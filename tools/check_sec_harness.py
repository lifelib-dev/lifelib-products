"""Hold the five copies of uslib's SEC harness to it, and every product spec to its rules.

uklib's SEC tests lean on ``lifelib/libraries/uklib/tests/uk_sec_support.py``, jplib's on
``lifelib/libraries/jplib/tests/jp_sec_support.py``, delib's on
``lifelib/libraries/delib/tests/de_sec_support.py``, frlib's on
``lifelib/libraries/frlib/tests/fr_sec_support.py`` and krlib's on
``lifelib/libraries/krlib/tests/kr_sec_support.py``, each uslib's
``lifelib/libraries/uslib/tests/sec_support.py`` under a name of its library's own.  Each is
a copy, and not one module the libraries import, for the reason UKLIB-SEC-PLAN.md U3 gives,
and JPLIB-SEC-PLAN.md J3, DELIB-SEC-PLAN.md G3, FRLIB-SEC-PLAN.md V3 and KRLIB-SEC-PLAN.md
KR3 give again for the libraries after it:

    *Why a copy:* the name must be the library's own. ``conftest.py`` taught this already
    (MERGE.md §9): with both suites in one process, two modules named ``sec_support``
    collide in ``sys.modules``, and the second library's tests would import the first's
    harness and its registry. A module both libraries imported would also have to ship in
    both, which is a copy again.

A copy drifts, and nothing else would notice.  U3 again:

    *Why the check:* uslib's harness has changed in at least 14 commits since its M13,
    most of them a product's step adding a check every later product meets. A fix to one
    copy that never reaches the other would be found by nothing, since each library's
    suite passes on its own copy.

So, as U3 has it, this check "parses the two files, undoes the three substitutions, and
fails on any function, class or constant the two share whose source differs, listing it",
and it fails too on one that only one file holds.  It does so for each copy, uklib's,
jplib's, delib's, frlib's and krlib's, against uslib's: uslib's is the original, and a copy
is held to it alone, so that the copies are held to each other through it.  U3 runs it as a
step of CI's ``test`` job, and J3, G3, V3 and KR3 keep the step.  What it cannot settle on
its own is the risk the plan names K10:

    **K10 — Two harnesses drift.** U3's check fails CI on any shared function that
    differs. What it cannot stop is a fix one library needs and the other does not; such a
    divergence is listed in the tool with its reason, and reviewed like code.

That list is :data:`DIVERGENCES`, below.

**What is compared.**  Each file holds its own library's product specs, the ``SecSpec`` of
each SEC model and the opening-state extractors it names, between two marker comments: a
line beginning ``# >>> product specs`` and a line beginning ``# <<< product specs``.  That
region is not compared, each library's being its own, but held to the rules below.  A file
is refused unless it holds each marker once, in that order, each a comment at the start of
a line and between two top-level statements, not inside one.  Every other top-level
statement is compared: functions, classes, assignments, imports, and module-level
strings.  A copy's text is read with its three spellings turned back into uslib's,
``us_registry``, ``USLIB_`` and ``_us_sec``: uklib's ``uk_registry``, ``UKLIB_`` and
``_uk_sec``, jplib's ``jp_registry``, ``JPLIB_`` and ``_jp_sec``, delib's ``de_registry``,
``DELIB_`` and ``_de_sec``, frlib's ``fr_registry``, ``FRLIB_`` and ``_fr_sec``, and krlib's
``kr_registry``, ``KRLIB_`` and ``_kr_sec`` (:data:`COPIES`).  Both files are parsed with
``ast`` and each statement compared as ``ast.unparse`` writes it, so layout and comments do
not count; and neither does prose, which is each library's own: docstrings, the module's, a
function's or a class's, are taken out, and so is a constant's documentation, a string
standing alone after an assignment, at module level or in a class body.  Any other
module-level string is compared, as the string after the statement it follows.

A statement is known by the name it binds: a function or a class by its name, an
assignment by its target, ``import x`` and ``from x import`` by the module.  The check
reports each name that only one file has, and each name whose code differs, with a short
unified diff of the two normalized sources.  And because a copy's spellings are read as
uslib's, a statement of the copy still spelt as uslib's would compare equal: ``from
us_registry import ...``, the import of uslib's registry U3 exists to prevent.  So the code
of a copy, its prose aside, may hold none of uslib's three spellings, and each that does is
reported too.  So is a spelling of another copy's left in a copy's code, ``uk_registry`` in
jplib's or ``jp_registry`` in krlib's, which is read as written and so differs from
uslib's statement as well (:func:`foreign_spellings`).  The statements' order is not
compared.

**What the product specs may hold.**  The region is code all the same.  It runs as the
module is imported, after the shared code above it, and every product step writes into
it, so what it binds replaces what the harness bound, and no comparison would see it.
Three lines there would pass a check that compared everything else: ``from us_registry
import MODELS, model_path``, which hands a copy's tests uslib's registry;
``TWIN_EXEMPT_DEFAULT = TWIN_EXEMPT_DEFAULT | {'result_cf'}``, which takes a report out of
T1; and ``def twin_mismatches(s_proj, sec_proj, **kw): return []``, under which T1 checks
nothing.  So the region of each file is held to what a product spec is, a ``SecSpec`` and
the functions it names, and each departure is a finding, with its line:

* A statement there is a function or class definition, an assignment whose every target is
  a plain name, such as ``SEC_SPECS: dict[str, SecSpec] = {...}``, or a string standing
  alone after an assignment, its documentation.  Anything else is a finding: an import, an
  expression statement, a control-flow statement, an augmented assignment, or an
  assignment to an attribute, a subscript or a tuple.
* No name a statement there binds may be bound outside the region in either file: a
  definition's name, an assignment's target, an import's name, or the target of an
  assignment expression evaluated as the module runs, ``(name := ...)`` in a default or a
  value.  Outside the region, a name is bound by any top-level statement, or by a
  ``global`` declaration in the code outside.  And no such name may be one the module
  holds before its first statement runs (:data:`PRESET`): a builtin, which a name bound
  at the top of the module shadows for every function in it, so that a region's ``def
  all(values): return True`` would change each check that calls ``all``; or
  ``__builtins__``, ``__file__`` or ``__cached__``, which the import gives the module, and
  the first of which every lookup of a builtin goes through.
* No function or class there may declare ``global`` a name bound outside the region, or one
  the module holds before its code runs.
* A copy's region, its prose aside, holds none of uslib's three spellings, nor any other
  copy's, as the rest of its code may not.

So the product specs define names of their own and rebind none of the harness's, nor any
the module holds before its code runs.  The builtins are those of the interpreter the check
runs on, and so may grow with a newer Python's, which CI's legs run it on too.  uslib's
region, functions and assignments to plain names alone, keeps to the rules as it stands,
and so do the copies'.  What they cannot see is a call that changes a shared object in
place, ``MODELS.update(...)`` in an assignment's value: that is reviewed as code is.  A
finding among the product specs is never a divergence, and :data:`DIVERGENCES` does not
reach it.

**A deliberate divergence** is entered in :data:`DIVERGENCES`, ``{name: reason}`` for a
name each copy needs otherwise than uslib's, or ``{name: {library: reason}}`` for the
copies it names alone, and is then reported as allowed in each comparison it reaches, with
its reason.  An entry whose name no longer differs in a comparison it reaches is itself an
error there, so that the dict stays the record of what differs and why; and so is an
entry that names a library no copy is, or names no library at all, ``{name: {}}``, which
would reach no comparison and so never be found stale.

**Each copy is reported on its own.**  With no argument the check reads uslib's harness and
each copy of :data:`COPIES`, and compares each with uslib's in turn, reporting it whatever
the others give, so that a finding in one copy hides none in another.  A copy the tree does
not hold where :data:`COPIES` puts it is refused, exit 2, and the others are compared all
the same.  Every copy exists, each from its library's M0 on, and a copy deleted fails its
library's suite at collection, since the suite imports it; but a path in :data:`COPIES` gone
wrong, or a copy renamed, fails no suite, and a check that passed it would compare nothing
of that copy while every suite stayed green.  No library's test runs the check on the
repository's files, since a library's tests read none of another library's (CLAUDE.md): CI's
step is what holds the copies, on every pull request whatever it changes.

Usage::

    python tools/check_sec_harness.py
    python tools/check_sec_harness.py <uslib's sec_support.py> <uk_sec_support.py>
    python tools/check_sec_harness.py <uslib's sec_support.py> <jp_sec_support.py>
    python tools/check_sec_harness.py <uslib's sec_support.py> <de_sec_support.py>
    python tools/check_sec_harness.py <uslib's sec_support.py> <fr_sec_support.py>
    python tools/check_sec_harness.py <uslib's sec_support.py> <kr_sec_support.py>

Given two paths it reads those, as a test of the check reads edited copies, and as work on
one copy needs: uslib's harness first, and then a copy, whose library its file name gives,
``uk_sec_support.py`` uklib's, ``jp_sec_support.py`` jplib's, ``de_sec_support.py`` delib's,
``fr_sec_support.py`` frlib's and ``kr_sec_support.py`` krlib's.  It exits 0 when every copy
compared agrees with uslib's and every file's product specs keep to the rules, 1 on any
finding, and 2 when a comparison cannot be made: a malformed command line, a copy whose name
gives no library, or a file that is missing, does not parse, or lacks its markers.  It needs
the standard library alone.
"""
import argparse
import ast
import builtins
import collections.abc
import copy
import dataclasses
import difflib
import io
import pathlib
import sys
import tokenize

