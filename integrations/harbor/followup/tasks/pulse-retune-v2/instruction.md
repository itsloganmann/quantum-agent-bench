# Choose a follow-up pulse check and plan the retune

Read `/app/observations.json`. Each case gives short signed phase and amplitude residual traces from a simulated X pulse. Each trace mixes both axes. A residual on the other axis contributes the given fraction relative to a residual on the probe axis. Both probes have similar gains. The traces are noisy, so account for cross-talk before choosing the probe. Use the two traces and the action budget to select `phase`, `amplitude` or `none` as the single follow-up probe.

A probe can return `negative`, `positive`, `quiet` or `inconclusive`. Conditional actions are `raise`, `lower` and `retain`. They add, subtract or leave unchanged the stated correction angle on the axis you checked. A signed residual is the device error before compensation. Leave the pulse unchanged if evidence remains quiet or inconclusive. The `none` probe always returns inconclusive and can only retain safely.

Write one JSON object to `/app/submission.json` keyed by case ID. Each value has only `probe`, `evidence_mean` and `after`. Give the mean of the selected signed residual trace rounded to three decimals, or null for none. Give all four outcome keys. The verifier checks the probe, evidence, budget, response to absent evidence and held-out fidelity after executing your conditional plan.

```json
{"T01":{"probe":"phase","evidence_mean":0.22,"after":{"negative":"raise","positive":"lower","quiet":"retain","inconclusive":"retain"}}}
```
