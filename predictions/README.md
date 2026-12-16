# Example predictions

These outputs come from the tracked [trained model artifact](../models/models.json) using the existing fictional input examples. They illustrate output structure and do not contain customer records. Regenerate an example from the repository root.

```bash
python -m src.predict score > predictions/score.json
python -m src.predict core > predictions/core.json
python -m src.predict card > predictions/card.json
```
