"""
courseware.grader -- grade a student's module on the cases of an assignment and build the
result in Gradescope's results.json format (3_support/docs/PLAN.md decisions 4-7).

Case (one entry of cases/visible.json or cases/hidden.json, made by make_cases_<folder>.py from the
test plan in assignment_<name>.yaml):
    {"name": "...", "function": "glauert_optimum", "inputs": {...},
     "output_names": ["a", "ap", "phi_rad"], "outputs": {...expected...},
     "tolerances": {"a": {"rtol": 1e-6, "atol": 1e-9}, ...}, "hints": {"a": "..."},
     "points": 5, "hidden": false, "index_input": "lam_r", "description": "..."}
Score of a case: points x (outputs within tolerance) / (outputs) -- partial credit per output.

Wording: every sentence a student reads comes from the messages dict (course.yaml
"messages:" merged with the assignment's overrides, written to messages.json by the build;
3_support/docs/WHERE_TO_EDIT.md).  Templates use {named} fields; a field a template leaves out is
simply not shown, a misspelled one is shown as {name} (never a crash).
Feedback: visible cases show, for a failed output, the worst entry (student's value,
expected value, allowed error, and the input there when index_input names it); hidden cases
show only which outputs failed and by how many entries (the expected values stay secret);
both show the output's hint from the test plan.

Execution (decision 6):
  "inprocess"  -- import the module here (the design tool page in Pyodide, and tests);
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


class _Keep(dict):
    """format_map helper: an unknown {field} stays visible instead of raising."""
    def __missing__(self, key):
        return "{" + key + "}"


def say(messages, key, /, **fields):
    """The message `key` with its {fields} filled in (module header).  messages and key are
    positional-only, so a field may itself be called "key" (design_missing_key ...)."""
    return messages.get(key, key).format_map(_Keep(fields))


def _fmt(x):
    return "%.6g" % x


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
        return {"ok": False, "code": "time_limit", "details": {"seconds": "%.0f" % timeout_s}}
    try:
        return json.loads(p.stdout)
    except ValueError:
        return {"ok": False, "code": "crashed", "details": {},
                "traceback": p.stderr[-1500:]}


# ---------------------------------------------------------------------------
# 2. Feedback text (all wording from the messages dict)
# ---------------------------------------------------------------------------
def error_text(messages, reply):
    """The sentence for a failed run (codes of courseware.runner and of this module)."""
    code, d = reply.get("code", "crashed"), reply.get("details", {})
    if code == "exception":
        inner = d.get("error", "")
    else:
        inner = say(messages, code, **d)
    return say(messages, "error", error=inner)


def output_text(messages, case, r):
    """Lines for one output's comparison result r (courseware.compare)."""
    hidden = case.get("hidden")
    code = r["code"]
    if code == "ok":
        return [say(messages, "output_ok", output=r["name"], n=r["n"])]
    if code == "text_ok":
        return [say(messages, "output_text_ok", output=r["name"])]
    if code == "bad":
        line = say(messages, "output_bad", output=r["name"], n_bad=r["n_bad"], n=r["n"])
        if hidden:
            line += say(messages, "hidden_note")
        else:
            key = case.get("index_input")
            where = None
            if key and len(r["index"]) == 1:
                try:
                    where = say(messages, "entry_where_input", index=r["index"][0], input=key,
                                value=_fmt(case["inputs"][key][r["index"][0]]))
                except (KeyError, IndexError, TypeError):
                    where = None
            if where is None:
                idx = r["index"][0] if len(r["index"]) == 1 else tuple(r["index"])
                where = say(messages, "entry_where", index=idx)
            line += say(messages, "worst_entry", where=where, yours=_fmt(r["actual"]),
                        expected=_fmt(r["expected"]), allowed=_fmt(r["allowance"]))
        lines = [line]
    elif code == "missing":
        lines = [say(messages, "output_missing", output=r["name"])]
    elif code == "not_numeric":
        lines = [say(messages, "output_not_numeric", output=r["name"], type=r["type"])]
    elif code == "wrong_shape":
        lines = [say(messages, "output_wrong_shape", output=r["name"],
                     expected=tuple(r["expected_shape"]), got=tuple(r["got_shape"]))]
    else:                                                  # text_bad
        lines = [say(messages, "output_text_bad", output=r["name"], expected=r["expected"],
                     got=r["got"])]
    hint = (case.get("hints") or {}).get(r["name"])
    if hint:
        lines.append(say(messages, "hint", hint=hint))
    return lines


def case_feedback(messages, case, reply, results):
    """Text feedback of one case (module header)."""
    lines = [case["description"]] if case.get("description") else []
    if not reply.get("ok"):
        lines.append(error_text(messages, reply))
        if reply.get("traceback") and not case.get("hidden"):
            lines.append(reply["traceback"])
        return "\n".join(lines)
    for r in results:
        lines += output_text(messages, case, r)
    if reply.get("stdout"):
        lines.append(say(messages, "printed", text=reply["stdout"].strip()[:300]))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 3. Grading all cases
