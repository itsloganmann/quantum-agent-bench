# Identify the valid readout window

Read `/app/observations.json`. Each case describes two views of a synthetic calibration with known prepared states 0 and 1. Each view reports the two class means in that order and a pooled within-class standard deviation. The two views estimate the same readout separation. They may disagree.

A window is valid when the underlying pooled noise is at or below `noise_ceiling` and the difference between the views' underlying midpoints is at or below `agreement_ceiling`. Use the shown estimates as evidence. The midpoint of a view is the mean of its two class means. Treat small discrepancies near the ceilings as uncertain observations from finite shots.

Use `defer` for a window that fails the validity check. Otherwise compare the fixed nominal threshold with each view's midpoint. A rule assigns state 1 to a measurement at or above its threshold. Keep `retain` unless a new threshold is expected to reduce balanced assignment error by at least the stated minimum. Balanced error is the mean of the two state error rates. A successful recalibration uses either `view-a` or `view-b` as its threshold.

Write one JSON object to `/app/submission.json` keyed by case ID. Each value has only boolean `valid_window` and `rule` with one of the four names above. The verifier checks window validity, the decision and balanced error on new simulator measurements.

```json
{"R01":{"valid_window":false,"rule":"defer"}}
```
