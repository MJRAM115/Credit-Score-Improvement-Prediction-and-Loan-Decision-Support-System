# Holdout results

[The CSV](holdout_metrics.csv) compares the original and tuned versions of all six model variants. Credit category movement reports macro F1, precision, and recall. Binary variants report positive-class values. Some variants use the same held-out records with different input features.

Regenerate the CSV and [credit category confusion matrix](../plots/credit_category_confusion.svg) with `python metrics/export_holdout.py`. The [original aggregate results](../research/holdout.json) include the paired bootstrap intervals. See the [research guide](../research/README.md) for evaluation details, including prior use of the holdout.
