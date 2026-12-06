# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.Cancer_JP_SEC.Projection` as ``data``. :mod:`~.Cancer_JP_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/cancer/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so
a diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Cancer_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Cancer_JP_S's.** The mortality, incidence, sex factor, survival,
lapse and stay tables are the files :mod:`~.Cancer_JP_S` reads, read here in place by
:mod:`~.Cancer_JP_S`'s own readers: one copy of each table serves both models, so an edit
to one reaches both. The model point table, ``model_point_table_sec.csv``, and its
companion, the cycle pipeline ``locked_pipeline_sec.csv``, are this model's own; they sit
beside :mod:`~.Cancer_JP_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference
and a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
locked_pipeline_file    locked_pipeline()               locked_pipeline_sec.csv
mort_table_file         mort_table()                    mort_table.csv
incidence_table_file    incidence_table()               incidence_table.csv
sex_factor_file         sex_factor_table()              sex_factor_table.csv
survival_table_file     survival_table()                survival_table.csv
lapse_table_file        lapse_table()                   lapse_table.csv
hosp_stay_file          hosp_stay_table()               hosp_stay_table.csv
======================  ==============================  ==========================

**The model point table and its pipeline are checked as they are read.** Eleven of the
table's columns are the in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the nine of a point's opening state, each documented in
``model-sec.md`` with the instant it is measured at; the pipeline holds the tenth, the
locked cohorts by lag. :func:`model_point_table` refuses a table that lacks a column,
repeats a ``point_id``, holds a count, a duration or a state no policy can have, or a
policy to be issued more than ``future_horizon_mth`` months after the valuation date, 120
as shipped. It refuses, too, what :mod:`~.Cancer_JP_S` projects without a word: a flag
that is not True or False, or 0 or 1, since ``bool`` of a blank is True and of any text
True too; a code that names no chassis, sex, premium period, premium mode or waiver
trigger; an issue age, a cycle, a waiting period or a treatment cap that is not a whole
number, which :mod:`~.Cancer_JP_S` reads with ``int``; and an amount, a premium or an
in-situ grading that is not a number in its range. :func:`locked_pipeline` refuses a lag
the point cannot hold and three states that do not sum to the count. The checks run in
turn, and the first that fails raises, naming the missing column or every point or line
that fails it.

Whether the contract issues a point's age and premium period, whether its terminal age
and cycle lie within the contract's bounds, whether the pipeline holds exactly the lags
the point reads, and whether a point is still in cover at the valuation date, are rules
of the product, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, is refused, naming the file, the column and
its lines; so are keys that repeat or leave a gap the projection would read. A value that
is blank, text, infinite or outside its range is refused, naming the file, the column and
its lines, whether or not a point reads it: ``Projection.mort_rate`` caps the annual rate
with ``min``, the bound second, so a NaN would stay NaN, but an infinity is a number,
which the cap reads as 1, certain death; and :mod:`~.Cancer_JP_S`'s clamp on the sex
factor read a blank as 0, which turned the male incidence off. The check of each table is
in the cell a projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`; :func:`lapse_last_year`; :func:`inc_band_first`;
:func:`sex_factor_age_first`; :func:`survival_rates`; and :func:`hosp_stay_rows`.

.. rubric:: The mortality table is a construction, not a copy

``mort_table.csv`` is :mod:`~.Cancer_JP_S`'s **[std]** construction, the library-wide
canonical proxy for 第三分野標準生命表2018, graduated log-linearly between the rates the
library quotes and attributes [REG-R18], because the publisher's terms prohibit
reproducing the table itself [REG-R21]; :mod:`~.Cancer_JP_S`'s ``Data`` docstring gives the
construction. Its terminal ages, 116 male and 118 female, close each sex's frame.

