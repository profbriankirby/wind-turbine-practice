"""
axis_labels.py -- the axis labels of every graph in the course (practice pages, quizzes and the
TikZ Background figures), from ONE table the instructor edits: 1_edit/00_axis_labels.yaml.

Purpose
  One name, symbol and unit per physical quantity, so that every figure labels a quantity the
  same way and in the course's notation, typeset as LaTeX math.

Method
  A table entry   key: name | symbol | unit   becomes the label
      name $symbol$ [unit]          e.g.  rotor speed $\\Omega$ [rpm]
  - an empty symbol or unit is left out; dimensionless quantities show no unit (never "(-)");
  - a space inside a unit prints as a centered dot ($\\cdot$): "MN m" -> MN.m with a raised dot,
    so the table stays plain ASCII;
  - label(key) is for matplotlib, which draws $...$ with its built-in LaTeX math (mathtext);
    label_tex(key) is the same text for LaTeX itself (TikZ figures): it escapes % as \\%.
  Importing this module also sets matplotlib's fonts to Computer Modern (mathtext.fontset "cm",
  serif text), so the figures match the LaTeX documents.  Mathtext knows standard LaTeX math
  (\\Omega, \\mathrm{...}, \\bar{U}, \\vert) but not the course's macros (\\CP, \\Urel).

Inputs / outputs
  1_edit/00_legend_labels.yaml -> legend_labels.json -> legend(key): recurring legend entries.
  1_edit/00_axis_labels.yaml (instructor's table) -> axis_labels.json beside this file (a copy
  the browser can read; Pyodide has no YAML) -> labels as strings.  sync() refreshes the copy;
  the build scripts call it.

Packages: matplotlib (optional: only for the font settings); PyYAML only in sync().
"""

# ---------------------------------------------------------------------------
# 1. The table
# ---------------------------------------------------------------------------
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSON_FILE = HERE / "axis_labels.json"                  # the copy shipped with the practice pages
YAML_FILE = HERE.parents[2] / "1_edit" / "00_axis_labels.yaml"   # the instructor's table
LEG_JSON = HERE / "legend_labels.json"                 # legend entries: copy for the browser
LEG_YAML = HERE.parents[2] / "1_edit" / "00_legend_labels.yaml"  # the instructor's legend table


def _parse(entry):
    """'name | symbol | unit' -> [name, symbol, unit] (missing fields empty)."""
    parts = [s.strip() for s in (str(entry) + "||").split("|")[:3]]
    return parts


def sync():
    """Rewrite axis_labels.json from the instructor's YAML table when the table is newer.

    Returns the number of entries.  Called by 2_run/build.py, build_quiz.py and the figure
    scripts, where PyYAML is available; the browser only ever reads the JSON copy."""
    if YAML_FILE.exists() and (not JSON_FILE.exists()
                               or YAML_FILE.stat().st_mtime > JSON_FILE.stat().st_mtime):
        import yaml
        raw = yaml.safe_load(YAML_FILE.read_text(encoding="utf-8"))
        table = {k: _parse(v) for k, v in raw.items()}
        JSON_FILE.write_text(json.dumps(table, indent=1, sort_keys=True), encoding="utf-8",
                             newline="\n")
    if LEG_YAML.exists() and (not LEG_JSON.exists()
                              or LEG_YAML.stat().st_mtime > LEG_JSON.stat().st_mtime):
        import yaml
        raw = yaml.safe_load(LEG_YAML.read_text(encoding="utf-8"))
        LEG_JSON.write_text(json.dumps({k: str(v) for k, v in raw.items()}, indent=1, sort_keys=True),
                            encoding="utf-8", newline="\n")
    _CACHE.pop("leg", None)
    return len(_table(reload=True))


_CACHE = {}


def _table(reload=False):
    """The table; refreshed from the YAML first when that is newer (locally: the browser has
    only the JSON copy)."""
    if reload or "t" not in _CACHE:
        if not reload and YAML_FILE.exists() and (not JSON_FILE.exists() or
                                                  YAML_FILE.stat().st_mtime > JSON_FILE.stat().st_mtime):
            sync()
        _CACHE["t"] = json.loads(JSON_FILE.read_text(encoding="utf-8"))
    return _CACHE["t"]


# ---------------------------------------------------------------------------
# 2. Labels
# ---------------------------------------------------------------------------
def _unit(u, dot):
    """A unit with each inner space printed as a centered dot and each power as a superscript
    ("10^6 kg m^2" -> 10$^{6}$.kg.m$^{2}$, the dots raised)."""
    def power(tok):
        if "^" in tok:
            base, exp = tok.split("^", 1)
            return "%s$^{%s}$" % (base, exp)
        return tok
    return dot.join(power(x) for x in u.split()) if u else ""


def label(key, extra="", unit=None, stacked=False):
    """matplotlib label of quantity `key`: 'name $symbol$ [unit]'; `extra` is appended to the
    name (e.g. ', mode 2'); `unit` replaces the table's unit where a figure rescales it (e.g.
    kW instead of MW); stacked=True (TikZ only) breaks the line after the name.  Unknown keys raise KeyError, so a typo fails the build."""
    name, sym, u0 = _table()[key]
    unit = u0 if unit is None else unit
    s = name + extra
    if sym:
        s += (r"\\" if stacked else " ") + "$%s$" % sym     # stacked: TikZ line break
    elif stacked and unit:
        s += r"\\"
    if unit:
        s += " [%s]" % _unit(unit, r"$\cdot$")
    return s


def label_tex(key, extra="", unit=None, stacked=False):
    """The same label for LaTeX (TikZ): % escaped."""
    return label(key, extra, unit, stacked).replace("%", r"\%")


def unit_only(u):
    """A bare '[unit]' label (bar charts of several quantities with one unit); '' if none."""
    return ("[%s]" % _unit(u, r"$\cdot$")) if u else ""


def legend(key):
    """A recurring legend entry from 1_edit/00_legend_labels.yaml (e.g. legend("yours"))."""
    if "leg" not in _CACHE:
        if LEG_YAML.exists() and (not LEG_JSON.exists() or
                                  LEG_YAML.stat().st_mtime > LEG_JSON.stat().st_mtime):
            sync()
        _CACHE["leg"] = json.loads(LEG_JSON.read_text(encoding="utf-8"))
    return _CACHE["leg"][key]


def unit(key):
    """The unit of `key` as printed (for a computed label such as a scaled unit)."""
    return _unit(_table()[key][2], r"$\cdot$")


# ---------------------------------------------------------------------------
# 3. Fonts: Computer Modern, as in the LaTeX documents
# ---------------------------------------------------------------------------
try:
    import matplotlib
    matplotlib.rcParams.update({"mathtext.fontset": "cm", "font.family": "serif",
                                "font.serif": ["CMU Serif", "DejaVu Serif"],
                                "axes.unicode_minus": False})
except ImportError:                     # LaTeX-only use (TikZ scripts) needs no matplotlib
    pass
