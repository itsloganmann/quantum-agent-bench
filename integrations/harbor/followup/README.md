# Quantum Agent Bench Harbor follow-up

This cohort has four simulated quantum-engineering tasks and one fictional post-quantum cryptography readiness task. It has its own calibration and score table. The published 45-task study and its 495 rollouts have their original task versions and settings.

## Tasks and calibration

The score is the mean of the deterministic rubric across the fixtures in one rollout. Each model completed one rollout per accepted task at high reasoning effort through the signed-in Codex app server. The models received the instructions and observations as text, with tools disabled. Harbor's separate Docker verifier ran the oracle and empty-submission checks using the same grader. These scores describe calibration on these fixtures.

| Task | Environment | Fixtures | Fixed baseline | GPT-6.2 Astra | GPT-6.2 Sol |
| --- | --- | ---: | ---: | ---: | ---: |
| [pulse-budget-v2](tasks/pulse-budget-v2/instruction.md) | Control pulses | 12 | 60.7% | 92.7% | 92.7% |
| [detector-transfer-v2](tasks/detector-transfer-v2/instruction.md) | Error correction | 12 | 35.1% | 98.8% | 98.8% |
| [readout-window-v1](tasks/readout-window-v1/instruction.md) | Readout | 8 | 42.2% | 86.6% | 74.6% |
| [pulse-retune-v2](tasks/pulse-retune-v2/instruction.md) | Control pulses | 12 | 61.7% | 85.8% | 85.8% |
| [pqc-migration-v3](tasks/pqc-migration-v3/instruction.md) | PQC readiness | 20 | 27.4% | 98.0% | 98.2% |

The simulator cases use independent draws for calibration and grading. Pulse tasks use a synthetic one-qubit rotation model. Detector events come from a distance-three, three-round Stim surface code. Readout uses two sampled Gaussian views and disjoint prepared-state verification shots. The fictional migration exercise uses planned compatibility evidence and offline rehearsal outcomes. It covers standards selection, evidence, ordering and pilot reliability.

The baseline policies use the fastest feasible search, an identity detector conversion with refusal to certify, the nominal readout threshold, a fixed first pulse probe, and standards-only migration, respectively. Every accepted task passed the Harbor oracle and earned zero from the empty submission. Focused offline tests also verify the deliberate mistakes described in the task references.

All 20 model rollouts across task revisions were scored and reviewed. The accepted versions account for 10 rollouts and 128 case reviews. Earlier versions account for 10 rollouts and 112 case reviews. We recorded one Harbor setup rejection and ten unscored verifier trials during packaging. Those were infrastructure events outside the model scores.

Each failed rubric check is linked in the private audit to the submitted case decision when the captured response establishes that link. The aggregate includes primary case labels, failed-check counts and link coverage. The recorded provider summaries were empty. [Calibration results](calibration-results.json) · [Failure taxonomy](../../../docs/failure-taxonomy.md)

## Run Harbor locally

Harbor 0.27.0 uses separate agent and verifier images for this export. The agent image contains the observations. The operator bundle also includes the grading references and a reference submission. Keep that bundle outside the agent's working copy and any published dataset.

From the repository root, with Docker running:

```sh
run_dir=$(mktemp -d)
umask 077
uv run python -c 'import secrets; print(secrets.token_hex(32))' > "$run_dir/seed"
uv run python integrations/harbor/followup/export.py \
  --seed-file "$run_dir/seed" --split calibration-v1 --output "$run_dir/bundle"
uvx --from 'harbor==0.27.0' harbor run \
  -p "$run_dir/bundle/tasks" -a oracle -n 2 -o "$run_dir/results"
uvx --from 'harbor==0.27.0' harbor run \
  -p "$run_dir/bundle/tasks" -a nop -n 2 -o "$run_dir/results"
```

A new seed reproduces the task contract with new fixtures. Keep the seed and the emitted bundle manifest to reproduce a particular run. Use `--task` to select one or more named task versions. The first line of `reward.txt` is the scalar Harbor reward. The private verifier log `score.json` contains the fixture scores and measured checks.

## Training and challenge split

The disclosed training sample contains one example fixture per task. The examples use a separate training seed and are available for practice or training. The challenge seed commitment and accepted task contract were frozen before any challenge rollout. Its fixtures and labels stay with the operator. [Training examples](pilot-training-v1.json) · [Frozen comparison protocol](pilot-protocol-v1.json)

For a before/after pilot, register both model snapshots, the settings, the scorer hash, the ordered challenge task list and the run budget before scoring either snapshot. Use the same task versions, cases, tools, effort and attempt budget. Compare the paired case scores and counts of missing or failed attempts. Retain each original trajectory. Keep model adaptation on the training side of the split. The pilot is a design for a future comparison.

## Sources

The four simulated engineering tasks use broad ideas from the pinned Anthropic release as starting points. They test lab decisions in simulation. The migration task uses NIST's published algorithm roles and migration guidance.

- Resource scaling, representation-preserving reductions, low-noise conditions and adaptation. [Four-paper release index](https://github.com/anthropics/formal-math/blob/44431b0b294e191241f480adc840c811fda1f44e/lattices/README.md)
- NIST guidance on a planned transition, including the December 3 assessment. [NIST assessment](https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security) · [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final)
- ML-KEM key establishment, ML-DSA signatures and SLH-DSA signatures. [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) · [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) · [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)
