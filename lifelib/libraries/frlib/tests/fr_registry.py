"""The model registry, and the locator that resolves it against this library.

Models are located relative to **this library directory**, so the suite runs from a clean
clone with no installation step, and keeps running from a copy made by
``lifelib.create()`` — where it tests *that copy's* models, which is the whole point of
shipping the tests inside the library.

That is why the path here is relative and not :data:`lifelib._dirs.TEMPLATES`: the
canonical locator resolves to the *installed* library, so a copy would silently test
lifelib's pristine models instead of the user's edited ones, and pass while proving
nothing.

:data:`MODELS` is the registry ``test_model_conventions_fr.py`` is parametrized over, so
registering a model here subjects it to the whole house style: it then either conforms or
fails.  The metadata records the projection basis — every model in this library now runs
on a monthly grid — and records that none of them discount.  That last entry is a property of the library, not an
omission: every ``technical-notes.md`` specifies *gross liability cash flows* and leaves
discounting and reserves to a separate layer that consumes them.

**The SEC keys.**  FRLIB-SEC-PLAN.md puts a ``_SEC`` model beside each ``_S`` one, as
USLIB-SEC-PLAN.md did for uslib and UKLIB-SEC-PLAN.md for uklib, and the metadata keys that
describe one are uslib's, with the meanings ``us_registry`` gives them (FRLIB-SEC-PLAN.md
V5).  ``"twin"`` names the S model an SEC model is derived from; its presence is what makes
an entry SEC (:func:`is_sec`).  ``"stage"`` is ``"E"`` while an SEC model runs in force at
``t = 0`` but does not yet compile, and ``"EC"`` once it does; the name does not change with
it.  ``"param"`` names the ``Projection`` parameter: ``"point_id"``, the default, or
``"idx"``, the position of a model point in the ``Data`` vectors, which a compiled model
takes as ``basiclife/BasicTerm_SC`` does.  ``"closing_pols_if"`` marks ``Rente_FR_SEC``
alone, whose ``pols_if`` is the probability that a payment obligation remains, a closing
measure as ``SPIA_US_SEC``'s and ``PA_UK_SEC``'s are, not the count that weights row ``t``
(FRLIB-SEC-PLAN.md §6.9).  At stage ``"EC"``, ``"reporting"`` names the model's label
accessors, the S cells that return a model point's text, which no other cell calls and
which stay Python when the model compiles; ``"reporting_columns"`` says what a label
returns where that is not its point's column of the label's own name; ``"python_calls"``
maps a ``Projection`` cell to the Python builtins its formula may still call; and
``"engine"`` names S's cells kept for a reader and for the twin identity that no compiled
cell calls.  ``us_registry``'s docstring gives each in full.  Read them through
:func:`meta`, which hands out a copy.

**Why :func:`point_keys` exists.**  An ``idx``-parameterized ``Projection`` is indexed by
position, not by table label.  The tables number their points from 1, so a test that
indexes such a model by label is off by one -- ``Projection[1]`` is the second point, and
the first is never projected -- and then fails at the last label, which lies past the end
of every vector, far from the line that caused it.  So no test indexes ``Projection`` by
hand: :func:`point_keys` gives the keys in table order, for whichever parameter the model
takes, and :func:`projection` turns a key into its ItemSpace.

**Why this is not in `conftest.py`.**  Four libraries now ship in-library suites, and
``conftest.py`` is a name pytest fixes.  Collecting them in one run puts several files
called ``conftest`` on ``sys.path``, one wins ``sys.modules``, and every ``from conftest
import LIB`` in *any* of the suites silently resolves to another library — a green run
against the wrong models, or the ``FileNotFoundError`` that revealed it.  The registry
therefore lives under a library-unique module name and ``conftest.py`` re-exports it for
its fixtures.

**Why the short names are what they are.**  Everywhere else in this library the French
name leads, because it is what the product is called.  A model name cannot follow: it is
a Python identifier and the name of a directory on disk, and *assurance vie en unités de
compte* has no spelling that survives that.  Where the French market itself uses a short
form the model takes it — ``UC``, ``PER``, ``ADE`` — and where it does not, the name is a
short descriptor.  The pairing to the French product is written down in the library index
rather than inferred.

Two of them are worth naming explicitly.  ``ADE_FR_S`` is *assurance des emprunteurs*,
mortgage borrower's protection: a death, PTIA, ITT and IPT cover written against an
amortising loan, and the largest individual protection market in France.  It is not term
assurance in ``TD_FR_S``'s sense, where the sum assured is a level or freely chosen
capital rather than the loan balance.  And ``EC_FR_S`` is *eurocroissance*, the hybrid
support whose capital guarantee bites only at a stated term — not a second euro fund.
"""
import operator
import pathlib

LIB = pathlib.Path(__file__).resolve().parents[1]

ANNUAL = {"grid": "annual", "age_basis": "ALB", "discounted": False}
MONTHLY = {"grid": "monthly", "age_basis": "ALB", "discounted": False}

