# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The six input CSVs are read here, **once per model**, and referenced from
:mod:`~.LTC_JP_SEC.Projection` as ``data``. :mod:`~.LTC_JP_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/nursing_care/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``LTC_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Four of the tables are LTC_JP_S's.** The mortality, lapse, prevalence and grade share
tables are the files :mod:`~.LTC_JP_S` reads, read here in place by :mod:`~.LTC_JP_S`'s
own readers: one copy of each table serves both models, so an edit to one reaches both.
The model point table, ``model_point_table_sec.csv``, and its companion, the annuity
cohorts ``ann_cohorts_sec.csv``, are this model's own; they sit beside
:mod:`~.LTC_JP_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
ann_cohorts_file        ann_cohorts()                   ann_cohorts_sec.csv
mort_table_file         mort_table()                    mort_table.csv
lapse_table_file        lapse_table()                   lapse_table.csv
prevalence_file         prevalence_table()              prevalence_table.csv
grade_share_file        grade_share_table()             grade_share_table.csv
======================  ==============================  ==========================

**The model point table and its cohorts are checked as they are read.** Nine of the
table's columns are the in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the seven of a point's opening state, each documented in
``model-sec.md`` with the instant it is measured at; the companion holds the eighth, the
annuity cohorts by the months since their 介護年金支払基準日. :func:`model_point_table`
refuses a table that lacks a column, repeats a ``point_id``, holds a count, a duration or
a state no policy can have, or a policy to be issued more than ``future_horizon_mth``
months after the valuation date, 120 as shipped. It refuses, too, what
:mod:`~.LTC_JP_S` projects without a word (``model-sec.md``, S's second and third
defects): a flag that is not True or False, or 0 or 1, since ``bool`` of a blank is True
and of any text True too; a code that names no sex or annuity test, a premium mode but
monthly or a premium period but whole of life, which :mod:`~.LTC_JP_S` reads nowhere; a
grade off the certification scale, one the grade table gives no share for, or the three
thresholds out of their order; an issue age or an ``annuity_max`` that is not a whole
number, which :mod:`~.LTC_JP_S` reads with ``int``; and an amount, a premium, a loading or
a recovery rate that is not a number in its range. :func:`ann_cohorts` refuses a cohort
the point cannot hold and cohorts off the ledgers' order. The checks run in turn, and the
first that fails raises, naming the missing column or every point or line that fails it.

