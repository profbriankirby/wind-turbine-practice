"""
courseware.grader -- grade a student's module on the cases of an assignment and build the
result in Gradescope's results.json format (docs/PLAN.md decisions 4-7).

Case (one entry of cases/visible.json or cases/hidden.json):
    {"name": "...", "function": "glauert_optimum", "inputs": {...},
     "output_names": ["a", "ap", "phi_rad"], "outputs": {...expected...},
     "tolerances": {"a": {"rtol": 1e-6, "atol": 0}, ...}, "points": 5,
     "hidden": false, "index_input": "lam_r", "description": "..."}
Score of a case: points x (outputs within tolerance) / (outputs) -- partial credit per output.
Feedback: visible cases show, for a failed output, the worst entry (student's value,
expected value, allowed error, and the input there when index_input names it); hidden cases
show only which outputs failed and by how many entries (the expected values stay secret).

Execution (decision 6):
  "inprocess"  -- import the module here (the practice page in Pyodide, and tests);
  "subprocess" -- each case in a child process (courseware.runner) with a timeout, optionally
                  as another user (Gradescope: runuser -u student --), so the student's code
                  cannot read the expected values or stop the grader.
Results: {"score", "output", "tests": [{"name", "score", "max_score", "output",
"visibility"}], "execution_time"} -- the subset of Gradescope's results.json used here.

Packages: standard library + numpy.
"""

import json
import os
import subprocess
import sys
import time

from courseware.compare import compare_outputs
from courseware.runner import call_function, load_module

RUNNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runner.py")


# ---------------------------------------------------------------------------
# 1. Running one case
# ---------------------------------------------------------------------------
def run_case_subprocess(module_path, case, timeout_s=20.0, runas=None, python=None,
                        runner=None):
    """Reply of courseware.runner for one case in a child process (module header).
    runner: path of runner.py (on Gradescope a copy the unprivileged user can read, outside
    the source folder that holds the expected values)."""
    req = {"module": module_path, "function": case["function"], "inputs": case["inputs"],
           "output_names": case["output_names"]}
    cmd = [python or sys.executable, "-I", runner or RUNNER]
    if runas:
        cmd = ["runuser", "-u", runas, "--"] + cmd
    env = {"PATH": os.environ.get("PATH", ""), "HOME": "/tmp",
           "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}     # Windows needs SYSTEMROOT
    try:
        p = subprocess.run(cmd, input=json.dumps(req), capture_output=True, text=True,
                           timeout=timeout_s, env=env, cwd=os.path.dirname(module_path))
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "time limit exceeded (%.0f s)" % timeout_s}
    try:
        return json.loads(p.stdout)
    except ValueError:
        return {"ok": False, "error": "the program stopped without a result",
                "traceback": p.stderr[-1500:]}


# ---------------------------------------------------------------------------
# 2. Feedback text
# ---------------------------------------------------------------------------
def _fmt(x):
    return "%.6g" % x


def case_feedback(case, reply, results):
    """Text feedback of one case (module header)."""
    lines = []
    if case.get("description"):
        lines.append(case["description"])
    if not reply.get("ok"):
        lines.append("ERROR: %s" % reply.get("error"))
        if reply.get("traceback") and not case.get("hidden"):
            lines.append(reply["traceback"])
        return "\n".join(lines)
    for r in results:
        if r["ok"]:
            lines.append("OK    %s: %s" % (r["name"], r["message"]))
            continue
        line = "FAIL  %s: %s" % (r["name"], r["message"])
        if case.get("hidden") or "index" not in r:
            lines.append(line + ("  (hidden case: values not shown)" if case.get("hidden")
                                 else ""))
            continue
        where = "entry %s" % (r["index"][0] if len(r["index"]) == 1 else tuple(r["index"]))
        key = case.get("index_input")
        if key and len(r["index"]) == 1:
            try:
                where += " (%s = %s)" % (key, _fmt(case["inputs"][key][r["index"][0]]))
            except (KeyError, IndexError, TypeError):
                pass
        lines.append(line + "; worst at %s: yours %s, expected %s, allowed error %s"
                     % (where, _fmt(r["actual"]), _fmt(r["expected"]), _fmt(r["allowance"])))
    if reply.get("stdout"):
        lines.append("(your code printed: %s)" % reply["stdout"].strip()[:300])
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 3. Grading all cases
# ---------------------------------------------------------------------------
def grade(cases, module_path=None, source=None, executor="inprocess", timeout_s=20.0,
          runas=None, runner=None):
    """Grade the student's module (file module_path, or source text) on cases (module
    header).  Returns the results dict, plus per test the raw comparison under
    "details" (for the practice page's figures)."""
    t0 = time.time()
    mod, load_error = None, None
    if executor == "inprocess":
        try:
            mod = load_module(module_path, source)
        except Exception as err:                  # the student's syntax error etc.
            load_error = "your file could not be loaded: %s: %s" % (type(err).__name__, err)
    tests = []
    for case in cases:
        if load_error:
            reply = {"ok": False, "error": load_error}
        elif executor == "inprocess":
            reply = call_function(mod, case["function"], case["inputs"],
                                  case["output_names"])
        else:
            reply = run_case_subprocess(module_path, case, timeout_s, runas, runner=runner)
        res = compare_outputs(reply.get("outputs") if reply.get("ok") else None,
                              case["outputs"], case.get("tolerances"))
        n_ok = sum(r["ok"] for r in res) if reply.get("ok") else 0
        pts = float(case.get("points", 1))
        tests.append({"name": case["name"], "score": round(pts * n_ok / max(len(res), 1), 4),
                      "max_score": pts, "output": case_feedback(case, reply, res),
                      "visibility": "visible",
                      "details": {"ok": bool(reply.get("ok")), "results": res,
                                  "outputs": reply.get("outputs") if not case.get("hidden")
                                  else None, "hidden": bool(case.get("hidden"))}})
    score = sum(t["score"] for t in tests)
    total = sum(t["max_score"] for t in tests)
    n_full = sum(t["score"] == t["max_score"] for t in tests)
    summary = ("%d of %d checks fully passed; score %.1f of %.1f."
               % (n_full, len(tests), score, total))
    if load_error:
        summary = load_error + "\n" + summary
    return {"score": round(score, 4), "output": summary, "tests": tests,
            "execution_time": round(time.time() - t0, 3)}


def gradescope_results(results):
    """results without the "details" entries (Gradescope's results.json)."""
    out = dict(results)
    out["tests"] = [{k: v for k, v in t.items() if k != "details"} for t in results["tests"]]
    return out