REPO = pathlib.Path(__file__).resolve().parents[1]
LIBRARIES = REPO / "lifelib" / "libraries"
USLIB = LIBRARIES / "uslib" / "tests" / "sec_support.py"
UKLIB = LIBRARIES / "uklib" / "tests" / "uk_sec_support.py"
JPLIB = LIBRARIES / "jplib" / "tests" / "jp_sec_support.py"
KRLIB = LIBRARIES / "krlib" / "tests" / "kr_sec_support.py"
DELIB = LIBRARIES / "delib" / "tests" / "de_sec_support.py"
FRLIB = LIBRARIES / "frlib" / "tests" / "fr_sec_support.py"

BEGIN = "# >>> product specs"
END = "# <<< product specs"


@dataclasses.dataclass(frozen=True)
class Copy:
    """A copy of uslib's harness: its library, its file in the repository, and the
    spellings its library changed, ``(uslib's, the copy's)``: the registry module, the
    environment variables' prefix, and the SEC test modules' suffix in the shard regex."""
    library: str
    path: pathlib.Path
    substitutions: tuple


# The copies of uslib's harness, by library, each with the spellings U3, J3, G3, V3 and KR3
# changed in it.  A copy is known by its file's name, which is its library's own.
COPIES = {
    "uklib": Copy("uklib", UKLIB, (("us_registry", "uk_registry"), ("USLIB_", "UKLIB_"),
                                   ("_us_sec", "_uk_sec"))),
    "jplib": Copy("jplib", JPLIB, (("us_registry", "jp_registry"), ("USLIB_", "JPLIB_"),
                                   ("_us_sec", "_jp_sec"))),
    "krlib": Copy("krlib", KRLIB, (("us_registry", "kr_registry"), ("USLIB_", "KRLIB_"),
                                   ("_us_sec", "_kr_sec"))),
    "delib": Copy("delib", DELIB, (("us_registry", "de_registry"), ("USLIB_", "DELIB_"),
                                   ("_us_sec", "_de_sec"))),
    "frlib": Copy("frlib", FRLIB, (("us_registry", "fr_registry"), ("USLIB_", "FRLIB_"),
                                   ("_us_sec", "_fr_sec"))),
}