Whether the contract issues a point's age and ``annuity_max``, whether its terminal age
lies within the contract's bounds, whether the companion holds exactly the cohorts the
point reads, whether the opening ledgers are nested as ``Projection.check_nesting``
holds them, and whether a point is still in cover at the valuation date, are rules of
the product, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``65.0`` is age 65, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, is refused, naming the file, the column and
its lines; so are keys that repeat or leave a gap the projection would read. A value that
is blank, text, infinite or outside its range is refused, naming the file, the column and
its lines, whether or not a point reads it: ``Projection.mort_rate`` caps the annual rate
with ``min``, the bound second, so a NaN would stay NaN, but an infinity is a number,
which the cap reads as 1, certain death; and a ``prev_ceil`` above 1 turns
:mod:`~.LTC_JP_S`'s incidence negative. The check of each table is in the cell a
projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`; :func:`lapse_last_year`; :func:`prevalence_params`; and
:func:`grade_shares`.

.. rubric:: The mortality table is a construction, not a copy

``mort_table.csv`` is :mod:`~.LTC_JP_S`'s **[std]** construction, the library-wide
canonical proxy for 第三分野標準生命表2018, graduated log-linearly between the rates the
library quotes and attributes [REG-R18], because the publisher's terms prohibit
reproducing the table itself; :mod:`~.LTC_JP_S`'s ``Data`` docstring gives the
construction. It holds ages 40 and over, the product's issue ages, and its terminal ages,
116 male and 118 female, close each sex's frame.

The morbidity basis is public and is split over two files. ``prevalence_table.csv``
carries the 認定率 the government publishes by broad age band, with the logistic that
interpolates it, and ``grade_share_table.csv`` the grade composition of certified
persons. Both are **prevalences**, and :mod:`~.LTC_JP_SEC.Projection` converts them into
an incidence at the attained age, where it belongs, because the conversion needs the
mortality basis. To swap in a company basis, replace the CSVs with same-schema files, or
point the ``*_file`` References at different names, and clear the cache; the change
reaches :mod:`~.LTC_JP_S` too, which reads the same files.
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

    Inputs are *external* files, not data stored inside the model, so the model folder is
    pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Nine columns are the in-force interface:
    ``policy_count`` and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``, and the seven of a point's opening state.  The
    rest are :mod:`~.LTC_JP_S`'s, but ``pols_if_init``, which ``policy_count`` replaces,
    and ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the
    generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a horizon that is not a finite
       number, not whole or below 0 is itself refused;
    6. each of ``company_limb``, ``dementia_rider`` and ``waiting_1y`` is True or False, or
       0 or 1, as read: :mod:`~.LTC_JP_S` reads each with ``bool``, and ``bool`` of a
       blank, NaN, is True, and of any text, ``"False"`` among it, True too;
    7. ``policy_id`` is text, which ``Projection.policy_id`` returns as it is;
    8. ``sex`` is M or F, ``annuity_test`` survival or state, ``prem_mode`` monthly and
       ``prem_period`` whole_life: :mod:`~.LTC_JP_S` reads neither of the last two, so a
       semi-annual point would be charged monthly (``model-sec.md``, S's third defect);
    9. ``grade_waiver``, ``grade_lump`` and ``grade_annuity`` are each a grade of the
       certification scale, ``support1``, ``support2`` and ``care1`` to ``care5``, which
       *grade_share_table.csv* gives a share for, and lie in that order on the scale,
       ``grade_waiver`` at or below ``grade_lump`` at or below ``grade_annuity``, so that
       the ledgers they open stay nested;
    10. ``issue_age`` and ``annuity_max`` are whole numbers, below ``2**53`` in size,
        which :mod:`~.LTC_JP_S` reads with ``int``, so that 60.5 would be 60;
    11. ``lump_amount``, ``annuity_amount``, ``dementia_amount``, ``mci_fraction``,
        ``premium`` and ``sel_lapse_lambda`` are numbers, zero or more, and ``rec_rate`` a
        number from 0 to 1, where :mod:`~.LTC_JP_S`'s monthly rate would go complex;
    12. the opening state is a number from 0 to 1: ``pols_act_init``, ``care_w_init``,
        ``care_l_init``, ``care_n_init``, ``care_dem_init``, ``lapse_cum_init`` and
        ``cohort_frac_init``;
    13. ``pols_act_init`` and ``care_w_init``, the active and the waived, sum to 1 within
        ``state_sum_tol``, 1e-10 as shipped, since the two are every policy in force.  The
        tolerance must be a finite number;
    14. ``lapse_cum_init`` and ``cohort_frac_init``, the issued cohort's share lapsed and
        its share in force and active, sum to 1 or less, being shares of one cohort that
        no life is in twice, so that the lapse ratio the selective loading reads stays 1
        or less;
    15. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 1
        for the active share and the cohort's share, 0 for every other;
    16. ``care_w_init``, ``care_l_init``, ``care_n_init`` and ``care_dem_init`` are 0 at a
        ``duration_mth`` of ``waiting_mths``, 12 with ``waiting_1y`` and 0 without, or
        less: no life enters a care grade inside the 不担保期間;
    17. ``care_dem_init`` is 0 unless ``dementia_rider`` is attached.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name, index_col="point_id")    # noqa: F821
    state = ("pols_act_init", "care_w_init", "care_l_init", "care_n_init",
             "care_dem_init", "lapse_cum_init", "cohort_frac_init")
    read = ("policy_id", "issue_age", "sex", "lump_amount", "annuity_amount",
            "grade_lump", "grade_annuity", "grade_waiver", "annuity_max", "annuity_test",
            "rec_rate", "company_limb", "dementia_rider", "dementia_amount",
            "mci_fraction", "waiting_1y", "sel_lapse_lambda", "premium", "prem_mode",
            "prem_period", "policy_count", "duration_mth", *state)
    for column in read:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    repeated = table.index[table.index.duplicated()].unique().tolist()
    if repeated:
        raise ValueError(f"{name}: point_id {repeated} appears more than once")
    count = pd.to_numeric(table["policy_count"], errors="coerce")    # noqa: F821
    bad = table.index[~((count >= 0) & (count < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: policy_count must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    months = pd.to_numeric(table["duration_mth"], errors="coerce")   # noqa: F821
    bad = table.index[~(months % 1 == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be a whole number of months; it "
                         f"is not at point_id {bad}")
    bad = table.index[~(months.abs() < 2.0 ** 53)].tolist()
    if bad:
        raise ValueError(f"{name}: duration_mth must be below 2**53 months; it is not at "
                         f"point_id {bad}")
    horizon = future_horizon_mth                                     # noqa: F821
    if not horizon - horizon == 0.0:
        raise ValueError(f"future_horizon_mth must be a finite number of months, not "
                         f"{float(horizon)}")
    if not horizon % 1.0 == 0.0:
        raise ValueError(f"future_horizon_mth must be a whole number of months, not "
                         f"{float(horizon)}")
    if horizon < 0:
        raise ValueError(f"future_horizon_mth must be 0 months or more, not "
                         f"{int(horizon)}")
    bad = table.index[months < -horizon].tolist()
    if bad and horizon == 0:
        raise ValueError(f"{name}: duration_mth must be 0 or more: this model takes no "
                         f"future new business; it is not at point_id {bad}")
    if bad:
        raise ValueError(f"{name}: duration_mth must be -{int(horizon)} or more, a "
                         f"policy issued at most {int(horizon)} months after the valuation "
                         f"date; it is not at point_id {bad}")
    for column in ("company_limb", "dementia_rider", "waiting_1y"):
        flag = table[column].map(
            lambda v: isinstance(v, (bool, np.bool_))                # noqa: F821
            or (isinstance(v, (int, float, np.integer, np.floating))  # noqa: F821
                and (v == 0 or v == 1)))
        bad = table.index[~flag.astype(bool)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be True or False, or 0 or 1; it is "
                             f"not at point_id {bad}")
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")), ("annuity_test", ("survival", "state")),
                          ("prem_mode", ("monthly",)), ("prem_period", ("whole_life",))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    scale = ("support1", "support2", "care1", "care2", "care3", "care4", "care5")
    for column in ("grade_waiver", "grade_lump", "grade_annuity"):
        bad = table.index[~table[column].isin(scale)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a grade of the certification "
                             f"scale, {', '.join(scale)}; it is not at point_id {bad}")
    shared = grade_shares().index
    for column in ("grade_waiver", "grade_lump", "grade_annuity"):
        bad = table.index[~table[column].isin(shared)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a grade {grade_share_file} gives "  # noqa: F821
                             f"a share for; it is not at point_id {bad}")
    rank = {grade: i for i, grade in enumerate(scale)}
    w, lump, n = (table[c].map(rank) for c in ("grade_waiver", "grade_lump",
                                               "grade_annuity"))
    bad = table.index[~((w <= lump) & (lump <= n))].tolist()
    if bad:
        raise ValueError(f"{name}: grade_waiver, grade_lump and grade_annuity must lie in "
                         f"that order on the certification scale, each at or above the "
                         f"one before; they do not at point_id {bad}")
    whole = {}
    for column in ("issue_age", "annuity_max"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"at point_id {bad}")
        whole[column] = v
    for column in ("lump_amount", "annuity_amount", "dementia_amount", "mci_fraction",
                   "premium", "sel_lapse_lambda", "rec_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        if column == "rec_rate":
            ok, what = (v >= 0) & (v <= 1), "a number from 0 to 1"
        else:
            ok, what = (v >= 0) & (v < float("inf")), "a number, zero or more"
        bad = table.index[~ok].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}; it is not at point_id "
                             f"{bad}")
    values = {}
    for column in state:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    total = values["pols_act_init"] + values["care_w_init"]
    bad = table.index[~((total - 1.0).abs() <= tol)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_act_init and care_w_init must sum to 1 within "
                         f"{float(tol)!r}; they do not at point_id {bad}")
    bad = table.index[~(values["lapse_cum_init"] + values["cohort_frac_init"]
                        <= 1)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_init and cohort_frac_init must sum to 1 or "
                         f"less; they do not at point_id {bad}")
    issued = {"pols_act_init": 1, "cohort_frac_init": 1}
    for column in state:
        value = issued.get(column, 0)
        bad = table.index[(months <= 0) & (values[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    waiting = table["waiting_1y"].map(bool).astype(bool) * 12
    for column in ("care_w_init", "care_l_init", "care_n_init", "care_dem_init"):
        bad = table.index[(months <= waiting) & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 at a duration_mth of the "
                             f"waiting months, 12 with waiting_1y and 0 without, or less; "
                             f"it is not at point_id {bad}")
    attached = table["dementia_rider"].map(bool).astype(bool)
    bad = table.index[~attached & (values["care_dem_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: care_dem_init must be 0 unless dementia_rider is "
                         f"attached; it is not at point_id {bad}")
    return table


def ann_cohorts():
    """The annuity cohorts of each point in force, from *ann_cohorts_sec.csv*, checked.

    Indexed by ``point_id`` and ``z``, both read by value as ints.  One row per cohort of
    lives in force at the valuation instant whose 介護年金 is in payment: ``z`` is the
    months since the cohort's 介護年金支払基準日, its first instalment, and
    ``ann_coh_init`` its lives at the start of month 0, carried there on the care-state
    survival, as a share of the policies in force, as the point's other states are.
    ``point_id`` is the only key to a point, and nothing else in the file names one.  A
    point holds a row for each ``z`` from 1 to ``min(12 (annuity_max - 1), duration_mth -
    waiting months)``, every one, 0 or not, and a point not yet in force none, which
    ``Projection.proj_len`` checks: ``z`` fixes the instalments paid and the months to the
    next and to the last, so the file needs no counter column.

    The checks run over the whole file at once, by 8 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column, the lines, the header line 1,
    or the points:

    1. the three columns are present;
    2. each of ``point_id`` and ``z`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``z`` appear together twice;
    5. no point not yet in force, ``duration_mth`` 0 or less, holds a cohort;
    6. ``z`` is from 1 to its point's ``12 (annuity_max - 1)`` and ``duration_mth`` less
       the waiting months, 12 with ``waiting_1y`` and 0 without: the cohort past
       ``12 (annuity_max - 1)`` took its last instalment before the valuation date, and
       no life enters the annuity grade inside the 不担保期間 or before issue;
    7. ``ann_coh_init`` is a number from 0 to 1, a share of the policies in force;
    8. on every point, its cohorts sum to ``care_n_init`` or more, within
       ``state_sum_tol``: :mod:`~.LTC_JP_S`'s annuity ledger is its cohorts' sum until the
       first termination, and runs below it after, since it takes a terminating cohort's
       deaths out twice (``model-sec.md``, S's first defect).  No rule holds the sum at or
       below ``care_l_init``: the same defect takes the lump-sum ledger below the cohorts
       too, where the lump-sum and annuity grades are one and under a heavy selective
       lapse, in states :mod:`~.LTC_JP_S` reaches with every check closing.
       ``Projection.proj_len`` holds ``care_n_init``, ``care_l_init`` and ``care_w_init``
       nested to half ``check_nesting``'s tolerance.
    """
    name = ann_cohorts_file                                          # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "z", "ann_coh_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "z"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~(v % 1 == 0)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not on "
                             f"line {bad}")
        bad = (table.index[~(v.abs() < 2.0 ** 53)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"on line {bad}")
        keys[column] = v.astype("int64")
    model_points = model_point_table()
    known = keys["point_id"].isin(model_points.index)
    bad = (table.index[~known] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][~known].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is no point of {points}")
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["z"]])  # noqa: F821
    faults = []
    for p, z in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["z"] == z)] + 2).tolist()
        faults.append(f"point_id {p} z {z} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and z must have one row; "
                         + "; ".join(faults))
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    issued = months.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[issued <= 0] + 2).tolist()
    if bad:
        ids = sorted(set(keys["point_id"][issued <= 0].tolist()))
        raise ValueError(f"{name}: point_id {ids} on line {bad} is not yet in force, "
                         f"duration_mth 0 or less, and holds no cohort")
    paid = pd.to_numeric(model_points["annuity_max"], errors="coerce")  # noqa: F821
    waiting = model_points["waiting_1y"].map(bool).astype(bool) * 12
    room = np.minimum(12 * (paid - 1), months - waiting)             # noqa: F821
    most = room.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["z"] >= 1) & (keys["z"] <= most))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: z must be from 1 to its point's 12 (annuity_max - 1) "
                         f"and duration_mth less the waiting months; it is not on line "
                         f"{bad}")
    v = pd.to_numeric(table["ann_coh_init"], errors="coerce")        # noqa: F821
    bad = (table.index[~((v >= 0) & (v <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_coh_init must be a number from 0 to 1; it is not "
                         f"on line {bad}")
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    held = v.groupby(keys["point_id"]).sum().reindex(model_points.index, fill_value=0.0)
    ledger = pd.to_numeric(model_points["care_n_init"], errors="coerce")  # noqa: F821
    bad = model_points.index[~(ledger <= held + tol)].tolist()
    if bad:
        raise ValueError(f"{name}: a point's ann_coh_init must sum to care_n_init or more, "
                         f"within {float(tol)!r}; they do not at point_id {bad}")
    out = table.assign(point_id=keys["point_id"], z=keys["z"], ann_coh_init=v)
    return out.set_index(["point_id", "z"]).sort_index()


def ann_cohorts_count():
    """The number of cohorts *ann_cohorts_sec.csv* holds for each point: a Series by
    ``point_id``.

    0 where the file holds none, read from :func:`ann_cohorts`, which checks the file
    first, refusing a ``z`` that is not whole, a ``z`` held twice and a ``z`` outside 1 to
    its point's ``12 (annuity_max - 1)`` and ``duration_mth`` less the waiting months.  So
    a point whose count is the number of cohorts it reads, ``min(12 (annuity_max - 1),
    duration_mth - waiting months)``, holds each of them once, which
    ``Projection.proj_len`` asks.
    """
    held = ann_cohorts().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """The mortality rates by sex and attained age, from *mort_table.csv*.

    :mod:`~.LTC_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std] construction** in the shape of 第三分野標準生命表2018, quoted anchors joined by a
    log-linear graduation, never a copy of the published table.  Read as the table rate,
    which ``Projection.mort_rate`` scales by ``mort_be_factor``; the ``age`` key is an
    attained age, read at ``Projection.age(t)`` on the policy clock.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def lapse_table():
    """The **[std]** annual lapse rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock.  :mod:`~.LTC_JP_S`'s reader,
    unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def prevalence_table():
    """The certification prevalence parameters, from *prevalence_table.csv*.

    Two sourced 認定率 anchors and the three parameters of the logistic **[std]** fitted
    through them, ``prev_ceil``, ``prev_beta`` and ``prev_x_mid``; the anchors are carried
    for provenance.  :mod:`~.LTC_JP_S`'s reader, unchanged; :func:`prevalence_params`
    checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / prevalence_file, index_col="param")            # noqa: F821


def grade_share_table():
    """The grade composition of certified persons, from *grade_share_table.csv*.

    ``share_ge`` is the share of all certified persons at that grade **or above**.
    :mod:`~.LTC_JP_S`'s reader, unchanged; :func:`grade_shares` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / grade_share_file, index_col="grade")           # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_base`` asks it before it reads the table, and
    ``Projection.proj_len`` asks :func:`mort_age_last`, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``65.0`` is 65, below ``2**53``
       in size;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs from the table's first age to its own last, one row an age, none
       below 0: a projection reads a rate at each attained age from the issue age to the
       sex's terminal age.  Every fault is named in one message: an age below 0 and an
       age a sex repeats each with its lines, and each span of ages a sex lacks;
    4. each ``mort_rate`` is a number from 0 to 1, a probability, read by the cap.
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_table().reset_index()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~(ages.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53 in size; it is not on line "
                         f"{bad}")
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = ages.astype("int64")
    faults = []
    for a in sorted(set(ages[ages < 0])):
        faults.append(f"age {a}, below 0, is on lines "
                      f"{lines[(ages == a).to_numpy()].tolist()}")
    kept = ages[ages >= 0]
    if kept.empty:
        raise ValueError(f"{name}: no line holds an age of 0 or more")
    first = int(kept.min())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        held = sorted(set(run))
        if not held:
            faults.append(f"no line holds sex {s}")
            continue
        spans = [] if held[0] == first else [(first, held[0] - 1)]
        spans += [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first}, the "
                         f"table's first, to its own last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, by sex: a Series, read
    once :func:`mort_age_first` has checked the table.

    :mod:`~.LTC_JP_S`'s ``omega_age()`` of the point's sex, 116 male and 118 female as
    shipped, which ``Projection.omega_age`` reads and ``Projection.proj_len`` holds at or
    below ``omega_age_max``.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"], errors="coerce").astype("int64")  # noqa: F821
    return ages.groupby(tbl["sex"]).max()


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.LTC_JP_S`'s ``max(tbl.index)``.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1: each policy year
    is a whole number, read by its value, below ``2**53`` in size; the years run from 1,
    one row a year, without a gap or a repeat, every fault named in one message; and each
    ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate has no
    real value, which :mod:`~.LTC_JP_S` meets as a ``TypeError`` a month later.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["policy_year"], errors="coerce")       # noqa: F821
    bad = lines[(~(years % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(years.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: policy_year must be below 2**53 in size; it is not on "
                         f"line {bad}")
    keys = years.astype("int64")
    faults = []
    for y in sorted(set(keys[keys < 1])):
        faults.append(f"policy_year {y}, below 1, is on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    for y in sorted(set(keys[keys.duplicated() & (keys >= 1)])):
        faults.append(f"policy_year {y} repeats on lines "
                      f"{lines[(keys == y).to_numpy()].tolist()}")
    held = sorted(set(keys[keys >= 1]))
    spans = [] if not held or held[0] == 1 else [(1, held[0] - 1)]
    spans += [(a + 1, b - 1) for a, b in zip(held, held[1:]) if b > a + 1]
    if not held:
        spans = [(1, 1)]
    for low, high in spans:
        faults.append("no line holds " + (f"policy years {low} to {high}" if high > low
                                          else f"policy_year {low}"))
    if faults:
        raise ValueError(f"{name}: the policy years must run from 1, one row a year, "
                         f"without a gap or a repeat; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return int(held[-1])


def prevalence_params():
    """*prevalence_table.csv*, checked, for ``Projection.prev_param`` to read: indexed by
    ``param``, its ``value`` read as floats.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: no ``param`` appears twice; ``prev_ceil``, ``prev_beta`` and
    ``prev_x_mid``, the logistic's three parameters, are each present; each ``value``,
    the sourced anchors' among them, is a finite number; ``prev_ceil`` is above 0 and no
    more than 1, the prevalence's ceiling, where above 1 the incidence identity's first
    term turns negative at the oldest ages and at 0 the slope divides by it; and
    ``prev_beta`` is 0 or more, where below 0 the prevalence would fall with age and the
    incidence with it below 0.
    """
    name = prevalence_file                                           # noqa: F821
    tbl = prevalence_table().reset_index()
    lines = tbl.index + 2
    faults = []
    for p in sorted(set(tbl["param"][tbl["param"].duplicated()].astype(str))):
        faults.append(f"param {p} is on lines "
                      f"{lines[(tbl['param'].astype(str) == p).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each param must have one row; " + "; ".join(faults))
    for p in ("prev_ceil", "prev_beta", "prev_x_mid"):
        if not (tbl["param"] == p).any():
            raise ValueError(f"{name}: no line holds param {p}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~((values > -float("inf")) & (values < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number; it is not on line {bad}")
    out = tbl.assign(value=values).set_index("param")
    ceil = float(out.loc["prev_ceil", "value"])
    if not (ceil > 0.0 and ceil <= 1.0):
        line = lines[(tbl["param"] == "prev_ceil").to_numpy()].tolist()
        raise ValueError(f"{name}: prev_ceil must be a number above 0 and no more than 1; "
                         f"it is not on line {line}")
    if not float(out.loc["prev_beta", "value"]) >= 0.0:
        line = lines[(tbl["param"] == "prev_beta").to_numpy()].tolist()
        raise ValueError(f"{name}: prev_beta must be a number, 0 or more; it is not on "
                         f"line {line}")
    return out


def grade_shares():
    """*grade_share_table.csv*, checked, for ``Projection.grade_share`` to read: indexed
    by ``grade``, its ``share_ge`` read as floats.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: each ``grade`` is a grade of the certification scale, ``support1``,
    ``support2`` and ``care1`` to ``care5``, and none appears twice; each ``share_ge`` is
    a number from 0 to 1, a share of the certified; and the shares do not rise up the
    scale, a share at a grade or above holding the shares above it, so that a higher
    threshold enters fewer lives and the ledgers stay nested.
    """
    name = grade_share_file                                          # noqa: F821
    tbl = grade_share_table().reset_index()
    lines = tbl.index + 2
    scale = ("support1", "support2", "care1", "care2", "care3", "care4", "care5")
    bad = lines[(~tbl["grade"].isin(scale)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: grade must be a grade of the certification scale, "
                         f"{', '.join(scale)}; it is not on line {bad}")
    faults = []
    for g in sorted(set(tbl["grade"][tbl["grade"].duplicated()]), key=scale.index):
        faults.append(f"grade {g} is on lines "
                      f"{lines[(tbl['grade'] == g).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each grade must have one row; " + "; ".join(faults))
    shares = pd.to_numeric(tbl["share_ge"], errors="coerce")         # noqa: F821
    bad = lines[(~((shares >= 0) & (shares <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: share_ge must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    ranked = sorted(zip(tbl["grade"].map(scale.index), shares, lines))
    bad = [line for (_, low, _), (_, high, line) in zip(ranked, ranked[1:]) if high > low]
    if bad:
        raise ValueError(f"{name}: share_ge must not rise up the certification scale; it "
                         f"does on line {bad}")
    return tbl.assign(share_ge=shares).set_index("grade")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

ann_cohorts_file = "ann_cohorts_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

prevalence_file = "prevalence_table.csv"

grade_share_file = "grade_share_table.csv"

future_horizon_mth = 120

state_sum_tol = 1e-10

pd = ("Module", "pandas")

np = ("Module", "numpy")
