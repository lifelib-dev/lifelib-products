"""Tests of ``tools/check_build_sec_cy.py``, which holds every library's build tool to one
file.

frlib carries the SEC build tool at its root, ``build_sec_cy.py``, as every library that
holds SEC models does, one file in them all (FRLIB-SEC-PLAN.md V4).  No library's tests may
hold their copy to another library's, since they read none of another library's files
(CLAUDE.md), so the copies are held by a tool CI's ``test`` job runs as a step, and a check
that passed everything would leave drifted copies green.  So each thing the check must see
is shown here on a small synthetic tree of libraries written to ``tmp_path``, the check run
on it through its command line:

* copies that are one file agree, exit 0, and a folder holding no copy is no library to
  it, nor is a ``build_sec_cy.py`` anywhere but at a library's root;
* a copy that differs fails, exit 1, whichever library's it is, with a short diff against
  the version most copies share, and among versions as common the first library's in name
  order;
* nothing is forgiven: a trailing space, a final newline, a tab, or line endings alone,
  which the report names as such since a diff would not show them;
* a long diff is cut short, saying how much more there is;
* fewer than two copies, a copy that cannot be read, or no folder to read, cannot be
  compared, exit 2, and so does a malformed command line.

No test runs the check on the repository's own libraries, whose other copies are other
libraries' files: CI's step does that.  The tool is the source repository's, outside the
library, so it is loaded by its path, under a module name of its own, and every test
skips, with the reason, where it is absent, as from a ``lifelib.create()`` copy.
"""
import importlib.util
import pathlib

import pytest

from fr_registry import LIB

TOOL = LIB.parents[2] / "tools" / "check_build_sec_cy.py"

# The synthetic build tool: a docstring and a few lines of code, enough to diff.
SOURCE = '''\
"""Compile an SEC model with modelx-cython: export, trace, translate, build."""
import pathlib

LIBRARY = pathlib.Path(__file__).resolve().parent

MODELX_CYTHON = "modelx-cython==0.1.0"


def build(product):
    """The compiled package's path."""
    return LIBRARY / product
'''

# A changed code line, as (what, its replacement).
CHANGED = ('MODELX_CYTHON = "modelx-cython==0.1.0"',
           'MODELX_CYTHON = "modelx-cython==0.2.0"')


