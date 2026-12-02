# Failure mode and trace analysis

[Open the interactive report](index.html). Download the HTML to use both views offline.

The taxonomy view links an expandable L1, L2 and L3 tree to the failure distribution. Filter by evaluation, configuration or task family. Joint pass rates come from the stored scoring rule. The label selector switches between the scoring rule and the saved trajectory review. Each failure has one primary label. One episode can miss multiple checks.

The trace view starts at the grader. Select a failed check to see the recorded result and threshold when available. A check review then shows the last relevant recorded step, the terminal decision, and how the submitted behavior affected the check. The episode-wide review stays separate. The public report includes a development example and a moving-fault example from the replication. The private report includes every failed or externally interrupted attempt and reviewed disagreement covered by the saved evidence. The report retains the 704 historical decoder records. The fresh-seed view incorporates the 56 early replication results once.

Start from the frozen grader record for each check. Review the available trace backwards. Cite the last relevant statement, tool action, or result. Link it to the final decision or submitted artifact that the grader measured. Leave a missing link explicit. The private report verifies the cited excerpts against the archived records and binds the review to the check results. Related excerpts are search matches for review. A causal claim requires a controlled comparison.

The owner report shows separate checks for fault scope, change over time, and affected qubits when the grader saved the submitted fields. An episode can miss several of these checks. Older archives can show a single diagnosis result.

Historical reviewer inputs sometimes shortened long outputs. Some recovered archives lack full checksums. Replication reviews cover archived Codex output without middle cuts. The report lists the number of budget stops with a possible uncaptured tail.

The owner report can show audited failures from the additional decoder evaluations under **Additional decoder evaluations** in the trace filter. Each row is tied to the exact recorded score, launch settings, and trajectory. The taxonomy chart and replication total use the original study population.

## Refresh from a verified snapshot

Run after the results and trajectory audit record the same snapshot.

    uv run python scripts/failure_report.py PRIVATE_EVIDENCE_DIR docs/failure-analysis/index.html
    uv run python scripts/failure_report.py PRIVATE_EVIDENCE_DIR PUBLIC_REPORT.html --private-output /absolute/path/to/PRIVATE_REPORT.html

The public report uses grouped counts and two approved examples. Keep the private report outside the repository.