# ``ANNUAL`` has no members below, and that is **not** the same as saying the library has no
# use for it.  The metadata is a statement about a model rather than about the library: a
# model added or converted to an annual step registers ``ANNUAL`` here, and
# ``test_the_name_carries_the_right_grid_suffix`` then requires its name to end ``_A``.  The
# row and the name move together, which is the point of asserting the suffix from the
# metadata rather than from the folder.

# name -> (path relative to the library root, metadata)
#
# The name is <short name>_<country>_<grid>: the short form the French market itself uses
# where there is one — UC, PER, ADE, EC — and a short descriptor where there is not, then
# FR, then _A for an annual step or _S for a monthly one.  The grid letters follow lifelib,
# where annuallife/TradLife_A is the annual-step model and basiclife/BasicTerm_S and
# savings/CashValue_SE are the monthly ones.
#
# This pairing is not derivable from the folder slug — "assurance_emprunteur" spelled out
# is unusable in a model name — so it lives here, and test_model_conventions_fr.py asserts
# that the name, the folder and the model's own _name all agree.
#
# An SEC model takes its twin's name with "EC" after the grid letter, and lives in its
# twin's product directory (FRLIB-SEC-PLAN.md V1): E for running in force at t = 0, as
# basiclife/BasicTerm_SE does, C for compiling, as basiclife/BasicTerm_SC does.  The name is
# the family's from the model's first commit, at stage "E" as at "EC", so it never moves
# when the stage does.  Its entry is the twin's metadata plus the SEC keys:
#
#     "TD_FR_SEC": ("products/temporaire_deces/TD_FR_SEC",
#                   {**MONTHLY, "twin": "TD_FR_S", "stage": "E"}),
#
# with "param": "idx" and the "reporting" label accessors added at stage "EC", and there
# "reporting_columns" where a label returns another column, "python_calls" where a cell
# keeps a Python builtin and "engine" where it keeps S's cells a compiled cell does not
# call; "closing_pols_if": True on Rente_FR_SEC alone.  Each is entered directly after its
# twin, with its INPUT_FILES set below.  TD_FR_SEC, the first, was entered exactly so at
# its stage "E" (M1), and is the first at "EC" (M2), its nine labels each returning the
# column of its name (FRLIB-SEC-PLAN.md §7).  Euro_FR_SEC is the second (M12), its four
# labels the same, and ADE_FR_SEC the third (M4), its five the same.
MODELS = {
    # Épargne (savings)
    "Euro_FR_S": ("products/assurance_vie_euro/Euro_FR_S", MONTHLY),
    "Euro_FR_SEC": ("products/assurance_vie_euro/Euro_FR_SEC",
                    {**MONTHLY, "twin": "Euro_FR_S", "stage": "EC", "param": "idx",
                     "reporting": ("policy_id", "sex", "guarantee_form",
                                   "scenario_id")}),
    "UC_FR_S": ("products/assurance_vie_uc/UC_FR_S", MONTHLY),
    "EC_FR_S": ("products/eurocroissance/EC_FR_S", MONTHLY),
    # Retraite (retirement)
    "PER_FR_S": ("products/per_assurance/PER_FR_S", MONTHLY),
    "PER_FR_SEC": ("products/per_assurance/PER_FR_SEC",
                   {**MONTHLY, "twin": "PER_FR_S", "stage": "E"}),
    "Rente_FR_S": ("products/rente_viagere/Rente_FR_S", MONTHLY),
    # Prévoyance (protection)
    "TD_FR_S": ("products/temporaire_deces/TD_FR_S", MONTHLY),
    "TD_FR_SEC": ("products/temporaire_deces/TD_FR_SEC",
                  {**MONTHLY, "twin": "TD_FR_S", "stage": "EC", "param": "idx",
                   "reporting": ("policy_id", "premium_form", "benefit_shape",
                                 "benefit_schedule_id", "sex", "smoker",
                                 "premium_rate_id", "prem_freq", "issue_date")}),
    "ADE_FR_S": ("products/assurance_emprunteur/ADE_FR_S", MONTHLY),
    "ADE_FR_SEC": ("products/assurance_emprunteur/ADE_FR_SEC",
                   {**MONTHLY, "twin": "ADE_FR_S", "stage": "EC", "param": "idx",
                    "reporting": ("policy_id", "sex", "premium_basis", "indemnity_basis",
                                  "ipt_benefit_basis")}),
    "Obseques_FR_S": ("products/obseques/Obseques_FR_S", MONTHLY),
    "Dep_FR_S": ("products/dependance/Dep_FR_S", MONTHLY),
}


