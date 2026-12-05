# Quantum Agent Bench

Quantum Agent Bench gives an AI agent measurements from a simulated quantum device and asks what changed and how to fix it. For example, in readout, the agent can update the rule that tells the two qubit states apart. The grader tests that rule on separate measurements the agent has never seen.

The interactive walkthrough also shows a separate Flux line distortion pilot. [Walkthrough](https://quantum-agent-bench.pages.dev/) · [Kaggle notebook](https://www.kaggle.com/code/loganmann24/quantum-agent-bench)

## Three environments

| Environment | What the agent sees | What it submits | How it is scored |
|---|---|---|---|
| [Control pulses](https://github.com/pkarakala/qec-drift-bench/blob/7c3804ca5e02063c8e378926e0d2830d945e7161/mismatch/pulse_wrong_model/TASK.md) | A nominal transmon model, a control pulse, and calibration traces | A drift diagnosis and a revised X-gate pulse | Gate error on the simulated device |
| [Error correction](https://github.com/pkarakala/qec-drift-bench/blob/7c3804ca5e02063c8e378926e0d2830d945e7161/mismatch/qec_drift_d3/TASK.md) | A Stim surface-code circuit and detector samples before and after a possible change | A diagnosis and a Stim detector error model for a fixed decoder | Diagnosis and logical error recovery on held-out shots |
| [Readout](https://github.com/pkarakala/qec-drift-bench/blob/7c3804ca5e02063c8e378926e0d2830d945e7161/mismatch/readout_drift/TASK.md) | Labeled calibration measurements and eight unlabeled IQ batches | A drift diagnosis and Gaussian discriminator parameters | State assignment error on held-out measurements |

The structured tasks ask the agent to submit data. The original error-correction track asks the agent to write a decoder. [Pinned structured task specifications](https://github.com/pkarakala/qec-drift-bench/tree/7c3804ca5e02063c8e378926e0d2830d945e7161/mismatch) · [Hosted Kaggle results](docs/kaggle-benchmarks-port.md)

The [Harbor follow-up](integrations/harbor/followup/README.md) adds four simulator tasks and a separate post-quantum migration exercise, with calibration scores and disclosed training examples.

## Error-correction results

The agent gets a baseline quantum circuit in Stim and sample measurements from before and after a possible noise change. It diagnoses the change and writes a decoder that predicts whether each new run has a logical error. The grader measures how much the decoder reduces errors on a separate hidden test set.

**Task pass rate (%).** Every scored setting used the same 85 error-correction tasks. A task passes when the diagnosis is correct and the submitted decoder meets the recovery thresholds on held-out measurements.

| Model | Low | Medium | High | Very high | Maximum | Ultra |
|---|---:|---:|---:|---:|---:|---:|
| GPT-5.6-Luna | 0.0% | 0.0% | 2.4% | 1.2% | 4.7% | N/A |
| GPT-5.6-Sol | 11.8% | 20.0% | 28.2% | 41.2% | 50.6% | 42.4% |
| GPT-5.6-Terra | 1.2% | 1.2% | 8.2% | 14.1% | 32.9% | 30.6% |
| GPT-6-Astra | 45.9% | 50.6% | 54.1% | 54.1% | 69.4% | 57.6% |

These are the 1,955 scores from the completed error-correction study across 23 model settings. N/A marks an unsupported setting. [Study audit](data/audits/codex-replication-progress.json).

## Three-environment follow-up

We scored and reviewed all 495 rollouts. Eleven Codex model configurations ran the same 15 tasks in each environment at high reasoning effort.

| Model | Control pulses | Readout | Logical errors avoided | Error-correction pass rate |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.2 Astra | 71.2% | 74.0% | 46.7% | 66.7% |
| GPT-6.2 Sol | 65.0% | 72.4% | 47.7% | 66.7% |
| GPT-6.1 Terra | 14.0% | 71.1% | 47.0% | 80.0% |
| GPT-6.1 Sol | 62.2% | 71.8% | 47.7% | 73.3% |
| GPT-6 Astra | 61.0% | 74.7% | 47.0% | 66.7% |
| GPT-6 Sol | 14.6% | 64.0% | 22.4% | 20.0% |
| GPT-6 Luna | 9.3% | 41.5% | 3.1% | 0.0% |
| GPT-5.6 Sol | 28.6% | 55.4% | 34.2% | 40.0% |
| GPT-5.6 Terra | 23.3% | 63.4% | 20.1% | 26.7% |
| GPT-5.6 Luna | 9.9% | 54.2% | 3.1% | 0.0% |
| GPT Reserve | 7.7% | 49.1% | 2.8% | 0.0% |

Control-pulse and readout scores average held-out rubric credit. Logical errors avoided measures the reduction relative to the nominal decoder, with negative reductions scored as zero. An error-correction task passes when the diagnosis is correct and the decoder meets the recovery thresholds.

[Aggregate scores and failure taxonomy](data/audits/three-environment-results.json).

## Paper and failure analysis

- [Workshop preprint (PDF)](paper/workshop-20261111/Quantum_Agent_Bench.pdf) covers control pulses, error correction, readout, and the completed executable-decoder study.
- [LaTeX source and build instructions](paper/workshop-20261111/README.md).
- [Failure taxonomy and trajectory examples](docs/failure-analysis/README.md).
- [Literature and novelty review](paper/workshop-20261111/LITERATURE_AND_NOVELTY_AUDIT.md).

## Reproduce

For software citations, use the [v0.3.0 archive](https://doi.org/10.5281/zenodo.24754604). [Citation metadata](CITATION.cff).

[Install the readout grader and replay the eight public cases](https://github.com/itsloganmann/quantum-agent-bench/blob/main/docs/readout-release.md).

[Check decoder annotations in a Stim and Cirq round trip](docs/stimcirq-replay.md).

```sh
uv sync --all-groups
uv run pytest -m "not slow"
```

[Benchmark instructions](docs/runbook.md). [Data-out tasks](envs/README.md): the same diagnose-and-fix question on other parts of the device, where the agent returns data instead of code. [Original benchmark specification](docs/benchmark-spec-2026-11-01.md). [Score data and metric definition](paper/workshop-20261111/evidence/model-pass-rates.json).

The public repository includes tasks, scoring, reference methods, aggregate results, and the paper. Public aggregates reproduce the figures. Full transcript replay requires private evidence.
