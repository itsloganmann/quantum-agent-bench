"""Run a solution's solve(data) in a fresh, isolated Python process. Same file in every env.

The child runs in the benchmark's macOS sandbox with a clean environment. Its temporary
directory contains a staged solution and only the current input. The solver returns JSON.
The grader never unpickles solver output.

Data ablation (maintainers): with MISMATCH_ABLATE=1 in the grader's environment, each call hands
the solver the previous instance's data instead of its own (the first instance keeps its own,
which can only raise the ablated score). A task that needs its data must then collapse; see
run_all.py --ablate. The solver's environment is stripped, so it cannot see the flag.
Licence: Apache-2.0.
"""

import json
import os
import pickle
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from qec_drift.agent.sandbox import profile

SANDBOX = Path("/usr/bin/sandbox-exec")
FILE_LIMIT = 5_000_000

_CHILD = r"""
import importlib.util, json, pickle, resource, sys
sol, tmp = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3])
resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
sys.path.insert(0, tmp)
import numpy as np
def plain(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError("solver must return JSON-compatible values")
with open(tmp + "/data.pkl", "rb") as f:
    data = pickle.load(f)
spec = importlib.util.spec_from_file_location("solution", sol)
mod = importlib.util.module_from_spec(spec)
sys.modules["solution"] = mod
spec.loader.exec_module(mod)
out = mod.solve(data)
with open(tmp + "/out.json", "w") as f:
    json.dump(out, f, default=plain, allow_nan=True)
"""


_PREV = []


def _bounded_file(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as file:
        info = os.fstat(file.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > FILE_LIMIT:
            raise ValueError("expected a bounded regular file")
        value = file.read(FILE_LIMIT + 1)
        if len(value) > FILE_LIMIT:
            raise ValueError("file exceeds the solver file limit")
        return value


def run_solver(solution_path, data, timeout_s):
    """Return (ok, output_or_error_text, seconds). Require an OS sandbox before grading."""
    if sys.platform != "darwin" or not os.access(SANDBOX, os.X_OK):
        raise RuntimeError("Readout grading requires the macOS sandbox-exec")
    if os.environ.get("MISMATCH_ABLATE") == "1":
        _PREV.append(data)
        data = _PREV.pop(0) if len(_PREV) > 1 else data
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="solve_") as directory:
        work = Path(directory).resolve()
        solution = work / "solver.py"
        try:
            solution.write_bytes(_bounded_file(solution_path))
        except (OSError, ValueError):
            return False, "invalid solution file", time.monotonic() - start
        with (work / "data.pkl").open("wb") as file:
            pickle.dump(data, file)
        env = {
            "PATH": "/usr/bin:/bin",
            "HOME": str(work),
            "OMP_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "VECLIB_MAXIMUM_THREADS": "1",
        }
        cmd = [
            str(SANDBOX),
            "-p",
            profile(work, read=(Path(sys.prefix).resolve(),)) + "\n(deny process-fork)",
            sys.executable,
            "-I",
            "-c",
            _CHILD,
            str(solution),
            str(work),
            str(FILE_LIMIT),
        ]
        with subprocess.Popen(
            cmd,
            cwd=work,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        ) as child:
            try:
                child.wait(timeout=timeout_s)
            except subprocess.TimeoutExpired:
                return False, "timeout", time.monotonic() - start
            finally:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
        if child.returncode:
            return False, f"solver exit {child.returncode}", time.monotonic() - start
        try:
            output = json.loads(_bounded_file(work / "out.json"))
        except (OSError, ValueError, TypeError, RecursionError):
            return False, "malformed output", time.monotonic() - start
        return True, output, time.monotonic() - start
