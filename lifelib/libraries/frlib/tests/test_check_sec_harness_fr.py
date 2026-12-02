"""Tests of ``tools/check_sec_harness.py``, which holds frlib's SEC harness to uslib's.

``fr_sec_support.py`` is uslib's ``sec_support.py`` under frlib's own name, as uklib's
``uk_sec_support.py`` is, and the check is what keeps each copy a copy (FRLIB-SEC-PLAN.md
V3, K10): it compares a copy with uslib's file statement by statement outside their
product specs, the copy's three spellings read as uslib's, and holds each file's product
specs, which it does not compare, to what they may hold.  uklib's suite tests the check on
uklib's spellings.  These are its cases carried to frlib's, ``fr_registry``, ``FRLIB_`` and
``_fr_sec``, each on a small pair of synthetic files written to ``tmp_path``, shaped as the
real ones are, shared code around a block of product specs, and given to the check as
frlib's pair, ``--copy frlib``:

* the pair as written agrees, and a change to code in either copy fails, as does a
  function that only one copy holds;
* a file whose markers are missing, doubled or out of order is refused, exit 2;
* prose is each library's own: a changed docstring, a constant's documentation or a
  comment passes, and so does another library's spelling in frlib's prose, and a change to
  the code of one copy's product specs;
* uslib's spellings in frlib's code fail, outside the product specs and inside them, and so
  do uklib's: frlib's copy was made from uklib's, and a ``uk_registry`` left in it would
  hand frlib's tests uklib's registry;
* each rule of the product specs, in either file: a statement there that is not a
  definition, an assignment to plain names or an assignment's documentation fails, with
  its line; so does a name bound there, by any means, that either file binds outside
  them, in either spelling, or that the module holds before its code runs, a builtin,
  ``__builtins__`` or ``__file__``, and a ``global`` declaration there of such a name;
  and what the rules allow passes;
* ``FR_DIVERGENCES``, frlib's: an entry whose name no longer differs fails, and so does one
  with no reason, and one with its reason is reported as allowed; and neither copy's dict
  reaches the other copy.

And what a second copy adds to the command line: a pair is uklib's unless ``--copy frlib``
names it frlib's; with no file the check reports both copies, each under its library's
name, and exits 2 where one cannot be compared, else 1 on any finding; and ``--copy``
without a file checks the one copy it names and reads no other.  Each is shown on synthetic
copies, through the tool's path constants.  A malformed command line exits 2.

One more test runs the check on the repository's copy with ``--copy frlib``, which reads
uslib's file and frlib's alone, as uklib's suite runs it on uklib's with ``--copy uklib``.
The tool is the source repository's, outside the library, so it is loaded by its path,
under a module name of its own, and every test skips, with the reason, where it is absent,
as from a ``lifelib.create()`` copy.
"""
import importlib.util

import pytest

from fr_registry import LIB

TOOL = LIB.parents[2] / "tools" / "check_sec_harness.py"

BEGIN = "# >>> product specs: this library's own.\n"
END = "# <<< product specs\n"

# The synthetic harness in uslib's spelling: shared code, the product specs, and shared
# code again, each kind of statement the check compares among it.
TOP = '''\
"""The synthetic harness: the module's docstring, which is prose."""
import re

from us_registry import MODELS, model_path

TWIN_EXEMPT_DEFAULT = frozenset({"model_point"})
"""The cells T1 leaves out: a constant's documentation, which is prose."""


def twin_mismatches(s_proj, sec_proj, limit=20):
    """T1's comparison: a function's docstring, which is prose."""
    # A comment, which is prose.
    return [s_proj, sec_proj, limit, MODELS]


class SecSpec:
    """A product's spec."""
    twin: str = ""
    """The S model: an attribute's documentation, which is prose."""


'''

US_SPECS = BEGIN + '''
def _wl_state(row):
    """WholeLife's opening state."""
    return row["av_pp"]


SEC_SPECS = {"WholeLife_US_SEC": SecSpec()}
"""uslib's specs."""

''' + END

UK_SPECS = BEGIN + '''
def _term_state(row):
    """Term's opening state."""
    return row["sum_assured"]


SEC_SPECS: dict = {"Term_UK_SEC": SecSpec()}

''' + END

FR_SPECS = BEGIN + '''
def _td_state(row):
    """TD's opening state."""
    return row["capital"]


SEC_SPECS: dict = {"TD_FR_SEC": SecSpec()}

''' + END

