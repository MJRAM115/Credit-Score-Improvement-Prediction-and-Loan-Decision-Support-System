"""Export aggregate holdout metrics and a confusion matrix for the project review."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = ("Decline", "Unchanged", "Improve")
TASKS = {
    "score": "credit category movement",
    "core": "loan repayment difficulty (core)",
    "expanded": "loan repayment difficulty (expanded)",
    "external": "loan repayment difficulty (external scores)",
    "card": "next-month card default (core)",
    "card_ratio": "next-month card default (ratios)",
}


def export_metrics(holdout):
    with (ROOT / "results" / "holdout_metrics.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([
            "variant", "task", "version", "rows", "f1_average", "f1", "roc_auc",
            "precision", "recall",
        ])
        for key, task in TASKS.items():
            for version in ("before", "after"):
                result = holdout[key][version]
                writer.writerow([
                    key, task, version, result["n"],
                    "macro" if key == "score" else "positive_class",
                    *(f"{result[field]:.6f}" for field in ("f1", "auc", "precision", "recall")),
                ])


def export_matrix(result):
    matrix = result["cm"]
    cells = []
    for i, row in enumerate(matrix):
        for j, count in enumerate(row):
            x, y = 224 + 148 * j, 123 + 82 * i
            fill, text = ("#353535", "#fff") if count > 500 else ("#f4f4f4", "#1c1c1c")
            weight = "bold" if i == j else "normal"
            cells.append(f'<rect x="{x}" y="{y}" width="148" height="82" fill="{fill}" stroke="#666"/>')
            cells.append(
                f'<text x="{x + 74}" y="{y + 50}" fill="{text}" font-size="26" '
                f'font-weight="{weight}" text-anchor="middle">{count:,}</text>'
            )
    for index, name in enumerate(OUTCOMES):
        cells.append(f'<text x="{298 + 148 * index}" y="110" text-anchor="middle">{name}</text>')
        cells.append(f'<text x="207" y="{171 + 82 * index}" text-anchor="end">{name}</text>')
    title = "Credit category movement"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="720" height="432" viewBox="0 0 720 432" role="img" aria-label="{title} confusion matrix">
  <rect width="720" height="432" fill="white"/>
  <g font-family="Arial,sans-serif" font-size="18" fill="#1c1c1c">
    <text x="38" y="44" font-size="30" font-weight="bold">{title}</text>
    <text x="38" y="74">Tuned model on {result["n"]:,} held-out cases</text>
    <text x="446" y="403" text-anchor="middle">Predicted outcome</text>
    <text x="46" y="249" transform="rotate(-90 46 249)" text-anchor="middle">Actual outcome</text>
    {chr(10).join(cells)}
  </g>
</svg>
'''
    (ROOT / "plots" / "credit_category_confusion.svg").write_text(svg, encoding="utf-8")


def main():
    holdout = json.loads((ROOT / "research" / "holdout.json").read_text(encoding="utf-8"))
    export_metrics(holdout)
    export_matrix(holdout["score"]["after"])


if __name__ == "__main__":
    main()