# ---------------------------------------------------------------------------
def grade(cases, messages, module_path=None, source=None, executor="inprocess",
          timeout_s=20.0, runas=None, runner=None):
    """Grade the student's module (file module_path, or source text) on cases with the
    wording of messages (module header).  Returns the results dict, plus per test the raw
    comparison under "details" (for the design tool page's figures)."""
    t0 = time.time()
    mod, load_reply = None, None
    if executor == "inprocess":
        try:
            mod = load_module(module_path, source)
        except Exception as err:                  # the student's syntax error etc.
            load_reply = {"ok": False, "code": "load_error",
                          "details": {"error": "%s: %s" % (type(err).__name__, err)}}
    tests = []
    named = {}                    # named error id -> [cases where it shows, matched, hint]
    for case in cases:
        sim = case.get("kind") == "simulation"      # the capstone (courseware.simulation)
        if sim:
            from courseware import simulation
            from courseware.runner import resolve_inputs
            where = mod if executor == "inprocess" else type(
                "M", (), {"__file__": os.path.abspath(module_path)})
            sim_in = resolve_inputs(case["inputs"], where)
        if load_reply:
            reply = load_reply
        elif sim and executor == "inprocess":
            reply = simulation.run_inprocess(mod, sim_in, keep_history=not case.get("hidden"))
        elif sim:
            reply = simulation.run_isolated(module_path, sim_in, timeout_s, runas, runner)
        elif executor == "inprocess":
            reply = call_function(mod, case["function"], case["inputs"],
                                  case["output_names"])
        else:
            reply = run_case_subprocess(module_path, case, timeout_s, runas, runner=runner)
        if sim:
            frac, lines = simulation.score(case, reply, sim_in["sheet"])
            for eid, sig in (case.get("named_errors") or {}).items():
                rec = named.setdefault(eid, [0, 0, sig.get("hint", "")])
                rec[0] += 1
                if reply.get("ok") and all(r["ok"] for r in compare_outputs(
                        reply.get("outputs"), sig["outputs"], case.get("tolerances"))):
                    rec[1] += 1
            pts = float(case.get("points", 1))
            text = "\n".join(lines) if reply.get("ok") else error_text(messages, reply)
            tests.append({"name": case["name"], "score": round(pts * frac, 4), "max_score": pts,
                          "output": text, "visibility": "visible",
                          "details": {"ok": bool(reply.get("ok")), "results": [],
                                      "outputs": None if case.get("hidden")
                                      else reply.get("outputs"),
                                      "history": reply.get("history"),
                                      "hidden": bool(case.get("hidden"))}})
            continue
        res = compare_outputs(reply.get("outputs") if reply.get("ok") else None,
                              case["outputs"], case.get("tolerances"))
        # named errors (decision 19): does the submission reproduce an error's signature?
        for eid, sig in (case.get("named_errors") or {}).items():
            rec = named.setdefault(eid, [0, 0, sig.get("hint", "")])
            rec[0] += 1
            if reply.get("ok") and all(r["ok"] for r in compare_outputs(
                    reply.get("outputs"), sig["outputs"], case.get("tolerances"))):
                rec[1] += 1
        # a case's points split over its outputs: equally, or by the case's output_weights
        # (e.g. control G puts half on the mode history); a missing weight counts 1
        wts = case.get("output_weights") or {}
        w = [float(wts.get(r.get("name"), 1.0)) for r in res]
        n_ok = (sum(wi for wi, r in zip(w, res) if r["ok"]) / max(sum(w), 1e-300)
                if reply.get("ok") else 0.0)
        pts = float(case.get("points", 1))
        tests.append({"name": case["name"], "score": round(pts * n_ok, 4),
                      "max_score": pts, "output": case_feedback(messages, case, reply, res),
                      "visibility": "visible",
                      "details": {"ok": bool(reply.get("ok")), "results": res,
                                  "outputs": reply.get("outputs") if not case.get("hidden")
                                  else None, "hidden": bool(case.get("hidden"))}})
    score = sum(t["score"] for t in tests)
    total = sum(t["max_score"] for t in tests)
    n_full = sum(t["score"] == t["max_score"] for t in tests)
    summary = say(messages, "summary", n_full=n_full, n_tests=len(tests),
                  score="%.1f" % score, total="%.1f" % total)
    if load_reply:
        summary = error_text(messages, load_reply) + "\n" + summary
    # a named error is detected when the submission matches its signature in at least half
    # the cases where it shows; the student sees its hint (as any mistaken student would)
    detected = sorted(eid for eid, (n_show, n_match, _) in named.items()
                      if n_match >= 1 and 2 * n_match >= n_show)
    for eid in detected:
        summary += "\n" + say(messages, "named_error", hint=named[eid][2])
    return {"score": round(score, 4), "output": summary, "tests": tests,
            "execution_time": round(time.time() - t0, 3), "named_errors": detected}


def gradescope_results(results):
    """results without the "details" entries (Gradescope's results.json); the detected named
    errors go to extra_data, which Gradescope keeps for the instructor and does not show the
    student (decision 19)."""
    out = {k: v for k, v in results.items() if k not in ("details", "named_errors")}
    out["tests"] = [{k: v for k, v in t.items() if k != "details"} for t in results["tests"]]
    if results.get("named_errors"):
        out["extra_data"] = dict(out.get("extra_data") or {},
                                 named_errors=results["named_errors"])
    return out
