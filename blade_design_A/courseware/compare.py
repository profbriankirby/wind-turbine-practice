"""
courseware.compare -- compare a student's outputs with the expected outputs of a case.

Rule (the same as numpy.isclose, per entry):  |actual - expected| <= atol + rtol |expected|
with atol, rtol given per output name in the case's "tolerances" (default rtol 1e-6, atol 0).
An output passes when it has the expected shape, contains no NaN where the expected value is
finite, and every entry satisfies the rule.  The report of a failed output names the worst
entry (largest error relative to its allowance), the student's and the expected value there,
and the allowance -- the detail a student needs to find the mistake.

Inputs: dicts output name -> number or (nested) list; tolerance dict.
Outputs: list of per-output result dicts (plain JSON).
Packages: numpy.
"""

import numpy as np

DEFAULT_TOL = {"rtol": 1e-6, "atol": 0.0}


def _array(x):
    """A float array of x, or None when x is not numeric (strings, ragged lists)."""
    try:
        a = np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        return None
    return a


def compare_output(name, actual, expected, tol=None):
    """Result dict for one output (module header): name, ok, message, and for numeric
    failures the worst entry's index, actual and expected values and allowance."""
    t = dict(DEFAULT_TOL, **(tol or {}))
    e = _array(expected)
    if e is None:                                   # non-numeric output: exact compare
        ok = actual == expected
        return {"name": name, "ok": bool(ok),
                "message": "matches" if ok else "expected %r, got %r" % (expected, actual)}
    if actual is None:
        return {"name": name, "ok": False, "message": "missing (the function did not return it)"}
    a = _array(actual)
    if a is None:
        return {"name": name, "ok": False,
                "message": "not numeric: got %s" % type(actual).__name__}
    if a.shape != e.shape:
        if a.size == e.size:
            a = a.reshape(e.shape)                  # e.g. (n, 1) vs (n,): accept the values
        else:
            return {"name": name, "ok": False,
                    "message": "wrong shape: expected %s, got %s" % (e.shape, a.shape)}
    allow = t["atol"] + t["rtol"] * np.abs(e)
    err = np.abs(a - e)
    bad = ~(err <= allow)                           # NaN in a counts as bad
    bad &= ~(np.isnan(e) & np.isnan(a))             # NaN expected and NaN given: fine
    if not bad.any():
        return {"name": name, "ok": True, "message": "all %d values within tolerance" % e.size,
                "max_err": float(np.nanmax(err)) if e.size else 0.0}
    ratio = np.where(bad, np.where(np.isfinite(err), err / np.maximum(allow, 1e-300), np.inf),
                     -1.0)
    k = np.unravel_index(int(np.argmax(ratio)), e.shape) if e.ndim else ()
    idx = [int(i) for i in k]
    return {"name": name, "ok": False, "n_bad": int(bad.sum()), "n": int(e.size),
            "index": idx, "actual": float(a[k]) if e.ndim else float(a),
            "expected": float(e[k]) if e.ndim else float(e),
            "allowance": float(allow[k]) if e.ndim else float(allow),
            "message": "%d of %d values outside tolerance" % (int(bad.sum()), e.size)}


def compare_outputs(actual, expected, tolerances=None):
    """List of compare_output results, one per expected output name."""
    tolerances = tolerances or {}
    return [compare_output(k, (actual or {}).get(k), v, tolerances.get(k))
            for k, v in expected.items()]
