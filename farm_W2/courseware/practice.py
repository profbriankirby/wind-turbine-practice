"""
courseware.practice -- the Python side of a practice page (runs in the browser in Pyodide;
3_support/docs/PLAN.md decision 2): grade the student's source text on the visible cases, in-process,
and draw the assignment's figures.

The page writes these files into Pyodide's file system: courseware/*.py, cases/visible.json,
messages.json (the wording, from course.yaml and assignment_<name>.yaml),
curves.json (reference curves for the figures, optional), spec.json (the practice-page spec:
learning outcomes, and per figure id its title, "shows" and "look for" text;
3_support/docs/PRACTICE_PAGES.md) and plots_<folder>.py (the assignment's figure function
plots(cases, results, curves) -> list of (figure id, case name, matplotlib figure)).
run_checks(source) returns JSON text: {"score", "output", "tests": [...], "figures":
[{"id", "case", "title", "shows", "look_for", "follow_up", "png_base64"}]}.

Design assignments (a data file, e.g. blade.json, instead of code): the page also writes
design.json ({"design": spec, "checks": [...]}, from assignment_<name>.yaml), reference.json (the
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
    from courseware.axis_labels import scale_units
    scale_units(fig)                    # [MN.m] instead of a "1e6" offset (axis_labels.py)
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
    # every message students read: course.yaml + assignment_<name>.yaml overrides (generated file)
    messages = json.load(open(os.path.join(folder, "messages.json"), encoding="utf-8"))
    res = grade(cases, messages, source=source)
    figs = []
    try:
        import plots
        cpath = os.path.join(folder, "curves.json")
        curves = json.load(open(cpath)) if os.path.exists(cpath) else {}
        figs = _figures(plots.plots(cases, res, curves), folder)
    except Exception as err:            # a figure problem must not hide the check results
        figs.append({"id": "", "case": "", "title": "figures could not be drawn: %s" % err,
                     "shows": "", "look_for": "", "follow_up": [], "png_base64": ""})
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
                    "follow_up": t.get("follow_up", []), "png_base64": _png(fig)})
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
                 "shows": "", "look_for": "", "follow_up": [], "png_base64": ""}]
    out = {k: res[k] for k in ("score", "output")}
    out["max_score"] = sum(t["max_score"] for t in res["tests"])
    out["tests"] = [{k: t[k] for k in ("name", "score", "max_score", "output")}
                    for t in res["tests"]]
    out["figures"] = figs
    return json.dumps(out)


# ---------------------------------------------------------------------------
# The "your suite" page (control H): the student's whole windpower package, as a zip
# ---------------------------------------------------------------------------
SUITE_ORDER = ("tables", "operating_point", "rotor_dynamics", "torque_law", "pitch_control",
               "supervisor")


def run_suite(data, folder=".", work_root=None):
    """The capstone's practice run on the student's zipped package (module header; docs:
    the control_H row of 3_support/docs/PLAN.md).  The page also writes windpower/ (the course's
    given.py and data), reference/<module>.py (the course's versions), cases/uses/<module>.json
    (each module's visible cases).  Returns the same JSON as run_checks."""
    import shutil
    import tempfile
    import matplotlib
    matplotlib.use("Agg")
    from courseware import package_files as pf
    from courseware.runner import load_module
    root = work_root or tempfile.mkdtemp(prefix="suite_")
    up, work = os.path.join(root, "upload"), os.path.join(root, "work")
    for d in (up, work):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    messages = json.load(open(os.path.join(folder, "messages.json"), encoding="utf-8"))
    curves = json.load(open(os.path.join(folder, "curves.json")))
    cases = json.load(open(os.path.join(folder, "cases", "visible.json")))
    max_score = sum(float(c.get("points", 1)) for c in cases)
    z = pf.unpack_zip(data, up)
    if not z["ok"]:
        return json.dumps({"score": 0.0, "max_score": max_score, "output": z["error"],
                           "tests": [], "figures": []})
    uses = curves.get("uses_versions", {})
    found = pf.package_modules(up, [m + ".py" for m in SUITE_ORDER] + ["controller.py"])
    pkg = os.path.join(work, "windpower")
    shutil.copytree(os.path.join(folder, "windpower"), pkg)
    lines = ["Your package (%d file(s) unpacked):" % len(z["files"])]
    lines += ["  note: " + n for n in found["notes"]]
    checked = set(curves.get("uses_check", ("torque_law", "pitch_control", "supervisor")))
    for mod in SUITE_ORDER:
        path = found["modules"].get(mod + ".py")
        ref = os.path.join(folder, "reference", mod + ".py")
        if path is None:
            line = "  %s.py: not found" % mod
            if mod in checked:
                shutil.copy(ref, os.path.join(pkg, mod + ".py"))
                line += " -- the course's version is used (on Gradescope: a deduction)"
            lines.append(line)
            continue
        shutil.copy(path, os.path.join(pkg, mod + ".py"))
        vpath = os.path.join(folder, "cases", "uses", mod + ".json")
        if not os.path.exists(vpath):
            lines.append("  %s.py: found" % mod)
            continue
        rr = grade(json.load(open(vpath)), messages, module_path=os.path.join(pkg, mod + ".py"))
        full = sum(t["max_score"] for t in rr["tests"])
        line = "  %s.py (%s): %.1f of %.1f on its visible cases" % (mod, uses.get(mod, ""),
                                                                    rr["score"], full)
        if mod in checked and rr["score"] < full - 1e-9:
            shutil.copy(ref, os.path.join(pkg, mod + ".py"))
            line += " -- not all pass: the course's version is used (on Gradescope: a deduction)"
        lines.append(line)
    # the feed-forward: the student's tables.py on the coarse grid, then the ideal schedule
    ff = dict(curves)
    if "tables.py" in found["modules"]:
        try:
            tmod = load_module(os.path.join(pkg, "tables.py"))
            rotor = json.load(open(os.path.join(pkg, curves["rotor_file"])))
            ct = curves["course_table"]
            st = tmod.performance_tables(rotor, ct["lambda"], ct["pitch_deg"],
                                         curves["U_ref_m_s"])
            mine = {"lambda": ct["lambda"], "pitch_deg": ct["pitch_deg"],
                    "Cp": [[float(v) for v in row] for row in st["Cp"]]}
            shutil.copy(os.path.join(folder, "reference", "operating_point.py"),
                        os.path.join(pkg, "_ref_operating_point.py"))
            op = load_module(os.path.join(pkg, "_ref_operating_point.py"))
            turb = dict(curves["c_turbine"], cp_table=mine)
            P = op.operating_points(curves["power_course"]["U_m_s"], turb)["P_elec_W"]
            ff["student_tables"] = mine
            ff["power_student"] = {"U_m_s": curves["power_course"]["U_m_s"],
                                   "P_elec_W": [float(x) for x in P]}
            lines.append("  your tables.py fed the ideal operating schedule (figure below)")
        except Exception as err:                   # the student's tables.py failed
            lines.append("  your tables.py could not make the table: %s: %s"
                         % (type(err).__name__, err))
    if "controller.py" not in found["modules"]:
        lines.append("No controller.py in your package: the capstone cannot run.")
        return json.dumps({"score": 0.0, "max_score": max_score, "output": "\n".join(lines),
                           "tests": [], "figures": []})
    shutil.copy(found["modules"]["controller.py"], os.path.join(pkg, "controller.py"))
    res = grade(cases, messages, module_path=os.path.join(pkg, "controller.py"))
    figs = []
    try:
        import plots
        figs = _figures(plots.plots(cases, res, ff), folder)
    except Exception as err:
        figs.append({"id": "", "case": "", "title": "figures could not be drawn: %s" % err,
                     "shows": "", "look_for": "", "follow_up": [], "png_base64": ""})
    out = {"score": res["score"], "max_score": max_score,
           "output": "\n".join(lines) + "\n\n" + res["output"],
           "tests": [{k: t[k] for k in ("name", "score", "max_score", "output")}
                     for t in res["tests"]], "figures": figs}
    return json.dumps(out)
