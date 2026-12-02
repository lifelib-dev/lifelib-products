"""Hold uklib's and frlib's SEC harnesses to uslib's, and each harness's product specs to
their rules.

uklib's SEC tests lean on ``lifelib/libraries/uklib/tests/uk_sec_support.py``, and frlib's
on ``lifelib/libraries/frlib/tests/fr_sec_support.py``.  Each is uslib's
``lifelib/libraries/uslib/tests/sec_support.py`` under a name of its library's own: a copy,
and not one module the libraries import, for the reason UKLIB-SEC-PLAN.md U3 gives, which
FRLIB-SEC-PLAN.md V3 carries to frlib:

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
and it fails too on one that only one file holds.  V3 has it hold each copy to uslib's file
so, frlib's read with frlib's own three spellings, and check both copies when it is given
no file, reporting each copy's findings under its library's name.  It runs as a step of
CI's ``test`` job.  What it cannot settle on its own is the risk FRLIB-SEC-PLAN.md names
K10, as UKLIB-SEC-PLAN.md named it for two:

    **K10 — Three harnesses drift.** V3's check holds both copies to uslib's. What it
    cannot stop is a fix one library needs and the others do not; such a divergence is
    listed in the tool, per copy, with its reason, and reviewed like code.

Each copy's list is a dict of its own: :data:`DIVERGENCES` is uklib's, under the name U3's
check gave it, and :data:`FR_DIVERGENCES` is frlib's.

**What is compared.**  Each file holds its own library's product specs, the ``SecSpec`` of
each SEC model and the opening-state extractors it names, between two marker comments: a
line beginning ``# >>> product specs`` and a line beginning ``# <<< product specs``.  That
region is not compared, each library's being its own, but held to the rules below.  A file
is refused unless it holds each marker once, in that order, each a comment at the start of
a line and between two top-level statements, not inside one.  Every other top-level
statement is compared: functions, classes, assignments, imports, and module-level
strings.  A copy's text is read with its library's three spellings (:data:`SPELLINGS`)
turned back into uslib's, ``us_registry``, ``USLIB_`` and ``_us_sec``: uklib's are
``uk_registry``, ``UKLIB_`` and ``_uk_sec``, and frlib's ``fr_registry``, ``FRLIB_`` and
``_fr_sec``.  Both files are parsed with ``ast`` and each statement compared as
``ast.unparse`` writes it, so layout and comments do not count; and neither does prose,
which is each library's own: docstrings, the module's, a function's or a class's, are
taken out, and so is a constant's documentation, a string standing alone after an
assignment, at module level or in a class body.  Any other module-level string is
compared, as the string after the statement it follows.

A statement is known by the name it binds: a function or a class by its name, an
assignment by its target, ``import x`` and ``from x import`` by the module.  The check
reports each name that only one file has, and each name whose code differs, with a short
unified diff of the two normalized sources.  And because a copy's spellings are read as
uslib's, a statement of a copy still spelt as uslib's would compare equal: ``from
us_registry import ...``, the import of uslib's registry U3 exists to prevent.  So the
code of each copy, its prose aside, may hold none of uslib's three spellings, nor any of
the other copy's: frlib's copy was made from uklib's, and a ``from uk_registry import ...``
left in it would hand frlib's tests uklib's registry.  Each such spelling is reported too.
The statements' order is not compared.

**What the product specs may hold.**  The region is code all the same.  It runs as the
module is imported, after the shared code above it, and every product step writes into
it, so what it binds replaces what the harness bound, and no comparison would see it.
Three lines there would pass a check that compared everything else: ``from us_registry
import MODELS, model_path``, which hands uklib's tests uslib's registry;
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
* No function or class there may declare ``global`` a name bound outside the region.
* A copy's region, its prose aside, holds no other library's spellings, as the rest of its
  code may not.

So the product specs define names of their own and rebind none of the harness's, nor any
the module holds before its code runs.  The builtins are those of the interpreter the check
runs on, and so may grow with a newer Python's, which CI's legs run it on too.  uslib's
region, functions and assignments to plain names alone, keeps to the rules as it stands,
and so do uklib's and frlib's.  What they cannot see is a call that changes a shared object
in place, ``MODELS.update(...)`` in an assignment's value: that is reviewed as code is.  A
finding among the product specs is never a divergence, and no copy's dict reaches it.

**A deliberate divergence** is entered in its copy's dict as ``{name: reason}``, uklib's in
:data:`DIVERGENCES` and frlib's in :data:`FR_DIVERGENCES`, and is then reported as allowed,
with its reason.  An entry whose name no longer differs in that copy is itself an error, so
that each dict stays the record of what differs in its copy and why.  Neither dict reaches
the other copy.

Usage::

    python tools/check_sec_harness.py
    python tools/check_sec_harness.py --copy frlib
    python tools/check_sec_harness.py <uslib sec_support.py> <uklib uk_sec_support.py>
    python tools/check_sec_harness.py --copy frlib <uslib sec_support.py> \\
        <frlib fr_sec_support.py>

With no file it reads the repository's files and checks both copies, uklib's and then
frlib's, each report under its library's name: CI's step runs it so.  ``--copy`` without a
file checks the repository's copy of the library it names, and reads uslib's file and that
copy alone, for work on one copy.  No library's test runs the check on the repository's
files, since a library's tests read none of another library's (CLAUDE.md): CI's step is
what holds the copies, on every pull request whatever it changes.  Given two files it reads
those, as a test of the check reads edited copies: uslib's harness and a copy, uklib's as
U3's check read the pair, or frlib's under ``--copy frlib``.  It exits 0 when each copy it
checks agrees with uslib's and the product specs keep to their rules, 1 on any finding, and
2 when a file cannot be compared: a malformed command line, or a file that is missing, does
not parse, or lacks its markers.  It needs the standard library alone.
"""
import argparse
import ast
import builtins
import copy
import dataclasses
import difflib
import io
import pathlib
import sys
import tokenize