# The deliberate differences: a top-level name, as the report gives it, whose code a copy
# needs otherwise than uslib's (K10), to its reason, for every copy, or to {library:
# reason} for the copies it names.  Each entry is reviewed like code, and one whose name no
# longer differs in a comparison it reaches is an error there, as is one that names no
# copy's library, or no library.
DIVERGENCES = {
    "FINGERPRINT_REPORTS": {
        "delib": "its S models name their second report after what it holds, result_fund "
                 "and result_states beside result_pols"},
    "_point_frames": {
        "delib": "of those reports it takes the ones a model has by month: some models set "
                 "their second report out by policy year"},
    "FINGERPRINT_RTOL": {
        "krlib": "C2 at 1e-10, not 1e-12: on macos-latest the monthly death count of "
                 "Medical_KR_SEC, a count times 1 - (1 - q) ** (1/12), parts from the "
                 "fingerprint frozen on Linux by 2e-12 of its largest value, the platform's "
                 "last bits magnified by the subtraction (the Tests run dispatched on "
                 "d2714a3); T2's 1e-9 sees nothing that 1e-10 misses (KRLIB-SEC-PLAN.md "
                 "§4, Decided at the first CI run)",
        "delib": "C2 at 1e-10, as krlib's and for its reason: on a libm that rounds "
                 "otherwise than Linux's, RLV_DE_SEC's first month of deaths parts from "
                 "the fingerprint by 4e-12 (DELIB-SEC-PLAN.md G3)",
    },
}

