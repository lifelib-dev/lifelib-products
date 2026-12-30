# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.ADE_FR_SEC.Projection` as ``data``. :mod:`~.ADE_FR_SEC.Projection` is
parameterized by ``idx``, a model point's position in the vectors below, so each
``Projection[N]`` is a separate ItemSpace with its own cells cache; if the readers lived
there, every model point would re-read every file. Holding them in an unparameterized Space
reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/assurance_emprunteur/``, rather than data stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``ADE_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Six of the tables are ADE_FR_S's.** The assumption tables are the files
:mod:`~.ADE_FR_S` reads, read here in place, to its readers' values: one copy of each serves
both models, so an edit to one reaches both. The other two are this model's own, beside the
one :mod:`~.ADE_FR_S` reads and never opened by it: the model point table, and the claims in
ITT payment of each point in force, by claim duration, which :mod:`~.ADE_FR_S` holds as one
state and one duration for the whole of a point.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

========================  ==============================  ==========================
Reference                 Cells                           File
========================  ==============================  ==========================
model_point_file          model_point_table()             model_point_table_sec.csv
inforce_cohorts_file      inforce_cohorts()               inforce_cohorts_sec.csv
mort_table_file           mort_table()                    mort_table.csv
itt_inception_file        itt_inception_table()           itt_inception_table.csv
itt_termination_file      itt_termination_table()         itt_termination_table.csv
franchise_file            franchise_table()               franchise_table.csv
lapse_table_file          lapse_table()                   lapse_table.csv
crd_rate_file             crd_rate_table()                crd_rate_table.csv
========================  ==============================  ==========================

**The model point table is checked as it is read.** Four of its columns are the in-force
interface: ``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and two
of the three shares of the opening state, ``pols_healthy_init`` and ``pols_ipt_init``, the
third being the claims :func:`inforce_cohorts` reads. :func:`model_point_table` refuses a
table that lacks a column a formula or a check reads, but the one a label alone returns,
repeats a ``point_id``, or holds a count, a duration or a state no contract can have; and a
contract to be issued more than ``future_horizon_mth`` months after the valuation date, 120
as shipped, so that future new business is written over a stated horizon, and none at all
where the Reference is 0. It refuses, too, what :mod:`~.ADE_FR_S` projects without a word or
meets only when a formula reaches it: a capital, a rate or a ratio that is not a number in
its range, an ITT cap that rounds to no month, a year and a half where a whole number is
read, a sex the tables do not rate. The checks run in turn, and the first that fails raises,
naming the missing column or every point that fails it. The contract's bounds on the issue
age, the loan's term and the ITT cap are References of the projection, and
``Projection.proj_len`` checks them.

**Each assumption table is checked before a value of it is read**, by its reader. Its keys
are read by their value, so an age written ``55.0`` is age 55, and a key that is blank, text
or not whole is refused, naming the file, the column and its lines; so are keys that repeat,
and claim or policy years that leave a gap. A value that is blank, text, infinite or outside
its range is refused, whether or not a point reads it: the caps of the projection's rates
would otherwise meet it, or lose it. Every cells made from a table asks its reader first, so
whichever is asked first refuses a table in the same words.

**The vectors.** The readers return what the files hold, and no
:mod:`~.ADE_FR_SEC.Projection` cells but a reporting one, ``model_point``, reads them. Every
other reads the arrays below instead, one element at a time, a model point's attribute being
the element at its position, ``data.entry_age()[idx]``. That is what lets the model compile
to C, as ``basiclife.BasicTerm_SC`` does: each array is a numpy vector or table of int64 or
float64, which compiles to a typed memoryview, never one of bools, objects or text, and each
extent that is one number is an int.

Text the projection needs is decoded here, into the number it selects, for every point at
once, as :mod:`~.ADE_FR_S` reads each value. The sex becomes its row of the mortality and
the inception tables, M 0 and F 1. The basis of the premium and that of the IPT benefit each
become a flag, 1 where the premium is a rate on the *capital restant dû* and where IPT is
paid as one capital. The basis of the indemnity and ``income_loss_ratio`` become one ratio,
1 on the *forfaitaire* basis. The ITT cap becomes a number of whole months, rounded here and
nowhere else, half to even, as Python's ``round`` rounds. And each table becomes an array
indexed by integers:

============================  =======  =============  ====================================
Cells                         dtype    Shape          From
============================  =======  =============  ====================================
point_id()                    int64    [point]        the table's index
policy_count()                float64  [point]        ``policy_count``
duration_mth()                int64    [point]        ``duration_mth``
pols_healthy_init()           float64  [point]        ``pols_healthy_init``
pols_ipt_init()               float64  [point]        ``pols_ipt_init``
entry_age()                   int64    [point]        ``entry_age``
sex_code()                    int64    [point]        ``sex``: 0 for M, 1 for F
capital_initial()             float64  [point]        ``capital_initial``
loan_rate_annual()            float64  [point]        ``loan_rate_annual``
loan_term_months()            int64    [point]        ``loan_term_months``
quotite()                     float64  [point]        ``quotite``
is_prem_on_crd()              int64    [point]        ``premium_basis``, 1 where
                                                      ``capital_restant_du``
premium_rate_annual()         float64  [point]        ``premium_rate_annual``
indemnity_ratio()             float64  [point]        ``indemnity_basis``: 1.0, or
                                                      ``income_loss_ratio``
income_loss_ratio()           float64  [point]        ``income_loss_ratio``
franchise_days()              int64    [point]        ``franchise_days``
franchise_factor()            float64  [point]        *franchise_table.csv*, at the point's
                                                      ``franchise_days``
itt_max_days()                int64    [point]        ``itt_max_days``
itt_max_months()              int64    [point]        ``itt_max_days``, in whole months
is_ipt_capital()              int64    [point]        ``ipt_benefit_basis``, 1 where ``crd``
deces_end_age()               int64    [point]        ``deces_end_age``
ptia_end_age()                int64    [point]        ``ptia_end_age``
itt_ipt_end_age()             int64    [point]        ``itt_ipt_end_age``
itt_dur_max()                 int      scalar         ``itt_max_days_max``, in whole months
itt_dur_init_max()            int64    [point]        *inforce_cohorts_sec.csv*
pols_itt_dur_init_array()     float64  [point, z]     *inforce_cohorts_sec.csv*
rate_age_first()              int      scalar         ``rate_age_min``
rate_age_last()               int      scalar         ``rate_age_max``
mort_table_array()            float64  [sex, age]     *mort_table.csv*
itt_inception_table_array()   float64  [sex, age]     *itt_inception_table.csv*
crd_rate_table_array()        float64  [age]          *crd_rate_table.csv*
itt_termination_last_year()   int      scalar         *itt_termination_table.csv*
itt_recovery_rate_array()     float64  [claim year]   ``itt_recovery_rate``
itt_to_ipt_rate_array()       float64  [claim year]   ``itt_to_ipt_rate``
itt_mort_rate_array()         float64  [claim year]   ``itt_mort_rate``
lapse_last_year()             int      scalar         *lapse_table.csv*
lapse_table_array()           float64  [policy year]  *lapse_table.csv*
============================  =======  =============  ====================================

