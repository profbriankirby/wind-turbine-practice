"""
courseware.package_files -- find the student's windpower package in an upload, whether
Gradescope has unzipped it into a folder or the "your suite" page receives the zip itself
(3_support/docs/PLAN.md decision 22; the Mac/PC issues discussed with the user, 2026-12-12).

What uploads look like, and what this module does about it
----------------------------------------------------------
  macOS Finder's Compress adds __MACOSX/ with AppleDouble files ._<name> (binary data with
    a .py name) and .DS_Store files; any system may leave __pycache__/ and .pyc files:
    all of these are IGNORED.
  The package may sit at the top of the zip (windpower/...), one or more folders down
    (hw3/windpower/...), or as loose files with no folder: the windpower folder is found at
    any depth; loose modules at the top level are accepted too.
  Windows and macOS do not distinguish capital letters in file names, Linux (Gradescope)
    and the browser's Python do: a module found only under another capitalization
    (Operating_point.py) is used, with a note telling the student to rename it.
  Compression methods Python's zipfile cannot read (Deflate64 from some Windows tools,
    LZMA where the browser lacks it), encrypted zips, and other archive formats (.7z, .rar)
    are reported in plain words: re-zip with the system's built-in Compress.
  Entries with absolute paths or '..' are refused (a zip must not write outside its folder).
Every function returns plain data (lists, dicts, strings) and never raises for a bad upload.

Functions
---------
  ignored(path)                     True for the files above that are never part of a package
  walk_files(root)                  every file under root that is not ignored
  find_module(root, filename)       {"path", "note"} of the student's module in a folder tree,
                                    or {"path": None, "note"} with what was found instead
  unpack_zip(data, dest)            unpack zip bytes into dest (ignoring the junk); returns
                                    {"ok", "files", "error"}
  package_modules(root, names)      {module file name: path} of the package's modules found
                                    under root, with notes (the suite page and the chain
                                    runner use it)
Units: none.  Packages: standard library.
"""

import io
import os
import zipfile

PACKAGE = "windpower"
_SKIP_DIRS = {"__macosx", "__pycache__", ".git", ".ipynb_checkpoints", ".idea", ".vscode"}
_MAGIC = {b"7z\xbc\xaf": "a 7-Zip (.7z) archive", b"Rar!": "a RAR archive",
          b"\x1f\x8b": "a gzip (.gz/.tgz) archive"}


def ignored(path):
    """True for a path that is never part of a package (module header)."""
    parts = [p for p in path.replace("\\", "/").split("/") if p]
    if any(p.lower() in _SKIP_DIRS for p in parts[:-1]):
        return True
    base = parts[-1] if parts else ""
    return (base.startswith("._") or base == ".DS_Store" or base.lower().endswith(".pyc")
            or base == "Thumbs.db" or base == "desktop.ini")


def walk_files(root):
    """Every file under root that is not ignored (module header)."""
    for d, dirs, fs in os.walk(root):
        dirs[:] = [x for x in dirs if x.lower() not in _SKIP_DIRS]
        for f in fs:
            p = os.path.join(d, f)
            if not ignored(os.path.relpath(p, root)):
                yield p


def _rank(path, filename):
    """Sort key: the exact name first, then inside a windpower folder, then the shallowest."""
    base = os.path.basename(path)
    in_pkg = os.path.basename(os.path.dirname(path)).lower() == PACKAGE
    return (base != filename, not in_pkg, path.count(os.sep), path)


def find_module(root, filename):
    """The student's module filename (e.g. operating_point.py) under root (module header)."""
    files = list(walk_files(root))
    hits = sorted((p for p in files if os.path.basename(p).lower() == filename.lower()),
                  key=lambda p: _rank(p, filename))
    if not hits:
        names = sorted({os.path.basename(p) for p in files})
        return {"path": None, "note": "no %s in the upload (found: %s)"
                % (filename, ", ".join(names) or "nothing")}
    best = hits[0]
    notes = []
    if os.path.basename(best) != filename:
        notes.append("your file is named %s: rename it %s (Gradescope and the practice page "
                     "tell capital letters apart; it was used as %s this time)"
                     % (os.path.basename(best), filename, filename))
    if len(hits) > 1:
        notes.append("%d copies of %s were found; this one was used: %s"
                     % (len(hits), filename, os.path.relpath(best, root).replace("\\", "/")))
    return {"path": best, "note": "; ".join(notes)}


def unpack_zip(data, dest):
    """Unpack zip bytes into folder dest, skipping the junk (module header).  Returns
    {"ok": bool, "files": [relative paths written], "error": text or ""}."""
    head = bytes(data[:4])
    for magic, what in _MAGIC.items():
        if head.startswith(magic):
            return {"ok": False, "files": [], "error": "the upload is %s, not a zip file: "
                    "compress your windpower folder with your computer's built-in Compress "
                    "(Windows: right-click > Send to > Compressed folder; macOS: right-click "
                    "> Compress)" % what}
    try:
        zf = zipfile.ZipFile(io.BytesIO(bytes(data)))
    except zipfile.BadZipFile:
        return {"ok": False, "files": [], "error": "the upload is not a readable zip file: "
                "compress your windpower folder again with your computer's built-in Compress"}
    written = []
    for info in zf.infolist():
        name = info.filename.replace("\\", "/")
        if info.is_dir() or ignored(name):
            continue
        parts = [p for p in name.split("/") if p]
        if name.startswith("/") or ".." in parts or (parts and ":" in parts[0]):
            return {"ok": False, "files": written, "error": "the zip contains a path outside "
                    "its folder (%s); compress the windpower folder itself" % info.filename}
        if info.flag_bits & 0x1:
            return {"ok": False, "files": written, "error": "the zip is password-protected: "
                    "compress the folder again without a password"}
        try:
            payload = zf.read(info)
        except NotImplementedError:
            return {"ok": False, "files": written, "error": "the zip uses a compression method "
                    "this Python cannot read (method %d, e.g. Deflate64 or LZMA from 7-Zip or "
                    "WinZip): compress the folder again with your computer's built-in Compress"
                    % info.compress_type}
        except (RuntimeError, zipfile.BadZipFile, OSError) as err:
            return {"ok": False, "files": written, "error": "the zip could not be read (%s): "
                    "compress the folder again with your computer's built-in Compress" % err}
        out = os.path.join(dest, *parts)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as fh:
            fh.write(payload)
        written.append("/".join(parts))
    if not written:
        return {"ok": False, "files": [], "error": "the zip is empty"}
    return {"ok": True, "files": written, "error": ""}


def package_modules(root, names):
    """{file name: path} of the modules names (e.g. ["tables.py", "operating_point.py"])
    found under root, and the notes (module header): {"modules": {...}, "missing": [...],
    "notes": [...]}."""
    found, missing, notes = {}, [], []
    for n in names:
        r = find_module(root, n)
        if r["path"] is None:
            missing.append(n)
        else:
            found[n] = r["path"]
            if r["note"]:
                notes.append(r["note"])
    dirs = {os.path.dirname(p) for p in found.values()}
    if len(dirs) > 1:
        notes.append("your modules are in %d different folders; keep them together in one "
                     "windpower folder" % len(dirs))
    return {"modules": found, "missing": missing, "notes": notes}
