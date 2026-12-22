# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.Cancer_KR_SEC.Projection` as ``data``. :mod:`~.Cancer_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/cancer/``, rather than data stored inside the model. The model folder therefore
holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a diff of
the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Cancer_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Seven of the tables are Cancer_KR_S's.** The mortality, incidence, tier share, tier,
survival, care and lapse tables are the files :mod:`~.Cancer_KR_S` reads, read here in
place by :mod:`~.Cancer_KR_S`'s own readers: one copy of each table serves both models, so
an edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own, and sits beside :mod:`~.Cancer_KR_S`'s ``model_point_table.csv``, which this
model never opens; so is the companion ``diag_cohorts_sec.csv``, the diagnosed cohorts of
each point in force by the months since their diagnosis.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

=======================  ================================  ==========================
Reference                Cells                             File
=======================  ================================  ==========================
model_point_file         model_point_table()               model_point_table_sec.csv
diag_cohorts_file        diag_cohorts()                    diag_cohorts_sec.csv
mort_table_file          mort_table()                      mort_table.csv
incidence_table_file     incidence_table()                 incidence_table.csv
tier_share_file          tier_share_table()                tier_share_table.csv
tier_table_file          tier_table()                      tier_table.csv
survival_table_file      survival_table()                  survival_table.csv
care_table_file          care_table()                      care_table.csv
lapse_table_file         lapse_table()                     lapse_table.csv
=======================  ================================  ==========================