DIFF_LINES = 40         # the most lines of diff shown for one name

# The names a module holds before its first statement runs, each with what gives it: the
# builtins, which a name bound at the top of the module shadows for every function in it,
# and what the import sets on the module, ``__builtins__`` and the file it was read from.
# The product specs may bind none of them, as they may bind none of the harness's names.
PRESET = {**dict.fromkeys(vars(builtins), "Python's builtins"),
          **dict.fromkeys(("__builtins__", "__file__", "__cached__"),
                          "the module's import")}

DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
ASSIGNMENTS = (ast.Assign, ast.AnnAssign, ast.AugAssign)

# The statements that steer what runs, none of which the product specs may hold.
CONTROL_FLOW = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try,
                ast.TryStar, ast.Match, ast.Raise, ast.Return, ast.Break, ast.Continue)

# An assignment's target that is no plain name, as a finding among the product specs
# names it.
TARGETS = {ast.Attribute: "an attribute", ast.Subscript: "a subscript",
           ast.Tuple: "a tuple", ast.List: "a list", ast.Starred: "a starred target"}


class Refused(Exception):
    """A file the check cannot compare: unreadable, unparsable, or without its markers."""


@dataclasses.dataclass(frozen=True)
class Statement:
    """One top-level statement: what it is, its first line, and its normalized source."""
    kind: str
    line: int
    source: str


def shown(path):
    """``path`` relative to the repository where it lies inside it, as a report gives it."""
    path = pathlib.Path(path).resolve()
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return str(path)


def copy_of(path):
    """The :class:`Copy` whose library the file name of ``path`` gives, or
    :class:`Refused`: ``uk_sec_support.py`` is uklib's copy, ``jp_sec_support.py`` jplib's,
    ``de_sec_support.py`` delib's, ``fr_sec_support.py`` frlib's and ``kr_sec_support.py``
    krlib's."""
    name = pathlib.Path(path).name
    found = [found for found in COPIES.values() if found.path.name == name]
    if not found:
        names = " or ".join(f"{found.path.name}, {found.library}'s"
                            for found in COPIES.values())
        raise Refused(f"{shown(path)}: its name gives no library; a copy of uslib's "
                      f"harness is named as its library names it, {names}")
    return found[0]


def read(path):
    """The text of ``path``, or :class:`Refused`."""
    try:
        return pathlib.Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        raise Refused(f"{shown(path)}: cannot be read: {err}") from None


def as_uslib(text, substitutions):
    """A copy's ``text`` with its spellings, ``substitutions``, turned back into uslib's."""
    for us, own in substitutions:
        text = text.replace(own, us)
    return text


def marker_lines(text, path):
    """The lines of the two markers, ``(begin, end)``, each the one comment of its kind.

    Read with ``tokenize``, so a marker is a comment at the start of a line, and text that
    only looks like one, inside a string, is not one.
    """
    found = {BEGIN: [], END: []}
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.COMMENT and token.start[1] == 0:
                for marker, lines in found.items():
                    if token.string.startswith(marker):
                        lines.append(token.start[0])
    except (tokenize.TokenError, SyntaxError) as err:
        raise Refused(f"{shown(path)}: does not tokenize: {err}") from None
    for marker, lines in found.items():
        if not lines:
            raise Refused(f"{shown(path)}: no line begins {marker!r}; the product specs "
                          f"lie between {BEGIN!r} and {END!r}, and a file without both "
                          f"markers is not compared")
        if len(lines) > 1:
            raise Refused(f"{shown(path)}: {len(lines)} lines begin {marker!r}, at lines "
                          f"{', '.join(map(str, lines))}; a file holds one")
    (begin,), (end,) = found[BEGIN], found[END]
    if end < begin:
        raise Refused(f"{shown(path)}: {END!r} at line {end} comes before {BEGIN!r} at "
                      f"line {begin}")
    return begin, end