REPO = pathlib.Path(__file__).resolve().parents[1]
USLIB = REPO / "lifelib" / "libraries" / "uslib" / "tests" / "sec_support.py"
UKLIB = REPO / "lifelib" / "libraries" / "uklib" / "tests" / "uk_sec_support.py"
FRLIB = REPO / "lifelib" / "libraries" / "frlib" / "tests" / "fr_sec_support.py"

BEGIN = "# >>> product specs"
END = "# <<< product specs"

# Each library's spelling of the three names U3 changed in a copy, in one order: the
# registry module, the environment variables' prefix, and the SEC test modules' suffix in
# the shard regex.  uslib's are the original's.  A copy is read with its own turned back
# into uslib's, and its code may hold no other library's.
SPELLINGS = {
    "uslib": ("us_registry", "USLIB_", "_us_sec"),
    "uklib": ("uk_registry", "UKLIB_", "_uk_sec"),
    "frlib": ("fr_registry", "FRLIB_", "_fr_sec"),
}

# The deliberate differences of each copy from uslib's file, name to reason: a top-level
# name, as the report gives it, whose code that copy's library needs otherwise than uslib
# (K10).  Each entry is reviewed like code, and one whose name no longer differs in its
# copy is an error.  uklib's keep the name U3's check gave them.
DIVERGENCES = {}            # uklib's copy
FR_DIVERGENCES = {}         # frlib's copy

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


@dataclasses.dataclass(frozen=True)
class Copy:
    """A copy of uslib's harness: its library, its file, its deliberate divergences, and
    the name of the dict that holds them, which a report gives."""
    lib: str
    path: pathlib.Path
    divergences: dict
    entered: str


def copies():
    """Each copy of uslib's harness, ``{library: Copy}``, uklib's and then frlib's.

    It is read from the module's constants when the check runs, so that a test of the
    check can point them at files and divergences of its own.  A library that gains a
    copy gains a line here, a line in :data:`SPELLINGS`, a path and a dict.
    """
    return {"uklib": Copy("uklib", UKLIB, DIVERGENCES, "DIVERGENCES"),
            "frlib": Copy("frlib", FRLIB, FR_DIVERGENCES, "FR_DIVERGENCES")}


def shown(path):
    """``path`` relative to the repository where it lies inside it, as a report gives it."""
    path = pathlib.Path(path).resolve()
    try:
        return path.relative_to(REPO).as_posix()
    except ValueError:
        return str(path)


def read(path):
    """The text of ``path``, or :class:`Refused`."""
    try:
        return pathlib.Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as err:
        raise Refused(f"{shown(path)}: cannot be read: {err}") from None


def as_uslib(text, lib="uklib"):
    """``text``, ``lib``'s copy, with its library's three spellings turned back into
    uslib's."""
    for us, theirs in zip(SPELLINGS["uslib"], SPELLINGS[lib]):
        text = text.replace(theirs, us)
    return text