**An array is read by element, never whole,** in this Space as in
:mod:`~.ADE_FR_SEC.Projection`. The compiler types an array cells as a memoryview only once
it has seen that every use of it, in either Space, is an element read: one ``len()``, slice,
loop over it or numpy call on it anywhere, and the cells compiles as a Python object. So an
array derived here reads the table's column, never another cells' array.

**No key a file gives sizes an array.** The three tables :mod:`~.ADE_FR_S` interpolates may
hold pivot ages as far apart as a file likes, and a claim's duration is the extract's. So
the arrays of ages run over the attained ages the contract admits, 18 to 98, the References
``rate_age_min`` and ``rate_age_max``, and the array of the claims over the months of the
longest ITT cap it admits, 36, those of the Reference ``itt_max_days_max``. They are the
extents ``Projection``'s own bounds make, ``issue_age_min``, ``issue_age_max``,
``loan_term_max`` and ``itt_max_days_max``, which this Space cannot see; a contract whose
bounds are moved past them needs them moved too, and until then ``Projection`` refuses the
age an array does not hold, and the cap whose claims run past theirs, naming the point. The
arrays of claim years and of policy years hold a row of their file an element, year 1 first.

**There is no loan schedule file, and that is deliberate.** The *échéancier* is
deterministic given the capital, the rate and the term, so ``Projection.crd`` computes
it and ``Projection.check_crd`` asserts it closes. A pasted amortisation table is the
notes' first-listed pitfall: it cannot be checked against the roll-forward, and the whole
product hangs off the *capital restant dû*.

The decrement files are separate because they are separate objects with different
parameterizations, exactly as a real basis would publish them. Mortality and ITT
inception are keyed by **sex and pivot age** and interpolated; ITT terminations are keyed
by **claim duration year** and split three ways — recovery, transition to IPT, death in
claim — because ITT has three competing exits and a real disability basis publishes them
apart. The *franchise* factor is its own one-column file because it is a property of the
deferred period rather than of the life, and the CRD premium scale is its own file
because it is a tariff and not a decrement.