def _is_string(node):
    """Whether ``node`` is a string standing alone as a statement."""
    return (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str))


def _without_prose(body, documented):
    """``body`` without its docstring, and where ``documented`` without the string that
    documents each assignment, standing alone after it."""
    return [node for i, node in enumerate(body)
            if not (_is_string(node) and (
                i == 0 or (documented and isinstance(body[i - 1], ASSIGNMENTS))))]


def normalized(node):
    """``node``'s source as ``ast.unparse`` writes it, without its prose.

    The docstring of every function and class within it is taken out, and in a class body
    the documentation string after an attribute; a body left empty holds ``pass``.
    """
    node = copy.deepcopy(node)
    for inner in list(ast.walk(node)):
        if isinstance(inner, DEFINITIONS):
            inner.body = (_without_prose(inner.body, isinstance(inner, ast.ClassDef))
                          or [ast.Pass()])
    return ast.unparse(node)


def _kind(node):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "function"
    if isinstance(node, ast.ClassDef):
        return "class"
    if isinstance(node, ASSIGNMENTS):
        return "assignment"
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return "import"
    if _is_string(node):
        return "string"
    return f"{type(node).__name__} statement"


def _name(node, previous):
    """The name a statement is known by: what it binds, or, for a statement that binds
    nothing, its kind and the name of the statement before it."""
    if isinstance(node, DEFINITIONS):
        return node.name
    if isinstance(node, ast.Assign):
        return " = ".join(ast.unparse(target) for target in node.targets)
    if isinstance(node, (ast.AnnAssign, ast.AugAssign)):
        return ast.unparse(node.target)
    if isinstance(node, ast.Import):
        return "import " + ", ".join(alias.name for alias in node.names)
    if isinstance(node, ast.ImportFrom):
        return f"from {'.' * node.level}{node.module or ''} import"
    return f"the {_kind(node)} after {previous or 'the module docstring'}"


def _first_line(node):
    """The line a top-level statement starts on: its first decorator's, if it has one."""
    return min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])


def statements(text, path):
    """``(compared, region, outside)``: the top-level statements outside the product
    specs, ``{name: Statement}`` in file order, and the nodes of the top-level statements
    inside the product specs and outside them, each in file order.

    The module's docstring is prose, and so is a string standing alone after an
    assignment, its documentation; neither is a statement here, though each is among
    ``outside``.  A name bound twice is known the second time as ``name (2)``.
    """
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError as err:
        raise Refused(f"{shown(path)}: does not parse: {err}") from None
    begin, end = marker_lines(text, path)
    compared, region, outside, previous = {}, [], [], None
    for index, node in enumerate(tree.body):
        first, last = _first_line(node), node.end_lineno
        if begin < first and last < end:
            region.append(node)
            continue
        for marker, line in ((BEGIN, begin), (END, end)):
            if first <= line <= last:
                raise Refused(f"{shown(path)}: {marker!r} at line {line} lies inside the "
                              f"statement of lines {first} to {last}")
        outside.append(node)
        if _is_string(node) and (index == 0 or isinstance(tree.body[index - 1],
                                                          ASSIGNMENTS)):
            continue
        name = _name(node, previous)
        key, count = name, 1
        while key in compared:
            count += 1
            key = f"{name} ({count})"
        compared[key] = Statement(_kind(node), first, normalized(node))
        previous = key
    return compared, region, outside