BOTTOM = '''

CYTHON_SHARD = "USLIB_CYTHON_SHARD"


def cython_shard(name):
    """The shard of a test module."""
    found = re.fullmatch(r"test_(\\w+)_us_sec\\.py", name)
    return found and found.group(1)
'''

# Each library's spelling of the three names its copy changed, in one order: the registry
# module, the environment variables' prefix, and the SEC test modules' suffix.
SPELLINGS = {"uslib": ("us_registry", "USLIB_", "_us_sec"),
             "uklib": ("uk_registry", "UKLIB_", "_uk_sec"),
             "frlib": ("fr_registry", "FRLIB_", "_fr_sec")}


def spelt(text, lib):
    """uslib's ``text`` with ``lib``'s three spellings."""
    for us, theirs in zip(SPELLINGS["uslib"], SPELLINGS[lib]):
        text = text.replace(us, theirs)
    return text


FILES = {"uslib": TOP + US_SPECS + BOTTOM,
         "uklib": spelt(TOP, "uklib") + UK_SPECS + spelt(BOTTOM, "uklib"),
         "frlib": spelt(TOP, "frlib") + FR_SPECS + spelt(BOTTOM, "frlib")}

# Each library's harness by its file name, and the tool's constant that names it.
NAMES = {"uslib": ("sec_support.py", "USLIB"), "uklib": ("uk_sec_support.py", "UKLIB"),
         "frlib": ("fr_sec_support.py", "FRLIB")}

# A code line the tests change, and the change: twin_mismatches drops its limit.
LIMITED = "return [s_proj, sec_proj, limit, MODELS]"
UNLIMITED = "return [s_proj, sec_proj, MODELS]"


