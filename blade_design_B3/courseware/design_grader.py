"""
courseware.design_grader -- grade a design submission (a data file, not code): check the
rules, evaluate the design, score each check of the assignment's check list, and build the
result in Gradescope's results.json format (the same format as courseware.grader).

Check list (assignment_<name>.yaml "checks:", written to the runtime config by the build):
    {"id", "name", "description", "points", "hint", "kind", ...}
kinds:
    valid          the file follows the rules (blade_eval.violations): full points or none;
                   when invalid, no other check is scored (they are reported as skipped)
    ratio_bands    quantity / reference against bands [[ratio, points], ...] (highest
                   reached band counts)
    at_most        quantity <= limit
    ratio_at_most  quantity / reference <= limit
    true           quantity is true
Quantities come from blade_eval.evaluate; reference values from the build (reference.json:
the optimum blade of the same specification).
A check with `hidden: true` (decision 16) exists only in Gradescope's configuration (the
design tool page never gets it); its feedback names the points, not the numbers.
Named errors (3_support/docs/PLAN.md decision 19): when the configuration lists "named_errors"
([{"id", "hint"}, ...]; Gradescope only, the design tool page never gets them), a parsed design
is compared with each error's blade shape (courseware.blade_errors.detect, even when it breaks
the rules: missing_B's chords exceed the transport limit); each detected error's hint is added
to the summary, and the ids go to results["named_errors"] (Gradescope extra_data, instructor
only, via courseware.grader.gradescope_results).
Wording: every sentence from the messages dict (course.yaml messages design_* and check_*;
3_support/docs/WHERE_TO_EDIT.md); numbers are formatted here.
Packages: standard library, numpy (and blade_eval's).
"""

import time

from courseware.blade_eval import evaluate, parse, violations
from courseware.grader import say


def _g(x):
    return "%.4g" % x


def violation_text(messages, v):
    """One rule violation as a sentence (codes of blade_eval.violations)."""
    fields = {k: (_g(x) if isinstance(x, float) else x) for k, x in v.items() if k != "code"}
    return say(messages, v["code"], **fields)


def grade_design(text, cfg, reference, messages, polars):
    """Grade the design file text (module header).  cfg: {"design": spec, "checks": [...]}.
    Returns the results dict with, under "details", the evaluation (for the figures)."""
    t0 = time.time()
    spec, checks = cfg["design"], cfg["checks"]
    d, problem = parse(text)
    bad = [problem] if problem else violations(d, spec)
    ev = None if bad else evaluate(d, spec, polars)
    tests = []
    for c in checks:
        pts, kind = float(c["points"]), c["kind"]
        lines = [c["description"]] if c.get("description") else []
        if kind == "valid":
            ok = not bad
            got = pts if ok else 0.0
            if ok:
                lines.append(say(messages, "check_valid_ok"))
            else:
                lines.append(say(messages, "check_valid_bad", n=len(bad)))
                lines += ["  - " + violation_text(messages, v) for v in bad]
        elif ev is None:
            got = 0.0
            lines.append(say(messages, "check_skipped"))
        else:
            q = ev[c["quantity"]] if c.get("quantity") else None
            ref = reference.get(c.get("reference", ""), None)
            if kind == "ratio_bands":
                ratio = q / ref
                got = 0.0
                for thr, p in sorted(c["bands"], key=lambda b: -b[0]):
                    if ratio >= thr:
                        got = float(p)
                        break
                if c.get("hidden"):                 # points only: nothing to probe
                    lines.append(say(messages, "check_hidden", label=c["label"],
                                     points="%g" % got, max="%g" % pts))
                else:
                    lines.append(say(messages, "check_bands", label=c["label"],
                                     value=_g(q), reference=_g(ref),
                                     ratio="%.3f" % ratio, points="%g" % got,
                                     max="%g" % pts))
                ok = got >= pts
            elif kind in ("at_most", "ratio_at_most"):
                val = q / ref if kind == "ratio_at_most" else q
                ok = val <= c["limit"]
                got = pts if ok else 0.0
                lines.append(say(messages, "check_limit_ok" if ok else "check_limit_bad",
                                 label=c["label"], value=_g(val), limit=_g(c["limit"]),
                                 ratio="%.3f" % val, reference=_g(ref) if ref else "-"))
            elif kind == "true":
                ok = bool(q)
                got = pts if ok else 0.0
                lines.append(say(messages, "check_true_ok" if ok else "check_true_bad",
                                 label=c["label"]))
            else:
                raise ValueError("unknown check kind %r" % kind)
            if not ok and c.get("hint"):
                lines.append(say(messages, "hint", hint=c["hint"]))
        tests.append({"name": c["name"], "score": got, "max_score": pts,
                      "output": "\n".join(lines), "visibility": "visible"})
    score = sum(t["score"] for t in tests)
    total = sum(t["max_score"] for t in tests)
    n_full = sum(t["score"] == t["max_score"] for t in tests)
    summary = say(messages, "summary", n_full=n_full, n_tests=len(tests),
                  score="%.1f" % score, total="%.1f" % total)
    # named errors (decision 19): imported only when configured (bemlib is then needed)
    named = cfg.get("named_errors") or []
    detected = []
    # (only for a complete file: a value out of range is compared, a missing or malformed
    # entry is not)
    if named and not problem and all(v["code"] == "design_range" for v in bad):
        from courseware.blade_errors import detect
        detected = detect(d, spec, polars, [e["id"] for e in named])
        hints = {e["id"]: e.get("hint", "") for e in named}
        for eid in detected:
            summary += "\n" + say(messages, "named_error", hint=hints[eid])
    return {"score": score, "tests": tests, "execution_time": round(time.time() - t0, 3),
            "output": summary, "named_errors": detected,
            "details": {"evaluation": ev, "violations": bad}}