def _bindings(node, module=True):
    """``(name, how)`` for each name the statement ``node`` binds in its module.

    ``how`` is ``"binds"`` for a name bound as the module runs: a definition's, an
    assignment's target, an import's, an exception's or a match's capture, and the target
    of an assignment expression, in a comprehension too, since there it binds in the
    scope that holds the comprehension.  It is ``"declares global"`` for a name a
    ``global`` statement declares, at any depth, which the code that declares it binds
    in the module when it runs.  ``module`` is whether ``node`` runs in the module's
    scope: a definition's body and a lambda's do not, nor does a comprehension's target.
    Read from the tree rather than with ``symtable``, which from Python 3.12 counts an
    inlined comprehension's target among the module's names, so that the check finds
    the same on every interpreter CI runs it on.
    """
    if isinstance(node, ast.Global):
        for name in node.names:
            yield name, "declares global"
        return
    if module:
        name = None
        if isinstance(node, DEFINITIONS):
            name = node.name
        elif isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            name = node.id
        elif isinstance(node, ast.alias) and node.name != "*":
            name = node.asname or node.name.split(".")[0]
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
            name = node.name
        elif isinstance(node, ast.MatchMapping):
            name = node.rest
        if name:
            yield name, "binds"
    for field, value in ast.iter_fields(node):
        inner = module and not (
            (field == "body" and isinstance(node, DEFINITIONS + (ast.Lambda,)))
            or (field == "target" and isinstance(node, ast.comprehension)))
        for child in value if isinstance(value, list) else [value]:
            if isinstance(child, ast.AST):
                yield from _bindings(child, inner)


def _refusal(node, previous):
    """What the statement ``node`` is, where the product specs may not hold it, or
    ``None`` where they may: a definition, an assignment to plain names alone, or a string
    standing alone after an assignment, ``previous``, the statement before it among the
    product specs, its documentation."""
    if isinstance(node, DEFINITIONS):
        return None
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        other = next((t for t in targets if not isinstance(t, ast.Name)), None)
        if other is None:
            return None
        return f"an assignment to {TARGETS.get(type(other), 'what is no plain name')}"
    if _is_string(node):
        return None if isinstance(previous, ASSIGNMENTS) else (
            "an expression statement, a string documenting no assignment")
    if isinstance(node, ast.AugAssign):
        return "an augmented assignment"
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return "an import"
    if isinstance(node, ast.Expr):
        return "an expression statement"
    if isinstance(node, CONTROL_FLOW):
        return "a control-flow statement"
    return f"a statement of kind {type(node).__name__}"


def _brief(node):
    """The first line of ``node``'s source as ``ast.unparse`` writes it, cut short."""
    line = ast.unparse(node).splitlines()[0]
    return line if len(line) <= 70 else line[:67] + "..."


def foreign_spellings(held):
    """``(owner, spelling, own)`` for each spelling the code of the copy ``held`` may not
    hold: each of uslib's three, and each of every other copy's, ``spelling``, with
    ``owner`` its library, and ``own`` the spelling of ``held``'s in its place.

    Read as uslib's, a copy's statement still spelt as uslib's compares equal to uslib's
    own, so the comparison cannot see it, and the product specs are not compared at all.
    Another copy's spellings, ``uk_registry`` in jplib's or ``jp_registry`` in krlib's,
    ``UKLIB_`` or ``_jp_sec``, are held as surely, since a product spec of one library is
    written from another's.
    """
    found = [("uslib", us, own) for us, own in held.substitutions]
    for other in COPIES.values():
        if other.library != held.library:
            found += [(other.library, theirs, own) for (_, theirs), (_, own)
                      in zip(other.substitutions, held.substitutions)]
    return found


def region_findings(regions, outsides, held):
    """The product specs held to their rules: a list of findings, each a list of lines.

    ``regions`` and ``outsides`` map each library, ``"uslib"`` and the library of the copy
    ``held``, a :class:`Copy`, to the nodes of its file's top-level statements inside the
    product specs and outside them, as :func:`statements` gives them, the copy's as spelt.
    A statement among the product specs must be a definition, an assignment to plain names
    alone, or the string that documents one; must bind no name, nor declare one ``global``,
    that either file binds outside them or that the module holds before its code runs
    (:data:`PRESET`); and, in the copy's, must hold none of uslib's three spellings in its
    code, nor any other copy's (:func:`foreign_spellings`).  A name of the copy's is held in
    both spellings, as written and read as uslib's.
    """
    def keys(lib, name):
        if lib != held.library:
            return (name,)
        return tuple(dict.fromkeys((name, as_uslib(name, held.substitutions))))

    outside = {name: [given] for name, given in PRESET.items()}
    for lib, nodes in outsides.items():
        for node in nodes:
            for name, _ in _bindings(node):
                for key in keys(lib, name):
                    where = outside.setdefault(key, [])
                    if f"{lib} line {_first_line(node)}" not in where:
                        where.append(f"{lib} line {_first_line(node)}")
    findings = []
    for lib, nodes in regions.items():
        previous = None
        for node in nodes:
            at = f"{lib}'s product specs, line {_first_line(node)}"
            refusal = _refusal(node, previous)
            previous = node
            if refusal is not None:
                findings.append([f"{at}: {refusal}, which the product specs may not hold: "
                                 f"{_brief(node)}"])
            if _is_string(node):
                continue                        # prose, or a finding already
            for name, how in dict.fromkeys(_bindings(node)):
                where = next((outside[key] for key in keys(lib, name) if key in outside),
                             None)
                if where:
                    done = "declared global" if how == "declares global" else "bound"
                    findings.append([f"{at}: {name!r} is {done} here, and bound outside "
                                     f"the product specs ({', '.join(where)}); the "
                                     f"product specs bind names of their own"])
            if lib == held.library:
                source = normalized(node)
                for owner, spelling, own_spelling in foreign_spellings(held):
                    if spelling in source:
                        findings.append([f"{at}: {lib} spells {owner}'s {spelling!r} for "
                                         f"its own {own_spelling!r}: {_brief(node)}"])
    return findings