**The model point table and the cohorts are checked as they are read.** Ten of the
table's columns are the in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, and the six scalars of a point's opening state; the cohorts
are the rest of it. :func:`model_point_table` refuses a table that lacks a column a formula
or a check reads, repeats a ``point_id``, holds a count, a duration or a state no policy can
have, or a policy to be issued more than ``future_horizon_mth`` months after the valuation
date, 120 as shipped: future new business is written over a stated horizon, so that no
frame runs longer than cover from issue plus that horizon. Set to 0, the Reference refuses
future new business altogether. It refuses, too, what :mod:`~.Cancer_KR_S` projects
without a word or meets only when a projection reaches it: a module flag that is not 0 or
1, which :mod:`~.Cancer_KR_S`'s ``int`` raises on unnamed at a blank, reads as off at 0.5
and doubles every diagnosis claim at 2; a code it does not know; an age, a term, a wait or a
감액기간 that is not a whole number, which ``int`` truncates, or that is off the contract's
menus, the 100세 계약해당일, 전기납, 10, 20 or 30년납, a 면책기간 of 0 or 3 months and a
감액기간 of 0, 12 or 24 months; a sum assured or a premium of 0 or less; and a 유사암 ratio
outside 0 to 1 (KRLIB-SEC-PLAN.md §6.5, *Decided* 7). :func:`diag_cohorts` refuses a lag a
point cannot hold and a state whose shares do not sum to 1. The checks run in turn, and the
first that fails raises, naming the missing column, the lines or every point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no formula reads, or that leave a gap the projection would read, naming the keys. A
value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it. :mod:`~.Cancer_KR_S` reads a blank
rate as NaN, which every flow would carry, and a lapse rate past 1 as a complex count, and
projects a negative excess hazard, which grows the diagnosed lives, with every check
passing (KRLIB-SEC-PLAN.md §6.5, *S's own defects met*). The check of each table is in the
cell a projection asks before it reads the table: :func:`mort_age_first`, beside
:func:`mort_age_last`, for the mortality table; :func:`incidence_grid` for the incidence
table; :func:`tier_share_grid` for the tier shares; :func:`tier_ladder` for the benefit
ladder; :func:`excess_hazards` for the survival table; :func:`care_rows` for the care
table; and :func:`lapse_rate_first` for the lapse table. The bounds ``Projection.proj_len``
states on the References read four of them: :func:`care_longest_stay`,
:func:`lapse_rate_max` and :func:`incidence_by_age`, and the mortality table's ages.

.. rubric:: The incidence basis is sourced, and the mortality basis is not

As in :mod:`~.Cancer_KR_S`: ``incidence_table.csv`` is **published data reproduced
verbatim**, 보험개발원's 「기타피부암 및 갑상선암 이외의 암 발생률」 grid by age and sex [R5]
[REG-R61], and ``mort_table.csv`` is a **[std] construction**, a Makeham reproducing the
국가데이터처 생명표's 2024 기대여명 at 40 and 65 [REG-R38], since the 제10회 경험생명표 is not
published in full [REG-R33] [REG-R34]. The four other files carry the standardizations, and
each says which in its ``provenance``: the tier decomposition, the post-diagnosis excess
hazard, the care intensities, which no Korean source publishes [R5], and the lapse level of
the FSS's prescribed 로그-선형 shape [REG-R27]. **This model is a mechanics demonstration,
not a pricing or reserving result.** To swap in a company basis, replace the CSVs with
same-schema files, or point the ``*_file`` References at different names, and clear the
cache; the change reaches :mod:`~.Cancer_KR_S` too, which reads the same files.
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
    following ``annuallife.TradLife_A``, so the model works from any checkout location.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  Ten columns are the in-force interface: ``policy_count`` and
    ``duration_mth``, the completed policy months at the valuation date, as in
    ``basiclife.BasicTerm_SE``, and the six scalars of a point's opening state, each
    :mod:`~.Cancer_KR_S`'s state entering the valuation month, a share of the policies in
    force or a value per policy in force: ``pols_healthy_init``, the share never diagnosed
    with an invasive cancer; ``pols_waived_ult_init`` and ``pols_minor_ult_init``, the two
    diagnosed states' ultimate buckets; ``similar_avail_init``, the 유사암 tier unused;
    ``av_pp_init``, the 계약자적립액; and ``premium_factor_init``, the 갱신 repricing so
    far.  The diagnosed cohorts of the first five select years are the companion,
    :func:`diag_cohorts`.  The rest are :mod:`~.Cancer_KR_S`'s, but ``pols_if_init``, which
    ``policy_count`` replaces, and ``row_kind``, ``source_policy_id``, ``source_mth`` and
    ``source_refs``, which record where the generator took each shipped row from and which
    no formula reads; ``note`` is a label no formula reads either.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months, which a compiled model would truncate as it is set (KRLIB-SEC-PLAN.md §4,
       after JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. each of ``hosp_module``, ``surg_module``, ``treat_module`` and ``diag_module`` is 0
       or 1.  :mod:`~.Cancer_KR_S` reads each with ``int``, which raises an unnamed
       ``ValueError`` at a blank, reads 0.5 as off and takes 2 as doubling the benefit;
    7. ``policy_id`` is text, which :mod:`~.Cancer_KR_S` reads with ``str``, so that a
       number would be its digits and a blank the label ``nan``; ``sex`` is M or F,
       ``chassis`` bi_gaengsin or gaengsin, ``waiver_trigger`` cancer_diag or none and
       ``cv_form`` mijigeup or pyojun;
    8. ``issue_age``, ``expiry_age``, ``pay_term_y``, ``wait_months`` and
       ``reduction_months`` are whole numbers, below ``2**53`` in size, which
       :mod:`~.Cancer_KR_S` reads with ``int``, so that 40.5 would be 40;
    9. each is on the contract's menu (``product-spec.md``): ``expiry_age`` 100, the 100세
       계약해당일; ``pay_term_y`` 0 (전기납), 10, 20 or 30; ``wait_months`` 0 or 3, the
       90-day 면책기간 or none on a 갱신계약; and ``reduction_months`` 0, 12 or 24, where
       :mod:`~.Cancer_KR_S` projects 110, -5, 1 or 90 without a word.  The issue age is
       held to its bounds by ``Projection.proj_len``, through References a variant can
       move;
    10. ``sum_assured`` and ``premium`` are numbers above 0, and ``similar_ratio`` a number
        from 0 to 1, a share of the 보험가입금액;
    11. the opening state is a number in its range: ``pols_healthy_init``,
        ``pols_waived_ult_init``, ``pols_minor_ult_init`` and ``similar_avail_init``, each
        from 0 to 1; ``av_pp_init``, won per policy, a number, zero or more, the account
        being floored at 0; and ``premium_factor_init`` above 0;
    12. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 1
        for the never-diagnosed share, the 유사암 tier and the repricing factor, 0 for the
        two ultimates and the account;
    13. ``premium_factor_init`` is 1 unless the chassis is gaengsin, the one chassis that
        reprices, and ``similar_avail_init`` is 1 where ``diag_module`` is 0: the 유사암
        benefit is a diagnosis benefit, never paid without the module, so
        :mod:`~.Cancer_KR_S` never uses the tier on such a point;
    14. the two ultimates are 0 before ``duration_mth`` reaches ``W + 61``, ``W`` the
        point's 면책기간, the shorter of its ``wait_months`` and the 일반암 tier's
        (:func:`tier_ladder`): no cohort can have left its fifth select year sooner.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    state = ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
             "similar_avail_init", "av_pp_init", "premium_factor_init")
    read = ("point_id", "policy_count", "duration_mth", *state, "policy_id", "sex",
            "issue_age", "expiry_age", "pay_term_y", "sum_assured", "premium", "chassis",
            "wait_months", "reduction_months", "similar_ratio", "hosp_module",
            "surg_module", "treat_module", "diag_module", "waiver_trigger", "cv_form")
    for column in read:
        if column not in table.columns:
            raise ValueError(f"{name} has no {column} column")
    table = table.set_index("point_id")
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
    if not horizon % 1 == 0:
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
    for column in ("hosp_module", "surg_module", "treat_module", "diag_module"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")), ("chassis", ("bi_gaengsin", "gaengsin")),
                          ("waiver_trigger", ("cancer_diag", "none")),
                          ("cv_form", ("mijigeup", "pyojun"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column in ("issue_age", "expiry_age", "pay_term_y", "wait_months",
                   "reduction_months"):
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
    for column, menu, what in (
            ("expiry_age", (100,), "100, the 100세 계약해당일"),
            ("pay_term_y", (0, 10, 20, 30), "0 (전기납), 10, 20 or 30 years"),
            ("wait_months", (0, 3), "0 or 3 months"),
            ("reduction_months", (0, 12, 24), "0, 12 or 24 months")):
        bad = table.index[~whole[column].isin(menu)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {what}, the contract's menu; it "
                             f"is not at point_id {bad}")
    for column in ("sum_assured", "premium"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above 0; it is not at "
                             f"point_id {bad}")
    v = pd.to_numeric(table["similar_ratio"], errors="coerce")       # noqa: F821
    bad = table.index[~((v >= 0) & (v <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: similar_ratio must be a number from 0 to 1; it is not "
                         f"at point_id {bad}")
    values = {}
    for column in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                   "similar_avail_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    v = pd.to_numeric(table["av_pp_init"], errors="coerce")          # noqa: F821
    bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a number, zero or more; it is not "
                         f"at point_id {bad}")
    values["av_pp_init"] = v
    v = pd.to_numeric(table["premium_factor_init"], errors="coerce")  # noqa: F821
    bad = table.index[~((v > 0) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be a number above 0; it is "
                         f"not at point_id {bad}")
    values["premium_factor_init"] = v
    issued = {"pols_healthy_init": 1, "similar_avail_init": 1, "premium_factor_init": 1}
    for column in state:
        value = issued.get(column, 0)
        bad = table.index[(months <= 0) & (values[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    bad = table.index[(table["chassis"] != "gaengsin")
                      & (values["premium_factor_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: premium_factor_init must be 1 unless the chassis is "
                         f"gaengsin; it is not at point_id {bad}")
    diag = pd.to_numeric(table["diag_module"], errors="coerce")      # noqa: F821
    bad = table.index[(diag == 0) & (values["similar_avail_init"] != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: similar_avail_init must be 1 where diag_module is 0, "
                         f"the 유사암 benefit never paid without the module; it is not at "
                         f"point_id {bad}")
    general = int(tier_ladder().loc["general", "wait_months"])
    waits = whole["wait_months"].clip(upper=general)
    early = months < waits + 61
    for column in ("pols_waived_ult_init", "pols_minor_ult_init"):
        bad = table.index[early & (values[column] != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 before duration_mth reaches "
                             f"the 면책기간 plus 61 months, when the first cohort leaves "
                             f"its fifth select year; it is not at point_id {bad}")
    return table


def diag_cohorts():
    """The diagnosed cohorts of each point in force, from *diag_cohorts_sec.csv*, checked.

    Indexed by ``point_id`` and ``lag``, both read by value as ints.  One row per month of
    diagnosis within the five select years before the valuation instant: ``lag`` ``l`` is
    the policy month ``l`` months before the valuation date in which a cohort was
    diagnosed, and ``pols_waived_init`` and ``pols_minor_init`` its 일반암 / 고액암 and its
    특정소액암 lives at the start of month 0, each carried there on its own buckets'
    survival, as shares of the policies in force, as ``pols_healthy_init`` is.  The cohort
    at ``lag`` is in select bucket ``ceil(lag / 12)``.  ``point_id`` is the only key to a
    point, and nothing else in the file names one.  A point holds a row for each lag from 1
    to ``min(60, duration_mth - W)``, every one, 0 or not, ``W`` its 면책기간, and a point
    not yet in force none, which ``Projection.proj_len`` checks.  The length, 60, is five
    select years of twelve months, fixed by :mod:`~.Cancer_KR_S`'s formulas; a cohort
    older than that is in the ultimate bucket, a scalar column of the point.

    The checks run over the whole file at once, by 7 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column, the lines, the header line 1,
    or the points:

    1. the four columns are present;
    2. each of ``point_id`` and ``lag`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``lag`` appear together twice;
    5. ``lag`` is from 1 to its point's ``min(60, duration_mth - W)``: no diagnosis falls in
       the 면책기간 or before issue, and a cohort older than 60 months is in the ultimate;
    6. ``pols_waived_init`` and ``pols_minor_init`` are each a number from 0 to 1, a share
       of the policies in force;
    7. on every point, ``pols_healthy_init``, its lags' two shares and the two ultimates
       sum to 1 within ``state_sum_tol``, 1e-10 as shipped, since the three states are
       every policy in force; or, on a point counting 0, to 0, every share 0: where
       :mod:`~.Cancer_KR_S` holds no life at the month a row is restated at, every life
       having died or lapsed, it holds none in any state, and its values per policy, the
       risk premium charged to the account and the 유사암 tier used, read that, where a
       split as at issue would charge a healthy policy's.  The tolerance must be a finite
       number, at which no sum could fail the rule, or every sum would.
    """
    name = diag_cohorts_file                                         # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "lag", "pols_waived_init", "pols_minor_init"):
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
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    general = int(tier_ladder().loc["general", "wait_months"])
    waits = pd.to_numeric(model_points["wait_months"],              # noqa: F821
                          errors="coerce").clip(upper=general)
    room = (months - waits).clip(upper=60)
    most = room.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["lag"] >= 1) & (keys["lag"] <= most))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lag must be from 1 to its point's min(60, duration_mth "
                         f"- W), W the 면책기간; it is not on line {bad}")
    shares = {}
    for column in ("pols_waived_init", "pols_minor_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = (table.index[~((v >= 0) & (v <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
        shares[column] = v
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    held = ((shares["pols_waived_init"] + shares["pols_minor_init"])
            .groupby(keys["point_id"]).sum()
            .reindex(model_points.index, fill_value=0.0))
    total = (pd.to_numeric(model_points["pols_healthy_init"], errors="coerce")  # noqa: F821
             + held
             + pd.to_numeric(model_points["pols_waived_ult_init"],  # noqa: F821
                             errors="coerce")
             + pd.to_numeric(model_points["pols_minor_ult_init"],   # noqa: F821
                             errors="coerce"))
    count = pd.to_numeric(model_points["policy_count"], errors="coerce")  # noqa: F821
    bad = model_points.index[~(((total - 1.0).abs() <= tol)
                               | ((count == 0.0) & (total == 0.0)))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_healthy_init, the point's pols_waived_init and "
                         f"pols_minor_init and the two ultimates must sum to 1 within "
                         f"{float(tol)!r}, or to 0 on a point counting 0; they do not at "
                         f"point_id {bad}")
    out = table.assign(point_id=keys["point_id"], lag=keys["lag"],
                       pols_waived_init=shares["pols_waived_init"],
                       pols_minor_init=shares["pols_minor_init"])
    return out.set_index(["point_id", "lag"]).sort_index()


def diag_cohorts_count():
    """The number of lags *diag_cohorts_sec.csv* holds for each point, a Series by
    ``point_id``, 0 where the file holds none.

    Read from :func:`diag_cohorts`, which checks the file first, refusing a lag that is not
    whole, a lag held twice and a lag outside 1 to its point's ``min(60, duration_mth -
    W)``.  So a point whose count is the number of lags it reads holds each of them once,
    lags 1 to the count, which ``Projection.proj_len`` asks.
    """
    held = diag_cohorts().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """The **[std]** all-cause mortality table by sex and age, from *mort_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    Makeham ``q(x) = 1 - exp(-(A + B c^(x+0.5)))`` whose two free parameters reproduce the
    국가데이터처 생명표's 2024 40세 and 65세 기대여명 exactly [REG-R38], **not** a copy of the
    제10회 경험생명표, which 보험개발원 does not publish in full [REG-R33] [REG-R34].  Ages 15
    to 100, the composite's issue-age range and its 100세 만기.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate`` asks it, and :func:`mort_age_last`, before it reads the
    table, so a table it cannot read is refused before any value of it is, and
    ``Projection.proj_len`` holds the two to every age of the contract.  The rules, each
    over the whole table, the first that fails raising ``ValueError`` and naming the lines,
    the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches.  Every
       fault is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.Cancer_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and
       below 0 it would add lives.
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
    first, last = int(kept.min()), int(kept.max())
    for s in ("M", "F"):
        group = ((tbl["sex"] == s) & (ages >= 0)).to_numpy()
        run = ages[group]
        for a in sorted(set(run[run.duplicated()])):
            faults.append(f"sex {s}, age {a} repeats on lines "
                          f"{lines[group & (ages == a).to_numpy()].tolist()}")
        spans, expected = [], first
        for a in sorted(set(run.tolist())):
            if a > expected:
                spans.append([expected, a - 1])
            expected = a + 1
        if expected <= last:
            spans.append([expected, last])
        for low, high in spans:
            faults.append(f"no line holds sex {s}, "
                          + (f"ages {low} to {high}" if high > low else f"age {low}"))
    if faults:
        raise ValueError(f"{name}: the ages of each sex must run from {first} to {last}, "
                         f"the table's first and last, one row an age, none below 0; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["mort_rate"], errors="coerce")         # noqa: F821
    bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table.  ``Projection.proj_len`` holds it at or
    past ``expiry_age_max``, so that ``Projection.mort_rate``'s clamp to it, kept from
    :mod:`~.Cancer_KR_S`, binds at no age a frame reads."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def incidence_table():
    """보험개발원 「기타피부암 및 갑상선암 이외의 암 발생률」, from *incidence_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`incidence_grid` checks the table.  The
    참조순보험요율 display in force from 2024-04-01, by age and sex, on the published
    ten-year grid [R5] [REG-R61]; the two rows above 80 are **[std]** extrapolations.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_table_file,                          # noqa: F821
        index_col=["sex", "age"])


def incidence_grid():
    """The incidence table, checked, indexed by ``sex`` and ``age`` in the order of its
    ages.

    ``Projection.inc_rate`` reads it, where :mod:`~.Cancer_KR_S` read
    :func:`incidence_table` in the file's order and took its first and last row as the
    grid's ends: held in the order of its ages, the table reads the same whatever the
    file's order, and as :mod:`~.Cancer_KR_S` reads the shipped one.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each holds at least one line, which a projection of that
       sex reads;
    2. each ``age`` is a whole number, read by its value, 0 or more, below ``2**53`` in
       size;
    3. no ``sex`` and ``age`` appear together twice;
    4. each ``inc_rate`` is a finite number above 0: the interpolation takes its logarithm,
       which :mod:`~.Cancer_KR_S` raised an unnamed ``math domain error`` on at 0 or below.
    """
    name = incidence_table_file                                      # noqa: F821
    tbl = incidence_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    absent = [s for s in ("M", "F") if not (tbl["sex"] == s).any()]
    if absent:
        raise ValueError(f"{name}: each sex must hold an age; no line holds sex "
                         f"{' or '.join(absent)}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~((ages >= 0) & (ages < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be 0 or more, below 2**53 in size; it is not "
                         f"on line {bad}")
    ages = ages.astype("int64")
    pairs = pd.MultiIndex.from_arrays([tbl["sex"], ages])            # noqa: F821
    faults = []
    for s, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"sex {s} age {a} is on line "
                      f"{lines[((tbl['sex'] == s) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex and age must have one row; "
                         + "; ".join(faults))
    rates = pd.to_numeric(tbl["inc_rate"], errors="coerce")          # noqa: F821
    bad = lines[(~((rates > 0) & (rates < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: inc_rate must be a finite number above 0; it is not on "
                         f"line {bad}")
    out = tbl.assign(age=ages, inc_rate=rates)
    return out.set_index(["sex", "age"]).sort_index()


def tier_share_table():
    """The **[std]** tier decomposition of the base incidence rate, by sex and age.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`tier_share_grid` checks the table.
    Three shares per row: ``minor_share``, the 특정소액암 tier's share of the base rate, its
    complement the 일반암 tier; ``high_share``, the 고액암 sub-share, which pays in addition;
    and ``similar_share``, 유사암 incidence as a ratio to the base rate, additive to it.
    Anchored at ages 20, 40, 60 and 80 and interpolated linearly in age.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / tier_share_file,                               # noqa: F821
        index_col=["sex", "age"])


def tier_share_grid():
    """The tier share table, checked, indexed by ``sex`` and ``age`` in the order of its
    ages.

    ``Projection.tier_share`` reads it, as ``Projection.inc_rate`` reads
    :func:`incidence_grid`.  The rules, the first that fails raising ``ValueError`` and
    naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each holds at least one line;
    2. each ``age`` is a whole number, read by its value, 0 or more, below ``2**53`` in
       size;
    3. no ``sex`` and ``age`` appear together twice;
    4. ``minor_share`` and ``high_share`` are each a number from 0 to 1, a share of the base
       rate, and ``similar_share`` a finite number, zero or more, a ratio to it, which may
       pass 1 where the 유사암 tier is the larger;
    5. ``high_share`` is at most ``1 - minor_share``: the 고액암 tier is a subset of the
       일반암 tier, which :mod:`~.Cancer_KR_S`'s ``check_tier_shares`` holds and fails
       otherwise (KRLIB-SEC-PLAN.md §6.5, *Decided* 4).  The additive rule, a 유사암 rate
       of 0 or more, is rule 4's.
    """
    name = tier_share_file                                           # noqa: F821
    tbl = tier_share_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    absent = [s for s in ("M", "F") if not (tbl["sex"] == s).any()]
    if absent:
        raise ValueError(f"{name}: each sex must hold an age; no line holds sex "
                         f"{' or '.join(absent)}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages % 1 == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number; it is not on line {bad}")
    bad = lines[(~((ages >= 0) & (ages < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be 0 or more, below 2**53 in size; it is not "
                         f"on line {bad}")
    ages = ages.astype("int64")
    pairs = pd.MultiIndex.from_arrays([tbl["sex"], ages])            # noqa: F821
    faults = []
    for s, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"sex {s} age {a} is on line "
                      f"{lines[((tbl['sex'] == s) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex and age must have one row; "
                         + "; ".join(faults))
    shares = {}
    for column in ("minor_share", "high_share"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
        shares[column] = v
    v = pd.to_numeric(tbl["similar_share"], errors="coerce")         # noqa: F821
    bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: similar_share must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    shares["similar_share"] = v
    bad = lines[(~(shares["high_share"] <= 1.0 - shares["minor_share"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: high_share must be at most 1 - minor_share, the 고액암 "
                         f"tier a subset of the 일반암 tier; it is not on line {bad}")
    out = tbl.assign(age=ages, **shares)
    return out.set_index(["sex", "age"]).sort_index()


def incidence_by_age():
    """The annual invasive incidence and the 유사암 ratio of each sex at every attained age,
    before ``Projection.inc_be_factor``: a DataFrame indexed by ``sex`` and ``age``, with
    columns ``inc_rate`` and ``similar_share``.

    Each value is computed as ``Projection.inc_rate`` and ``Projection.similar_share``
    compute it, the same expressions in the same order, on :func:`incidence_grid` and
    :func:`tier_share_grid`, at every whole age from the two tables' first age to their
    last: an age outside that span is read at its end by both, so these rows hold every
    value a frame can read.  ``Projection.proj_len`` reads them, over the ages of the
    contract, to bound ``inc_be_factor`` where a month's invasive or 유사암 incidence could
    pass 1, each path in its cell's own order, float for float (JPLIB-SEC-PLAN.md §4,
    *Decided at the review of M11*).
    """
    inc = incidence_grid()
    shares = tier_share_grid()
    first = min(inc.index.get_level_values("age").min(),
                shares.index.get_level_values("age").min())
    last = max(inc.index.get_level_values("age").max(),
               shares.index.get_level_values("age").max())
    rows = []
    for s in ("M", "F"):
        tbl = inc.loc[s]
        ages = list(tbl.index)
        sim = shares.loc[s]
        sim_ages = list(sim.index)
        for x in range(int(first), int(last) + 1):
            a = min(max(x, ages[0]), ages[-1])
            lo = max(g for g in ages if g <= a)
            hi = min(g for g in ages if g >= a)
            r_lo = float(tbl.loc[lo, "inc_rate"])
            if hi == lo:
                rate = r_lo
            else:
                r_hi = float(tbl.loc[hi, "inc_rate"])
                frac = (a - lo) / (hi - lo)
                rate = math.exp(math.log(r_lo) + frac * (                # noqa: F821
                    math.log(r_hi) - math.log(r_lo)))                # noqa: F821
            b = min(max(x, sim_ages[0]), sim_ages[-1])
            lo = max(g for g in sim_ages if g <= b)
            hi = min(g for g in sim_ages if g >= b)
            v_lo = float(sim.loc[lo, "similar_share"])
            if hi == lo:
                share = v_lo
            else:
                v_hi = float(sim.loc[hi, "similar_share"])
                share = v_lo + (v_hi - v_lo) * (b - lo) / (hi - lo)
            rows.append({"sex": s, "age": x, "inc_rate": rate, "similar_share": share})
    return pd.DataFrame(rows).set_index(["sex", "age"])              # noqa: F821


def tier_table():
    """The benefit ladder and each tier's own 면책기간, from *tier_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`tier_ladder` checks the table.  Four
    rows: ``high`` (고액암, 100% *in addition*), ``general`` (일반암, 100%), ``minor``
    (특정소액암, 60%) and ``similar`` (유사암, 20%) [S3 별표 1].  ``wait_months`` is 3 for
    the invasive tiers and **0** for 유사암, the product's two start dates;
    ``waives_premium``, which no formula reads, is 1 for 일반암 and 고액암 alone [S3
    제14조제1항] [S1 제9조제1항], the waiver being wired to them through ``pols_payer``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / tier_table_file, index_col="tier")             # noqa: F821


def tier_ladder():
    """The tier table, checked, indexed by ``tier``.

    ``Projection.benefit_ratio`` and ``Projection.tier_wait_months`` read it, where
    :mod:`~.Cancer_KR_S` read :func:`tier_table` in every call.  The rules, the first that
    fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``tier`` is high, general, minor or similar, and each of the four is on exactly
       one line, every fault named in one message;
    2. each ``benefit_ratio`` is a finite number, zero or more, a share of the 보험가입금액;
    3. each ``wait_months`` is a whole number, zero or more, below ``2**53`` in size, which
       :mod:`~.Cancer_KR_S` reads with ``int``.

    ``waives_premium`` is read by no formula and held to nothing; the similar row's
    ``benefit_ratio`` and the high and minor rows' ``wait_months`` are read by none either,
    and held all the same.
    """
    name = tier_table_file                                           # noqa: F821
    tbl = tier_table().reset_index()
    lines = tbl.index + 2
    tiers = ("high", "general", "minor", "similar")
    faults = []
    bad = lines[(~tbl["tier"].isin(tiers)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no tier")
    for tier in tiers:
        at = (tbl["tier"] == tier).to_numpy()
        if at.sum() != 1:
            faults.append(f"tier {tier} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the tiers must be high, general, minor and similar, one "
                         f"line each; " + "; ".join(faults))
    ratios = pd.to_numeric(tbl["benefit_ratio"], errors="coerce")    # noqa: F821
    bad = lines[(~((ratios >= 0) & (ratios < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: benefit_ratio must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    waits = pd.to_numeric(tbl["wait_months"], errors="coerce")       # noqa: F821
    bad = lines[(~((waits % 1 == 0) & (waits >= 0)
                   & (waits < 2.0 ** 53))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: wait_months must be a whole number, zero or more, below "
                         f"2**53 in size; it is not on line {bad}")
    out = tbl.assign(benefit_ratio=ratios, wait_months=waits)
    return out.set_index("tier")


def survival_table():
    """The **[std]** post-diagnosis excess hazard by sex, tier and select year.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`excess_hazards` checks the table.
    Indexed by ``sex``, ``tier`` and ``dur_year`` 1 to 5 with 6 standing for the ultimate,
    calibrated so that ``exp(-sum of the five annual hazards)`` reproduces the published
    2019-2023 5년 상대생존율 excluding thyroid, 남 65.9% / 여 74.0% [R1], for the general
    tier, and an [R1]-derived 87.1% / 88.8% for the 특정소액암 tier.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / survival_table_file,                           # noqa: F821
        index_col=["sex", "tier", "dur_year"])


def excess_hazards():
    """The survival table, checked, indexed by ``sex``, ``tier`` and ``dur_year``.

    ``Projection.excess_hazard`` reads it, where :mod:`~.Cancer_KR_S` read
    :func:`survival_table` in every call.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F and each ``tier`` general or minor, the two diagnosed states;
    2. each ``dur_year`` is a whole number from 1 to 6, the five select years and the
       ultimate, below ``2**53`` in size;
    3. each sex, tier and select year is on exactly one line, all 24 of them: a projection
       reads every one, and a gap would read as pandas' ``KeyError`` only where it reached
       it.  Every fault is named in one message;
    4. each ``excess_hazard`` is a finite number, zero or more: below 0 the diagnosed lives
       would grow, which :mod:`~.Cancer_KR_S` projects with every check passing.
    """
    name = survival_table_file                                       # noqa: F821
    tbl = survival_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    bad = lines[(~tbl["tier"].isin(["general", "minor"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: tier must be general or minor; it is not on line {bad}")
    years = pd.to_numeric(tbl["dur_year"], errors="coerce")          # noqa: F821
    bad = lines[(~((years % 1 == 0) & (years >= 1) & (years <= 6))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_year must be a whole number from 1 to 6; it is not "
                         f"on line {bad}")
    years = years.astype("int64")
    faults = []
    for s in ("M", "F"):
        for tier in ("general", "minor"):
            for k in range(1, 7):
                at = ((tbl["sex"] == s) & (tbl["tier"] == tier) & (years == k)).to_numpy()
                if at.sum() != 1:
                    faults.append(f"sex {s}, tier {tier}, dur_year {k} is on "
                                  f"{int(at.sum())} lines"
                                  + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each sex, tier and dur_year 1 to 6 must be on one line; "
                         + "; ".join(faults))
    hazards = pd.to_numeric(tbl["excess_hazard"], errors="coerce")   # noqa: F821
    bad = lines[(~((hazards >= 0) & (hazards < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: excess_hazard must be a finite number, zero or more; it "
                         f"is not on line {bad}")
    out = tbl.assign(dur_year=years, excess_hazard=hazards)
    return out.set_index(["sex", "tier", "dur_year"])


def care_table():
    """The **[std]** care intensities per diagnosed life, by select year since diagnosis.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`care_rows` checks the table.  Cancer
    admissions and mean days per admission, 관혈 and 비관혈 operations, and the annual hazard
    of the *first* qualifying 항암약물.방사선 treatment, by ``dur_year`` 1 to 5 with 6
    standing for the ultimate.  Every figure is a standardization [R5].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / care_table_file, index_col="dur_year")         # noqa: F821


def care_rows():
    """The care table, checked, indexed by ``dur_year``.

    ``Projection.claims``, ``Projection.claim_expenses``, ``Projection.treat_avail`` and
    ``Projection.treat_cum_pp`` read it, where :mod:`~.Cancer_KR_S` read
    :func:`care_table` in every call.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``dur_year`` is a whole number from 1 to 6, and each of the six is on exactly
       one line, every fault named in one message;
    2. each of ``hosp_adm_yr``, ``hosp_days_adm``, ``surg_open_yr``, ``surg_closed_yr`` and
       ``treat_hazard_yr`` is a finite number, zero or more: a frequency, a mean stay or a
       hazard;
    3. the ultimate's ``treat_hazard_yr``, ``dur_year`` 6, is 0: the 치료급여금 is
       「최초 1회한」 [S1] [S4] [S5], and a non-zero ultimate hazard lets its cumulative
       payment pass 1 on a long frame, which :mod:`~.Cancer_KR_S`'s ``check_treat_ledger``
       fails (KRLIB-SEC-PLAN.md §6.5, *Decided* 4).
    """
    name = care_table_file                                           # noqa: F821
    tbl = care_table().reset_index()
    lines = tbl.index + 2
    years = pd.to_numeric(tbl["dur_year"], errors="coerce")          # noqa: F821
    faults = []
    bad = lines[(~((years % 1 == 0) & (years >= 1) & (years <= 6))).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} hold no dur_year 1 to 6")
    for k in range(1, 7):
        at = (years == k).to_numpy()
        if at.sum() != 1:
            faults.append(f"dur_year {k} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: dur_year must be 1 to 6, one line each; "
                         + "; ".join(faults))
    values = {}
    for column in ("hosp_adm_yr", "hosp_days_adm", "surg_open_yr", "surg_closed_yr",
                   "treat_hazard_yr"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, zero or more; it "
                             f"is not on line {bad}")
        values[column] = v
    ultimate = (years == 6).to_numpy()
    bad = lines[ultimate & (values["treat_hazard_yr"] != 0).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: the ultimate's treat_hazard_yr, dur_year 6, must be 0, "
                         f"the once-only treatment benefit's cap; it is not on line {bad}")
    out = tbl.assign(dur_year=years.astype("int64"), **values)
    return out.set_index("dur_year")


def care_longest_stay():
    """The longest mean stay per admission *care_table.csv* gives, in days, the table
    checked first by :func:`care_rows`.  ``Projection.proj_len`` refuses a
    ``hosp_day_cap_days`` below it, where :mod:`~.Cancer_KR_S`'s ``check_hosp_cap``
    fails."""
    return float(care_rows()["hosp_days_adm"].max())


def lapse_table():
    """The three-segment **[std]** lapse basis, from *lapse_table.csv*.

    :mod:`~.Cancer_KR_S`'s reader, unchanged; :func:`lapse_rate_first` checks the table.
    ``first_year`` 4.6%, ``at_completion`` 0.1% and ``post_payment`` 0.8%, a 로그-선형
    model converging to 0.1% at 완납 with a 0.8% post-완납 ultimate [REG-R27].
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="segment")         # noqa: F821


def lapse_rate_first():
    """The lapse rate of the first policy year, ``first_year``, the table checked first.

    ``Projection.lapse_rate`` reads the curve's three rates from here,
    :func:`lapse_rate_completion` and :func:`lapse_rate_post`, each of which asks this
    cell first, so a table it cannot read is refused before any rate of it is read, where
    :mod:`~.Cancer_KR_S` read the three by ``.loc`` in every call.  The rules, the first
    that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``segment`` is first_year, at_completion or post_payment, and each of the three
       is on exactly one line, every fault named in one message;
    2. each ``lapse_rate`` is a number from 0 to 1, a probability: past 1 the monthly rate
       has no real value, which :mod:`~.Cancer_KR_S` meets as a ``TypeError``;
    3. ``first_year``'s rate is above 0: the log-linear curve divides by it
       (KRLIB-SEC-PLAN.md §6.5, *S's own defects met*).
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    segments = ("first_year", "at_completion", "post_payment")
    faults = []
    bad = lines[(~tbl["segment"].isin(segments)).to_numpy()].tolist()
    if bad:
        faults.append(f"lines {bad} name no segment")
    for s in segments:
        at = (tbl["segment"] == s).to_numpy()
        if at.sum() != 1:
            faults.append(f"segment {s} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: the segments must be first_year, at_completion and "
                         f"post_payment, one line each; " + "; ".join(faults))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    first = float(rates[(tbl["segment"] == "first_year").to_numpy()].iloc[0])
    if not first > 0:
        line = lines[(tbl["segment"] == "first_year").to_numpy()].tolist()
        raise ValueError(f"{name}: first_year's lapse_rate must be above 0, the log-linear "
                         f"curve's base, which it divides by; it is not on line {line}")
    return first


def lapse_rate_completion():
    """The lapse rate at 납입완료, ``at_completion``, the convergence point of the
    log-linear curve, read once :func:`lapse_rate_first` has checked the table."""
    lapse_rate_first()
    return float(lapse_table().loc["at_completion", "lapse_rate"])


def lapse_rate_post():
    """The post-완납 ultimate lapse rate, ``post_payment``, read once
    :func:`lapse_rate_first` has checked the table."""
    lapse_rate_first()
    return float(lapse_table().loc["post_payment", "lapse_rate"])


def lapse_rate_max():
    """The largest annual rate the lapse table's curve can give, the table checked first.

    ``Projection.lapse_rate`` gives the post-완납 rate past the 납입기간, and otherwise
    ``first (completion / first)^((y - 1) / (n - 1))``, whose exponent runs from 0 to 1
    over the paying years, so that its largest value is at one end, ``first`` at 0 or
    ``first (completion / first)`` at 1, as the cell computes each.  This is the largest of
    the three, each formed in the cell's own order, so that it is the largest value the
    curve can take, float for float (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*).
    ``Projection.proj_len`` reads it to refuse a ``lapse_canc_factor`` under which a
    diagnosed life's monthly lapse could pass 1.
    """
    first, completion = lapse_rate_first(), lapse_rate_completion()
    post = lapse_rate_post()
    return max(post, first * (completion / first) ** 0.0,
               first * (completion / first) ** 1.0)


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

diag_cohorts_file = "diag_cohorts_sec.csv"

mort_table_file = "mort_table.csv"

incidence_table_file = "incidence_table.csv"

tier_share_file = "tier_share_table.csv"

tier_table_file = "tier_table.csv"

survival_table_file = "survival_table.csv"

care_table_file = "care_table.csv"

lapse_table_file = "lapse_table.csv"

future_horizon_mth = 120

state_sum_tol = 1e-10

math = ("Module", "math")

pd = ("Module", "pandas")
