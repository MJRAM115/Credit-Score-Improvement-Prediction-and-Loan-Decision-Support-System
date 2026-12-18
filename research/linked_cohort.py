"""Offline study on one linked cohort. Keep all applicant records outside Git."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import f1_score, mean_absolute_error, roc_auc_score

FEATURES = ["score_now", "income", "monthly_debt", "utilisation_pct", "delay_days"]


def read(path):
    data = pd.read_csv(path, dtype={"borrower_key": str})
    required = FEATURES + ["borrower_key", "as_of", "score_90d", "approved"]
    if sorted(data.columns) != sorted(required) or data.isna().any().any():
        raise ValueError("Expected complete linked records with the documented columns")
    keys = data.borrower_key.str.strip()
    if keys.eq("").any() or keys.duplicated().any():
        raise ValueError("Use one row per pseudonymous borrower")
    data["borrower_key"] = keys
    data["as_of"] = pd.to_datetime(data.as_of, format="%Y-%m-%d", errors="raise")
    values = data[FEATURES + ["score_90d", "approved"]].to_numpy(float)
    if (not np.isfinite(values).all() or set(data.approved) != {0, 1}
            or (data.income <= 0).any() or (data.monthly_debt < 0).any()
            or not data.utilisation_pct.between(0, 100).all()
            or not data[["score_now", "score_90d"]].apply(
                lambda col: col.between(300, 900)).all().all()):
        raise ValueError("Check numeric fields, score range and presence of both decisions")
    return data


def study(train, valid, future):
    fit, dev = read(train), read(valid)
    seen = set(fit.borrower_key)

    def check(previous, current):
        if seen.intersection(current.borrower_key):
            raise ValueError("Borrower overlap across partitions")
        if previous.as_of.max() + pd.Timedelta(days=90) >= current.as_of.min():
            raise ValueError("Allow all 90-day outcomes to mature before the next period")
        seen.update(current.borrower_key)

    check(fit, dev)
    x = fit[FEATURES]
    reg = HistGradientBoostingRegressor(random_state=42, early_stopping=False)
    reg.fit(x, fit.score_90d - fit.score_now)
    candidates = []
    for weight in [None, "balanced"]:
        model = HistGradientBoostingClassifier(class_weight=weight, random_state=42,
                                               early_stopping=False).fit(x, fit.approved)
        prob = model.predict_proba(dev[FEATURES])[:, 1]
        for threshold in np.arange(1, 20) / 20:
            score = f1_score(dev.approved, prob >= threshold, average="macro")
            candidates.append((score, threshold, weight, model))
    best, cutoff, weight, classifier = max(candidates, key=lambda row: row[0])
    # Freeze both choices before opening the later evaluation file.
    use_reg = mean_absolute_error(dev.score_90d - dev.score_now,
                                  reg.predict(dev[FEATURES])) < (dev.score_90d - dev.score_now).abs().mean()
    test = read(future)
    check(dev, test)
    delta = test.score_90d - test.score_now
    predicted = reg.predict(test[FEATURES]) if use_reg else np.zeros(len(test))
    p = classifier.predict_proba(test[FEATURES])[:, 1]
    return dict(rows=len(test), score_model="boosting" if use_reg else "no change",
                score_change_mae=mean_absolute_error(delta, predicted),
                no_change_mae=float(delta.abs().mean()), class_weight=weight,
                threshold=float(cutoff), validation_macro_f1=best,
                historical_decision_macro_f1=f1_score(test.approved, p >= cutoff, average="macro"),
                historical_decision_auc=roc_auc_score(test.approved, p),
                input_sha256=[hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in (train, valid, future)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("train", "validation", "future"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(study(args.train, args.validation, args.future), indent=2))