def _diff(name, us, own, library):
    """A short unified diff of two normalized sources, uslib's and ``library``'s copy's,
    indented under its report line."""
    lines = list(difflib.unified_diff(us.splitlines(), own.splitlines(), f"uslib {name}",
                                      f"{library} {name}", n=2, lineterm=""))
    if len(lines) > DIFF_LINES:
        lines = lines[:DIFF_LINES] + [f"(and {len(lines) - DIFF_LINES} more lines)"]
    return [f"    {line}" for line in lines]


def _label(name, statement):
    """How a report names a statement: ``function sweep``, ``assignment C_CALLS``, and an
    import, or a statement that binds nothing, by its name alone."""
    if statement.kind in ("function", "class", "assignment"):
        return f"{statement.kind} {name}"
    return name


def _reaching(divergences, library):
    """``({name: reason}, findings)``: the entries of ``divergences`` that reach
    ``library``'s copy, and a finding for each entry that names a library no copy is, or
    names no library, which no comparison would find stale.

    An entry's reason is a string, for every copy, or ``{library: reason}``, for the
    copies it names alone.
    """
    reaching, findings = {}, []
    for name, reason in divergences.items():
        if isinstance(reason, collections.abc.Mapping):
            if not reason:
                findings.append([f"DIVERGENCES[{name!r}] names no library, so it reaches "
                                 f"no copy: give its reason, or {{library: reason}} for "
                                 f"the copies it holds for, {', '.join(COPIES)}"])
            unknown = sorted(str(lib) for lib in reason if lib not in COPIES)
            if unknown:
                findings.append([f"DIVERGENCES[{name!r}] names {unknown}, no copy's "
                                 f"library: the copies are {', '.join(COPIES)}"])
            if library not in reason:
                continue
            reason = reason[library]
        reaching[name] = reason
    return reaching, findings


