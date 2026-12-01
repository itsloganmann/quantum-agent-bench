# Literature and novelty audit

Search and verification dates were 11, 13, 14, 18, 22, and 26 November 2026. The targeted search covers the Quantum Agent Bench calibration and error-correction tasks and trajectory audit.

## Verification standard

The bibliography contains 30 papers. We checked primary records for titles, cited authors, dates, and link destinations. Journal entries use publisher metadata. Preprints use arXiv records.

Additional checks are recorded for [decoder priors and recovery advice](evidence/reference-verification-20261113.json) and [Quantum-Harbor](evidence/reference-verification-20261114.json).

The [18 November verification](evidence/reference-verification-20261118.json) records FrontierChallenge's arXiv metadata, revised PDF, and DataCite record. Its PDF uses the collective byline Apodex Team and lists the individual authors in Appendix A. The bibliography follows that contributor list and the matching metadata.

The first page of the RL-control preprint uses a collective institutional byline. Its individual authors were verified in the full paper and the Nature/Crossref record. The Spitz journal title includes “in a Time-Dependent Environment”; this is the verified journal title, although the arXiv metadata uses a shorter title. The AlphaQubit 2 citation uses the initial preprint year, 2025, while the retrieved PDF is the revised March 2026 version. These are version differences, not different papers.

The online SSI environment is a verified project artifact, not a paper. It is identified as such in a footnote and does not occupy a bibliography entry. Third-party search snippets were used for discovery only. No uncertain or unverified paper remains in the bibliography. Verification details are in `evidence/reference-verification.json`, `evidence/arxiv-metadata.json`, and the five `evidence/crossref-*.json` records. Downloaded third-party PDFs are retained locally for checking and excluded from the distributable source bundle.

## Search record

The searches covered four neighborhoods: adaptive/learned QEC decoding, quantum coding-agent evaluations, general scientific-agent evaluations, and trajectory/judge reliability. Queries included:

- `large language model agents quantum error correction decoding benchmark noise drift diagnosis repair`
- `quantum error correction decoder noise drift calibration correlation adaptive decoding`
- `LLM agent quantum error correction benchmark AlphaQubit QECBench`
- `DGR Decoders Tackling Noise Drift and Correlated Noise arxiv`
- `surface code decoding SSI index agent benchmark scientific research`
- `LLM benchmark quantum error correction diagnose noise decoder agent benchmark 2026`
- `quantum computing agent benchmark decoder drift`
- `quantum coding benchmark QCoder Qiskit code LLM QuantumBench 2025 2026`
- `Why Do Multi-Agent LLM Systems Fail arxiv`
- `science agents benchmark Scientist-Bench ScienceAgentBench PaperBench SciCode`
- Exact-title and identifier searches for each retained reference, followed by official-record and PDF checks.
- On 13 November, follow-up searches covered scientific agents that design decoders, decoder calibration, and prior work on validating AI-proposed recovery updates under physical noise drift.

- On 14 November, indexed literature searches covered scientific coding agents, hidden-shot decoder evaluation, QEC fault diagnosis, and quantum engineering benchmarks. The Quantum-Harbor paper was checked against arXiv, its PDF, and DataCite.

- On 18 November, searches covered quantum error correction agents, decoder drift and diagnosis, and scientific workflow completion. FrontierChallenge was added for its completion criteria and trajectory analysis. AG-CoT was screened against its arXiv record and PDF. It studies verified Clifford-circuit synthesis, which falls within the circuit-synthesis precedent already represented by StabilizerBench.

Sources were screened for a concrete overlap with the paper's task, evaluation method, or failure analysis. Primary abstracts and relevant method descriptions support the scope distinctions below. Search absence cannot establish priority, and the paper makes no universal “first” claim. New papers after the search date may narrow the contribution further.

## Source-by-source overlap and claim support

