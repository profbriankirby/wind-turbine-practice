"""
courseware.compare -- compare a student's outputs with the expected outputs of a case.

Rule (the same as numpy.isclose, per entry):  |actual - expected| <= atol + rtol |expected|
with atol, rtol given per output name in the case's "tolerances" (default rtol 1e-6, atol 0).
An output passes when it has the expected shape, contains no NaN where the expected value is
finite, and every entry satisfies the rule.

The result is DATA, not text: a code and the numbers behind it.  The wording students read
is in course.yaml / assignment_<name>.yaml (messages output_ok, output_bad, output_missing, ...)
and is applied by courseware.grader -- so all wording can be edited without code.
Codes: ok, bad (with n_bad, n and the worst entry: index, actual, expected, allowance),
missing, not_numeric (type), wrong_shape (expected_shape, got_shape), text_ok, text_bad.

Inputs: dicts output name -> number or (nested) list; tolerance dict.
Outputs: list of per-output result dicts (plain JSON).
Packages: numpy.
"""

import numpy as np

DEFAULT_TOL = {"rtol": 1e-6, "atol": 0.0}


def _array(x):
    """A float array of x, or None when x is not numeric (strings, ragged lists)."""
    try:
        return np.asarray(x, dtype=float)
    except (TypeError, ValueError):
        return None


def compare_output(name, actual, expected, tol=None):
    """Result dict for one output (module header): name, ok, code and its numbers."""
    t = dict(DEFAULT_TOL, **(tol or {}))
    e = _array(expected)
    if e is None:                                   # non-numeric output: exact compare
        ok = actual == expected
        return {"name": name, "ok": bool(ok), "code": "text_ok" if ok else "text_bad",
                "expected": repr(expected), "got": repr(actual)}
    if actual is None:
        return {"name": name, "ok": False, "code": "missing"}
    a = _array(actual)
    if a is None:
        return {"name": name, "ok": False, "code": "not_numeric",
                "type": type(actual).__name__}
    if a.shape != e.shape:
        if a.size == e.size:
            a = a.reshape(e.shape)                  # e.g. (n, 1) vs (n,): accept the values
        else:
            return {"name": name, "ok": False, "code": "wrong_shape",
                    "expected_shape": list(e.shape), "got_shape": list(a.shape)}
    allow = t["atol"] + t["rtol"] * np.abs(e)
    err = np.abs(a - e)
    bad = ~(err <= allow)                           # NaN in a counts as bad
    bad &= ~(np.isnan(e) & np.isnan(a))             # NaN expected and NaN given: fine
    if not bad.any():
        return {"name": name, "ok": True, "code": "ok", "n": int(e.size),
                "max_err": float(np.nanmax(err)) if e.size else 0.0}
    ratio = np.where(bad, np.where(np.isfinite(err), err / np.maximum(allow, 1e-300), np.inf),
                     -1.0)
    k = np.unravel_index(int(np.argmax(ratio)), e.shape) if e.ndim else ()
    return {"name": name, "ok": False, "code": "bad", "n_bad": int(bad.sum()),
            "n": int(e.size), "index": [int(i) for i in k],
            "actual": float(a[k]) if e.ndim else float(a),
            "expected": float(e[k]) if e.ndim else float(e),
            "allowance": float(allow[k]) if e.ndim else float(allow)}


def compare_outputs(actual, expected, tolerances=None):
    """List of compare_output results, one per expected output name."""
    tolerances = tolerances or {}
    return [compare_output(k, (actual or {}).get(k), v, tolerances.get(k))
            for k, v in expected.items()]