# name -> the exact set of input files a full sweep of the shipped model point table reads.
#
# ``test_model_conventions_fr.py`` asserts this set, not merely that whatever was read was
# read once.  Counting only the files that happen to be read makes the check self-
# fulfilling: a file that stops being read drops out of the counter, and the read-once
# assertion then passes over less coverage rather than failing.  Registering the set is
# what turns "each file is read once per model" into a statement about *which* files.
INPUT_FILES = {
    "ADE_FR_S": {
        "crd_rate_table.csv", "franchise_table.csv", "itt_inception_table.csv",
        "itt_termination_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv"},
    "ADE_FR_SEC": {
        "crd_rate_table.csv", "franchise_table.csv", "inforce_cohorts_sec.csv",
        "itt_inception_table.csv", "itt_termination_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "Dep_FR_S": {
        "cause_mix_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv", "prevalence_table.csv", "reduction_table.csv",
        "revision_table.csv", "severity_share_table.csv"},
    "EC_FR_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "scenario_table.csv", "tec_curve.csv"},
    "Euro_FR_S": {
        "fin_rate_table.csv", "lapse_table.csv", "model_point_table.csv",
        "mort_table.csv"},
    "Euro_FR_SEC": {
        "fin_rate_table_sec.csv", "lapse_table.csv", "model_point_table_sec.csv",
        "mort_table.csv", "ppb_vintages_sec.csv"},
    "Obseques_FR_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "select_table.csv", "single_prem_table.csv", "surr_scale_table.csv"},
    "PER_FR_S": {
        "allocation_grid.csv", "annuity_factor.csv", "exit_table.csv",
        "model_point_table.csv", "mort_table.csv"},
    "PER_FR_SEC": {
        "allocation_grid.csv", "annuity_factor.csv", "exit_table.csv",
        "model_point_table_sec.csv", "mort_table.csv"},
    "Rente_FR_S": {
        "model_point_table.csv", "mort_table.csv", "reversion_coeff_table.csv"},
    "TD_FR_S": {
        "benefit_schedule.csv", "freq_loading_table.csv", "lapse_table.csv",
        "model_point_table.csv", "mort_table.csv", "premium_rate_table.csv"},
    "TD_FR_SEC": {
        "benefit_schedule.csv", "freq_loading_table.csv", "lapse_table.csv",
        "model_point_table_sec.csv", "mort_table.csv", "premium_rate_table.csv"},
    "UC_FR_S": {
        "lapse_table.csv", "model_point_table.csv", "mort_table.csv",
        "plancher_rate_table.csv", "uc_scenario_table.csv"},
}


def model_path(name):
    """Absolute path to a model folder, from its entry in :data:`MODELS`."""
    return LIB / MODELS[name][0]


def meta(name):
    """The metadata registered for ``name``, as a dict of its own.

    A copy, so that a test that sets a key on it sets it for no other entry, and no other
    test.  Keys an entry does not carry are absent rather than defaulted, so a caller states
    its default where it reads one: ``meta(n).get("param", "point_id")``.
    """
    return dict(MODELS[name][1])


def is_sec(name):
    """Whether ``name`` is SEC, i.e. registered with the ``"twin"`` it is derived from."""
    return "twin" in MODELS[name][1]


def _parameter(model):
    """The name of the ``Projection`` parameter, which must be one the helpers here know."""
    parameters = tuple(model.Projection.parameters or ())
    if parameters in (("point_id",), ("idx",)):
        return parameters[0]
    raise ValueError(
        f"{model.name}: Projection is parameterized by {parameters!r}; the registry "
        "helpers know ('point_id',), the table label, and ('idx',), its position")


def point_keys(model):
    """The key of each model point's ``Projection`` ItemSpace, in table order.

    The table labels when ``Projection`` is parameterized by ``point_id``; the positions
    ``0 .. n-1`` when it is parameterized by ``idx``, where position ``i`` is row ``i`` of
    ``model.Data.model_point_table()`` -- the row the ``Data`` vectors hold at ``i``.  Any
    other parameter raises ``ValueError``: a key of an unknown kind is exactly the error
    this helper exists to prevent, so it is not guessed at.
    """
    table = model.Data.model_point_table()
    if _parameter(model) == "idx":
        return list(range(len(table)))
    return list(table.index)


def projection(model, key):
    """The ``Projection`` ItemSpace for ``key``, one of :func:`point_keys`.

    modelx builds an ItemSpace for any argument at all, so a key the table does not have --
    position 0 on a ``point_id`` model, the last label on an ``idx`` one, a label of the
    wrong type -- would otherwise surface later, as whatever error the first lookup inside
    the projection raises.  It raises ``KeyError`` here instead.  What it cannot catch is a
    valid key of the wrong kind, such as label 1 on an ``idx`` model, which is also
    position 1; that is why the keys come from :func:`point_keys` and not from the table.
    A position is passed on as a Python ``int``, whatever integer type it arrived as.
    """
    table = model.Data.model_point_table()
    if _parameter(model) == "idx":
        try:
            position = operator.index(key)
        except TypeError:
            position = None
        if position is None or not 0 <= position < len(table):
            raise KeyError(
                f"{model.name}: {key!r} is not a position 0 .. {len(table) - 1}; an idx "
                "Projection is indexed by position, as point_keys() gives")
        return model.Projection[position]
    if key not in table.index:
        raise KeyError(f"{model.name}: no model point labelled {key!r}")
    return model.Projection[key]