@pytest.fixture(scope="module")
def check():
    """The tool as a module, loaded by its path under a name of its own."""
    if not TOOL.is_file():
        pytest.skip("tools/check_build_sec_cy.py is the source repository's, and it is "
                    "absent, as from a lifelib.create() copy")
    spec = importlib.util.spec_from_file_location("check_build_sec_cy_fr", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tree(tmp_path, copies):
    """A folder of libraries in ``tmp_path``, each of ``copies``, ``{library: bytes or
    None}``, a library folder holding that copy of the tool, or none where ``None``."""
    libraries = tmp_path / "libraries"
    for lib, data in copies.items():
        (libraries / lib).mkdir(parents=True)
        (libraries / lib / "index.md").write_text("A library.\n", encoding="utf-8")
        if data is not None:
            (libraries / lib / "build_sec_cy.py").write_bytes(data)
    return libraries


def _run(check, capsys, args):
    """The check's command line on ``args``: ``(exit code, its report)``."""
    code = check.main([str(arg) for arg in args])
    return code, capsys.readouterr().out


def _changed(old, new, text=SOURCE):
    assert text.count(old) == 1, old
    return text.replace(old, new).encode("utf-8")


ONE = SOURCE.encode("utf-8")


def test_copies_that_are_one_file_agree(check, capsys, tmp_path):
    """Three copies byte for byte alike agree, exit 0, the report naming each library's;
    a library without the tool has no copy, and neither is a ``build_sec_cy.py`` at the
    libraries' root, nor one in a product folder."""
    libraries = _tree(tmp_path, {"frlib": ONE, "jplib": None, "uklib": ONE, "uslib": ONE})
    (libraries / "build_sec_cy.py").write_text("stray = 1\n", encoding="utf-8")
    deeper = libraries / "uslib" / "products" / "term_life" / "build_sec_cy.py"
    deeper.parent.mkdir(parents=True)
    deeper.write_text("stray = 2\n", encoding="utf-8")
    code, out = _run(check, capsys, [libraries])
    assert code == 0, out
    assert out.startswith("check_build_sec_cy: the 3 copies of build_sec_cy.py in "), out
    assert "frlib's, uklib's and uslib's, are one file, byte for byte" in out, out


@pytest.mark.parametrize("lib", ["frlib", "uklib", "uslib"])
def test_a_changed_copy_fails_whichever_library_s_it_is(check, capsys, tmp_path, lib):
    """One copy changed fails, exit 1: it is held to the version the other two share, the
    first of them in name order, and its diff shows the line from that copy's side to its
    own."""
    copies = {name: ONE for name in ("frlib", "uklib", "uslib")}
    copies[lib] = _changed(*CHANGED)
    code, out = _run(check, capsys, [_tree(tmp_path, copies)])
    assert code == 1, out
    held = [name for name in copies if name != lib][0]
    assert (f"are held to {held}'s, whose version 2 of the 3 copies share:") in out, out
    assert f"{lib}'s copy differs from {held}'s:" in out, out
    assert f"    --- {held}/build_sec_cy.py" in out, out
    assert f"    +++ {lib}/build_sec_cy.py" in out, out
    assert f"    -{CHANGED[0]}" in out and f"    +{CHANGED[1]}" in out, out
    assert sum(line.endswith("'s copy differs from " + f"{held}'s:")
               for line in out.splitlines()) == 1, out
    assert out.splitlines()[-1].startswith(
        f"check_build_sec_cy: 1 of the 3 copies differs from {held}'s."), out


# Differences a comparison of text might forgive, and the copy's bytes with each: what the
# report must show.
BYTES = {
    "a trailing space": (_changed("import pathlib\n", "import pathlib \n"),
                         ["    -import pathlib", "    +import pathlib "]),
    "no final newline": (ONE.rstrip(b"\n"),
                         ["    +    return LIBRARY / product",
                          "    \\ No newline at end of file"]),
    "a tab for spaces": (_changed("    return LIBRARY", "\treturn LIBRARY"),
                         ["    +\treturn LIBRARY / product"]),
    "line endings alone": (ONE.replace(b"\n", b"\r\n"),
                           ["uklib's copy differs from frlib's in its line endings alone: "
                            "11 of its lines end in CRLF, and 0 of frlib's"]),
}


@pytest.mark.parametrize("case", sorted(BYTES))
def test_nothing_is_forgiven(check, capsys, tmp_path, case):
    """The copies are one file, so they are compared by their bytes: a difference no
    text comparison would see fails all the same, and the report shows it, line endings
    alone named as such."""
    data, shows = BYTES[case]
    code, out = _run(check, capsys, [_tree(tmp_path, {"frlib": ONE, "uklib": data,
                                                       "uslib": ONE})])
    assert code == 1, out
    for line in shows:
        assert line in out.splitlines(), out


def test_no_version_shared_holds_each_to_the_first_library_s(check, capsys, tmp_path):
    """Where no two copies agree, each is held to the first library's in name order."""
    copies = {"frlib": ONE, "uklib": _changed(*CHANGED),
              "uslib": _changed("import pathlib", "import os")}
    code, out = _run(check, capsys, [_tree(tmp_path, copies)])
    assert code == 1, out
    assert "are held to frlib's, the first in name order, since no two copies agree:" \
        in out, out
    assert "uklib's copy differs from frlib's:" in out, out
    assert "uslib's copy differs from frlib's:" in out, out
    assert out.splitlines()[-1].startswith(
        "check_build_sec_cy: 2 of the 3 copies differ from frlib's."), out


def test_the_version_most_copies_share_is_the_reference(check, capsys, tmp_path):
    """Two versions shared by two copies each: the first library's in name order of
    those is the reference; and a version three copies share outranks one copy that comes
    first."""
    other = _changed(*CHANGED)
    copies = {"alib": other, "blib": ONE, "clib": ONE, "dlib": other}
    code, out = _run(check, capsys, [_tree(tmp_path, copies)])
    assert code == 1, out
    assert ("are held to alib's, whose version 2 of the 4 copies share, the first in "
            "name order of the versions as common:") in out, out
    assert "blib's copy differs from alib's:" in out, out
    assert "clib's copy differs from alib's:" in out, out
    copies = {"alib": other, "blib": ONE, "clib": ONE, "dlib": ONE}
    code, out = _run(check, capsys, [_tree(tmp_path / "second", copies)])
    assert code == 1, out
    assert "are held to blib's, whose version 3 of the 4 copies share:" in out, out
    assert "alib's copy differs from blib's:" in out, out
    assert out.splitlines()[-1].startswith(
        "check_build_sec_cy: 1 of the 4 copies differs from blib's."), out


def test_two_copies_that_differ_fail(check, capsys, tmp_path):
    code, out = _run(check, capsys, [_tree(tmp_path, {"frlib": ONE,
                                                      "uslib": _changed(*CHANGED)})])
    assert code == 1, out
    assert "uslib's copy differs from frlib's:" in out, out


def test_a_long_diff_is_cut_short(check, capsys, tmp_path):
    """A copy whose every line differs shows the first lines of its diff, and how many
    more there are."""
    many = "".join(f"line_{n} = {n}\n" for n in range(100))
    copies = {"frlib": many.encode("utf-8"), "uklib": many.encode("utf-8"),
              "uslib": many.replace(" = ", " == ").encode("utf-8")}
    code, out = _run(check, capsys, [_tree(tmp_path, copies)])
    assert code == 1, out
    diff = [line for line in out.splitlines() if line.startswith("    ")]
    assert len(diff) == check.DIFF_LINES + 1, out
    assert diff[-1].startswith("    (and ") and diff[-1].endswith(" more lines)"), out


@pytest.mark.parametrize("copies", [{}, {"frlib": None, "jplib": None}, {"frlib": ONE},
                                    {"frlib": ONE, "uklib": None}])
def test_fewer_than_two_copies_cannot_be_compared(check, capsys, tmp_path, copies):
    libraries = _tree(tmp_path, copies)
    libraries.mkdir(exist_ok=True)
    code, out = _run(check, capsys, [libraries])
    assert code == 2, out
    assert out.startswith("check_build_sec_cy: refused: ") and "the check compares two " \
        "or more" in out, out


def test_a_copy_that_cannot_be_read_cannot_be_compared(check, capsys, tmp_path):
    """A ``build_sec_cy.py`` that is a folder is a copy no one can read: exit 2, naming it,
    and not a copy left out, which would let the other two agree."""
    libraries = _tree(tmp_path, {"frlib": ONE, "uklib": ONE, "uslib": None})
    (libraries / "uslib" / "build_sec_cy.py").mkdir()
    code, out = _run(check, capsys, [libraries])
    assert code == 2, out
    assert out.startswith("check_build_sec_cy: refused: ") and "cannot be read" in out, out
    assert "uslib" in out, out


def test_no_folder_to_read_cannot_be_compared(check, capsys, tmp_path):
    code, out = _run(check, capsys, [tmp_path / "nowhere"])
    assert code == 2, out
    assert out.startswith("check_build_sec_cy: refused: ") and "is no folder of " \
        "libraries" in out, out


def test_a_malformed_command_line_exits_2(check, capsys, tmp_path):
    with pytest.raises(SystemExit) as raised:
        check.main([str(tmp_path), str(tmp_path)])
    assert raised.value.code == 2, capsys.readouterr()


def test_the_default_folder_is_the_repository_s_libraries(check):
    """Given nothing, the check reads the folder this library sits in, as CI's step runs
    it; read here by its path alone, since the other copies are other libraries' files."""
    assert pathlib.Path(check.LIBRARIES).resolve() == LIB.parent.resolve()
    assert check.TOOL == "build_sec_cy.py"