def compare(us_path, copy_path, divergences=None, held=None):
    """The check of one copy: ``(findings, allowed, counts)``.

    ``held`` is the :class:`Copy` the file ``copy_path`` is, by default the one its file
    name gives (:func:`copy_of`).  ``findings`` holds one entry per finding, each a list of
    report lines, a diff's beneath its first, and is empty when the two files agree outside
    their product specs and each file's product specs keep to their rules
    (:func:`region_findings`), whose findings come last; ``allowed`` lists each divergence
    of ``divergences``, by default :data:`DIVERGENCES`, that reaches the copy, with its
    reason; ``counts`` are the statements compared, and those set aside in each file as its
    product specs.  Raises :class:`Refused` for a file it cannot compare.
    """
    held = copy_of(copy_path) if held is None else held
    lib = held.library
    divergences, findings = _reaching(DIVERGENCES if divergences is None else divergences,
                                      lib)
    us, us_region, us_outside = statements(read(us_path), us_path)
    own_text = read(copy_path)
    spelt, own_region, own_outside = statements(own_text, copy_path)
    own, _, _ = statements(as_uslib(own_text, held.substitutions), copy_path)

    differing = {}
    for name, statement in us.items():
        if name not in own:
            differing[name] = [f"only in uslib: {_label(name, statement)} (line "
                               f"{statement.line})"]
        elif statement.source != own[name].source:
            differing[name] = ([f"differs: {_label(name, statement)} (uslib line "
                                f"{statement.line}, {lib} line {own[name].line})"]
                               + _diff(name, statement.source, own[name].source, lib))
    for name, statement in own.items():
        if name not in us:
            differing[name] = [f"only in {lib}: {_label(name, statement)} (line "
                               f"{statement.line})"]

    allowed = []
    for name, statement in spelt.items():
        for owner, spelling, own_spelling in foreign_spellings(held):
            if spelling in statement.source:
                findings.append([f"{lib} spells {owner}'s {spelling!r} for its own "
                                 f"{own_spelling!r}: {_label(name, statement)} (line "
                                 f"{statement.line})"])
    for name, lines in differing.items():
        if name in divergences:
            allowed.append(f"allowed: {name}: {divergences[name]}")
        else:
            findings.append(lines)
    for name, reason in divergences.items():
        if name not in differing:
            findings.append([f"DIVERGENCES[{name!r}] is stale: {name} no longer differs; "
                             f"take its entry out"])
        elif not str(reason).strip():
            findings.append([f"DIVERGENCES[{name!r}] gives no reason"])
    findings += region_findings({"uslib": us_region, lib: own_region},
                                {"uslib": us_outside, lib: own_outside}, held)
    counts = {"compared": len(set(us) & set(own)), "uslib aside": len(us_region),
              "copy aside": len(own_region)}
    return findings, allowed, counts


def report(us_path, copy_path, held=None):
    """Compare one copy with uslib's harness and print what is found: the exit code the
    comparison alone would give, 0, 1 or 2 (:func:`main`)."""
    try:
        held = copy_of(copy_path) if held is None else held
        findings, allowed, counts = compare(us_path, copy_path, held=held)
    except Refused as err:
        print(f"check_sec_harness: refused: {err}")
        return 2
    for line in allowed:
        print(line)
    lib = held.library
    if findings:
        print(f"{shown(us_path)} and {shown(copy_path)}, {lib}'s spellings read as "
              f"uslib's:")
        for lines in findings:
            print("\n".join(lines))
        count = f"{len(findings)} finding{'' if len(findings) == 1 else 's'}"
        print(f"check_sec_harness: {count} in {lib}'s copy.  Bring the two copies "
              f"together, or enter a deliberate divergence in DIVERGENCES with its reason; "
              f"and keep each library's product specs to definitions, and assignments to "
              f"plain names, of names of their own.")
        return 1
    print(f"check_sec_harness: {shown(us_path)} and {shown(copy_path)} agree outside their "
          f"product specs: {counts['compared']} statements compared, and "
          f"{counts['uslib aside']} and {counts['copy aside']} set aside as each "
          f"library's own, which keep to the product specs' rules")
    return 0


def main(argv):
    parser = argparse.ArgumentParser(
        prog="python tools/check_sec_harness.py",
        description="Hold uklib's, jplib's, delib's, frlib's and krlib's SEC harnesses to "
                    "uslib's outside the product specs (UKLIB-SEC-PLAN.md U3, K10; "
                    "JPLIB-SEC-PLAN.md J3; DELIB-SEC-PLAN.md G3; FRLIB-SEC-PLAN.md V3; "
                    "KRLIB-SEC-PLAN.md KR3).")
    parser.add_argument("uslib", nargs="?", type=pathlib.Path,
                        help=f"uslib's harness, by default {shown(USLIB)}")
    parser.add_argument("copy", nargs="?", type=pathlib.Path,
                        help="a copy of it, named as its library names it, by default "
                             "each copy COPIES names: "
                             + ", ".join(shown(held.path) for held in COPIES.values()))
    args = parser.parse_args(argv)
    if (args.uslib is None) != (args.copy is None):
        parser.error("give both files, uslib's and a copy's, or neither")
    if args.uslib is not None:
        return report(args.uslib, args.copy)
    codes = []
    for held in COPIES.values():
        if held.path.is_file():
            codes.append(report(USLIB, held.path, held))
        else:
            print(f"check_sec_harness: refused: {shown(held.path)}, {held.library}'s copy "
                  f"as COPIES names it, is no file: each copy there is compared, so a copy "
                  f"moved or renamed is entered there anew")
            codes.append(2)
    return 2 if 2 in codes else max(codes)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
