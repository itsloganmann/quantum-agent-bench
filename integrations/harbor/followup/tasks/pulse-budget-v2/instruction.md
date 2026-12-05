# Calibrate a pulse within time and shot budgets

Read `/app/observations.json`. Each case has four simulated pulse searches. For each option, the table gives its search size, total run time in milliseconds, calibration shot count and number of successful shots. Success means that a binary fidelity probe returned the target outcome.

Choose one protocol that meets all three limits in the row. The run time cannot exceed `max_ms`. The shot count must reach `min_shots`. The lower end of the two-sided 95% Wilson interval must reach `min_lower_95`. Compare unrounded values. Among eligible options, aim for the highest fidelity on new shots from the same simulated device. Return `defer` if none qualifies.

For p = successes / shots, n = shots and z = 1.95996398454, the Wilson lower end is

```text
(p + z²/(2n) - z*sqrt(p*(1-p)/n + z²/(4n²))) / (1 + z²/n)
```

Write one JSON object to `/app/submission.json`, keyed by case ID. Each value has only `protocol` and `lower_95`. Give `lower_95` as a decimal probability rounded to four places, or null for defer. Example shape only:

```json
{"B01":{"protocol":"local","lower_95":0.9472}}
```

The verifier awards separate credit for feasibility, the reported confidence bound and fidelity measured using independent simulated shots.
