"""
courseware.practice -- the Python side of a practice page (runs in the browser in Pyodide;
docs/PLAN.md decision 2): grade the student's source text on the visible cases, in-process,
and draw the assignment's figures.

The page writes these files into Pyodide's file system: courseware/*.py, cases/visible.json,
messages.json (the wording, from course.yaml and assignment.yaml),
curves.json (reference curves for the figures, optional), spec.json (the practice-page spec:
learning outcomes, and per figure id its title, "shows" and "look for" text;
docs/PRACTICE_PAGES.md) and plots.py (the assignment's figure function
plots(cases, results, curves) -> list of (figure id, case name, matplotlib figure)).
run_checks(source) returns JSON text: {"score", "output", "tests": [...], "figures":
[{"id", "case", "title", "shows", "look_for", "png_base64"}]}.

Design assignments (a data file, e.g. blade.json, instead of code): the page also writes
design.json ({"design": spec, "checks": [...]}, from assignment.yaml), reference.json (the
optimum blade's values and Cp curve -- not its shape), polars/<airfoil>.json and the bemlib
package; run_checks sees design.json and grades the text with
courseware.design_grader.grade_design instead (plots signature:
plots(details, reference, cfg, design)).

Packages: numpy, matplotlib (Agg backend); scipy for design assignments.
"""

import base64
import io
import json
import os

from courseware.grader import grade


def _png(fig):
    import matplotlib.pyplot as plt
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def run_checks(source, folder="."):
    """Grade source on the visible cases and draw the figures (module header)."""
    import matplotlib
    matplotlib.use("Agg")
    if os.path.exists(os.path.join(folder, "design.json")):
        return _run_design(source, folder)
    cases = json.load(open(os.path.join(folder, "cases", "visible.json")))
    # every message students read: course.yaml + assignment.yaml overrides (generated file)
    messages = json.load(open(os.path.join(folder, "messages.json"), encoding="utf-8"))
    res = grade(cases, messages, source=source)
    figs = []
    try:
        import plots
        cpath = os.path.join(folder, "curves.json")
        curves = json.load(open(cpath)) if os.path.exists(cpath) else {}
        spath = os.path.join(folder, "spec.json")
        spec = json.load(open(spath)) if os.path.exists(spath) else {"figures": []}
        text = {f["id"]: f for f in spec["figures"]}
        for fid, case, fig in plots.plots(cases, res, curves):
            t = text.get(fid, {})
            figs.append({"id": fid, "case": case, "title": t.get("title", fid),
                         "shows": t.get("shows", ""), "look_for": t.get("look_for", ""),
                         "png_base64": _png(fig)})
    except Exception as err:            # a figure problem must not hide the check results
        figs.append({"id": "", "case": "", "title": "figures could not be drawn: %s" % err,
                     "shows": "", "look_for": "", "png_base64": ""})
    out = {k: res[k] for k in ("score", "output")}
    out["max_score"] = sum(t["max_score"] for t in res["tests"])
    out["tests"] = [{k: t[k] for k in ("name", "score", "max_score", "output")}
                    for t in res["tests"]]
    out["figures"] = figs
    return json.dumps(out)


def _figures(drawn, folder):
    """Figure dicts for the page from (figure id, label, figure), with page.md's text."""
    spath = os.path.join(folder, "spec.json")
    spec = json.load(open(spath)) if os.path.exists(spath) else {"figures": []}
    text = {f["id"]: f for f in spec["figures"]}
    out = []
    for fid, case, fig in drawn:
        t = text.get(fid, {})
        out.append({"id": fid, "case": case, "title": t.get("title", fid),
                    "shows": t.get("shows", ""), "look_for": t.get("look_for", ""),
                    "png_base64": _png(fig)})
    return out


def _run_design(source, folder):
    """Grade a design file's text with the assignment's checks and draw its figures."""
    import matplotlib
    matplotlib.use("Agg")
    from courseware.design_grader import grade_design
    cfg = json.load(open(os.path.join(folder, "design.json")))
    reference = json.load(open(os.path.join(folder, "reference.json")))
    messages = json.load(open(os.path.join(folder, "messages.json"), encoding="utf-8"))
    polars = {n: json.load(open(os.path.join(folder, "polars", n + ".json")))
              for n in cfg["design"]["rules"]["airfoils"]}
    res = grade_design(source, cfg, reference, messages, polars)
    try:
        import plots
        design = json.loads(source) if res["details"]["evaluation"] else None
        figs = _figures(plots.plots(res["details"], reference, cfg, design), folder)
    except Exception as err:            # a figure problem must not hide the check results
        figs = [{"id": "", "case": "", "title": "figures could not be drawn: %s" % err,
                 "shows": "", "look_for": "", "png_base64": ""}]
    out = {k: res[k] for k in ("score", "output")}
    out["max_score"] = sum(t["max_score"] for t in res["tests"])
    out["tests"] = [{k: t[k] for k in ("name", "score", "max_score", "output")}
                    for t in res["tests"]]
    out["figures"] = figs
    return json.dumps(out)