Every shipped rate table carries a ``provenance`` column saying in words that it is a
**[std]** proxy. No French decrement, incidence or termination table for this product was
retrieved: insurer rate cards are proprietary, and TH 00-02 / TF 00-02 are cited by name
but are not redistributable. A licensee replaces the files and changes no formula.
"""

from modelx.serialize.jsonvalues import *

_formula = None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def input_dir():
    """The directory holding the input CSVs: the model folder's parent.

    Inputs are *external* files, not data stored inside the model, so the model
    folder is pure formulas.  The path is resolved at run time from where the model
    was read, following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Four columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``; and ``pols_healthy_init`` and ``pols_ipt_init``, the shares
    of the count in health and in IPT payment at the start of month 0, before any month-0
    event, whose third is in *inforce_cohorts_sec.csv*.  The rest are :mod:`~.ADE_FR_S`'s,
    but ``pols_if_init``, ``status`` and ``claim_duration_months``, which these four and the
    claim cohorts replace, and ``row_kind``, ``source_policy_id`` and ``source_mth``, which
    record where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on.  *In force* is
    ``duration_mth`` above 0:

    1. every column a formula or a check reads is present, ``point_id`` first.  The one a
       label alone returns, ``policy_id``, is not asked for: without it every point
       projects, and that label raises ``KeyError``, as :mod:`~.ADE_FR_S`'s does;
    2. each ``point_id`` is a whole number, read by its value, and none appears twice;
    3. ``policy_count`` is a number, 0 or more;
    4. ``duration_mth`` is a whole number of months below ``2**53`` in size, which numpy
       would otherwise cast to the least int64 without a word: positive for a contract in
       force, 0 for one issued at the valuation date, negative for one issued later;
    5. no contract is issued more than ``future_horizon_mth`` months after the valuation
       date.  At 0 the model takes no future new business, and the message says so; a
       horizon that is not a whole number of months, 0 or more, is itself refused;
    6. ``pols_healthy_init`` and ``pols_ipt_init`` are numbers from 0 to 1, shares of the
       count, and on a contract not yet in force, which is issued healthy, 1 and 0;
    7. ``sex`` is M or F, ``premium_basis`` capital_initial or capital_restant_du,
       ``indemnity_basis`` forfaitaire or indemnitaire and ``ipt_benefit_basis`` echeance or
       crd; and the mortality and inception tables both rate the point's sex, where
       :mod:`~.ADE_FR_S` raises the table's ``KeyError``;
    8. ``entry_age``, ``loan_term_months``, ``franchise_days``, ``itt_max_days`` and the
       three cover-end ages are whole numbers, 0 or more, which :mod:`~.ADE_FR_S` reads with
       ``int``, so that a year and a half would read as one;
    9. ``itt_max_days`` is 16 or more, the fewest days that round to a month
       (``Projection.itt_max_months``): below, :mod:`~.ADE_FR_S` builds claim cohorts of the
       wrong number;
    10. ``franchise_days`` is a deferred period of *franchise_table.csv*;
    11. ``capital_initial`` is a number above 0, ``loan_rate_annual`` one from 0 to 1, so
        that one above 1 % written in per cent is refused, and ``quotite`` one above 0 and
        at most 1.  ``premium_rate_annual`` is a number from 0 to 1 on a point whose
        ``premium_basis`` is capital_initial, and ``income_loss_ratio`` one on a point whose
        ``indemnity_basis`` is indemnitaire: nothing reads either elsewhere, and elsewhere
        it may be blank;
    12. ``pols_ipt_init`` is 0 where nobody can be in IPT payment: on the crd IPT benefit
        basis, where IPT is a capital and no state; on a contract fewer than 2 months in
        force, since a claim incepts at the end of a month and can turn IPT at the end of
        the next; and on one whose ITT/IPT cover ended before the valuation date,
        ``duration_mth`` above twelve times ``itt_ipt_end_age`` less ``entry_age``, whose
        claims the end of cover moved back into health.  At that very anniversary the move
        is month 0's own, and the claims are still held.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "policy_count", "duration_mth", "pols_healthy_init",
                   "pols_ipt_init", "entry_age", "sex", "capital_initial",
                   "loan_rate_annual", "loan_term_months", "quotite", "premium_basis",
                   "premium_rate_annual", "indemnity_basis", "income_loss_ratio",
                   "franchise_days", "itt_max_days", "ipt_benefit_basis", "deces_end_age",
                   "ptia_end_age", "itt_ipt_end_age"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    ids = pd.to_numeric(table["point_id"], errors="coerce")          # noqa: F821
    bad = (table.index[~((ids % 1 == 0) & (ids.abs() < 2.0 ** 53))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: point_id must be a whole number below 2**53; it is not "
                         f"on line {bad}")
    table = table.assign(point_id=ids.astype("int64")).set_index("point_id")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    inf = float("inf")

    def number(column):
        return pd.to_numeric(table[column], errors="coerce")         # noqa: F821

    def refuse(bad, what):
        points = table.index[bad].tolist()
        if points:
            raise ValueError(f"{name}: {what}; it is not at point_id {points}")

    count = number("policy_count")
    refuse(~((count >= 0) & (count < inf)), "policy_count must be a number, 0 or more")
    months = number("duration_mth")
    refuse(~((months % 1 == 0) & (months.abs() < 2.0 ** 53)),
           "duration_mth must be a whole number of months below 2**53")
    horizon = future_horizon_mth                                     # noqa: F821
    if not (horizon >= 0 and horizon < 2.0 ** 53 and horizon % 1 == 0):
        raise ValueError(f"future_horizon_mth must be a whole number of months, 0 or more, "
                         f"below 2**53, not {float(horizon)}")
    if horizon == 0:
        refuse(months < 0, "duration_mth must be 0 or more: this model takes no future new "
                           "business")
    refuse(months < -horizon,
           f"duration_mth must be -{int(horizon)} or more, a contract issued at most "
           f"{int(horizon)} months after the valuation date")
    in_force = months > 0
    for column, issued in (("pols_healthy_init", 1), ("pols_ipt_init", 0)):
        v = number(column)
        refuse(~((v >= 0) & (v <= 1)),
               f"{column} must be a number from 0 to 1, a share of the count")
        refuse(~in_force & (v != issued),
               f"{column} must be {issued} on a contract not yet in force, duration_mth 0 "
               f"or less, which is issued healthy")
    for column, codes in (("sex", "M or F"),
                          ("premium_basis", "capital_initial or capital_restant_du"),
                          ("indemnity_basis", "forfaitaire or indemnitaire"),
                          ("ipt_benefit_basis", "echeance or crd")):
        refuse(~table[column].isin(codes.split(" or ")), f"{column} must be {codes}")
    for file, rated in ((mort_table_file, mort_table()),             # noqa: F821
                        (itt_inception_file, itt_inception_table())):  # noqa: F821
        refuse(~table["sex"].isin(rated.index.get_level_values("sex")),
               f"sex must be one {file} rates")
    for column in ("entry_age", "loan_term_months", "franchise_days", "itt_max_days",
                   "deces_end_age", "ptia_end_age", "itt_ipt_end_age"):
        v = number(column)
        refuse(~((v % 1 == 0) & (v >= 0) & (v < 2.0 ** 53)),
               f"{column} must be a whole number below 2**53, 0 or more")
    refuse(number("itt_max_days") < 16,
           "itt_max_days must be 16 or more, the fewest days that round to a month")
    refuse(~number("franchise_days").isin(franchise_table().index),
           f"franchise_days must be a franchise_days of {franchise_file}")  # noqa: F821
    v = number("capital_initial")
    refuse(~((v > 0) & (v < inf)), "capital_initial must be a number above 0")
    v = number("loan_rate_annual")
    refuse(~((v >= 0) & (v <= 1)), "loan_rate_annual must be a number from 0 to 1")
    v = number("quotite")
    refuse(~((v > 0) & (v <= 1)), "quotite must be a number above 0 and at most 1")
    for column, basis, read in (
            ("premium_rate_annual", "premium_basis", "capital_initial"),
            ("income_loss_ratio", "indemnity_basis", "indemnitaire")):
        v = number(column)
        refuse((table[basis] == read) & ~((v >= 0) & (v <= 1)),
               f"{column} must be a number from 0 to 1 where {basis} is {read}")
    ipt = number("pols_ipt_init")
    refuse((table["ipt_benefit_basis"] == "crd") & (ipt != 0),
           "pols_ipt_init must be 0 where ipt_benefit_basis is crd, on which IPT is a "
           "capital paid once and no state")
    refuse((months < 2) & (ipt != 0),
           "pols_ipt_init must be 0 on a contract fewer than 2 months in force, the least "
           "an IPT takes to be reached")
    refuse((months > 12 * (number("itt_ipt_end_age") - number("entry_age"))) & (ipt != 0),
           "pols_ipt_init must be 0 on a contract whose ITT/IPT cover ended before the "
           "valuation date, duration_mth above 12 times itt_ipt_end_age less entry_age")
    return table


def inforce_cohorts():
    """The claims in ITT payment of each point in force, from *inforce_cohorts_sec.csv*.

    ``pols_itt_dur_init`` keyed ``(point_id, z)``: the share of the point's ``policy_count``
    in ITT payment at claim duration ``z`` at the start of month 0, before any month-0
    event.  Cohort ``z`` incepted at the end of month ``-z``, and month 0 is its ``z``-th
    payment: 1 for a claim that starts paying at the end of month 0, 36 for one the
    1 095-day cap assesses then.  ``point_id`` is the only key to a point, and nothing else
    in the file names one.  The file is sparse, and so is this, an entry a line, sorted by
    its key: a duration at which a point holds no life has none, nor has a point with no
    claim in ITT payment, and a file of a header alone is one of no claims.

    The checks run over the whole file at once, and the first that fails raises
    ``ValueError``, naming the missing column or the lines, the header line 1, or, for the
    last, the points it fails on:

    1. the three columns are present, ``point_id``, ``z`` and ``pols_itt_dur_init``;
    2. each ``point_id`` and each ``z`` is a whole number below ``2**53`` in size, read by
       its value;
    3. each ``point_id`` is a point of :func:`model_point_table`, and one in force: a
       contract not yet in force is issued healthy;
    4. each ``z`` is from 1 to the point's months in force, a claim incepting while the
       contract is, and to the months of its ITT cap, ``itt_max_days`` in whole months, at
       which a claim is assessed and leaves ITT;
    5. no ``point_id`` and ``z`` appear together twice;
    6. each ``pols_itt_dur_init`` is a number from 0 to 1, a share of the count;
    7. none is above 0 on a point whose ITT/IPT cover ended before the valuation date,
       ``duration_mth`` above twelve times ``itt_ipt_end_age`` less ``entry_age``, whose
       claims the end of cover moved back into health.  At that very anniversary the move
       is month 0's own, and the claims are still held;
    8. on each point in force ``pols_healthy_init``, the shares held here and
       ``pols_ipt_init`` come to 1, the shares of one count, to half a millionth for each
       share the point can hold, a claim duration at a time up to rule 4's: an extract may
       carry each to six decimals, and leave out a claim that rounds to none, so the sum
       of a healthy share, an IPT share and 36 cohorts can miss by 19 millionths.  The
       projection opens on the shares as they stand (``Projection.pols_states_init``).
    """
    name = inforce_cohorts_file                                      # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "z", "pols_itt_dur_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    keys = {}
    for column in ("point_id", "z"):
        v = pd.to_numeric(table[column], errors="coerce").astype("float64")  # noqa: F821
        bad = lines(~((v % 1 == 0) & (v.abs() < 2.0 ** 53)))
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number below 2**53; it is "
                             f"not on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()

    def column_of(column):
        return pd.to_numeric(model_points[column]).astype("float64")  # noqa: F821

    months = column_of("duration_mth")
    held = model_points.index[months > 0]
    for known, what in ((model_points.index, f"no point of {points}"),
                        (held, "a contract not yet in force, which is issued healthy")):
        strange = ~keys["point_id"].isin(known)
        if strange.any():
            raise ValueError(f"{name}: point_id "
                             f"{sorted(set(keys['point_id'][strange].tolist()))} on line "
                             f"{lines(strange)} is {what}")
    longest = column_of("itt_max_days").map(
        lambda days: int(round(days * 12.0 / 365.25)))
    bad = lines(~((keys["z"] >= 1) & (keys["z"] <= keys["point_id"].map(months))
                  & (keys["z"] <= keys["point_id"].map(longest))))
    if bad:
        raise ValueError(f"{name}: z must be from 1 to the point's duration_mth, and to "
                         f"its itt_max_days in whole months; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["z"]],  # noqa: F821
                                      names=["point_id", "z"])
    faults = []
    for p, z in sorted(set(pairs[pairs.duplicated()].tolist())):
        both = (keys["point_id"] == p) & (keys["z"] == z)
        faults.append(f"point_id {p} z {z} is on line {lines(both)}")
    if faults:
        raise ValueError(f"{name}: each point_id and z must have one row; "
                         + "; ".join(faults))
    v = pd.to_numeric(table["pols_itt_dur_init"], errors="coerce").astype(  # noqa: F821
        "float64")
    bad = lines(~((v >= 0) & (v <= 1)))
    if bad:
        raise ValueError(f"{name}: pols_itt_dur_init must be a number from 0 to 1, a share "
                         f"of the count; it is not on line {bad}")
    ended = months > 12 * (column_of("itt_ipt_end_age") - column_of("entry_age"))
    bad = lines(keys["point_id"].map(ended).astype("bool") & (v > 0))
    if bad:
        raise ValueError(f"{name}: pols_itt_dur_init must be 0 on a contract whose ITT/IPT "
                         f"cover ended before the valuation date, duration_mth above 12 "
                         f"times itt_ipt_end_age less entry_age; it is not on line {bad}")
    shares = pd.Series(v.to_numpy(), index=pairs,                    # noqa: F821
                       name="pols_itt_dur_init").sort_index()
    total = (column_of("pols_healthy_init")[held]
             + shares.groupby(level="point_id").sum().reindex(held, fill_value=0.0)
             + column_of("pols_ipt_init")[held])
    slack = 5e-7 * (months.clip(upper=longest)[held] + 2) + 1e-12
    bad = held[~((total - 1.0).abs() <= slack)].tolist()
    if bad:
        raise ValueError(f"{points}: pols_healthy_init and pols_ipt_init must come to 1 "
                         f"with the point's pols_itt_dur_init in {name}, the shares of one "
                         f"count, to half a millionth a share; they do not at point_id "
                         f"{bad}")
    return shares


def mort_table():
    """Healthy-life annual mortality by sex and pivot age, from *mort_table.csv*, checked.

    A **[std]** proxy.  The homologated French tables for a non-annuity contract are
    TH 00-02 / TF 00-02 with the annexed *décalage d'âge*, cited by name in the notes but
    not redistributable, so the shipped values are shaped from INSEE population data —
    the only freely redistributable French series.  Population mortality is heavier than
    medically-selected insured experience, so the proxy overstates death cost for a
    standard-risk book and understates it for a book written without medical selection.
    The female rows are 0.60 x male, a pick; one sampled insurer is unisex instead.

    :mod:`~.ADE_FR_S`'s reader's value, ``sex`` and ``age`` its index, sorted.  The rates
    are interpolated linearly between the ages and held flat outside them
    (:func:`mort_table_array`), so any ages will do.  The rules, each over the whole table,
    the first that fails raising ``ValueError`` and naming the missing column or the lines,
    the header line 1:

    1. ``sex``, ``age`` and ``mort_rate`` are present, and the table holds a line;
    2. each ``sex`` is M or F;
    3. each ``age`` is a whole number, 0 or more, read by its value, so ``55.0`` is 55;
    4. no ``sex`` and ``age`` have two lines;
    5. each ``mort_rate`` is a number from 0 to 1, a probability.
    """
    name = mort_table_file                                           # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "mort_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if len(table) == 0:
        raise ValueError(f"{name} holds no line of rates")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    bad = lines(~table["sex"].isin(("M", "F")))
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(table["age"], errors="coerce")              # noqa: F821
    bad = lines(~((ages % 1 == 0) & (ages >= 0) & (ages < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53, 0 or more; it "
                         f"is not on line {bad}")
    table = table.assign(age=ages.astype("int64"))
    faults = [f"{sex}, {age} is on lines {(g.index + 2).tolist()}"
              for (sex, age), g in table.groupby(["sex", "age"]) if len(g) > 1]
    if faults:
        raise ValueError(f"{name}: each sex and age must have one line; "
                         + "; ".join(faults))
    rates = pd.to_numeric(table["mort_rate"], errors="coerce")       # noqa: F821
    bad = lines(~((rates >= 0) & (rates <= 1)))
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return table.set_index(["sex", "age"]).sort_index()


def itt_inception_table():
    """ITT claim-payment inception rates, read from *itt_inception_table.csv*, checked.

    Annual rates per life in ``healthy``, by sex and pivot age.  Shaped as a **claim
    payment** inception rate — the quantity a real disability basis publishes per
    deferred period — so a sickness spell that recovers inside the *franchise* never
    leaves ``healthy`` and no separate "sick, not yet in payment" state is needed.  The
    shipped rates are the *franchise* 90 days column; :func:`franchise_table` scales them
    to the other four.  Every value is **[std]**.

    :mod:`~.ADE_FR_S`'s reader's value, ``sex`` and ``age`` its index, sorted, held to the
    rules of :func:`mort_table`, its column ``itt_inception_rate``, in the same order and
    the same words.
    """
    name = itt_inception_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("sex", "age", "itt_inception_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if len(table) == 0:
        raise ValueError(f"{name} holds no line of rates")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    bad = lines(~table["sex"].isin(("M", "F")))
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(table["age"], errors="coerce")              # noqa: F821
    bad = lines(~((ages % 1 == 0) & (ages >= 0) & (ages < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53, 0 or more; it "
                         f"is not on line {bad}")
    table = table.assign(age=ages.astype("int64"))
    faults = [f"{sex}, {age} is on lines {(g.index + 2).tolist()}"
              for (sex, age), g in table.groupby(["sex", "age"]) if len(g) > 1]
    if faults:
        raise ValueError(f"{name}: each sex and age must have one line; "
                         + "; ".join(faults))
    rates = pd.to_numeric(table["itt_inception_rate"], errors="coerce")  # noqa: F821
    bad = lines(~((rates >= 0) & (rates <= 1)))
    if bad:
        raise ValueError(f"{name}: itt_inception_rate must be a number from 0 to 1; it is "
                         f"not on line {bad}")
    return table.set_index(["sex", "age"]).sort_index()


def itt_termination_table():
    """The three ITT exit rates by claim year, from *itt_termination_table.csv*, checked.

    Annual recovery, transition-to-IPT and death-in-claim rates.  Three columns rather
    than one because ITT has three competing exits and they move in opposite directions
    with duration: recovery falls 0.55 to 0.15 across the three duration years while the
    IPT transition rises 0.02 to 0.12.  Short claims mostly recover and long claims mostly
    consolidate, which is the qualitative structure of any disability termination basis
    and the reason the in-claim population needs a duration dimension at all.  The values
    are **[std]** proxies with no French anchor.

    :mod:`~.ADE_FR_S`'s reader's value, ``claim_duration_year`` its index, sorted.  Every
    year past the last is read at the last.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the missing column or the lines, the header
    line 1:

    1. ``claim_duration_year`` and the three rates' columns are present;
    2. each year is a whole number, read by its value;
    3. the years run from 1, one line a year, without a gap or a repeat, every fault named
       in one message;
    4. each rate is a number from 0 to 1, a probability.
    """
    name = itt_termination_file                                      # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    exits = ("itt_recovery_rate", "itt_to_ipt_rate", "itt_mort_rate")
    for column in ("claim_duration_year", *exits):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    years = pd.to_numeric(table["claim_duration_year"], errors="coerce")  # noqa: F821
    years = years.astype("float64")
    bad = lines(~((years % 1 == 0) & (years.abs() < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: claim_duration_year must be a whole number below 2**53; "
                         f"it is not on line {bad}")
    years = years.astype("int64")
    faults = [f"claim_duration_year {y}, {'below 1, is' if y < 1 else 'repeats'} on lines "
              f"{lines(years == y)}"
              for y in sorted(set(years[(years < 1) | years.duplicated()].tolist()))]
    held = [0, *sorted({y for y in years.tolist() if y >= 1})]
    for low, high in zip(held, held[1:]):
        if high > low + 1:
            faults.append(f"no line holds claim_duration_year {low + 1}"
                          + (f" to {high - 1}" if high > low + 2 else ""))
    if faults or held == [0]:
        raise ValueError(f"{name}: the years must run from 1, one line a year, without a "
                         f"gap or a repeat; " + ("; ".join(faults) or "no line holds one"))
    for column in exits:
        rates = pd.to_numeric(table[column], errors="coerce")        # noqa: F821
        bad = lines(~((rates >= 0) & (rates <= 1)))
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
    return table.assign(claim_duration_year=years).set_index(
        "claim_duration_year").sort_index()


def franchise_table():
    """The *franchise* multipliers on the inception rate, from *franchise_table.csv*.

    Keyed by ``franchise_days`` over the sourced 30 / 60 / 90 / 120 / 180 menu.  A longer
    deferred period admits fewer spells to payment, so the factor falls 1.60 to 0.65 with
    1.00 at the 90-day pick the inception table is written on.  The menu is sourced; the
    factors are **[std]**.

    :mod:`~.ADE_FR_S`'s reader's value, checked first.  The rules, the first that fails
    raising ``ValueError`` and naming the missing column or the lines, the header line 1:
    ``franchise_days`` and ``franchise_factor`` are present; each ``franchise_days`` is a
    whole number, 0 or more, read by its value, and none has two lines; and each
    ``franchise_factor`` is a finite number, 0 or more, a factor on a rate.
    """
    name = franchise_file                                            # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("franchise_days", "franchise_factor"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    days = pd.to_numeric(table["franchise_days"], errors="coerce")   # noqa: F821
    bad = lines(~((days % 1 == 0) & (days >= 0) & (days < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: franchise_days must be a whole number below 2**53, 0 or "
                         f"more; it is not on line {bad}")
    days = days.astype("int64")
    faults = [f"{d} is on lines {lines(days == d)}"
              for d in sorted(set(days[days.duplicated()].tolist()))]
    if faults:
        raise ValueError(f"{name}: each franchise_days must have one line; "
                         + "; ".join(faults))
    factors = pd.to_numeric(table["franchise_factor"], errors="coerce")  # noqa: F821
    bad = lines(~((factors >= 0) & (factors < float("inf"))))
    if bad:
        raise ValueError(f"{name}: franchise_factor must be a finite number, 0 or more; it "
                         f"is not on line {bad}")
    return table.assign(franchise_days=days).set_index("franchise_days")


def lapse_table():
    """*Résiliation* rates by policy year, read from *lapse_table.csv*, checked.

    The loi Lemoine substitution decrement, and the behavioural heart of the product:
    4 % in year 1, 12 % in years 2 and 3, 10 %, then a 7 % ultimate.  Materially higher
    than a classic protection lapse because the cover does not stop, it moves — the
    borrower may cancel *à tout moment* and the insurer must remind them annually.  The
    shape is a reading of the statutory mechanics rather than of data: the published
    French series are counts of substitution *requests*, not portfolio lapse rates, so
    the whole table is **[std]**.

    :mod:`~.ADE_FR_S`'s reader's value, ``policy_year`` its index, sorted, held to the rules
    of :func:`itt_termination_table`, its key ``policy_year`` and its one rate
    ``lapse_rate``, in the same order and the same words.
    """
    name = lapse_table_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("policy_year", "lapse_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    years = pd.to_numeric(table["policy_year"], errors="coerce")     # noqa: F821
    years = years.astype("float64")
    bad = lines(~((years % 1 == 0) & (years.abs() < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number below 2**53; it is "
                         f"not on line {bad}")
    years = years.astype("int64")
    faults = [f"policy_year {y}, {'below 1, is' if y < 1 else 'repeats'} on lines "
              f"{lines(years == y)}"
              for y in sorted(set(years[(years < 1) | years.duplicated()].tolist()))]
    held = [0, *sorted({y for y in years.tolist() if y >= 1})]
    for low, high in zip(held, held[1:]):
        if high > low + 1:
            faults.append(f"no line holds policy_year {low + 1}"
                          + (f" to {high - 1}" if high > low + 2 else ""))
    if faults or held == [0]:
        raise ValueError(f"{name}: the years must run from 1, one line a year, without a "
                         f"gap or a repeat; " + ("; ".join(faults) or "no line holds one"))
    rates = pd.to_numeric(table["lapse_rate"], errors="coerce")      # noqa: F821
    bad = lines(~((rates >= 0) & (rates <= 1)))
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return table.assign(policy_year=years).set_index("policy_year").sort_index()


def crd_rate_table():
    """The CRD-basis premium scale by attained age, from *crd_rate_table.csv*, checked.

    Annual rates applied to the *capital restant dû* at each policy anniversary, used
    only when ``premium_basis = capital_restant_du``.  A tariff, not a decrement, and
    **[std]**: it is calibrated so its present value over the worked-example cell matches
    the level 0.84 % *capital initial* scale to about 0.11 %.  The model revises no premium,
    which one contract on this basis guarantees for the whole term [S2] and is **[std]** for
    the others, so a contract in force reads one scale at every anniversary, the last before
    the valuation date among them, and this file must be the scale it pays on now
    (``products/assurance_emprunteur/model-sec.md``).

    :mod:`~.ADE_FR_S`'s reader's value, ``age`` its index, sorted, held to the rules of
    :func:`mort_table` but the sex's, its key ``age`` and its column ``crd_rate``, an annual
    premium as a share of the balance, in the same order and the same words.
    """
    name = crd_rate_file                                             # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("age", "crd_rate"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    if len(table) == 0:
        raise ValueError(f"{name} holds no line of rates")

    def lines(bad):
        return (table.index[bad] + 2).tolist()

    ages = pd.to_numeric(table["age"], errors="coerce")              # noqa: F821
    bad = lines(~((ages % 1 == 0) & (ages >= 0) & (ages < 2.0 ** 53)))
    if bad:
        raise ValueError(f"{name}: age must be a whole number below 2**53, 0 or more; it "
                         f"is not on line {bad}")
    table = table.assign(age=ages.astype("int64"))
    faults = [f"{age} is on lines {(g.index + 2).tolist()}"
              for age, g in table.groupby("age") if len(g) > 1]
    if faults:
        raise ValueError(f"{name}: each age must have one line; " + "; ".join(faults))
    rates = pd.to_numeric(table["crd_rate"], errors="coerce")        # noqa: F821
    bad = lines(~((rates >= 0) & (rates <= 1)))
    if bad:
        raise ValueError(f"{name}: crd_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return table.set_index("age").sort_index()


def rate_age_first():
    """The first attained age the arrays of rates by age hold, ``rate_age_min``, checked.

    18 as shipped, ``Projection``'s ``issue_age_min``, the least attained age a point the
    contract admits can have.  ``Projection``'s three cells that read the arrays ask it and
    :func:`rate_age_last` first, and refuse an age outside the two, naming the point.  The
    two are refused unless they are whole numbers, 0 or more and below 1,000, the first no
    more than the last: they size the three arrays, :func:`mort_table_array`,
    :func:`itt_inception_table_array` and :func:`crd_rate_table_array`.
    """
    low, high = rate_age_min, rate_age_max                           # noqa: F821
    if not (low >= 0 and low % 1 == 0 and high % 1 == 0 and low <= high < 1000):
        raise ValueError(
            f"rate_age_min and rate_age_max must be whole numbers, 0 <= rate_age_min <= "
            f"rate_age_max < 1000; they are {float(low)} and {float(high)}")
    return int(low)


def rate_age_last():
    """The last attained age the arrays of rates by age hold, ``rate_age_max``, checked as
    :func:`rate_age_first` checks the two.

    98 as shipped, the attained age of the last month of the longest loan taken at the
    greatest age, ``issue_age_max + (loan_term_max - 1) // 12`` of ``Projection``'s bounds.
    """
    rate_age_first()
    return int(rate_age_max)                                         # noqa: F821


def mort_table_array():
    """The healthy-life annual mortality rates by sex and attained age, interpolated from
    *mort_table.csv*: float64 [sex, age].

    Row ``s`` is a sex, M 0 and F 1, and column ``x - rate_age_first()`` the attained age
    ``x``, to :func:`rate_age_last`, so that no column is of an age no contract reaches.
    Each element is :mod:`~.ADE_FR_S`'s rate at its age, made as its cells makes it, on
    Python floats, to the last bit: linear between the two pivot ages about ``x``,
    ``r_lo + (r_hi - r_lo) (x - lo) / (hi - lo)``, and the first or the last pivot's outside
    them.  A sex the file does not hold is a row of NaN, which no formula reads,
    :func:`model_point_table` having refused each point of it.  ``Projection.mort_rate``
    alone reads it.
    """
    first, last = rate_age_first(), rate_age_last()
    table = mort_table()
    rates = pd.to_numeric(table["mort_rate"]).to_numpy(dtype="float64")  # noqa: F821
    keys = table.index.tolist()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for s in range(2):
        ages = [int(age) for sex, age in keys if sex == ("M", "F")[s]]
        held = [float(rates[i]) for i in range(len(keys)) if keys[i][0] == ("M", "F")[s]]
        for x in range(first, last + 1 if ages else first):
            if x <= ages[0]:
                r = held[0]
            elif x >= ages[-1]:
                r = held[-1]
            else:
                j = max(i for i in range(len(ages)) if ages[i] <= x)
                r = held[j] + ((held[j + 1] - held[j]) * (x - ages[j])
                               / (ages[j + 1] - ages[j]))
            out[s, x - first] = r
    return out


def itt_inception_table_array():
    """The annual ITT inception rates by sex and attained age, interpolated from
    *itt_inception_table.csv*, on the 90-day *franchise*: float64 [sex, age].

    Laid out, interpolated and padded as :func:`mort_table_array` is, and read by
    ``Projection.itt_inception_rate`` alone, which floors, scales and caps it.
    """
    first, last = rate_age_first(), rate_age_last()
    table = itt_inception_table()
    rates = pd.to_numeric(table["itt_inception_rate"])               # noqa: F821
    rates = rates.to_numpy(dtype="float64")
    keys = table.index.tolist()
    out = np.full((2, last - first + 1), np.nan)                     # noqa: F821
    for s in range(2):
        ages = [int(age) for sex, age in keys if sex == ("M", "F")[s]]
        held = [float(rates[i]) for i in range(len(keys)) if keys[i][0] == ("M", "F")[s]]
        for x in range(first, last + 1 if ages else first):
            if x <= ages[0]:
                r = held[0]
            elif x >= ages[-1]:
                r = held[-1]
            else:
                j = max(i for i in range(len(ages)) if ages[i] <= x)
                r = held[j] + ((held[j + 1] - held[j]) * (x - ages[j])
                               / (ages[j + 1] - ages[j]))
            out[s, x - first] = r
    return out


def crd_rate_table_array():
    """The annual premium rates on the *capital restant dû* by attained age, interpolated
    from *crd_rate_table.csv*: float64 [age].

    Column ``x - rate_age_first()`` is the attained age ``x``, interpolated and held flat as
    :func:`mort_table_array` is; the scale has no sex, and no padding.
    ``Projection.crd_rate`` alone reads it, on the points whose premium is a rate on the
    balance, so a block with none asks for no scale.
    """
    first, last = rate_age_first(), rate_age_last()
    table = crd_rate_table()
    rates = pd.to_numeric(table["crd_rate"]).to_numpy(dtype="float64")  # noqa: F821
    ages = [int(age) for age in table.index]
    held = [float(rates[i]) for i in range(len(ages))]
    out = np.zeros(last - first + 1)                                 # noqa: F821
    for x in range(first, last + 1):
        if x <= ages[0]:
            r = held[0]
        elif x >= ages[-1]:
            r = held[-1]
        else:
            j = max(i for i in range(len(ages)) if ages[i] <= x)
            r = held[j] + ((held[j + 1] - held[j]) * (x - ages[j])
                           / (ages[j + 1] - ages[j]))
        out[x - first] = r
    return out


def itt_termination_last_year():
    """The last claim year *itt_termination_table.csv* gives rates for, at which every later
    one is read, :mod:`~.ADE_FR_S`'s ``tbl.index.max()``: 3 as shipped, the year the
    1 095-day cap falls in."""
    return int(itt_termination_table().index.max())


def itt_recovery_rate_array():
    """The annual recovery rates out of ITT by claim year, from *itt_termination_table.csv*:
    float64 [claim year], element ``y - 1`` the claim year ``y``.

    The years run from 1 without a gap, which :func:`itt_termination_table` checks, so the
    array holds a row of the file an element, and no padding.  ``Projection`` reads the
    three exits at :func:`itt_termination_last_year` from there on.
    """
    table = itt_termination_table()
    return pd.to_numeric(table["itt_recovery_rate"]).to_numpy(       # noqa: F821
        dtype="float64")


def itt_to_ipt_rate_array():
    """The annual rates of transition from ITT to IPT by claim year: float64 [claim year],
    laid out as :func:`itt_recovery_rate_array` is."""
    table = itt_termination_table()
    return pd.to_numeric(table["itt_to_ipt_rate"]).to_numpy(         # noqa: F821
        dtype="float64")


def itt_mort_rate_array():
    """The annual mortality rates in ITT by claim year: float64 [claim year], laid out as
    :func:`itt_recovery_rate_array` is."""
    table = itt_termination_table()
    return pd.to_numeric(table["itt_mort_rate"]).to_numpy(           # noqa: F821
        dtype="float64")


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, at which every later one is
    read, :mod:`~.ADE_FR_S`'s ``tbl.index.max()``: 5 as shipped."""
    return int(lapse_table().index.max())


def lapse_table_array():
    """The annual *résiliation* rates by policy year, from *lapse_table.csv*: float64
    [policy year], element ``y - 1`` the policy year ``y``, which run from 1 without a gap,
    so that the array holds a row of the file an element, and no padding.
    ``Projection.lapse_rate_base`` alone reads it."""
    return pd.to_numeric(lapse_table()["lapse_rate"]).to_numpy(      # noqa: F821
        dtype="float64")


def itt_dur_max():
    """The longest claim duration :func:`pols_itt_dur_init_array` holds: the months of
    ``itt_max_days_max``, the longest ITT cap the contract admits, 36 as shipped.

    The Reference is ``Projection``'s ``itt_max_days_max``, 1 095, held here too, since the
    claims are tabled here and this Space cannot see that one; it is refused unless it is a
    whole number of days, from 0 to 36 525, a hundred years, and rounded as each point's cap
    is (:func:`itt_max_months`).
    """
    days = itt_max_days_max                                          # noqa: F821
    if not (days >= 0 and days <= 36525 and days % 1 == 0):
        raise ValueError(f"itt_max_days_max must be a whole number of days, from 0 to "
                         f"36525, not {float(days)}")
    return int(round(days * 12.0 / 365.25))


def itt_dur_init_max():
    """The longest claim duration at which each model point brings a claim in ITT payment,
    0 where it brings none: int64 [point].

    The largest ``z`` of the point's lines in *inforce_cohorts_sec.csv*.
    ``Projection.itt_dur_live`` reads it on a point in force, for the oldest claim a month
    can hold.
    """
    labels = model_point_table().index.tolist()
    longest = {}
    for p, z in inforce_cohorts().index.tolist():
        longest[p] = max(longest.get(p, 0), z)
    out = np.zeros(len(labels), dtype="int64")                       # noqa: F821
    for i in range(len(labels)):
        out[i] = longest.get(labels[i], 0)
    return out


def pols_itt_dur_init_array():
    """The claims in ITT payment by model point and claim duration, from
    *inforce_cohorts_sec.csv*: float64 [point, z].

    Element ``[i, z]`` is the share of point ``i``'s count at claim duration ``z``, the
    points in the table's order, and 0.0 where the file, which :func:`inforce_cohorts`
    checks, has no line, as on every point not yet in force.  Its columns run to
    :func:`itt_dur_max`, whatever the file holds; a line past it is on a point whose own cap
    is past it, which ``Projection.proj_len`` refuses, and is held nowhere.  Column 0, no
    claim duration, holds NaN, which no formula reads: ``Projection.pols_itt_dur_init``
    reads a duration from 1 to the point's cap.
    """
    last = itt_dur_max()
    shares = inforce_cohorts()
    labels = model_point_table().index.tolist()
    position = {}
    for i in range(len(labels)):
        position[labels[i]] = i
    out = np.zeros((len(labels), last + 1))                          # noqa: F821
    out[:, 0] = np.nan                                               # noqa: F821
    for (p, z), share in zip(shares.index.tolist(), shares.tolist()):
        if z <= last:
            out[position[p], z] = share
    return out


def point_id():
    """The ``point_id`` of every model point, in table order: int64 [point].

    ``Projection`` is indexed by position, ``idx``, so this is how a projection names its
    point: ``Projection.point_id()`` is the element at ``idx``, and every refusal quotes it.
    :func:`model_point_table` has read each label by its value, so that one written ``3.0``
    is 3, and has refused one that is not a whole number below ``2**53``.
    """
    return model_point_table().index.to_numpy(dtype="int64")


def policy_count():
    """The ``policy_count`` of every model point: float64 [point].

    :func:`model_point_table` has checked it: a number, 0 or more.
    """
    return pd.to_numeric(model_point_table()["policy_count"]).to_numpy(  # noqa: F821
        dtype="float64")


def duration_mth():
    """The ``duration_mth`` of every model point, in whole months: int64 [point].

    :func:`model_point_table` has checked that each is whole and below ``2**53`` in size, so
    a duration written ``60.0`` is the int 60.
    """
    months = pd.to_numeric(model_point_table()["duration_mth"])      # noqa: F821
    return months.to_numpy(dtype="int64")


def pols_healthy_init():
    """The share of each model point's count in health at the start of month 0: float64
    [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["pols_healthy_init"]).to_numpy(dtype="float64")


def pols_ipt_init():
    """The share of each model point's count in IPT payment at the start of month 0: float64
    [point]."""
    return pd.to_numeric(model_point_table()["pols_ipt_init"]).to_numpy(  # noqa: F821
        dtype="float64")


def entry_age():
    """The age at adhesion of every model point: int64 [point].

    :func:`model_point_table` has held it, as ``loan_term_months``, ``franchise_days``,
    ``itt_max_days`` and the three cover-end ages, to a whole number, 0 or more and below
    ``2**53``, so an age written ``52.0`` is the int 52.
    """
    ages = pd.to_numeric(model_point_table()["entry_age"])           # noqa: F821
    return ages.to_numpy(dtype="int64")


def sex_code():
    """The row of the mortality and the inception arrays each model point's ``sex`` selects:
    int64 [point], 0 for M and 1 for F.

    The key :mod:`~.ADE_FR_S` reads the two tables by, numbered as :func:`mort_table_array`
    and :func:`itt_inception_table_array` number the two, whatever the order of the files.
    :func:`model_point_table` has refused any other, and one a table does not rate.
    """
    sexes = model_point_table()["sex"].tolist()
    out = np.zeros(len(sexes), dtype="int64")                        # noqa: F821
    for i in range(len(sexes)):
        out[i] = ("M", "F").index(sexes[i])
    return out


def capital_initial():
    """The capital borrowed of every model point, at adhesion: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["capital_initial"]).to_numpy(dtype="float64")


def loan_rate_annual():
    """The nominal annual rate of every model point's loan: float64 [point]."""
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["loan_rate_annual"]).to_numpy(dtype="float64")


def loan_term_months():
    """The term of every model point's loan, in months from adhesion: int64 [point]."""
    months = pd.to_numeric(model_point_table()["loan_term_months"])  # noqa: F821
    return months.to_numpy(dtype="int64")


def quotite():
    """The insured share of every model point's loan: float64 [point]."""
    return pd.to_numeric(model_point_table()["quotite"]).to_numpy(   # noqa: F821
        dtype="float64")


def is_prem_on_crd():
    """1 where a model point's ``premium_basis`` is ``capital_restant_du``, a rate on the
    balance owed, 0 where ``capital_initial``: int64 [point].

    :mod:`~.ADE_FR_S`'s comparison, ``premium_basis() == "capital_initial"``, made element
    by element; :func:`model_point_table` has refused any other basis.
    """
    bases = model_point_table()["premium_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 0 if bases[i] == "capital_initial" else 1
    return out


def premium_rate_annual():
    """The annual premium rate on the capital borrowed of every model point: float64
    [point].

    NaN where the column is blank or holds text, which :func:`model_point_table` accepts of
    a point whose premium is a rate on the balance alone, on which no formula reads it.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["premium_rate_annual"], errors="coerce").to_numpy(
            dtype="float64")


def indemnity_ratio():
    """The share of the *échéance* each model point's indemnity pays: float64 [point].

    1.0 where ``indemnity_basis`` is ``forfaitaire``, and ``income_loss_ratio`` where
    ``indemnitaire``, as :mod:`~.ADE_FR_S`'s cells reads the two columns, whatever the ratio
    says on the first basis; :func:`model_point_table` has refused any other basis.
    """
    table = model_point_table()
    bases = table["indemnity_basis"].tolist()
    ratios = pd.to_numeric(table["income_loss_ratio"], errors="coerce")  # noqa: F821
    ratios = ratios.tolist()
    out = np.zeros(len(bases))                                       # noqa: F821
    for i in range(len(bases)):
        out[i] = 1.0 if bases[i] == "forfaitaire" else ratios[i]
    return out


def income_loss_ratio():
    """The ``income_loss_ratio`` of every model point: float64 [point].

    NaN where the column is blank or holds text, which :func:`model_point_table` accepts of
    a *forfaitaire* point alone.  No formula reads it: :func:`indemnity_ratio` has it on the
    points it decides.
    """
    return pd.to_numeric(                                            # noqa: F821
        model_point_table()["income_loss_ratio"], errors="coerce").to_numpy(
            dtype="float64")


def franchise_days():
    """The *franchise* of every model point, in days: int64 [point]."""
    days = pd.to_numeric(model_point_table()["franchise_days"])      # noqa: F821
    return days.to_numpy(dtype="int64")


def franchise_factor():
    """The multiplier on the inception rate of every model point's *franchise*, from
    *franchise_table.csv*: float64 [point].

    The row of the point's ``franchise_days``, which :func:`model_point_table` has held to
    one the file has, whatever the order of its lines.
    """
    days = pd.to_numeric(model_point_table()["franchise_days"])      # noqa: F821
    factors = pd.to_numeric(franchise_table()["franchise_factor"])   # noqa: F821
    return factors.loc[days.astype("int64")].to_numpy(dtype="float64")


def itt_max_days():
    """The ITT cap of every model point, in days: int64 [point]."""
    days = pd.to_numeric(model_point_table()["itt_max_days"])        # noqa: F821
    return days.to_numpy(dtype="int64")


def itt_max_months():
    """The ITT cap of every model point, in whole months: int64 [point].

    :mod:`~.ADE_FR_S`'s ``int(round(itt_max_days x 12 / 365.25))``, made once here, by
    Python's ``round``, which rounds a half to the even month: 36 at 1 095 days, and 1 at
    16, the fewest days :func:`model_point_table` accepts.
    """
    days = pd.to_numeric(model_point_table()["itt_max_days"])        # noqa: F821
    days = days.tolist()
    out = np.zeros(len(days), dtype="int64")                         # noqa: F821
    for i in range(len(days)):
        out[i] = int(round(days[i] * 12.0 / 365.25))
    return out


def is_ipt_capital():
    """1 where a model point's ``ipt_benefit_basis`` is ``crd``, IPT paid as one capital, 0
    where ``echeance``, a state paid monthly: int64 [point].

    :mod:`~.ADE_FR_S`'s comparison, ``ipt_benefit_basis() == "crd"``, made element by
    element; :func:`model_point_table` has refused any other basis.
    """
    bases = model_point_table()["ipt_benefit_basis"].tolist()
    out = np.zeros(len(bases), dtype="int64")                        # noqa: F821
    for i in range(len(bases)):
        out[i] = 1 if bases[i] == "crd" else 0
    return out


def deces_end_age():
    """The age at which every model point's Décès guarantee ceases: int64 [point]."""
    ages = pd.to_numeric(model_point_table()["deces_end_age"])       # noqa: F821
    return ages.to_numpy(dtype="int64")


def ptia_end_age():
    """The age at which every model point's PTIA guarantee ceases: int64 [point]."""
    ages = pd.to_numeric(model_point_table()["ptia_end_age"])        # noqa: F821
    return ages.to_numpy(dtype="int64")


def itt_ipt_end_age():
    """The age at which every model point's ITT and IPT guarantees cease: int64 [point]."""
    ages = pd.to_numeric(model_point_table()["itt_ipt_end_age"])     # noqa: F821
    return ages.to_numpy(dtype="int64")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

inforce_cohorts_file = "inforce_cohorts_sec.csv"

mort_table_file = "mort_table.csv"

itt_inception_file = "itt_inception_table.csv"

itt_termination_file = "itt_termination_table.csv"

franchise_file = "franchise_table.csv"

lapse_table_file = "lapse_table.csv"

crd_rate_file = "crd_rate_table.csv"

future_horizon_mth = 120

rate_age_min = 18.0

rate_age_max = 98.0

itt_max_days_max = 1095.0

pd = ("Module", "pandas")

np = ("Module", "numpy")