def foreign(lib):
    """``(library, spelling, own)`` for each spelling the code of ``lib``'s copy may not
    hold: each of the other libraries' spellings, uslib's first, beside ``lib``'s own
    spelling of the same name."""
    return [(other, spelling, own) for other, spellings in SPELLINGS.items() if other != lib
            for spelling, own in zip(spellings, SPELLINGS[lib])]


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


def region_findings(regions, outsides):
    """The product specs held to their rules: a list of findings, each a list of lines.

    ``regions`` and ``outsides`` map each library, ``"uslib"`` and the copy's, ``"uklib"``
    or ``"frlib"``, to the nodes of its file's top-level statements inside the product
    specs and outside them, as :func:`statements` gives them, the copy's as spelt.  A
    statement among the product specs must be a definition, an assignment to plain names
    alone, or the string that documents one; must bind no name, nor declare one
    ``global``, that either file binds outside them or that the module holds before its
    code runs (:data:`PRESET`); and, in the copy's, must hold no other library's
    spellings in its code (:func:`foreign`).  A name of the copy's is held in both
    spellings, as written and read as uslib's.
    """
    outside = {name: [given] for name, given in PRESET.items()}
    for lib, nodes in outsides.items():
        for node in nodes:
            for name, _ in _bindings(node):
                for key in {name, as_uslib(name, lib)} if lib != "uslib" else {name}:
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
                keys = (name, as_uslib(name, lib)) if lib != "uslib" else (name,)
                where = next((outside[key] for key in keys if key in outside), None)
                if where:
                    done = "declared global" if how == "declares global" else "bound"
                    findings.append([f"{at}: {name!r} is {done} here, and bound outside "
                                     f"the product specs ({', '.join(where)}); the "
                                     f"product specs bind names of their own"])
            if lib != "uslib":
                source = normalized(node)
                for other, spelling, own in foreign(lib):
                    if spelling in source:
                        findings.append([f"{at}: {lib} spells {other}'s {spelling!r} "
                                         f"for its own {own!r}: {_brief(node)}"])
    return findings


def _diff(name, us, theirs, lib):
    """A short unified diff of two normalized sources, uslib's and ``lib``'s copy's,
    indented under its report line."""
    lines = list(difflib.unified_diff(us.splitlines(), theirs.splitlines(),
                                      f"uslib {name}", f"{lib} {name}", n=2, lineterm=""))
    if len(lines) > DIFF_LINES:
        lines = lines[:DIFF_LINES] + [f"(and {len(lines) - DIFF_LINES} more lines)"]
    return [f"    {line}" for line in lines]


def _label(name, statement):
    """How a report names a statement: ``function sweep``, ``assignment C_CALLS``, and an
    import, or a statement that binds nothing, by its name alone."""
    if statement.kind in ("function", "class", "assignment"):
        return f"{statement.kind} {name}"
    return name


def compare(us_path, copy_path, divergences=None, *, lib="uklib"):
    """The check of one copy: ``(findings, allowed, counts)``.

    ``copy_path`` is ``lib``'s copy, ``"uklib"`` or ``"frlib"``, which is read with its
    library's spellings turned back into uslib's.  ``findings`` holds one entry per
    finding, each a list of report lines, a diff's beneath its first, and is empty when
    the two files agree outside their product specs and each file's product specs keep to
    their rules (:func:`region_findings`), whose findings come last; ``allowed`` lists each
    divergence of ``divergences``, by default that copy's dict (:func:`copies`), with its
    reason; ``counts`` are the statements compared, and those set aside in each file as its
    product specs.  Raises :class:`Refused` for a file it cannot compare.
    """
    divergences = copies()[lib].divergences if divergences is None else divergences
    us, us_region, us_outside = statements(read(us_path), us_path)
    text = read(copy_path)
    spelt, their_region, their_outside = statements(text, copy_path)
    theirs, _, _ = statements(as_uslib(text, lib), copy_path)

    differing = {}
    for name, statement in us.items():
        if name not in theirs:
            differing[name] = [f"only in uslib: {_label(name, statement)} (line "
                               f"{statement.line})"]
        elif statement.source != theirs[name].source:
            differing[name] = ([f"differs: {_label(name, statement)} (uslib line "
                                f"{statement.line}, {lib} line {theirs[name].line})"]
                               + _diff(name, statement.source, theirs[name].source, lib))
    for name, statement in theirs.items():
        if name not in us:
            differing[name] = [f"only in {lib}: {_label(name, statement)} (line "
                               f"{statement.line})"]

    findings, allowed = [], []
    for name, statement in spelt.items():
        for other, spelling, own in foreign(lib):
            if spelling in statement.source:
                findings.append([f"{lib} spells {other}'s {spelling!r} for its own "
                                 f"{own!r}: {_label(name, statement)} (line "
                                 f"{statement.line})"])
    for name, lines in differing.items():
        if name in divergences:
            allowed.append(f"allowed: {name}: {divergences[name]}")
        else:
            findings.append(lines)
    entered = copies()[lib].entered
    for name, reason in divergences.items():
        if name not in differing:
            findings.append([f"{entered}[{name!r}] is stale: {name} no longer differs; "
                             f"take its entry out"])
        elif not str(reason).strip():
            findings.append([f"{entered}[{name!r}] gives no reason"])
    findings += region_findings({"uslib": us_region, lib: their_region},
                                {"uslib": us_outside, lib: their_outside})
    counts = {"compared": len(set(us) & set(theirs)), "uslib aside": len(us_region),
              f"{lib} aside": len(their_region)}
    return findings, allowed, counts