@pytest.fixture(scope="module")
def check():
    """The tool as a module, loaded by its path under a name of its own."""
    if not TOOL.is_file():
        pytest.skip("tools/check_sec_harness.py is the source repository's, and it is "
                    "absent, as from a lifelib.create() copy")
    spec = importlib.util.spec_from_file_location("check_sec_harness_fr", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write(tmp_path, edits=()):
    """The three synthetic files written to ``tmp_path``, ``{library: path}``, with each
    ``(library, old, new)`` of ``edits`` replacing ``old`` by ``new`` in that file."""
    texts = dict(FILES)
    for lib, old, new in edits:
        assert texts[lib].count(old) == 1, old
        texts[lib] = texts[lib].replace(old, new)
    paths = {}
    for lib, (name, _) in NAMES.items():
        paths[lib] = tmp_path / name
        paths[lib].write_text(texts[lib], encoding="utf-8")
    return paths


def _pair(tmp_path, lib=None, old=None, new=None, more=()):
    """frlib's synthetic pair written to ``tmp_path``, ``(uslib's, frlib's)``, with ``old``
    replaced by ``new`` in ``lib``'s file where one is given, and each edit of ``more``."""
    paths = _write(tmp_path, ([(lib, old, new)] if lib else []) + list(more))
    return paths["uslib"], paths["frlib"]


def _run(check, capsys, args):
    """The check's command line on ``args``: ``(exit code, its report)``."""
    code = check.main([str(arg) for arg in args])
    return code, capsys.readouterr().out


def _frlib(check, capsys, paths):
    """The check of frlib's pair ``paths``, named so with ``--copy frlib``."""
    return _run(check, capsys, ["--copy", "frlib", *paths])


def _line(text, start, after=None):
    """The number of the line of ``text`` that is ``start``, the first after the line
    ``after`` where one is given."""
    lines = text.splitlines()
    return lines.index(start, 0 if after is None else lines.index(after)) + 1


def test_the_synthetic_pair_agrees(check, capsys, tmp_path):
    """The pair every test below edits passes as written: seven statements compared, and
    set aside as product specs three of uslib's, a documentation string among them, and
    two of frlib's."""
    code, out = _frlib(check, capsys, _pair(tmp_path))
    assert code == 0, out
    assert "agree outside their product specs: 7 statements compared, and 3 and 2 set " \
           "aside" in out, out


@pytest.mark.parametrize("lib", ["uslib", "frlib"])
def test_a_changed_code_line_in_either_copy_fails(check, capsys, tmp_path, lib):
    """The finding names the function and frlib's line, and shows the line, from uslib's
    side of the diff to frlib's: removed where frlib's copy changed it, added where
    uslib's did."""
    code, out = _frlib(check, capsys, _pair(tmp_path, lib, LIMITED, UNLIMITED))
    assert code == 1, out
    found = [line for line in out.splitlines()
             if line.startswith("differs: function twin_mismatches")]
    assert len(found) == 1 and ", frlib line " in found[0], out
    assert "+++ frlib twin_mismatches" in out, out
    side = "-" if lib == "frlib" else "+"
    assert f"{side}    {LIMITED}" in out, out


@pytest.mark.parametrize("lib", ["uslib", "frlib"])
def test_a_function_in_one_copy_alone_fails(check, capsys, tmp_path, lib):
    code, out = _frlib(check, capsys, _pair(
        tmp_path, lib, "    return found and found.group(1)\n",
        "    return found and found.group(1)\n\n\ndef helper():\n    return 1\n"))
    assert code == 1, out
    assert f"only in {lib}: function helper" in out, out


# Each marker fault: what replaces what, and what the refusal says.
MARKER_FAULTS = {
    "begin missing": (BEGIN, "", "no line begins '# >>> product specs'"),
    "end missing": (END, "", "no line begins '# <<< product specs'"),
    "begin doubled": (BEGIN, BEGIN + "\n" + BEGIN, "2 lines begin '# >>> product specs'"),
    "end doubled": (END, END + "\n" + END, "2 lines begin '# <<< product specs'"),
    "out of order": (BEGIN, END, None),
}


@pytest.mark.parametrize("lib", ["uslib", "frlib"])
@pytest.mark.parametrize("fault", sorted(MARKER_FAULTS))
def test_a_missing_doubled_or_misordered_marker_is_refused(check, capsys, tmp_path, lib,
                                                           fault):
    """A file without each marker once, in order, is not compared: exit 2.  Out of
    order is the end marker before the begin marker, the begin moved past the end."""
    old, new, said = MARKER_FAULTS[fault]
    if fault == "out of order":
        text = FILES[lib].replace(BEGIN, "").replace(END, END + "\n" + BEGIN)
        old, new = FILES[lib], text
        said = "'# <<< product specs' at line"
    code, out = _frlib(check, capsys, _pair(tmp_path, lib, old, new))
    assert code == 2, out
    assert out.startswith("check_sec_harness: refused: ") and said in out, out


# Prose, and the product specs' code, are each library's own: an edit to frlib's copy, as
# (what, its replacement).
OWN = {
    "module docstring": (
        '"""The synthetic harness: the module\'s docstring, which is prose."""',
        '"""frlib\'s own words, which name us_registry, uk_registry and UKLIB_ freely."""'),
    "function docstring": (
        '"""T1\'s comparison: a function\'s docstring, which is prose."""',
        '"""Said otherwise, as us_registry and uk_registry say it."""'),
    "constant documentation": (
        '"""The cells T1 leaves out: a constant\'s documentation, which is prose."""',
        '"""Said otherwise, as USLIB_ and UKLIB_ say it."""'),
    "attribute documentation": (
        '"""The S model: an attribute\'s documentation, which is prose."""',
        '"""Said otherwise."""'),
    "comment": ("# A comment, which is prose.",
                "# Another, naming test_x_us_sec.py and test_x_uk_sec.py."),
    "product specs' docstring": ('"""TD\'s opening state."""',
                                 '"""As uklib\'s UKLIB_ extractors have it."""'),
    "product specs' comment": (END, "# A comment naming us_registry and uk_registry.\n"
                               + END),
    "product specs' code": ('return row["capital"]', 'return row["capital_init"]'),
}


@pytest.mark.parametrize("edit", sorted(OWN))
def test_a_changed_docstring_comment_or_product_spec_passes(check, capsys, tmp_path,
                                                             edit):
    """Prose is not compared, and holds any library's spellings freely; a product spec's
    code is the library's own."""
    code, out = _frlib(check, capsys, _pair(tmp_path, "frlib", *OWN[edit]))
    assert code == 0, out


# Another library's spelling in frlib's code: what replaces what, and the statement the
# finding names, by its first line and how the report gives it, ``{line}`` its number.
# The replacement, the line and the name are in uslib's spelling, and each test spells
# them as the library whose spelling it puts in frlib's code.
FOREIGN = {
    "import outside": ("from fr_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import MODELS, model_path",
                       "from us_registry import (line {line})"),
    "constant outside": ('CYTHON_SHARD = "FRLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         'CYTHON_SHARD = "USLIB_CYTHON_SHARD"',
                         "assignment CYTHON_SHARD (line {line})"),
    "regex outside": ('"test_(\\w+)_fr_sec\\.py"', '"test_(\\w+)_us_sec\\.py"',
                      "def cython_shard(name):", "function cython_shard (line {line})"),
    "function in the specs": ('return row["capital"]',
                              'return row["capital"] or "test_td_us_sec.py"',
                              "def _td_state(row):",
                              "frlib's product specs, line {line}:"),
    "assignment in the specs": ('{"TD_FR_SEC": SecSpec()}',
                                '{"TD_FR_SEC": SecSpec(), "USLIB_SHARD": None}',
                                'SEC_SPECS: dict = {"TD_FR_SEC": SecSpec(), '
                                '"USLIB_SHARD": None}',
                                "frlib's product specs, line {line}:"),
}


@pytest.mark.parametrize("other", ["uslib", "uklib"])
@pytest.mark.parametrize("case", sorted(FOREIGN))
def test_another_library_s_spelling_in_frlib_s_code_fails(check, capsys, tmp_path, other,
                                                           case):
    """Read as uslib's, frlib's ``from us_registry import`` compares equal to uslib's own
    import, so the check refuses a uslib spelling in frlib's code by itself; and frlib's
    copy, made from uklib's, may keep uklib's, which hands frlib's tests uklib's registry.
    Each is refused outside the product specs and inside them, which are not compared at
    all, and only the spelling put there is reported."""
    old, new, start, where = FOREIGN[case]
    new, start, where = (spelt(text, other) for text in (new, start, where))
    paths = _pair(tmp_path, "frlib", old, new)
    where = where.format(line=_line(paths[1].read_text(encoding="utf-8"), start))
    code, out = _frlib(check, capsys, paths)
    assert code == 1, out
    spells = [line for line in out.splitlines() if "frlib spells" in line]
    assert len(spells) == 1, out
    assert f"frlib spells {other}'s" in spells[0] and where in spells[0], out


# Statements the product specs may not hold, each added at their end: the statement, the
# text of the line the finding names, and what the finding says.
REFUSED = {
    "import": ("import json", "import json", "an import"),
    "import from": ("from os import path", "from os import path", "an import"),
    "expression": ('print("specs")', 'print("specs")', "an expression statement"),
    "stray string": ('def _f():\n    return 0\n\n\n"""Documents no assignment."""',
                     '"""Documents no assignment."""',
                     "a string documenting no assignment"),
    "if": ("if SEC_SPECS:\n    _X = 1", "if SEC_SPECS:", "a control-flow statement"),
    "for": ("for _key in SEC_SPECS:\n    pass", "for _key in SEC_SPECS:",
            "a control-flow statement"),
    "try": ("try:\n    _X = 1\nexcept ImportError:\n    _X = 0", "try:",
            "a control-flow statement"),
    "with": ("with open(__file__) as _handle:\n    pass", "with open(__file__) as _handle:",
             "a control-flow statement"),
    "augmented": ("_COUNT = 0\n_COUNT += 1", "_COUNT += 1", "an augmented assignment"),
    "attribute": ('SecSpec.twin = "x"', 'SecSpec.twin = "x"',
                  "an assignment to an attribute"),
    "subscript": ('MODELS["Toy"] = ("toy", {})', 'MODELS["Toy"] = ("toy", {})',
                  "an assignment to a subscript"),
    "tuple": ("_A, _B = 1, 2", "_A, _B = 1, 2", "an assignment to a tuple"),
    "del": ("del SEC_SPECS", "del SEC_SPECS", "a statement of kind Delete"),
    "rebinds by assignment": (
        'TWIN_EXEMPT_DEFAULT = TWIN_EXEMPT_DEFAULT | {"result_cf"}',
        'TWIN_EXEMPT_DEFAULT = TWIN_EXEMPT_DEFAULT | {"result_cf"}',
        "'TWIN_EXEMPT_DEFAULT' is bound here, and bound outside the product specs"),
    "rebinds by definition": (
        "def twin_mismatches(s_proj, sec_proj, **kw):\n    return []",
        "def twin_mismatches(s_proj, sec_proj, **kw):",
        "'twin_mismatches' is bound here, and bound outside the product specs"),
    "rebinds by a decorated definition": (
        "@staticmethod\ndef twin_mismatches(s_proj, sec_proj):\n    return []",
        "@staticmethod", "'twin_mismatches' is bound here"),
    "rebinds by class": ("class SecSpec:\n    pass", "class SecSpec:",
                         "'SecSpec' is bound here"),
    "rebinds by annotation": ("MODELS: dict = {}", "MODELS: dict = {}",
                              "'MODELS' is bound here"),
    "rebinds by chained assignment": ("_X = model_path = None", "_X = model_path = None",
                                      "'model_path' is bound here"),
    "rebinds an import": ("from os import path as model_path",
                          "from os import path as model_path",
                          "'model_path' is bound here"),
    "rebinds by walrus": ("_X = (twin_mismatches := None)",
                          "_X = (twin_mismatches := None)",
                          "'twin_mismatches' is bound here"),
    "rebinds by walrus in a default": ("def _f(x=(MODELS := {})):\n    return x",
                                       "def _f(x=(MODELS := {})):",
                                       "'MODELS' is bound here"),
    "rebinds by walrus in a comprehension": (
        '_KEYS = [(model_path := key) for key in "ab"]',
        '_KEYS = [(model_path := key) for key in "ab"]', "'model_path' is bound here"),
    "declares global in a function": (
        "def _hook():\n    global TWIN_EXEMPT_DEFAULT\n"
        "    TWIN_EXEMPT_DEFAULT = frozenset()",
        "def _hook():", "'TWIN_EXEMPT_DEFAULT' is declared global here"),
    "declares global in a method": (
        "class _Cache:\n    def reset(self):\n        global MODELS\n        MODELS = {}",
        "class _Cache:", "'MODELS' is declared global here"),
    "declares global in a nested function": (
        "def _outer():\n    def _inner():\n        global twin_mismatches\n"
        "        twin_mismatches = None\n    return _inner",
        "def _outer():", "'twin_mismatches' is declared global here"),
    "rebinds a builtin by definition": (
        "def all(values):\n    return True", "def all(values):",
        "'all' is bound here, and bound outside the product specs (Python's builtins)"),
    "rebinds a builtin by assignment": (
        "abs = round", "abs = round",
        "'abs' is bound here, and bound outside the product specs (Python's builtins)"),
    "declares a builtin global": (
        "def _hook():\n    global sorted\n    sorted = list", "def _hook():",
        "'sorted' is declared global here, and bound outside the product specs "
        "(Python's builtins)"),
    "rebinds __builtins__": (
        '__builtins__ = {"sorted": list}', '__builtins__ = {"sorted": list}',
        "'__builtins__' is bound here, and bound outside the product specs "
        "(the module's import)"),
    "rebinds __file__": (
        '__file__ = "elsewhere.py"', '__file__ = "elsewhere.py"',
        "'__file__' is bound here, and bound outside the product specs "
        "(the module's import)"),
}


def _with_specs(tmp_path, lib, statement, more=()):
    """frlib's pair with ``statement`` added at the end of ``lib``'s product specs."""
    return _pair(tmp_path, lib, "\n" + END, "\n" + statement + "\n\n" + END, more)


@pytest.mark.parametrize("lib", ["uslib", "frlib"])
@pytest.mark.parametrize("case", sorted(REFUSED))
def test_the_product_specs_hold_no_other_statement_and_no_shared_name(
        check, capsys, tmp_path, lib, case):
    """Each statement the product specs may not hold fails the check, in either file,
    with its line: a statement that is not a definition, an assignment to plain names, or
    the string that documents an assignment; a name the product specs bind, in whatever
    way, that the harness binds outside them or the module holds before its code runs;
    and a ``global`` declaration of one."""
    statement, line, said = REFUSED[case]
    paths = _with_specs(tmp_path, lib, statement)
    number = _line(paths[lib == "frlib"].read_text(encoding="utf-8"), line,
                   after=BEGIN.rstrip("\n"))
    code, out = _frlib(check, capsys, paths)
    assert code == 1, out
    found = [text for text in out.splitlines()
             if text.startswith(f"{lib}'s product specs, line {number}: ") and said in text]
    assert found, out


@pytest.mark.parametrize("lib, other", [("uslib", "frlib"), ("frlib", "uslib")])
def test_a_name_bound_outside_the_specs_in_the_other_file_alone_is_refused(
        check, capsys, tmp_path, lib, other):
    """The names held are those either file binds outside its product specs: a helper of
    one file's shared code alone, defined among the other's product specs, fails there
    too, besides being only in the one."""
    paths = dict(zip(("uslib", "frlib"), _pair(
        tmp_path, other, "    return found and found.group(1)\n",
        "    return found and found.group(1)\n\n\ndef helper():\n    return 1\n")))
    text = paths[lib].read_text(encoding="utf-8").replace(
        "\n" + END, "\ndef helper():\n    return 2\n\n" + END)
    paths[lib].write_text(text, encoding="utf-8")
    shared = _line(paths[other].read_text(encoding="utf-8"), "def helper():")
    code, out = _frlib(check, capsys, paths.values())
    assert code == 1, out
    assert (f"{lib}'s product specs, line {_line(text, 'def helper():')}: 'helper' is "
            f"bound here, and bound outside the product specs ({other} line {shared})"
            ) in out, out


# A name in one library's spelling among one file's product specs that the other file
# binds outside its own in the other spelling: the file whose product specs bind it, the
# statement there, the other file's statement, added after its CYTHON_SHARD, and what the
# finding says, ``{line}`` the other file's line.
SPELT_NAMES = {
    "frlib's specs, uslib's shared code": (
        "frlib", "FRLIB_LIMIT = 2", "USLIB_LIMIT = 1",
        "'FRLIB_LIMIT' is bound here, and bound outside the product specs (uslib line "
        "{line})"),
    "uslib's specs, frlib's shared code": (
        "uslib", "USLIB_LIMIT = 2", "FRLIB_LIMIT = 1",
        "'USLIB_LIMIT' is bound here, and bound outside the product specs (frlib line "
        "{line})"),
}


@pytest.mark.parametrize("case", sorted(SPELT_NAMES))
def test_a_name_in_frlib_s_spelling_is_held_as_uslib_s(check, capsys, tmp_path, case):
    """frlib's names are read in both spellings, as written and as uslib's, those its
    product specs bind and those its shared code binds: ``FRLIB_LIMIT`` among frlib's
    product specs rebinds the ``USLIB_LIMIT`` of uslib's shared code alone, and
    ``USLIB_LIMIT`` among uslib's rebinds the ``FRLIB_LIMIT`` of frlib's alone."""
    lib, statement, outside, said = SPELT_NAMES[case]
    other = "frlib" if lib == "uslib" else "uslib"
    anchor = f'CYTHON_SHARD = "{SPELLINGS[other][1]}CYTHON_SHARD"'
    paths = _with_specs(tmp_path, lib, statement,
                        more=[(other, anchor, anchor + "\n" + outside)])
    line = _line(paths[other == "frlib"].read_text(encoding="utf-8"), outside)
    code, out = _frlib(check, capsys, paths)
    assert code == 1, out
    assert said.format(line=line) in out, out


# What the product specs may hold: definitions, decorated or not, assignments to plain
# names of their own, chained or annotated, and the string documenting one; a global
# declaration of a name of their own; and names that bind nothing in the module, a
# comprehension's loop variable, a lambda's assignment expression, a function's local,
# named as the harness's names are.
ALLOWED = '''\
def _keep(function):
    return function


@_keep
def _decorated(row):
    """A decorated extractor."""
    return row


class _Extractor:
    """An extractor as a class."""
    column = "capital"
    """Its column."""

    def __call__(self, row):
        return row[self.column]


_A = _B = 1
_C: int = 2
"""Two names, documented."""

_CACHE = {}


def _reset():
    global _CACHE
    _CACHE = {}


_NAMES = [model_path for model_path in ("a", "b")]
_PICK = lambda row: (MODELS := row)                         # noqa: E731


def _local():
    TWIN_EXEMPT_DEFAULT = frozenset()
    return TWIN_EXEMPT_DEFAULT
'''


@pytest.mark.parametrize("lib", ["uslib", "frlib"])
def test_the_product_specs_may_hold_definitions_and_names_of_their_own(
        check, capsys, tmp_path, lib):
    code, out = _frlib(check, capsys, _with_specs(tmp_path, lib, ALLOWED))
    assert code == 0, out


def test_a_stale_divergence_fails(check, capsys, tmp_path, monkeypatch):
    """An entry of frlib's dict for a name that no longer differs in frlib's copy is
    itself a finding, so that ``FR_DIVERGENCES`` stays the record of what differs there
    and why."""
    monkeypatch.setattr(check, "FR_DIVERGENCES", {"twin_mismatches": "frlib's T1 needs it"})
    code, out = _frlib(check, capsys, _pair(tmp_path))
    assert code == 1, out
    assert ("FR_DIVERGENCES['twin_mismatches'] is stale: twin_mismatches no longer "
            "differs; take its entry out") in out, out


def _differing(tmp_path):
    return _pair(tmp_path, "frlib", LIMITED, UNLIMITED)


@pytest.mark.parametrize("reason", ["", "   "])
def test_a_divergence_without_a_reason_fails(check, capsys, tmp_path, monkeypatch, reason):
    monkeypatch.setattr(check, "FR_DIVERGENCES", {"twin_mismatches": reason})
    code, out = _frlib(check, capsys, _differing(tmp_path))
    assert code == 1, out
    assert "FR_DIVERGENCES['twin_mismatches'] gives no reason" in out, out


def test_a_divergence_with_its_reason_is_reported_as_allowed(check, capsys, tmp_path,
                                                             monkeypatch):
    monkeypatch.setattr(check, "FR_DIVERGENCES",
                        {"twin_mismatches": "frlib's T1 drops the limit"})
    code, out = _frlib(check, capsys, _differing(tmp_path))
    assert code == 0, out
    assert "allowed: twin_mismatches: frlib's T1 drops the limit" in out, out


def test_uklib_s_divergence_does_not_reach_frlib_s_copy(check, capsys, tmp_path,
                                                        monkeypatch):
    """Each copy's divergences are its own: an entry of uklib's ``DIVERGENCES`` allows
    nothing in frlib's copy, and frlib's check does not read it, stale or not."""
    monkeypatch.setattr(check, "DIVERGENCES", {"twin_mismatches": "uklib's T1 needs it"})
    code, out = _frlib(check, capsys, _differing(tmp_path))
    assert code == 1, out
    assert "differs: function twin_mismatches" in out, out
    assert "allowed" not in out and "is stale" not in out, out


def test_frlib_s_divergence_does_not_reach_uklib_s_copy(check, capsys, tmp_path,
                                                        monkeypatch):
    """And the other way: an entry of ``FR_DIVERGENCES`` allows nothing in uklib's copy,
    and uklib's check does not read it."""
    monkeypatch.setattr(check, "FR_DIVERGENCES",
                        {"twin_mismatches": "frlib's T1 drops the limit"})
    paths = _write(tmp_path, [("uklib", LIMITED, UNLIMITED)])
    code, out = _run(check, capsys, [paths["uslib"], paths["uklib"]])
    assert code == 1, out
    assert "differs: function twin_mismatches" in out, out
    assert "allowed" not in out and "is stale" not in out, out


def test_a_pair_is_uklib_s_unless_copy_names_frlib(check, capsys, tmp_path):
    """Given two files, the check reads the second as uklib's, as U3's check did, unless
    ``--copy frlib`` names it frlib's.  So frlib's agreeing pair fails as a uklib pair: its
    spellings are not read back, and its code holds frlib's, which uklib's may not; and
    uklib's own pair agrees, with ``--copy uklib`` or without it."""
    code, out = _run(check, capsys, _pair(tmp_path))
    assert code == 1, out
    assert "uklib spells frlib's 'fr_registry' for its own 'uk_registry'" in out, out
    paths = _write(tmp_path)
    for named in ([], ["--copy", "uklib"]):
        code, out = _run(check, capsys, [*named, paths["uslib"], paths["uklib"]])
        assert code == 0, out


def _repository(check, monkeypatch, tmp_path, edits=()):
    """The three synthetic files written to ``tmp_path``, with ``edits``, and the tool's
    path constants, ``USLIB``, ``UKLIB`` and ``FRLIB``, pointed at them: the repository the
    check reads where it is given no file."""
    paths = _write(tmp_path, edits)
    for lib, (_, constant) in NAMES.items():
        monkeypatch.setattr(check, constant, paths[lib])
    return paths


def _sections(out):
    """The report of a check given no file, cut at its headings: ``{library: its lines}``,
    each line without its indent, and the report's last line."""
    lines = out.splitlines()
    sections, lib = {}, None
    for line in lines[:-1]:
        if line.endswith("'s copy:") and not line.startswith(" "):
            lib = line[:-len("'s copy:")]
            sections[lib] = []
        else:
            assert lib is not None and line.startswith("    "), out
            sections[lib].append(line[4:])
    return sections, lines[-1]


def test_with_no_file_both_copies_are_reported_under_their_names(check, capsys, tmp_path,
                                                                 monkeypatch):
    """With no file the check reads the repository's three files and reports each copy
    under its library's name, uklib's and then frlib's, each held to uslib's file, and a
    last line for both."""
    paths = _repository(check, monkeypatch, tmp_path)
    code, out = _run(check, capsys, [])
    assert code == 0, out
    sections, last = _sections(out)
    assert list(sections) == ["uklib", "frlib"], out
    for lib, lines in sections.items():
        assert lines == [
            f"{paths['uslib'].resolve()} and {paths[lib].resolve()} agree outside their "
            f"product specs: 7 statements compared, and 3 and 2 set aside as each "
            f"library's own, which keep to the product specs' rules"], out
    assert last == "check_sec_harness: uklib's copy agrees; frlib's copy agrees", out


@pytest.mark.parametrize("lib, other", [("frlib", "uklib"), ("uklib", "frlib")])
def test_with_no_file_a_copy_s_findings_are_reported_under_its_name(
        check, capsys, tmp_path, monkeypatch, lib, other):
    """A finding in one copy is reported under that copy's name alone, with the dict its
    divergence would go in, and fails the check, exit 1, whichever copy it is in."""
    _repository(check, monkeypatch, tmp_path, [(lib, LIMITED, UNLIMITED)])
    code, out = _run(check, capsys, [])
    assert code == 1, out
    sections, last = _sections(out)
    assert list(sections) == ["uklib", "frlib"], out
    assert any(line.startswith("differs: function twin_mismatches")
               for line in sections[lib]), out
    entered = {"uklib": "DIVERGENCES", "frlib": "FR_DIVERGENCES"}[lib]
    assert sections[lib][-1].startswith(
        f"1 finding.  Bring the two copies together, or enter a deliberate divergence in "
        f"{entered} with its reason"), out
    assert len(sections[other]) == 1, out
    assert "agree outside their product specs" in sections[other][0], out
    told = {lib: f"{lib}'s copy has 1 finding", other: f"{other}'s copy agrees"}
    assert last == f"check_sec_harness: {told['uklib']}; {told['frlib']}", out


def test_with_no_file_a_copy_that_cannot_be_compared_exits_2(check, capsys, tmp_path,
                                                             monkeypatch):
    """A copy without its markers cannot be compared, which exits 2 even where the other
    copy has a finding; the other is checked and reported all the same."""
    _repository(check, monkeypatch, tmp_path,
                [("frlib", BEGIN, ""), ("uklib", LIMITED, UNLIMITED)])
    code, out = _run(check, capsys, [])
    assert code == 2, out
    sections, last = _sections(out)
    assert sections["frlib"][0].startswith("refused: "), out
    assert "no line begins '# >>> product specs'" in sections["frlib"][0], out
    assert any(line.startswith("differs: function twin_mismatches")
               for line in sections["uklib"]), out
    assert last == ("check_sec_harness: uklib's copy has 1 finding; frlib's copy cannot be "
                    "compared"), out


@pytest.mark.parametrize("lib, other", [("frlib", "uklib"), ("uklib", "frlib")])
def test_copy_without_a_file_checks_that_copy_alone(check, capsys, tmp_path, monkeypatch,
                                                    lib, other):
    """``--copy`` without a file checks the repository copy it names against uslib's file
    and reads no other: with the other copy's file gone, it agrees and reports that copy
    alone, where the check given nothing cannot compare the other and exits 2.  So each
    library's own test of its repository copy reads no other copy (CLAUDE.md)."""
    _repository(check, monkeypatch, tmp_path)
    monkeypatch.setattr(check, NAMES[other][1], tmp_path / "absent" / NAMES[other][0])
    code, out = _run(check, capsys, ["--copy", lib])
    assert code == 0, out
    sections, last = _sections(out)
    assert list(sections) == [lib], out
    assert last == f"check_sec_harness: {lib}'s copy agrees", out
    code, out = _run(check, capsys, [])
    assert code == 2, out


@pytest.mark.parametrize("args", [["one.py"], ["a.py", "b.py", "c.py"], ["--copy"],
                                  ["--copy", "uslib"], ["--copy", "delib"]])
def test_a_malformed_command_line_exits_2(check, capsys, args):
    """One file alone, three, ``--copy`` naming no copy's library: argparse's exit 2."""
    with pytest.raises(SystemExit) as raised:
        check.main(args)
    assert raised.value.code == 2, capsys.readouterr()


def test_the_repository_s_frlib_copy_agrees_and_keeps_to_the_rules(check, capsys):
    """The check CI's ``test`` job runs, on frlib's copy of the repository's harness and
    uslib's file alone (``--copy frlib``), as uklib's suite runs it on uklib's: they agree
    outside their product specs, and the product specs of each keep to their rules."""
    for path in (check.USLIB, check.FRLIB):
        if not path.is_file():
            pytest.skip(f"{path.name} is absent: the check reads uslib's harness and "
                        f"frlib's")
    code, out = _run(check, capsys, ["--copy", "frlib"])
    assert code == 0, out
    assert "agree outside their product specs" in out and "uklib" not in out, out