``incidence_table.csv`` is the opposite case: the age-banded 罹患率 of 全国がん登録 are
public and reproduced verbatim with their attribution in ``provenance``. What is
**[std]** about the incidence basis is only the *sex split*, in ``sex_factor_table.csv``.
``hosp_stay_table.csv`` carries two bases, ``all_ages`` and ``age_band``. To swap in a
company basis, replace the CSVs with same-schema files, or point the ``*_file``
References at different names, and clear the cache; the change reaches
:mod:`~.Cancer_JP_S` too, which reads the same files.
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

    Indexed by ``point_id``.  Eleven columns are the in-force interface:
    ``policy_count`` and ``duration_mth``, the completed policy months at the valuation
    date, as in ``basiclife.BasicTerm_SE``, and the nine of a point's opening state.  The
    rest are :mod:`~.Cancer_JP_S`'s, but ``pols_if_init``, which ``policy_count``
    replaces, and ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs``,
    which record where the generator took each shipped row from and which no formula
    reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. the eleven in-force columns are present;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number;
    6. each of ``adv_rider``, ``disch_rider`` and ``repeat_conditioned`` is True or False,
       or 0 or 1, as read: :mod:`~.Cancer_JP_S` reads each with ``bool``, and ``bool`` of
       a blank, NaN, is True, and of any text, ``"False"`` among it, True too;
    7. ``chassis`` is shushin or teiki, ``sex`` M or F, ``prem_period`` whole_life or
       to_65, ``prem_mode`` monthly, semiannual or annual and ``waiver_trigger``
       cancer_diag, disability or none;
    8. ``issue_age``, ``cycle_months``, ``wait_months`` and ``treat_cap`` are whole
       numbers, below ``2**53`` in size, which :mod:`~.Cancer_JP_S` reads with ``int``,
       so that 40.5 would be 40 and a cycle of 2.5 would be 2; ``wait_months`` and
       ``treat_cap`` are zero or more;
    9. ``base_amount``, ``diag_benefit``, ``daily_amount``, ``surg_mult``,
       ``treat_benefit`` and ``outp_daily`` are numbers, zero or more; ``premium`` a number
       above 0, the premium every policy pays or has paid; and ``insitu_pct`` a number
       from 0 to 1, a grading of the diagnosis benefit;
    10. the opening state is a number in its range: ``pols_healthy_init``,
        ``pols_open_init``, ``insitu_avail_init``, ``lapse_cum_init`` and
        ``cohort_frac_init``, each from 0 to 1; ``treat_months_init``, months per
        diagnosed life, and ``adv_paid_init``, yen per diagnosed life, each a number,
        zero or more, which ``Projection.proj_len`` holds to the point's cap as the cap
        checks do; ``adv_capped_init`` 0 or 1; and ``premium_factor_init`` above 0;
    11. ``lapse_cum_init`` and ``cohort_frac_init``, the issued cohort's share lapsed
        while never diagnosed and its share in force never diagnosed, sum to 1 or less,
        being shares of one cohort that no life is in twice, so that the lapse ratio the
        selective loading reads stays 1 or less;
    12. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 1
        for the never-diagnosed share, the in-situ tier, the cohort's share and the
        repricing factor, 0 for every other;
    13. ``adv_paid_init`` and ``adv_capped_init`` are 0 unless ``adv_rider`` is
        attached, and ``premium_factor_init`` is 1 unless the chassis is teiki;
    14. ``pols_open_init`` is 0 before ``duration_mth`` reaches ``cycle_months`` plus
        ``wait_months``: no cycle can have run out sooner.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name, index_col="point_id")    # noqa: F821
    state = ("pols_healthy_init", "pols_open_init", "insitu_avail_init",
             "treat_months_init", "adv_paid_init", "adv_capped_init",
             "lapse_cum_init", "cohort_frac_init", "premium_factor_init")
    for column in ("policy_count", "duration_mth", *state):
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
    for column in ("adv_rider", "disch_rider", "repeat_conditioned"):
        flag = table[column].map(
            lambda v: isinstance(v, (bool, np.bool_))                # noqa: F821
            or (isinstance(v, (int, float, np.integer, np.floating))  # noqa: F821
                and (v == 0 or v == 1)))
        bad = table.index[~flag.astype(bool)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be True or False, or 0 or 1; it is "
                             f"not at point_id {bad}")
    for column, codes in (("chassis", ("shushin", "teiki")), ("sex", ("M", "F")),
                          ("prem_period", ("whole_life", "to_65")),
                          ("prem_mode", ("monthly", "semiannual", "annual")),
                          ("waiver_trigger", ("cancer_diag", "disability", "none"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column, low in (("issue_age", None), ("cycle_months", None),
                        ("wait_months", 0), ("treat_cap", 0)):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~(v % 1 == 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number; it is not at "
                             f"point_id {bad}")
        bad = table.index[~(v.abs() < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not "
                             f"at point_id {bad}")
        if low is not None:
            bad = table.index[~(v >= low)].tolist()
            if bad:
                raise ValueError(f"{name}: {column} must be {low} or more; it is not at "
                                 f"point_id {bad}")
        whole[column] = v
    for column, what in (("base_amount", "a number, zero or more"),
                         ("diag_benefit", "a number, zero or more"),
                         ("daily_amount", "a number, zero or more"),
                         ("surg_mult", "a number, zero or more"),
                         ("treat_benefit", "a number, zero or more"),
                         ("outp_daily", "a number, zero or more"),
                         ("premium", "a number above 0"),
                         ("insitu_pct", "a number from 0 to 1")):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        if column == "premium":
            ok = (v > 0) & (v < float("inf"))
        elif column == "insitu_pct":
            ok = (v >= 0) & (v <= 1)
        else:
            ok = (v >= 0) & (v < float("inf"))
        bad = table.index[~ok].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}; it is not at point_id "
                             f"{bad}")
    values = {}
    for column in ("pols_healthy_init", "pols_open_init", "insitu_avail_init",
                   "lapse_cum_init", "cohort_frac_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    v = pd.to_numeric(table["treat_months_init"], errors="coerce")   # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: treat_months_init must be a number, zero or more; it "
                         f"is not at point_id {bad}")
    values["treat_months_init"] = v
    v = pd.to_numeric(table["adv_paid_init"], errors="coerce")       # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: adv_paid_init must be a number, zero or more; it is "
                         f"not at point_id {bad}")
    values["adv_paid_init"] = v
    v = pd.to_numeric(table["adv_capped_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((v == 0) | (v == 1))].tolist()
    if bad:
        raise ValueError(f"{name}: adv_capped_init must be 0 or 1; it is not at "
                         f"point_id {bad}")
    values["adv_capped_init"] = v
    v = pd.to_numeric(table["premium_factor_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be a number above 0; it is "
                         f"not at point_id {bad}")
    values["premium_factor_init"] = v
    bad = table.index[~(values["lapse_cum_init"] + values["cohort_frac_init"]
                        <= 1)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_cum_init and cohort_frac_init must sum to 1 or "
                         f"less; they do not at point_id {bad}")
    issued = {"pols_healthy_init": 1, "insitu_avail_init": 1, "cohort_frac_init": 1,
              "premium_factor_init": 1}
    for column in state:
        value = issued.get(column, 0)
        bad = table.index[(months <= 0) & (values[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    attached = table["adv_rider"].map(bool).astype(bool)
    for column in ("adv_paid_init", "adv_capped_init"):
        bad = table.index[~attached & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 unless adv_rider is attached; "
                             f"it is not at point_id {bad}")
    bad = table.index[(table["chassis"] != "teiki")
                      & (values["premium_factor_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be 1 unless the chassis is "
                         f"teiki; it is not at point_id {bad}")
    early = months < whole["cycle_months"] + whole["wait_months"]
    bad = table.index[early & (values["pols_open_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_open_init must be 0 before duration_mth reaches "
                         f"cycle_months plus wait_months; it is not at point_id {bad}")
    return table


def locked_pipeline():
    """The cycle pipeline of each point in force, from *locked_pipeline_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row per cohort
    of diagnosed lives still inside the two-year cycle at the valuation instant:
    ``lag`` ``k`` is the policy month ``k`` months before the valuation date in which the
    cohort's last payment trigger fell, and ``pols_locked_init`` its lives at the start
    of month 0, carried there on the diagnosed survival, as a share of the policies in
    force, as ``pols_healthy_init`` and ``pols_open_init`` are.  The locked lives are in
    force, so the share is of the count that holds them.  ``point_id`` is the only key to
    a point, and nothing else in the file names one.  A point holds a row for each lag
    from 1 to ``min(cycle_months - 1, duration_mth - wait_months)``, every one, 0 or not,
    and a point not yet in force none, which ``Projection.proj_len`` checks.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column, the lines, the header line 1,
    or the points:

    1. the three columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``cycle_months - 1`` and ``duration_mth -
       wait_months``: the cohort ``cycle_months`` back has unlocked, and no trigger falls
       in the waiting period or before issue;
    6. ``pols_locked_init`` is a number from 0 to 1, a share of the policies in force;
    7. on every point, ``pols_healthy_init``, ``pols_open_init`` and its lags'
       ``pols_locked_init`` sum to 1 within ``state_sum_tol``, 1e-10 as shipped, since the
       three states are every policy in force.  The tolerance must be a finite number.
    """
    name = locked_pipeline_file                                      # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "pols_locked_init"):
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    keys = {}
    for column in ("point_id", "lag"):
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
    pairs = pd.MultiIndex.from_arrays([keys["point_id"], keys["lag"]])  # noqa: F821
    faults = []
    for p, k in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["lag"] == k)] + 2).tolist()
        faults.append(f"point_id {p} lag {k} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and lag must have one row; "
                         + "; ".join(faults))
    number = {c: pd.to_numeric(model_points[c], errors="coerce")     # noqa: F821
              for c in ("duration_mth", "cycle_months", "wait_months")}
    room = np.minimum(number["cycle_months"] - 1,                    # noqa: F821
                      number["duration_mth"] - number["wait_months"])
    most = room.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= most))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's cycle_months - 1 and "
                         f"duration_mth - wait_months; it is not on line {bad}")
    v = pd.to_numeric(table["pols_locked_init"], errors="coerce")    # noqa: F821
    bad = (table.index[~((v >= 0) & (v <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: pols_locked_init must be a number from 0 to 1; it is "
                         f"not on line {bad}")
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    locked = v.groupby(keys["point_id"]).sum().reindex(model_points.index, fill_value=0.0)
    total = (pd.to_numeric(model_points["pols_healthy_init"], errors="coerce")  # noqa: F821
             + pd.to_numeric(model_points["pols_open_init"], errors="coerce")  # noqa: F821
             + locked)
    bad = model_points.index[~((total - 1.0).abs() <= tol)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_healthy_init, pols_open_init and the point's "
                         f"pols_locked_init must sum to 1 within {float(tol)!r}; they do "
                         f"not at point_id {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"], pols_locked_init=v)
    return out.set_index(["point_id", "lag"]).sort_index()


def locked_pipeline_count():
    """The number of lags *locked_pipeline_sec.csv* holds for each point: a Series by
    ``point_id``.

    0 where the file holds none, read from :func:`locked_pipeline`, which checks the file
    first.  ``Projection.proj_len`` asks it, with :func:`locked_pipeline_last`, whether a
    point holds exactly the lags it reads.
    """
    held = locked_pipeline().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def locked_pipeline_last():
    """The last lag *locked_pipeline_sec.csv* holds for each point: a Series by
    ``point_id``.

    0 where the file holds none, read from :func:`locked_pipeline`, which checks the file
    first and refuses a lag below 1 or held twice.  So a point whose last lag equals its
    count holds lags 1 to that count, one each, which is what ``Projection.proj_len``
    asks.
    """
    lags = locked_pipeline().reset_index().groupby("point_id")["lag"].max()
    return lags.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """The **[std]** mortality table by sex and age, from *mort_table.csv*.

    :mod:`~.Cancer_JP_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    log-linear graduation of the 第三分野標準生命表2018 rates the library quotes and
    attributes, **not** a copy of that table.  Read as the valuation-basis rate, which
    ``Projection.mort_rate`` scales by ``mort_be_factor``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def incidence_table():
    """全国がん登録 first-diagnosis 罹患率 by five-year age band, from *incidence_table.csv*.

    Both sexes combined, all sites C00-C96, crude rate per 100,000, 2023 diagnoses.
    Indexed by ``band_start``; the last row is the 100+ open band.
    :mod:`~.Cancer_JP_S`'s reader, unchanged; :func:`inc_band_first` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_table_file, index_col="band_start")  # noqa: F821


def sex_factor_table():
    """The two sourced male / both-sexes incidence ratios, from *sex_factor_table.csv*.

    ``Projection.sex_factor`` interpolates linearly in age between them.
    :mod:`~.Cancer_JP_S`'s reader, unchanged; :func:`sex_factor_age_first` checks the
    table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / sex_factor_file, index_col="age")              # noqa: F821


def survival_table():
    """全国がん登録 5年相対生存率 by sex, from *survival_table.csv*.

    All sites, 2018 diagnoses, converted by ``Projection.mu_ex`` into an excess hazard
    added to the baseline.  :mod:`~.Cancer_JP_S`'s reader, unchanged;
    :func:`survival_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / survival_table_file, index_col="sex")          # noqa: F821


def lapse_table():
    """The **[std]** annual lapse rates by policy year, from *lapse_table.csv*.

    The key column ``policy_year`` is the **contractual, 1-based** label, read at
    ``Projection.policy_year(t)`` on the policy clock.  :mod:`~.Cancer_JP_S`'s reader,
    unchanged; :func:`lapse_last_year` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="policy_year")     # noqa: F821


def hosp_stay_table():
    """患者調査 mean stay in days for 悪性新生物 discharges, from *hosp_stay_table.csv*.

    Two bases in one file, selected by the ``basis`` column: ``all_ages`` and
    ``age_band``.  :mod:`~.Cancer_JP_S`'s reader, unchanged; :func:`hosp_stay_rows`
    checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / hosp_stay_file)                                # noqa: F821


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it before it reads the table, and
    ``Projection.proj_len`` asks :func:`mort_age_last`, so a table it cannot read is
    refused before any value of it is.  The rules, each over the whole table, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53``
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

    :mod:`~.Cancer_JP_S`'s ``index.max()`` of the point's sex, 116 male and 118 female
    as shipped.  ``Projection.proj_len`` refuses a terminal age past it, and
    ``Projection.mort_rate_at_age`` reads an older age at it.
    """
    mort_age_first()
    tbl = mort_table().reset_index()
    ages = pd.to_numeric(tbl["age"], errors="coerce").astype("int64")  # noqa: F821
    return ages.groupby(tbl["sex"]).max()


def lapse_last_year():
    """The last policy year *lapse_table.csv* gives a rate for, the table checked first.

    ``Projection.lapse_rate`` asks it before it reads the table, and reads every later
    policy year at it, :mod:`~.Cancer_JP_S`'s ``tbl.index.max()``.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1: each policy
    year is a whole number, read by its value, below ``2**53`` in size; the years run from
    1, one row a year, without a gap or a repeat, every fault named in one message; and
    each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate has
    no real value, which :mod:`~.Cancer_JP_S` meets as a ``TypeError`` a month later.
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


def lapse_rate_mth_max():
    """The largest monthly lapse rate *lapse_table.csv* gives, the table checked first.

    Each policy year's rate as ``Projection.lapse_rate_mth`` computes it,
    ``1 - (1 - rate)^(1/12)``, in its order: 0.0078 a month in policy year 1 as shipped.
    ``Projection.proj_len`` reads it to refuse a diagnosed lapse loading under which a
    month's diagnosed lapse could pass 1.
    """
    lapse_last_year()
    return max(1.0 - (1.0 - float(r)) ** (1.0 / 12.0)
               for r in lapse_table()["lapse_rate"])


def inc_band_first():
    """The first band *incidence_table.csv* holds, its lower edge, the table checked
    first.

    ``Projection.inc_band_at_age`` asks it, with :func:`inc_band_last`, before it reads the
    table: an age below the first band reads the first, and one above the last the last,
    the open band, as :mod:`~.Cancer_JP_S` reads them; between them every age is in the
    band its five-year step finds.  The rules, the first that fails raising ``ValueError``
    and naming the lines, the header line 1:

    1. each ``band_start`` is a whole number, read by its value, below ``2**53`` in size;
    2. each is a multiple of 5, the registry's five-year bands, which the projection's
       ``5 (a // 5)`` finds;
    3. the bands run five years apart, from the first to the last, without a gap or a
       repeat, every fault named in one message;
    4. each ``rate_per_100k`` is a number, zero or more.
    """
    name = incidence_table_file                                      # noqa: F821
    tbl = incidence_table().reset_index()
    lines = tbl.index + 2
    edges = pd.to_numeric(tbl["band_start"], errors="coerce")        # noqa: F821
    bad = lines[(~(edges % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: band_start must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(edges.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: band_start must be below 2**53 in size; it is not on "
                         f"line {bad}")
    keys = edges.astype("int64")
    bad = lines[(~(keys % 5 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: band_start must be a multiple of 5; it is not on line "
                         f"{bad}")
    faults = []
    for b in sorted(set(keys[keys.duplicated()])):
        faults.append(f"band_start {b} repeats on lines "
                      f"{lines[(keys == b).to_numpy()].tolist()}")
    held = sorted(set(keys))
    for a, b in zip(held, held[1:]):
        if b > a + 5:
            faults.append("no line holds " + (f"band_start {a + 5}" if b == a + 10 else
                                              f"band_start {a + 5} to {b - 5}"))
    if faults:
        raise ValueError(f"{name}: the bands must run five years apart, without a gap or "
                         f"a repeat; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["rate_per_100k"], errors="coerce")     # noqa: F821
    bad = lines[(~((rates >= 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate_per_100k must be a number, zero or more; it is "
                         f"not on line {bad}")
    return int(held[0])


def inc_band_last():
    """The last band *incidence_table.csv* holds, the 100+ open band as shipped, read once
    :func:`inc_band_first` has checked the table."""
    inc_band_first()
    return int(pd.to_numeric(incidence_table().index).max())         # noqa: F821


def sex_factor_age_first():
    """The first age *sex_factor_table.csv* gives a factor at, the table checked first.

    ``Projection.sex_factor`` asks it, with :func:`sex_factor_age_last`, before it reads
    the table, and interpolates between the two.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1: each ``age`` is a finite
    number, band midpoints by design, so not whole; no age appears twice; the table holds
    two ages or more, so that the line between the first and the last has a slope; and
    each ``f_male`` is a number from 0 to 2, where both sex limbs are rates.
    """
    name = sex_factor_file                                           # noqa: F821
    tbl = sex_factor_table().reset_index()
    lines = tbl.index + 2
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~((ages > -float("inf")) & (ages < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a finite number; it is not on line {bad}")
    faults = []
    for a in sorted(set(ages[ages.duplicated()])):
        faults.append(f"age {a} repeats on lines {lines[(ages == a).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each age must have one row; " + "; ".join(faults))
    if len(ages) < 2:
        raise ValueError(f"{name}: the table must hold two ages or more; it holds "
                         f"{len(ages)}")
    f = pd.to_numeric(tbl["f_male"], errors="coerce")                # noqa: F821
    bad = lines[(~((f >= 0) & (f <= 2))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: f_male must be a number from 0 to 2; it is not on line "
                         f"{bad}")
    return float(ages.min())


def sex_factor_age_last():
    """The last age *sex_factor_table.csv* gives a factor at, read once
    :func:`sex_factor_age_first` has checked the table."""
    sex_factor_age_first()
    return float(pd.to_numeric(sex_factor_table().index).max())     # noqa: F821


def inc_rate_max():
    """The largest annual incidence *incidence_table.csv* gives, over every band and both
    sex limbs, unloaded, the tables checked first.

    Each band's rate as ``Projection.inc_rate`` computes it, the band rate over 100,000
    times the sex limb at the band's midpoint, the sex factor clamped to 0 to 2 as
    ``Projection.sex_factor`` clamps it, and the larger of the two limbs.
    ``Projection.proj_len`` reads it to refuse a loading under which a month's incidence
    could pass 1.
    """
    inc_band_first()
    a0 = sex_factor_age_first()
    a1 = sex_factor_age_last()
    factors = sex_factor_table()
    f0 = float(factors.loc[a0, "f_male"])
    f1 = float(factors.loc[a1, "f_male"])
    peak = 0.0
    for band, rate in incidence_table()["rate_per_100k"].items():
        f = min(max(f0 + (f1 - f0) * (int(band) + 2.5 - a0) / (a1 - a0), 0.0), 2.0)
        peak = max(peak, float(rate) / 100000.0 * max(f, 2.0 - f))
    return peak


def survival_rates():
    """The 5年相対生存率 by sex, *survival_table.csv* checked first: a Series by sex.

    ``Projection.surv_5y`` reads the element of the point's sex.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1: each sex is
    M or F, and each appears once, both present; and each ``surv_5y`` is a number above 0
    and no more than 1, a survival ratio whose log the excess hazard is: above 1 the
    diagnosed lives' mortality would go below the never-diagnosed lives'.
    """
    name = survival_table_file                                       # noqa: F821
    tbl = survival_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    faults = []
    for s in ("M", "F"):
        held = lines[(tbl["sex"] == s).to_numpy()].tolist()
        if len(held) != 1:
            faults.append(f"sex {s} is on lines {held}")
    if faults:
        raise ValueError(f"{name}: each sex must have one row; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["surv_5y"], errors="coerce")           # noqa: F821
    bad = lines[(~((rates > 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: surv_5y must be a number above 0 and no more than 1; "
                         f"it is not on line {bad}")
    return pd.Series(rates.to_numpy(), index=tbl["sex"])             # noqa: F821


def hosp_stay_rows():
    """*hosp_stay_table.csv*, checked, for ``Projection.hosp_stay_days`` to read.

    The rules, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1: each ``basis`` is all_ages or age_band; each ``age_from`` is a whole
    number, read by its value, below ``2**53`` in size; no basis holds an ``age_from``
    twice, where the projection's read would depend on the file's order; and each
    ``days`` is a number, zero or more.  The rows are returned in the file's order, which
    the projection's read does not depend on, with ``age_from`` read as ints.
    """
    name = hosp_stay_file                                            # noqa: F821
    tbl = hosp_stay_table()
    lines = tbl.index + 2
    bad = lines[(~tbl["basis"].isin(["all_ages", "age_band"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: basis must be all_ages or age_band; it is not on line "
                         f"{bad}")
    ages = pd.to_numeric(tbl["age_from"], errors="coerce")           # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_from must be a whole number; it is not on line "
                         f"{bad}")
    bad = lines[(~(ages.abs() < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_from must be below 2**53 in size; it is not on "
                         f"line {bad}")
    ages = ages.astype("int64")
    pairs = pd.MultiIndex.from_arrays([tbl["basis"], ages])          # noqa: F821
    faults = []
    for b, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"basis {b}, age_from {a} is on lines "
                      f"{lines[((tbl['basis'] == b) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each basis and age_from must have one row; "
                         + "; ".join(faults))
    days = pd.to_numeric(tbl["days"], errors="coerce")               # noqa: F821
    bad = lines[(~((days >= 0) & (days < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: days must be a number, zero or more; it is not on line "
                         f"{bad}")
    return tbl.assign(age_from=ages, days=days)


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

locked_pipeline_file = "locked_pipeline_sec.csv"

mort_table_file = "mort_table.csv"

incidence_table_file = "incidence_table.csv"

sex_factor_file = "sex_factor_table.csv"

survival_table_file = "survival_table.csv"

lapse_table_file = "lapse_table.csv"

hosp_stay_file = "hosp_stay_table.csv"

future_horizon_mth = 120

state_sum_tol = 1e-10

pd = ("Module", "pandas")

np = ("Module", "numpy")