| Key | Verified primary source | What overlaps | Defensible distinction or use in this paper | Locator |
|---|---|---|---|---|
| `harbor` | Guo et al., 2026, [arXiv:2609.17439](https://arxiv.org/abs/2609.17439) | QIQCBench includes an agent task that retunes a lattice-surgery decoder after merging patches introduces correlated errors. Acceptance uses fresh syndrome records. The benchmark verifies execution evidence and reports broad failure categories. | The closest joint task and verification precedent. The error-correction track requires an explicit planted-fault diagnosis across multiple drift families and reports decoder-specific failure modes for score-linked trajectories. | Figure 1(b), Sections II.1 and II.4. |
| priors | Sivak, Newman, and Klimov, 2024, [Physical Review Letters](https://doi.org/10.1103/PhysRevLett.133.150603) | Tunes decoder priors against measured logical error in repetition and surface codes. | Prior work on optimizing the decoder against the physical outcome. The error-correction track evaluates coding agents that both diagnose faults and submit a decoder. | Abstract and introduction. |
| adviser | Özgüler, 2026 preprint, [arXiv:2609.19090](https://arxiv.org/abs/2609.19090) | Tests AI-proposed recovery updates against an independent calibration check under uncertainty and drift. | Prior work on trusted evaluation and syndrome ambiguity. The error-correction track scores diagnosis and executable repair on hidden shots across a common task set. | Abstract and Section I. |
| `spitz` | Spitz et al., 2018, [DOI](https://doi.org/10.1002/qute.201800012) | Infers matching weights from syndrome data in a changing environment. | An early adaptive decoding method that estimates noise from syndromes. | Abstract and adaptive-weight method. |
| `dgr` | Wang et al., 2023 preprint, [arXiv:2311.16214](https://arxiv.org/abs/2311.16214) | Reweights decoding graphs for drift and correlated errors. | Prior method, not an implemented baseline reproduction in this audit. | Abstract; alignment and correlation reweighting sections. |
| `alpha` | Bausch et al., 2024, [DOI](https://doi.org/10.1038/s41586-024-08148-8) | Learns surface-code decoding with a recurrent transformer. | Establishes learned decoding; no superiority claim is made against it. | Abstract and decoder architecture. |
| `alpha2` | Senior et al., 2025 preprint, [arXiv:2512.07737](https://arxiv.org/abs/2512.07737) | Scalable, real-time learned topological-code decoding. | Reports real-time decoding performance. Our simulation evaluates decoder accuracy. | Abstract; revised PDF first page. |
| `rl` | Sivak et al., 2026, [DOI](https://doi.org/10.1038/s41586-026-10759-2) | Uses QEC detection signals to steer physical controls against drift. | Experimental autonomous adaptation predates this paper. Our agents write software in simulation. | Abstract and injected-drift experiment. |
| `stim` | Gidney, 2021, [DOI](https://doi.org/10.22331/q-2021-07-06-497) | Stabilizer-circuit simulation. | Simulator dependency and scope of ground truth. | Abstract and simulator description. |
| `sparse` | Higgott and Gidney, 2025, [DOI](https://doi.org/10.22331/q-2025-01-20-1600) | Efficient minimum-weight matching. | Decoding infrastructure, not evidence that our custom adaptive reference is literature-equivalent. | Abstract and implementation. |
| `stabilizer` | Paz et al., 2026, [arXiv:2604.21287](https://arxiv.org/abs/2604.21287) | Agent-assisted QEC circuit synthesis with verification. | QEC agents and simulator verification are prior art. Our output is a deployment decoder plus explicit noise diagnosis. | Abstract; task definitions. |
| `qcoder` | Mikuriya et al., 2025, [arXiv:2510.26101](https://arxiv.org/abs/2510.26101) | Quantum code generation with simulator feedback. | An earlier benchmark for quantum programming. | Abstract; benchmark formulation. |
| `quanbench` | Slim et al., 2026, [arXiv:2604.08570](https://arxiv.org/abs/2604.08570) | Quantum code generation across multiple frameworks. | Related programming benchmark rather than a planted physical drift-and-diagnosis contract. | Abstract; aligned task design. |
| `apidrift` | Rasyidi and Faiz, 2026, [arXiv:2607.04072](https://arxiv.org/abs/2607.04072) | Quantum code failure and documentation-guided repair under SDK changes. | Software API drift differs from the physical noise drift in this study. | Abstract; version-fidelity protocol. |
| `quantumaudit` | Seefried et al., 2026, [arXiv:2610.28678](https://arxiv.org/abs/2610.28678) | Quantum-code benchmark and evaluator defects; output validity and uncertainty. | Closest evaluation-audit precedent. This paper cannot claim to discover evaluator failure in quantum coding. | Abstract; evaluator audits. |
| `scicode` | Tian et al., 2024, [arXiv:2407.13168](https://arxiv.org/abs/2407.13168) | Scientist-curated research coding. | Prior broad scientific coding evaluation; ours separates planted-fault diagnosis from executable recovery in one domain. | Abstract; benchmark construction. |
| `scienceagent` | Chen et al., 2024 preprint, [arXiv:2410.05080](https://arxiv.org/abs/2410.05080) | Data-driven scientific tasks completed by language agents. | Prior scientific workflow evaluation; no broad “first scientific-agent benchmark” claim is warranted. | Abstract; task extraction and grading. |
| `mle` | Chan et al., 2024 preprint, [arXiv:2410.07095](https://arxiv.org/abs/2410.07095) | Kaggle-derived machine-learning engineering competitions. | A precedent for scoring executable deliverables in a different domain. | Abstract; competition/evaluation setup. |
| `paperbench` | Starace et al., 2025, [arXiv:2504.01848](https://arxiv.org/abs/2504.01848) | Agents replicate research, with explicit grading. | Research-workflow precedent. A generated paper alone is not evidence of a completed experiment. | Abstract; task and grading descriptions. |
| `frontierchallenge` | Su et al., 2026, [arXiv:2608.24979](https://arxiv.org/abs/2608.24979) | Grades completion of scientific artifact bundles and analyzes incomplete agent trajectories. | Prior work on scientific delivery and contract failures. The error-correction track jointly scores a planted diagnosis and executable decoder repair on simulated deployment shots. | Sections 3, 4.2, and 4.6; Appendix A for authors. |
| `scigym` | Shen et al., 2026, [arXiv:2602.12984](https://arxiv.org/abs/2602.12984) | Multistep scientific tool use. | Broad tool-use evaluation precedes this domain-specific audit. | Abstract; environment and evaluation suite. |
| `sciarena` | Liu et al., 2026, [arXiv:2606.12736](https://arxiv.org/abs/2606.12736) | Scientific agent challenges across scales. | Broad scientific-agent research context, not a baseline result compared numerically here. | Abstract; benchmark scope. |
| `mast` | Cemri et al., 2025, [arXiv:2503.13657](https://arxiv.org/abs/2503.13657) | Empirical trajectory taxonomy, including expert annotation. | Failure taxonomies are established. Our priority tree is decoder-specific and lacks independently established human agreement. | Abstract; taxonomy and annotation method. |
| `judge` | Zheng et al., 2023, [arXiv:2306.05685](https://arxiv.org/abs/2306.05685) | LLM judging, agreement, and biases. | Supports treating automated agreement as fallible. The development-set audit found four labels that implied sufficient repair when measured recovery fell below the required floor. | Abstract; limitations of model judges. |

Separate verified project artifact: [OpenSSI surface-code environment](https://openssi.dev/ssi-index/environments/surface-code-decoding/), “The task”, “What the agent develops”, and “How it is judged”. It already evaluates an agent developing a surface-code decoder from experimental data. Our paper therefore does not claim the first agent-written QEC decoder.

## Follow-up search on 22 November

We searched for quantum calibration and drift benchmarks, recent QEC noise learning, and scientific-agent trajectory audits. The following preprints extend the comparison. The links point to the primary versions reviewed.

| Study | Overlap and scope | Locator |
|---|---|---|
| Isogawa et al., *Agentic AI for Scientific Reasoning in Autonomous Quantum Sensing Experiments* (2026). [arXiv:2607.25145v1](https://arxiv.org/html/2607.25145v1) | The Ramsey checkpoint benchmark asks agents to infer a residual calibration offset from real measurement records. The error-correction track evaluates planted faults in simulated error-correction data and verifies the submitted decoder on hidden shots in the same task. | Ramsey checkpoint benchmark in Results and Methods. |
| Gong and Hu, *Provably Efficient Self-Calibrating Quantum Fault Tolerance* (2026). [arXiv:2608.05686v2](https://arxiv.org/html/2608.05686v2) | Uses syndrome measurements to track drifting analog controls. Its convergence and tracking guarantees apply to the proposed calibration algorithm. The error-correction track measures how well coding agents diagnose drift and update decoder software. | Abstract and Section II.3. |
| Zhong et al., *SCI-AGENT-EXAM: Benchmarking Agents on Scientific Research Tasks* (2026). [arXiv:2610.32441v1](https://arxiv.org/html/2610.32441v1) | Jointly evaluates scientific reports and executable artifacts and rescores workspace snapshots to measure regressions and recovery. The error-correction track pairs known fault labels and hidden logical outcomes with a decoder-specific failure taxonomy. | Section 3.4 and Figure 5. |
| Siow et al., *RIDAR: Safeguarding Research Integrity in Autonomous Research Agents via Automated Detection and Runtime Intervention* (2026). [arXiv:2610.31372v2](https://arxiv.org/html/2610.31372v2) | Uses segment-level review and a second pass to identify research integrity violations. It provides a direct precedent for segmented trajectory review. The error-correction track assigns one primary failure label using observed behavior, submission evidence, and measured outcomes. | Post-hoc detection method and Section 6. |

Howe et al. learn fault probabilities from the internal iterations of a belief propagation decoder. This advances QEC noise learning and uses a different unit of analysis from the observable execution of a coding agent. [TCBP-JOBS, arXiv:2611.21321v1](https://arxiv.org/html/2611.21321v1)

## Calibration and readout follow-up on 26 November

We searched for quantum calibration benchmarks and for agents that fit pulse, frequency, and readout parameters under drift. The publisher and arXiv records below verify the bibliographic metadata. The articles and preprints establish the physical methods and evaluation precedents.

| Key | Primary source | Relevance | Locator |
|---|---|---|---|
| koch | Koch et al., 2007, [Physical Review A](https://journals.aps.org/pra/abstract/10.1103/PhysRevA.76.042319) | Introduces the transmon used as the control environment's device model. | Abstract and transmon design. |
| motzoi | Motzoi et al., 2009, [Physical Review Letters](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.103.110501) | Derives a derivative-based control pulse to reduce leakage. The benchmark gives a nominal pulse and grades the revised samples. | Abstract and pulse construction. |
| blais | Blais et al., 2021, [Reviews of Modern Physics](https://journals.aps.org/rmp/abstract/10.1103/RevModPhys.93.025005) | Reviews circuit QED and dispersive readout, the physical setting for the classification task. | Dispersive qubit readout. |
| qcaleval | Cao et al., 2026, [arXiv:2604.25884v1](https://arxiv.org/html/2604.25884v1) | Evaluates interpretation of calibration plots through separate questions. Quantum Agent Bench grades submitted repairs by applying them in simulation. | Evaluation protocol. |
| vibecal | Xu et al., 2026, [arXiv:2606.22376v1](https://arxiv.org/html/2606.22376v1) | Orchestrates calibration workflows on a physical transmon processor. The structured tasks supply fixed observations and use simulation for scoring. | Abstract and system-scale calibration results. |
| transmonagent | Tripathy and Krishnan, 2026, [arXiv:2607.03193v1](https://arxiv.org/html/2607.03193v1) | Measures hidden-parameter recovery and downstream gate fidelity in a sequential drifting transmon simulator. This is direct precedent for scoring both physics inference and repair. Our pilot uses fixed observations across three distinct environments. | Sections 3.5 and 4.4. |

## Claim boundary

The structured environments use fixed observations and simulator-scored diagnosis and repair at three independently simulated stages. The 20-case hosted pilot establishes feasibility at its stated rubric and case mix. The executable-decoder study combines nominal-to-deployment noise shift, explicit diagnosis, a decoder graded on hidden simulated observables, a joint pass rule, and a score-linked trajectory audit. The literature search supports positioning this combination as a specific benchmark and audit contribution. Claims are limited to the evaluated tasks and protocols.
