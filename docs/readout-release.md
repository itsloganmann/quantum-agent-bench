# Install and replay the public readout grader

`qec-drift` 0.3.0 includes the readout grader and its calibration-only starter solution.
The readout grader requires macOS with `/usr/bin/sandbox-exec`. It runs the solution
in a separate process under that sandbox.

From a fresh directory containing the release wheel, run:

```sh
uv init --bare --no-workspace --name qab-readout-replay --python 3.12.13
uv add --python 3.12.13 --link-mode copy ./qec_drift-0.3.0-py3-none-any.whl \
  numpy==2.5.4 scipy==1.18.1
env -u MISMATCH_SEED -u MISMATCH_ABLATE uv run --locked --python 3.12.13 \
  python -Im qec_drift.readout_drift.evaluate --quick --tier hard --report report.json
```

Use the copied project environment created above. On macOS, `uv run --isolated --with`
can resolve NumPy in uv's archive cache, which the sandboxed solver cannot read,
even with `--link-mode copy`. A report with NumPy import errors indicates an
installation failure. A successful replay has `summary.errors` equal to zero.

The expected output is `0.5000`. The report lists eight cases, in order:
`4001`, `4004`, `4006`, `4009`, `4016`, `4017`, `4018`, `4019`.
All eight submissions are valid. The first four score 0 and the last four score 1.
Pass `--solution /path/to/solution.py` to grade a different submission.

The grader regenerates the public cases from their seeds. Kaggle distributes the
[version 1 synthetic inputs](https://www.kaggle.com/datasets/loganmann24/quantum-agent-bench-synthetic-readout/versions/1)
under CC BY 4.0. The
[original fixed replay](https://qab-replay-43dae2.pages.dev/review/43dae23fb4b5/quantum-agent-bench-readout-replay.zip)
pins its own source and documents the expected case-level results.

See [LICENSE](../LICENSE) and [NOTICE](../NOTICE) for the software license and scope.
