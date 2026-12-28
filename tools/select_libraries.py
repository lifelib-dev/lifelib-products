"""Select the libraries a pull request reaches, for the ``changes`` job of CI's ``Tests``.

A library's tests read the library's own files and the repository's shared files outside
the libraries, and none of another library's (CLAUDE.md).  So a path in
``lifelib/libraries/<lib>/`` reaches that library alone; a path no test reads reaches none:
``doc/``, the markdown at the root and ``.gitignore``; and every other path reaches every
library: the workflow, ``tools/``, the requirements, ``.gitattributes``, and a path new to
the repository, until it is placed here.

On a pull request the ``test`` job collects every library and deselects the tests of those
not reached, and uslib's, uklib's, jplib's, delib's, frlib's and krlib's own jobs run where
their library is reached.  A push to ``main`` and a manual run ask nothing of this: they run
everything.

Usage::

    python tools/select_libraries.py <revision>...

The revisions are ``git diff``'s: the workflow passes ``HEAD^1 HEAD``, a pull request's
merge commit and the tip of the branch it merges into, and from a working copy
``origin/main...HEAD`` gives what a branch has changed since it left ``main``.  It prints
each path with what it reaches, then the outputs, which it also writes to the file
``$GITHUB_OUTPUT`` names: ``libraries``, the libraries reached, space-separated, empty for
none; ``deselect``, pytest's ``--deselect lifelib/libraries/<lib>/`` for each library not
reached; and ``uslib``, ``uklib``, ``jplib``, ``delib``, ``frlib`` and ``krlib``, each
``true`` or ``false`` (:func:`outputs`).  It exits 2 where git cannot give the change or the
checkout holds no library.  The examples below are its tests, ``python -m doctest
tools/select_libraries.py``, which the ``changes`` job runs first.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIBRARIES = "lifelib/libraries/"

# A library's folder name.  The names reach the test job's command line, so a folder named
# otherwise is no library, and a path in one reaches every library.
NAME = re.compile(r"[a-z][a-z0-9_]*")

# What reaches() gives for a path that reaches every library, and for one that reaches none.
EVERY, NONE = "*", ""

# The libraries with jobs of their own beside the test job, each an output of its name
# (UKLIB-SEC-PLAN.md U7, JPLIB-SEC-PLAN.md J7, DELIB-SEC-PLAN.md G7, FRLIB-SEC-PLAN.md V7,
# KRLIB-SEC-PLAN.md KR7).
GATED = ("uslib", "uklib", "jplib", "delib", "frlib", "krlib")


def reaches(path):
    """The library a change to ``path`` reaches, or :data:`EVERY`, or :data:`NONE`.

    >>> reaches("lifelib/libraries/jplib/products/term_life/model_point_table.csv")
    'jplib'
    >>> reaches("lifelib/libraries/uslib/build_sec_cy.py")
    'uslib'
    >>> reaches("lifelib/libraries/frlib/tests/fr_sec_support.py")
    'frlib'
    >>> reaches("doc/source/libraries/jplib/index.md"), reaches("README.md")
    ('', '')
    >>> reaches(".github/workflows/tests.yml"), reaches("tools/check_sec_harness.py")
    ('*', '*')
    >>> reaches("lifelib/libraries/conftest.py"), reaches("lifelib/libraries/Draft/x.py")
    ('*', '*')
    """
    if path.startswith(LIBRARIES):
        name, _, rest = path[len(LIBRARIES):].partition("/")
        return name if rest and NAME.fullmatch(name) else EVERY
    docs = path.startswith("doc/") or path.endswith(".md") and "/" not in path
    if docs or path == ".gitignore":
        return NONE
    return EVERY


def select(paths, present):
    """The libraries of ``present`` that a change to ``paths`` reaches, in order.

    >>> present = ["frlib", "jplib", "uklib"]
    >>> select(["lifelib/libraries/uklib/index.md", "README.md"], present)
    ['uklib']
    >>> paths = ["lifelib/libraries/uklib/index.md", "lifelib/libraries/frlib/index.md"]
    >>> select(paths, present)
    ['frlib', 'uklib']
    >>> select(["lifelib/libraries/uklib/index.md", "tools/doccheck.py"], present)
    ['frlib', 'jplib', 'uklib']
    >>> select(["doc/source/conf.py"], present)
    []
    """
    found = {reaches(path) for path in paths}
    if EVERY in found:
        return list(present)
    return [name for name in present if name in found]


def outputs(selected, present):
    """The ``changes`` job's outputs, ``{name: value}``, for the libraries ``selected`` of
    those ``present``: the libraries, pytest's ``--deselect`` for each of the others, and
    for each library of :data:`GATED` whether it is selected, under its own name.

    >>> present = ["frlib", "jplib", "uslib"]
    >>> for key, value in outputs(["frlib"], present).items():
    ...     print(f"{key}={value}")
    libraries=frlib
    deselect=--deselect lifelib/libraries/jplib/ --deselect lifelib/libraries/uslib/
    uslib=false
    uklib=false
    jplib=false
    delib=false
    frlib=true
    krlib=false
    >>> present = ["jplib", "krlib", "uslib"]
    >>> for key, value in outputs(["krlib"], present).items():
    ...     print(f"{key}={value}")
    libraries=krlib
    deselect=--deselect lifelib/libraries/jplib/ --deselect lifelib/libraries/uslib/
    uslib=false
    uklib=false
    jplib=false
    delib=false
    frlib=false
    krlib=true
    >>> outputs(["jplib"], present)["jplib"], outputs(["uklib"], ["uklib"])["deselect"]
    ('true', '')
    >>> found = outputs(select(["tools/check_sec_harness.py"], present), present)
    >>> found["jplib"], found["krlib"], found["uklib"]
    ('true', 'true', 'false')
    >>> present = ["delib", "frlib", "jplib", "krlib", "uklib", "uslib"]
    >>> every = outputs(select([".github/workflows/tests.yml"], present), present)
    >>> sorted(name for name in GATED if every[name] == "true") == present
    True
    >>> outputs([], present)["libraries"], outputs([], present)["krlib"]
    ('', 'false')
    """
    found = {
        "libraries": " ".join(selected),
        "deselect": " ".join(f"--deselect {LIBRARIES}{name}/" for name in present
                             if name not in selected),
    }
    found.update({name: str(name in selected).lower() for name in GATED})
    return found


def main(argv):
    if not argv or any(arg.startswith("-") for arg in argv):
        print("usage: python tools/select_libraries.py <revision>...", file=sys.stderr)
        return 2
    done = subprocess.run(
        ["git", "diff", "-z", "--name-only", "--no-renames", "--no-relative", *argv, "--"],
        cwd=ROOT, capture_output=True)
    if done.returncode:
        error = done.stderr.decode(errors="replace").strip()
        print(f"select_libraries: git diff failed: {error}", file=sys.stderr)
        return 2
    paths = [path for path in done.stdout.decode(errors="surrogateescape").split("\0")
             if path]
    present = sorted(path.name for path in (ROOT / LIBRARIES).iterdir()
                     if path.is_dir() and NAME.fullmatch(path.name))
    if not present:
        print(f"select_libraries: {LIBRARIES} holds no library", file=sys.stderr)
        return 2
    for path in paths:
        print(f"{reaches(path) or '-':6} {path}")
    selected = select(paths, present)
    lines = [f"{key}={value}" for key, value in outputs(selected, present).items()]
    print("\n".join(lines))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
