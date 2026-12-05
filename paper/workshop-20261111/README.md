# Quantum Agent Bench workshop paper

Logan Mann and Pranav Reddy, University of California, Santa Barbara. The circulation version uses the official ICML 2026 style and has four main pages, followed by references and an appendix.

- [Paper PDF](Quantum_Agent_Bench.pdf)
- [Earlier structured-task pilot](https://github.com/itsloganmann/quantum-agent-bench/blob/bdccba0c71cabfaf76fbe234306aee2a27a4b108/paper/workshop-20261111/Quantum_Agent_Bench.pdf) and [development paper](https://github.com/itsloganmann/quantum-agent-bench/blob/3c1fc049df884fc10ddfb2f7eceb774884ab9d7b/paper/workshop-20261111/QEC_Drift_Workshop_Paper.pdf)
- [Source](paper.tex), [appendix](appendix.tex), [results macros](results.tex), and [references](references.bib)
- [Literature and novelty review](LITERATURE_AND_NOVELTY_AUDIT.md) and [workshop format rules](WORKSHOP_FORMAT_RULES.md)
- [Pass rates](evidence/model-pass-rates.json), [taxonomy counts](evidence/hierarchical-taxonomy.json), and [figure data](evidence/paper-aggregates.json)

The paper describes the three simulated environments and a 20-case hosted pilot of their structured tasks. A separate executable-decoder study reports the percentage of tasks passed by each of 23 supported Codex configurations across the same 85 evaluation tasks. The appendix reports the earlier results on 23 tasks selected during development. The public data reproduce the figures and include one anonymous excerpt from an observable trajectory. The appendix also gives matched scores from 495 rollouts across the three environments. [Follow-up score and failure data](../../data/audits/three-environment-results.json). Full replay of the executable-decoder study requires the private trajectory archive and scoring fixtures.

## Build

Rebuild the PDF from the supplied source and vector figures with a recent TeX Live distribution:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build paper.tex
cp build/paper.pdf Quantum_Agent_Bench.pdf
```

To regenerate the figures from the public aggregate data:

```sh
uv run --no-project --with matplotlib==3.11.2 --with numpy==2.5.4 python make_figures.py
```

The hashes in `SHA256SUMS.json` describe the distributed files. The reference checks and upstream style provenance are in `evidence/`.
