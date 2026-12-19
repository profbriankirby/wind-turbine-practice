"""
courseware.runner -- call one function of a student's module and return its outputs: the
code that runs on the student's side of the isolation boundary (3_support/docs/PLAN.md decision 6).

As a child process (Gradescope):  python runner.py  < request.json  > reply.json
  (python runner.py --serve: the capstone's step-by-step server, serve() below)
  request: {"module": path to the student's .py file, "function": name, "inputs": {...},
            "output_names": [...]}
  reply:   {"ok": true, "outputs": {name: value}, "stdout": text}  or
           {"ok": false, "code": ..., "details": {...}, "traceback": text, "stdout": ...}
Error codes (worded by course.yaml messages through courseware.grader): load_error
(details.error), no_function (function), wrong_count (count, names, type), exception
(error: "ExceptionType: message" -- Python's own text).
Anything the student's code prints goes to the reply's "stdout" field, not into the reply
itself.  In the browser (Pyodide) and in tests the same call_function runs in-process.

The returned value is mapped onto the output names: a dict by its keys; a tuple or list
with one entry per name, in order; anything else when there is a single name.  numpy
arrays become lists (JSON).

Packages: standard library + numpy (and whatever the student's module imports).
"""

import contextlib
import importlib.util
import io
import json
import os
import sys
import traceback
import types

import numpy as np



PACKAGE = "windpower"          # the students' package (3_support/docs/INTERFACE.md)

class StudentError(Exception):
    """An error in the student's function, with a code and details for the message."""
    def __init__(self, code, **details):
        super().__init__(code)
        self.code, self.details = code, details


def load_module(path=None, source=None, name="student_submission"):
    """The student's module from a file path, or from source text (the design tool page)."""
    if source is not None:
        mod = types.ModuleType(name)
        mod.__file__ = "<%s>" % name
        if os.path.isdir(PACKAGE):
            # the practice page ships the course's package beside the page: the student's
            # module then stands inside it, so its {"$package": ...} inputs resolve there
            mod.__file__ = os.path.abspath(os.path.join(PACKAGE, name + ".py"))
        exec(compile(source, mod.__file__, "exec"), mod.__dict__)
        return mod
    folder = os.path.dirname(os.path.abspath(path))
    if os.path.basename(folder) == PACKAGE:
        # a module of the students' package (3_support/docs/INTERFACE.md): imported as
        # windpower.<module>, so it can import the package's other modules
        for key in [k for k in sys.modules if k == PACKAGE or k.startswith(PACKAGE + ".")]:
            del sys.modules[key]                    # a fresh package for every submission
        root = os.path.dirname(folder)
        if root not in sys.path:
            sys.path.insert(0, root)
        importlib.invalidate_caches()
        return importlib.import_module("%s.%s" % (PACKAGE, os.path.splitext(
            os.path.basename(path))[0]))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _jsonable(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    return x


def map_outputs(value, names):
    """The returned value as a dict output name -> value (module header)."""
    if isinstance(value, dict):
        return {n: _jsonable(value.get(n)) for n in names}
    if len(names) == 1:
        return {names[0]: _jsonable(value)}
    if isinstance(value, (tuple, list)) and len(value) == len(names):
        return {n: _jsonable(v) for n, v in zip(names, value)}
    raise StudentError("wrong_count", count=len(names), names=", ".join(names),
                       type=type(value).__name__)


def package_refs(value):
    """The set of package paths named as {"$package": "<path>"} anywhere in value (the
    builders ship these files with the zip and the practice page)."""
    if isinstance(value, dict):
        if set(value) == {"$package"}:
            return {value["$package"]}
        return set().union(*[package_refs(v) for v in value.values()]) if value else set()
    if isinstance(value, list):
        return set().union(*[package_refs(v) for v in value]) if value else set()
    return set()


def resolve_inputs(inputs, module):
    """Inputs with every {"$package": "<path>"} replaced by that JSON file of the students'
    package (decision 22: large data such as a rotor's polars ship once with the package and
    the cases name them), at any depth.  The path is relative to the package folder (the
    module's own)."""
    base = os.path.dirname(os.path.abspath(getattr(module, "__file__", "") or "."))

    def res(v):
        # at any depth: a turbine dict may name its coefficient table this way
        if isinstance(v, dict) and set(v) == {"$package"}:
            with open(os.path.join(base, v["$package"]), encoding="utf-8") as fh:
                return json.load(fh)
        if isinstance(v, dict):
            return {k: res(x) for k, x in v.items()}
        return v
    return {k: res(v) for k, v in inputs.items()}


def call_function(module, function, inputs, output_names):
    """Call module.function(**inputs) and map its result (module header).  Returns the
    reply dict; never raises for errors in the student's code."""
    inputs = resolve_inputs(inputs, module)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            f = getattr(module, function, None)
            if f is None:
                raise StudentError("no_function", function=function)
            out = map_outputs(f(**inputs), output_names)
        return {"ok": True, "outputs": out, "stdout": buf.getvalue()[-2000:]}
    except StudentError as err:
        return {"ok": False, "code": err.code, "details": err.details,
                "stdout": buf.getvalue()[-2000:]}
    except Exception as err:                       # the student's error, reported to them
        tb = traceback.format_exc().splitlines()
        return {"ok": False, "code": "exception",
                "details": {"error": "%s: %s" % (type(err).__name__, err)},
                "traceback": "\n".join(tb[-6:]), "stdout": buf.getvalue()[-2000:]}


def serve():
    """The child process of an isolated capstone run (python runner.py --serve;
    courseware.simulation.run_isolated): one JSON request per line on stdin -- {"op": "load",
    "module", "sheet", "table"} first, then {"op": "step", "meas"} per time step -- and one
    JSON reply per line on stdout.  The student's params and state stay in this process;
    whatever the student's code prints is discarded."""
    real = sys.stdout
    state, params, mod = None, None, None
    for line in sys.stdin:
        req = json.loads(line)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                if req["op"] == "load":
                    mod = load_module(req["module"])
                    params = mod.controller_params(req["sheet"], req["table"])
                    reply = {"ok": True}
                else:
                    cmd, state = mod.controller_step(state, req["meas"], params)
                    mode = cmd.get("mode", -1)
                    reply = {"ok": True, "cmd": {
                        "Q_gen_Nm": float(cmd["Q_gen_Nm"]),
                        "pitch_dem_deg": float(cmd["pitch_dem_deg"]),
                        "brake_on": bool(cmd.get("brake_on", False)),
                        "mode": mode if isinstance(mode, (str, int)) else -1}}
        except Exception as err:
            reply = {"ok": False, "error": "%s: %s" % (type(err).__name__, err)}
        real.write(json.dumps(reply) + "\n")
        real.flush()
        if not reply["ok"]:
            return


def main():
    if "--serve" in sys.argv[1:]:
        serve()
        return
    req = json.loads(sys.stdin.read())
    real_stdout = sys.stdout
    try:
        with contextlib.redirect_stdout(io.StringIO()):     # prints during import
            mod = load_module(req["module"])
    except Exception as err:
        reply = {"ok": False, "code": "load_error",
                 "details": {"error": "%s: %s" % (type(err).__name__, err)},
                 "traceback": "\n".join(traceback.format_exc().splitlines()[-6:])}
    else:
        reply = call_function(mod, req["function"], req["inputs"], req["output_names"])
    real_stdout.write(json.dumps(reply))
    real_stdout.flush()


if __name__ == "__main__":
    main()