@dataclasses.dataclass(frozen=True)
class Outcome:
    """One copy checked: the exit code it makes, the lines of its report, and its last
    line, the verdict, which the command line prints after the tool's name or under the
    copy's library's; and the number of findings."""
    code: int
    lines: list
    verdict: str
    found: int = 0


def check(theirs, us_path):
    """The copy ``theirs``, a :class:`Copy`, checked against uslib's harness at
    ``us_path``: an :class:`Outcome`, its report as U3's check printed uklib's."""
    lib = theirs.lib
    try:
        findings, allowed, counts = compare(us_path, theirs.path, theirs.divergences,
                                            lib=lib)
    except Refused as err:
        return Outcome(2, [], f"refused: {err}")
    pair = f"{shown(us_path)} and {shown(theirs.path)}"
    if findings:
        lines = allowed + [f"{pair}, {lib}'s spellings read as uslib's:"]
        lines += [line for finding in findings for line in finding]
        count = f"{len(findings)} finding{'' if len(findings) == 1 else 's'}"
        return Outcome(1, lines,
                       f"{count}.  Bring the two copies together, or enter a deliberate "
                       f"divergence in {theirs.entered} with its reason; and keep each "
                       f"library's product specs to definitions, and assignments to plain "
                       f"names, of names of their own.", len(findings))
    return Outcome(0, allowed,
                   f"{pair} agree outside their product specs: {counts['compared']} "
                   f"statements compared, and {counts['uslib aside']} and "
                   f"{counts[f'{lib} aside']} set aside as each library's own, which keep "
                   f"to the product specs' rules")


def main(argv):
    known = copies()
    parser = argparse.ArgumentParser(
        prog="python tools/check_sec_harness.py",
        description="Hold uklib's and frlib's SEC harnesses to uslib's outside the "
                    "product specs (UKLIB-SEC-PLAN.md U3, FRLIB-SEC-PLAN.md V3, K10).")
    parser.add_argument("--copy", dest="lib", choices=list(known),
                        help="the library whose copy the second file is, uklib by "
                             "default; with no file, the one repository copy to check, "
                             "instead of both")
    parser.add_argument("uslib", nargs="?", type=pathlib.Path,
                        help=f"uslib's harness, by default {shown(USLIB)}")
    parser.add_argument("copy", nargs="?", type=pathlib.Path,
                        help=f"the copy's harness, by default each copy's: "
                             f"{', '.join(shown(c.path) for c in known.values())}")
    args = parser.parse_args(argv)
    if (args.uslib is None) != (args.copy is None):
        parser.error("give both files, uslib's and the copy's, or neither")

    if args.uslib is not None:
        outcome = check(dataclasses.replace(known[args.lib or "uklib"], path=args.copy),
                        args.uslib)
        for line in outcome.lines:
            print(line)
        print(f"check_sec_harness: {outcome.verdict}")
        return outcome.code

    outcomes = {}
    for lib in [args.lib] if args.lib else known:
        outcome = outcomes[lib] = check(known[lib], USLIB)
        print(f"{lib}'s copy:")
        for line in outcome.lines + [outcome.verdict]:
            print(f"    {line}")
    told = []
    for lib, outcome in outcomes.items():
        if outcome.code == 0:
            told.append(f"{lib}'s copy agrees")
        elif outcome.code == 1:
            told.append(f"{lib}'s copy has {outcome.found} finding"
                        f"{'' if outcome.found == 1 else 's'}")
        else:
            told.append(f"{lib}'s copy cannot be compared")
    print(f"check_sec_harness: {'; '.join(told)}")
    return max(outcome.code for outcome in outcomes.values())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
