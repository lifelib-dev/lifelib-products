"""Hold the libraries' copies of the SEC build tool to one file, byte for byte.

Each library that holds SEC models carries the build tool at its root,
``lifelib/libraries/<lib>/build_sec_cy.py``: uslib's and uklib's, and jplib's, krlib's,
delib's and frlib's, each of which came before its library's first SEC model
(JPLIB-SEC-PLAN.md J4, KRLIB-SEC-PLAN.md KR4, DELIB-SEC-PLAN.md G4, FRLIB-SEC-PLAN.md V4).
The tool ships in the library, and not in this repository's ``tools/``, because lifelib
takes a library and not ``tools/`` (lifelib-dev/lifelib issue 195, USLIB-SEC-PLAN.md D12).
And the copies are one file: nothing in the tool is any one library's, and a fix one copy
needs, every library's models need.

Nothing else holds them so.  A library's tests read the library's own files and none of
another library's (CLAUDE.md), because on a pull request CI runs a library's tests only
where the pull request changes a file of that library or a shared file
(``tools/select_libraries.py``).  A test in one library that read another's copy would not
run when that copy changed, and the break would surface only after the merge.  uklib's
suite once held its copy to uslib's, and that rule took the test out, after which nothing
held the copies, jplib's among them, until this tool (JPLIB-SEC-PLAN.md J4).  So, as
CLAUDE.md has it for libraries that must stay in step, a tool under ``tools/`` holds the
copies, and CI's ``test`` job runs it as a step, on every pull request whatever it changes
(FRLIB-SEC-PLAN.md V4, §9 item 9).  This is that tool.

**What is compared.**  Every ``build_sec_cy.py`` directly in a folder of
``lifelib/libraries/``, one to a library; a library that carries none has no copy.  The
copies' bytes are compared, and nothing is forgiven, a line ending, a trailing space or a
final newline among it, since the copies are one file.  Where they differ, each copy is
held to a reference: the version most copies share, and among versions as common the one
of the first library in name order.  Each copy that differs from it is reported with a
short unified diff against it, or as differing in its line endings alone where that is
all, which a diff would not show.

Usage::

    python tools/check_build_sec_cy.py
    python tools/check_build_sec_cy.py <a folder of libraries>

With no argument it reads the repository's ``lifelib/libraries``, as CI's step does; given
a folder it reads that one's libraries, as its tests read synthetic trees.  It exits 0 when
the copies are one file, 1 when any differs, and 2 when it cannot compare them: fewer than
two copies, a copy that cannot be read, a folder that is not one, or a malformed command
line.  It needs the standard library alone.
"""
import argparse
import collections
import difflib
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
LIBRARIES = REPO / "lifelib" / "libraries"

# The build tool's file name, at each library's root.
TOOL = "build_sec_cy.py"

DIFF_LINES = 40         # the most lines of diff shown for one copy

CRLF = b"\r\n"


class Refused(Exception):
    """Copies the check cannot compare: too few, unreadable, or no folder to look in."""


def shown(path):
    """``path`` relative to the repository where it lies inside it, as a report gives it."""
    path = pathlib.Path(path).resolve()
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return str(path)


def copies(libraries):
    """``{library: bytes}``: the copy of the tool at the root of each folder of
    ``libraries`` that has one, in the libraries' name order.  Raises :class:`Refused`
    where ``libraries`` is no folder, a copy cannot be read, or there are fewer than two."""
    libraries = pathlib.Path(libraries)
    if not libraries.is_dir():
        raise Refused(f"{shown(libraries)} is no folder of libraries")
    found = {}
    for path in sorted(libraries.glob(f"*/{TOOL}")):
        try:
            found[path.parent.name] = path.read_bytes()
        except OSError as err:
            raise Refused(f"{shown(path)} cannot be read: {err}") from None
    if len(found) < 2:
        held = f": {', '.join(found)}'s" if found else ""
        raise Refused(f"{shown(libraries)} holds {len(found)} "
                      f"{'copy' if len(found) == 1 else 'copies'} of {TOOL}{held}, and "
                      f"the check compares two or more")
    return found


def reference(found):
    """``(library, why)``: the library whose copy each copy is held to, and why that one.

    It is the version most copies share, and among versions as common the one of the
    first library in name order, ``found`` being in that order."""
    counts = collections.Counter(found.values())
    most = max(counts.values())
    lib = next(name for name, data in found.items() if counts[data] == most)
    if most == 1:
        why = "the first in name order, since no two copies agree"
    elif list(counts.values()).count(most) > 1:
        why = (f"whose version {most} of the {len(found)} copies share, the first in name "
               f"order of the versions as common")
    else:
        why = f"whose version {most} of the {len(found)} copies share"
    return lib, why


def _lines(data):
    return data.decode("utf-8", errors="replace").splitlines(keepends=True)


def difference(ref_lib, ref, lib, data):
    """How ``lib``'s copy, ``data``, differs from ``ref_lib``'s, ``ref``: a list of report
    lines, a short unified diff, or the line endings where they are all that differs."""
    if ref.replace(CRLF, b"\n") == data.replace(CRLF, b"\n"):
        theirs, ours = data.count(CRLF), ref.count(CRLF)
        return [f"{lib}'s copy differs from {ref_lib}'s in its line endings alone: "
                f"{theirs} of its lines end in CRLF, and {ours} of {ref_lib}'s"]
    lines = []
    for line in difflib.unified_diff(_lines(ref), _lines(data), f"{ref_lib}/{TOOL}",
                                     f"{lib}/{TOOL}", n=2):
        lines.append(line.rstrip("\r\n"))
        if not line.endswith("\n"):
            lines.append("\\ No newline at end of file")
    if len(lines) > DIFF_LINES:
        lines = lines[:DIFF_LINES] + [f"(and {len(lines) - DIFF_LINES} more lines)"]
    return [f"{lib}'s copy differs from {ref_lib}'s:"] + [f"    {line}" for line in lines]


def main(argv):
    parser = argparse.ArgumentParser(
        prog="python tools/check_build_sec_cy.py",
        description=f"Hold every library's {TOOL} to one file, byte for byte "
                    f"(FRLIB-SEC-PLAN.md V4, CLAUDE.md).")
    parser.add_argument("libraries", nargs="?", type=pathlib.Path,
                        help=f"the folder of libraries, by default {shown(LIBRARIES)}")
    args = parser.parse_args(argv)
    libraries = args.libraries or LIBRARIES
    try:
        found = copies(libraries)
    except Refused as err:
        print(f"check_build_sec_cy: refused: {err}")
        return 2
    names = [f"{lib}'s" for lib in found]
    listed = f"{', '.join(names[:-1])} and {names[-1]}"
    ref_lib, why = reference(found)
    differing = [lib for lib, data in found.items() if data != found[ref_lib]]
    if not differing:
        print(f"check_build_sec_cy: the {len(found)} copies of {TOOL} in "
              f"{shown(libraries)}, {listed}, are one file, byte for byte")
        return 0
    print(f"{shown(libraries)}: the {len(found)} copies of {TOOL}, {listed}, are held to "
          f"{ref_lib}'s, {why}:")
    for lib in differing:
        print("\n".join(difference(ref_lib, found[ref_lib], lib, found[lib])))
    print(f"check_build_sec_cy: {len(differing)} of the {len(found)} copies "
          f"{'differs' if len(differing) == 1 else 'differ'} from {ref_lib}'s.  The tool "
          f"is one file in every library that carries it: make each change to it in "
          f"every copy.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
