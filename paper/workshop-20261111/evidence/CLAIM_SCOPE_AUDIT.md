# Scope of the evidence

The benchmark measures diagnosis and repair in three simulated environments. The 20-case structured pilot uses distinct task rubrics and supports hosted feasibility. The executable-decoder study uses new fault locations and simulation seeds within the same task templates. It supports comparisons on those tasks. Generalization to unseen fault families, physical hardware, and repeated model samples remains open.

| Question | Evidence and limits |
|---|---|
| What was compared? | The 23 supported Codex model and reasoning configurations use the same 85 eligible tasks. The frozen CLI controls the harness. Provider weight revisions can vary. |
| How were scores measured? | Planted faults define the diagnosis targets. Hidden logical outcomes measure decoder performance. The pass rule requires both diagnosis and recovery. Task eligibility is determined before the model runs. |
| What varies across tasks? | Selected fault families, templates, and simulation draws. The paired bootstrap resamples task clusters and describes uncertainty across the task sample. Each configuration has one scored episode per task. |
| What did the trajectory reviewer see? | The archived streams, the score, and available decoder source. Every available archived section was reviewed in the replication. Two budget-stop attempts have unverified possible post-stop tails, disclosed in the appendix and the aggregate review coverage. Score-aware labels explain observable behavior. |
| Where is older evidence weaker? | Development tasks were selected after interim results. Older archives sometimes lack unique attempt identifiers or contain shortened views. The first 56 replication decoder snapshots were retained after scoring. Source-based subtypes are heuristic. |

The report keeps measured scores and reviewer judgments separate. The observed failures suggest interventions for follow-up experiments. Their effects were not measured here.
