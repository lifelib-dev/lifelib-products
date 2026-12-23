# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.LTC_KR_SEC.Projection` as ``data``. :mod:`~.LTC_KR_SEC.Projection` is parameterized
by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its own cells cache;
if the readers lived there, every model point would re-read every file. Holding them in an
unparameterized Space reads each file once no matter how many policies are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/long_term_care/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's IOSpec
machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``LTC_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

**Seven of the tables are LTC_KR_S's.** The mortality, prevalence, grade share, incidence,
dementia, lapse and 계약자적립액 tables are the files :mod:`~.LTC_KR_S` reads, read here in
place by :mod:`~.LTC_KR_S`'s own readers: one copy of each table serves both models, so an
edit to one reaches both. The model point table, ``model_point_table_sec.csv``, is this
model's own, and sits beside :mod:`~.LTC_KR_S`'s ``model_point_table.csv``, which this model
never opens; so is the companion ``ann_cohorts_sec.csv``, the annuity cohorts of each point
in force by the months since their 진단확정일.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
ann_cohorts_file        ann_cohorts()                   ann_cohorts_sec.csv
mort_table_file         mort_table()                    mort_table.csv
prevalence_file         prevalence_table()              prevalence_table.csv
grade_share_file        grade_share_table()             grade_share_table.csv
incidence_file          incidence_table()               incidence_table.csv
dementia_file           dementia_table()                dementia_table.csv
lapse_table_file        lapse_table()                   lapse_table.csv
av_table_file           av_table()                      av_table.csv
======================  ==============================  ==========================

**The model point table and the cohorts are checked as they are read.** Ten of the table's
columns are the in-force interface: ``policy_count`` and ``duration_mth``, as in
``basiclife.BasicTerm_SE``, the four shares of a point's opening state and the three
columns of its basis fixed at issue; the annuity cohorts are the rest of it.
:func:`model_point_table` refuses a table that lacks a column a formula or a check reads,
repeats a ``point_id``, holds a count, a duration or a state no policy can have, or a policy
to be issued more than ``future_horizon_mth`` months after the valuation date, 120 as
shipped: future new business is written over a stated horizon, so that no frame runs longer
than cover from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.LTC_KR_S` projects without a word or meets only
when a projection reaches it: a flag that is not True or False, which
:mod:`~.LTC_KR_S`'s ``bool`` reads as on at a blank and at any text, ``"False"`` among it; a
code it does not know; an age, a term, a period or a window that is not a whole number,
which ``int`` truncates, or that leaves no cover; an amount below 0; and a basis the account
cannot run on (KRLIB-SEC-PLAN.md §6.6, *S's own defects met*, 3). :func:`ann_cohorts` refuses
a cohort a point cannot hold, a count no cohort can have, an amount the grade blend and the
감액 do not reach, and a sum of live lives the care compartment does not hold. The checks
run in turn, and the first that fails raises, naming the missing column, the lines or every
point that fails it.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``35.0`` is age 35, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, that name a
code no formula reads, or that leave a gap the projection would read, naming the keys. A
value that is blank, text, infinite or outside its range is refused, naming the file, the
column and its lines, whether or not a point reads it. :mod:`~.LTC_KR_S` reads a blank rate
as NaN, which every flow would carry, a lapse or mortality rate past 1 as a complex count,
a prevalence ceiling past 1 as a negative incidence, and divides by zero at a first-year
lapse rate, a disclosed incidence or a grade share of 0 (KRLIB-SEC-PLAN.md §6.6, *S's own
defects met*, 3). The check of each table is in the cell a projection asks before it reads
the table: :func:`mort_age_first`, beside :func:`mort_age_last`, for the mortality table;
:func:`prevalence_params` for the prevalence table; :func:`grade_shares` for the grade
shares; :func:`incidence_rates` for the disclosed incidence; :func:`dementia_params` for the
dementia table; :func:`lapse_params` for the lapse table; and :func:`av_anchors` for the
계약자적립액 progression.

.. rubric:: Every decrement here is a construction, and the reason is Korean

As in :mod:`~.LTC_KR_S`: **no Korean mortality table in this library is a published
table.** 경험생명표 is produced by 보험개발원 and is **not** released in full [REG-R33]
[REG-R34], so ``mort_table.csv`` is a **[std] Makeham-Gompertz construction** calibrated on
the published 65세 기대여명. The morbidity basis is public administrative data, split over
three files because it is three different things: the 연령별 인정률 prevalence and its
logistic [R4], the grade composition of certified lives by age band, and the one disclosed
long-term-care incidence rate [S1], used for its sub-65 gradient alone; ``dementia_table.csv``
carries the 2023 치매역학조사 prevalence for the optional rider [R7]. ``av_table.csv`` is the
one file whose numbers come from a carrier's own published figures [S2]. **This model is a
mechanics demonstration, not a pricing or reserving result.** To swap in a company basis,
replace the CSVs with same-schema files, or point the ``*_file`` References at different
names, and clear the cache; the change reaches :mod:`~.LTC_KR_S` too, which reads the same
files.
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
    ``basiclife.BasicTerm_SE``; the four shares of a point's opening state, each
    :mod:`~.LTC_KR_S`'s state entering the valuation month over its count in force,
    ``pols_healthy_init``, ``pols_light_init``, ``pols_care_init`` and ``pols_dem_init``;
    and the basis fixed at issue, ``prem_int_rate``, ``surr_chg_ratio`` and
    ``surr_chg_years``, each :mod:`~.LTC_KR_S`'s Reference of the name on every generated
    row.  The annuity cohorts are the companion, :func:`ann_cohorts`.  The rest are
    :mod:`~.LTC_KR_S`'s, but ``pols_if_init``, which ``policy_count`` replaces, and
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which record where the generator
    took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` among them;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for a
       policy in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no policy is issued more than ``future_horizon_mth`` months after the valuation date,
       so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes no
       future new business, and the message says so; a negative horizon is itself refused,
       and so is one that is not a finite number, at which no comparison would hold, or the
       message's ``int()`` raise, and one that is not a whole number of months, which a
       compiled model would truncate as it is set (KRLIB-SEC-PLAN.md §4, after
       JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. ``annuity_on`` and ``dementia_rider`` are each True or False, the text of either
       read as itself, where :mod:`~.LTC_KR_S`'s ``bool`` reads a blank as on and any text,
       ``"False"`` among it, as on too, so that one bad cell, which makes pandas read the
       whole column as text, would switch the module on for every point without a word;
    7. ``policy_id`` is text, which :mod:`~.LTC_KR_S` reads with ``str``, so that a number
       would be its digits and a blank the label ``nan``; ``sex`` is M or F,
       ``benefit_grade`` g1 to g6, ``cv_form`` mijigeup, half_during or pyojun,
       ``lapse_form`` mujihae or pyojun, and ``prem_mode`` monthly, the one mode the
       contract writes here and the one :mod:`~.LTC_KR_S` projects whatever the column
       says;
    8. ``issue_age``, ``term_age``, ``prem_period_years``, ``annuity_max_mths``,
       ``annuity_guar_mths``, ``wait_mths``, ``red_mths`` and ``surr_chg_years`` are whole
       numbers, below ``2**53`` in size, which :mod:`~.LTC_KR_S` reads with ``int``, so that
       40.5 would be 40;
    9. ``term_age`` is above ``issue_age``: at it :mod:`~.LTC_KR_S` projects one row whose
       checks pass vacuously;
    10. ``prem_period_years`` is 1 or more, at most the years of cover, ``term_age -
        issue_age``, where :mod:`~.LTC_KR_S` divides by zero at 0 and charges premium to
        the 만기 past the cover; and ``wait_mths``, ``red_mths`` and ``surr_chg_years`` are
        0 or more, ranges rather than menus (KRLIB-SEC-PLAN.md §6.6, *Decided* 7).  The
        issue age, the term and the 간병연금's cap and guarantee are held to the contract by
        ``Projection.proj_len``, through References a variant can move;
    11. ``lump_amount``, ``annuity_high``, ``annuity_low``, ``dementia_amount`` and
        ``premium`` are numbers, 0 or more; ``uw_loading`` a number, 1 or more, where a
        negative loading failed :mod:`~.LTC_KR_S`'s ``check_cv_form``; ``surr_chg_ratio`` a
        number, 0 or more; and ``prem_int_rate`` a number at most 1, a domain chosen, at
        which the monthly rate ``(1 + i)^(1/12) - 1``, computed as the account computes it,
        is above 0: :mod:`~.LTC_KR_S` divides by it, by zero at a rate of 0 and at one so
        small that ``1 + i`` rounds to 1;
    12. each opening share, ``pols_healthy_init``, ``pols_light_init``,
        ``pols_care_init`` and ``pols_dem_init``, is a number from 0 to 1;
    13. a policy not yet in force, ``duration_mth`` 0 or less, holds the issue values: 1
        for the healthy share, 0 for the light and care shares and the rider's ledger;
    14. the three compartments sum to 1 within ``state_sum_tol``, 1e-10 as shipped, since
        they are every policy in force.  The tolerance must be a finite number, at which no
        sum could fail the rule, or every sum would;
    15. the care share is 0 at a ``duration_mth`` of ``wait_mths`` or less, no
        certification paying before the 보장개시일; the light share 0 on a ``g6`` point,
        whose gate leaves no light state, :func:`grade_shares` holding its share at 1; and
        the rider's ledger 0 without the rider, which :mod:`~.LTC_KR_S` tracks no ledger
        for.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    shares = ("pols_healthy_init", "pols_light_init", "pols_care_init", "pols_dem_init")
    read = ("point_id", "policy_count", "duration_mth", *shares, "prem_int_rate",
            "surr_chg_ratio", "surr_chg_years", "policy_id", "issue_age", "sex",
            "term_age", "prem_period_years", "benefit_grade", "lump_amount", "annuity_on",
            "annuity_high", "annuity_low", "annuity_max_mths", "annuity_guar_mths",
            "dementia_rider", "dementia_amount", "wait_mths", "red_mths", "cv_form",
            "lapse_form", "uw_loading", "premium", "prem_mode")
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
    flags = {}
    for column in ("annuity_on", "dementia_rider"):
        v = table[column].map(lambda x: bool(x) if type(x).__name__ == "bool"
                              else {"True": True, "False": False}.get(x)
                              if isinstance(x, str) else None)
        bad = table.index[v.isna()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be True or False; it is not at "
                             f"point_id {bad}")
        flags[column] = v.astype(bool)
    text = table["policy_id"].map(lambda v: isinstance(v, str))
    bad = table.index[~text.astype(bool)].tolist()
    if bad:
        raise ValueError(f"{name}: policy_id must be text; it is not at point_id {bad}")
    for column, codes in (("sex", ("M", "F")),
                          ("benefit_grade", ("g1", "g2", "g3", "g4", "g5", "g6")),
                          ("cv_form", ("mijigeup", "half_during", "pyojun")),
                          ("lapse_form", ("mujihae", "pyojun")),
                          ("prem_mode", ("monthly",))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    whole = {}
    for column in ("issue_age", "term_age", "prem_period_years", "annuity_max_mths",
                   "annuity_guar_mths", "wait_mths", "red_mths", "surr_chg_years"):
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
    bad = table.index[~(whole["term_age"] > whole["issue_age"])].tolist()
    if bad:
        raise ValueError(f"{name}: term_age must be above issue_age, which leaves no cover "
                         f"at or below it; it is not at point_id {bad}")
    years = whole["term_age"] - whole["issue_age"]
    bad = table.index[~((whole["prem_period_years"] >= 1)
                        & (whole["prem_period_years"] <= years))].tolist()
    if bad:
        raise ValueError(f"{name}: prem_period_years must be 1 or more, at most the years "
                         f"of cover, term_age - issue_age; it is not at point_id {bad}")
    for column in ("wait_mths", "red_mths", "surr_chg_years"):
        bad = table.index[~(whole[column] >= 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or more; it is not at point_id "
                             f"{bad}")
    for column in ("lump_amount", "annuity_high", "annuity_low", "dementia_amount",
                   "premium", "surr_chg_ratio"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not at "
                             f"point_id {bad}")
    v = pd.to_numeric(table["uw_loading"], errors="coerce")          # noqa: F821
    bad = table.index[~((v >= 1) & (v < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: uw_loading must be a number, 1 or more; it is not at "
                         f"point_id {bad}")
    v = pd.to_numeric(table["prem_int_rate"], errors="coerce")       # noqa: F821
    j = v.map(lambda r: (1.0 + r) ** (1.0 / 12.0) - 1.0 if 0 < r <= 1 else 0.0)
    bad = table.index[~(j > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: prem_int_rate must be a number at most 1 at which the "
                         f"monthly rate, (1 + i)^(1/12) - 1, the account's divisor, is "
                         f"above 0; it is not at point_id {bad}")
    values = {}
    for column in shares:
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v <= 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"at point_id {bad}")
        values[column] = v
    issued = {"pols_healthy_init": 1}
    for column in shares:
        value = issued.get(column, 0)
        bad = table.index[(months <= 0) & (values[column] != value)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {value} on a policy not yet in "
                             f"force, duration_mth 0 or less; it is not at point_id {bad}")
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    total = ((values["pols_healthy_init"] + values["pols_light_init"])
             + values["pols_care_init"])
    bad = table.index[~((total - 1.0).abs() <= tol)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_healthy_init, pols_light_init and pols_care_init "
                         f"must sum to 1 within {float(tol)!r}; they do not at point_id "
                         f"{bad}")
    bad = table.index[(months <= whole["wait_mths"])
                      & (values["pols_care_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_care_init must be 0 at a duration_mth of wait_mths "
                         f"or less, no certification paying before the 보장개시일; it is "
                         f"not at point_id {bad}")
    bad = table.index[(table["benefit_grade"] == "g6")
                      & (values["pols_light_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_light_init must be 0 on a g6 point, whose gate "
                         f"leaves no light state; it is not at point_id {bad}")
    bad = table.index[~flags["dementia_rider"] & (values["pols_dem_init"] != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: pols_dem_init must be 0 without the rider; it is not "
                         f"at point_id {bad}")
    return table.assign(annuity_on=flags["annuity_on"],
                        dementia_rider=flags["dementia_rider"])


def ann_cohorts():
    """The annuity cohorts of each point in force, from *ann_cohorts_sec.csv*, checked.

    Indexed by ``point_id`` and ``z``, both read by value as ints.  One row per month of
    certification whose cohort is still in payment at the valuation instant: ``z`` is the
    months since the cohort's 진단확정일 then, and the three columns are, each of the cohort
    certified in policy month ``d - z``: ``ann_live_init``, its lives alive in care at the
    instant, and ``ann_paid_init``, the lives its block of instalments under way is paid on,
    each **counted as the policies are**, a count beside ``policy_count`` and never a ratio
    to it (KRLIB-SEC-PLAN.md §9 item 13); and ``ann_amount_init``, its monthly 간병연금,
    frozen at certification.  ``point_id`` is the only key to a point, and nothing else in
    the file names one.  A point in force with the 간병연금 attached holds a row for each
    ``z`` from 1 to ``min(annuity_max_mths - 1, duration_mth - wait_mths)``, every one, 0 or
    not, and every other point none, which ``Projection.proj_len`` checks.

    The checks run over the whole file at once, by 8 rules in turn, and the first that
    fails raises ``ValueError``, naming the missing column, the lines, the header line 1,
    or the points:

    1. the five columns are present;
    2. each of ``point_id`` and ``z`` is a whole number, below ``2**53`` in size;
    3. each ``point_id`` is a point of :func:`model_point_table`;
    4. no ``point_id`` and ``z`` appear together twice;
    5. ``z`` is from 1 to its point's window, ``min(annuity_max_mths - 1, duration_mth -
       wait_mths)`` on a point in force with the annuity, 0 on any other: a cohort
       certified at or before the 보장개시일 voided its cover, and one ``annuity_max_mths``
       months or more past its 진단확정일 took its last instalment before month 0;
    6. ``ann_live_init`` is a number, 0 or more, and ``ann_amount_init`` a number from 0 to
       its point's larger annuity, ``max(annuity_high, annuity_low)``, the grade blend
       times a 감액 factor of at most 1, within ``2**-51`` of it: on a g1 point the blend
       divides the share it multiplied by, which rounds an amount to a float above the
       annuity, one ulp above it on the shipped tables.  On a cohort certified at or
       after the point's ``red_mths``, ``duration_mth - z`` at least it, the 감액 factor is
       exactly 1 and the blend a weighted mean of the two annuities, so the amount is at
       least the smaller annuity, ``min(annuity_high, annuity_low)``, within ``2**-51`` of
       it, the blend's rounding the other way, whatever grade table or References struck it
       (KRLIB-SEC-PLAN.md §6.6, M13's review, finding 1); inside the 감액기간 the factor runs
       from 0 to 1 over the References' domains, and 0 stays the bound;
    7. ``ann_paid_init`` is blank exactly where it is read nowhere, at a ``z`` that is a
       whole number of years at or past ``annuity_guar_mths``, whose survival test is the
       valuation month's event, made on the live lives (§6.6, *Decided* 3), and elsewhere a
       number at least ``ann_live_init``: deaths since the last test, or inside the
       guarantee, do not stop the block;
    8. on every point, the cohorts' live lives sum to at most its care lives,
       ``policy_count x pols_care_init``, within ``state_sum_tol`` times ``max(policy_count,
       1)``, and on a point with the annuity to them where every cohort certified since
       cover attached is still in the window, ``duration_mth - wait_mths`` at most
       ``annuity_max_mths - 1``: the care state is absorbing and the window is not.
    """
    name = ann_cohorts_file                                          # noqa: F821
    points = model_point_file                                        # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    for column in ("point_id", "z", "ann_live_init", "ann_paid_init", "ann_amount_init"):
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
    for p, k in sorted(set(pairs[pairs.duplicated()])):
        lines = (table.index[(keys["point_id"] == p) & (keys["z"] == k)] + 2).tolist()
        faults.append(f"point_id {p} z {k} is on line {lines}")
    if faults:
        raise ValueError(f"{name}: each point_id and z must have one row; "
                         + "; ".join(faults))
    months = pd.to_numeric(model_points["duration_mth"], errors="coerce")  # noqa: F821
    caps = pd.to_numeric(model_points["annuity_max_mths"], errors="coerce")  # noqa: F821
    waits = pd.to_numeric(model_points["wait_mths"], errors="coerce")  # noqa: F821
    window = (months - waits).clip(upper=caps - 1).clip(lower=0)
    window = window.where((months > 0) & model_points["annuity_on"], 0)
    most = window.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((keys["z"] >= 1) & (keys["z"] <= most))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: z must be from 1 to its point's min(annuity_max_mths - "
                         f"1, duration_mth - wait_mths) on a point in force with the "
                         f"annuity, and none on another; it is not on line {bad}")
    live = pd.to_numeric(table["ann_live_init"], errors="coerce")    # noqa: F821
    bad = (table.index[~((live >= 0) & (live < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_live_init must be a number, 0 or more; it is not on "
                         f"line {bad}")
    amount = pd.to_numeric(table["ann_amount_init"], errors="coerce")  # noqa: F821
    top = pd.concat([pd.to_numeric(model_points["annuity_high"], errors="coerce"),  # noqa: F821
                     pd.to_numeric(model_points["annuity_low"], errors="coerce")],  # noqa: F821
                    axis=1).max(axis=1)
    most_amount = (top * (1.0 + 2.0 ** -51)).reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[~((amount >= 0) & (amount <= most_amount))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_amount_init must be a number from 0 to its point's "
                         f"max(annuity_high, annuity_low), within 2**-51 of it, the rounding "
                         f"of the grade blend; it is not on line {bad}")
    least = pd.concat([pd.to_numeric(model_points[c], errors="coerce")  # noqa: F821
                       for c in ("annuity_high", "annuity_low")], axis=1).min(axis=1)
    least_amount = (least * (1.0 - 2.0 ** -51)).reindex(
        keys["point_id"].to_numpy()).to_numpy()
    reds = pd.to_numeric(model_points["red_mths"], errors="coerce")  # noqa: F821
    certified = months.reindex(keys["point_id"].to_numpy()).to_numpy() - keys["z"].to_numpy()
    past = certified >= reds.reindex(keys["point_id"].to_numpy()).to_numpy()
    bad = (table.index[past & ~(amount >= least_amount)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_amount_init must be at least its point's "
                         f"min(annuity_high, annuity_low), within 2**-51 of it, on a cohort "
                         f"certified at or after red_mths, whose 감액 factor is 1; it is not "
                         f"on line {bad}")
    guars = pd.to_numeric(model_points["annuity_guar_mths"], errors="coerce")  # noqa: F821
    guar = guars.reindex(keys["point_id"].to_numpy()).to_numpy()
    tested = ((keys["z"] % 12 == 0) & (keys["z"] >= guar)).to_numpy()
    raw = table["ann_paid_init"]
    blank = raw.isna().to_numpy()
    bad = (table.index[tested & ~blank] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_paid_init must be blank at a z that is a whole "
                         f"number of years at or past annuity_guar_mths, its survival test "
                         f"the valuation month's event; it is not on line {bad}")
    paid = pd.to_numeric(raw, errors="coerce")                       # noqa: F821
    bad = (table.index[~tested & ~((paid >= live) & (paid < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: ann_paid_init must be a number, at least ann_live_init, "
                         f"wherever it is read; it is not on line {bad}")
    tol = state_sum_tol                                              # noqa: F821
    if not tol - tol == 0.0:
        raise ValueError(f"state_sum_tol must be a finite number, not {float(tol)}")
    held = live.groupby(keys["point_id"]).sum().reindex(model_points.index,
                                                       fill_value=0.0)
    counts = pd.to_numeric(model_points["policy_count"], errors="coerce")  # noqa: F821
    care = counts * pd.to_numeric(model_points["pols_care_init"],    # noqa: F821
                                  errors="coerce")
    room = tol * counts.clip(lower=1.0)
    whole_window = ((months > 0) & model_points["annuity_on"]
                    & (months - waits <= caps - 1))
    bad = model_points.index[~((held - care <= room)
                               & (~whole_window | ((held - care).abs() <= room)))].tolist()
    if bad:
        raise ValueError(f"{name}: the cohorts' ann_live_init must sum to at most the care "
                         f"lives, policy_count x pols_care_init, within state_sum_tol "
                         f"times max(policy_count, 1), and to them where every cohort "
                         f"since cover attached is in the window; they do not at point_id "
                         f"{bad}")
    out = table.assign(point_id=keys["point_id"], z=keys["z"], ann_live_init=live,
                       ann_paid_init=paid, ann_amount_init=amount)
    return out.set_index(["point_id", "z"]).sort_index()


def ann_cohorts_count():
    """The number of cohorts *ann_cohorts_sec.csv* holds for each point, a Series by
    ``point_id``, 0 where the file holds none.

    Read from :func:`ann_cohorts`, which checks the file first, refusing a ``z`` that is not
    whole, one held twice and one outside 1 to its point's window.  So a point whose count
    is the number of cohorts it reads holds each of them once, ``z`` 1 to the count, which
    ``Projection.proj_len`` asks.
    """
    held = ann_cohorts().groupby(level="point_id").size()
    return held.reindex(model_point_table().index, fill_value=0)


def mort_table():
    """Healthy-life annual mortality by sex and 만나이, from *mort_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`mort_age_first` checks the table.  A
    **[std] Makeham-Gompertz construction** whose one calibration anchor per sex is the
    published 제10회 경험생명표 65세 기대여명 [REG-R33].  The largest age present is 120,
    where ``mort_rate`` is 1.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / mort_table_file,                               # noqa: F821
        index_col=["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` asks it before it reads the table, and
    ``Projection.proj_len`` holds it and :func:`mort_age_last` to every age of the
    contract.  The rules, each over the whole table, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each age is a whole number, read by its value, so ``35.0`` is 35, below ``2**53`` in
       size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a policy reaches.  Every
       fault is named in one message: an age below 0 and an age a sex repeats each with its
       lines, and each span of ages a sex lacks, found from the ages it holds, so that a
       stray age far past the others is named at once;
    4. each ``mort_rate`` is a number from 0 to 1, a probability: past 1
       :mod:`~.LTC_KR_S`'s monthly rate ``1 - (1 - q)^(1/12)`` has no real value, and below
       0 it would add lives.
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
    past ``term_age_max``, so that :mod:`~.LTC_KR_S`'s clamp to 120 reads an age the table
    holds at every age a frame reads."""
    mort_age_first()
    ages = pd.to_numeric(mort_table().reset_index()["age"], errors="coerce")  # noqa: F821
    return int(ages.max())


def prevalence_table():
    """The certification-prevalence parameters by sex, from *prevalence_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`prevalence_params` checks the table.  Five
    sourced 인정률 anchors per sex, the 2024 연령별 인정률 of the 노인장기요양보험 통계연보
    [R4], and the three parameters of the logistic **[std]** fitted through them,
    ``prev_ceil``, ``prev_beta`` and ``prev_x_mid``.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / prevalence_file, index_col=["sex", "param"])   # noqa: F821


def prevalence_params():
    """The prevalence table, checked, indexed by ``sex`` and ``param``.

    ``Projection.prev_param`` reads it, where :mod:`~.LTC_KR_S` read
    :func:`prevalence_table` unchecked.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F;
    2. no ``sex`` and ``param`` appear together twice;
    3. each sex holds ``prev_ceil``, ``prev_beta`` and ``prev_x_mid``, the three the
       logistic reads;
    4. each ``value`` is a finite number, the anchors among them;
    5. each ``prev_ceil`` is above 0 and at most 1: the prevalence slope divides by it, and
       past 1 the prevalence could pass 1, where :mod:`~.LTC_KR_S`'s incidence turns
       negative with every check passing.
    """
    name = prevalence_file                                           # noqa: F821
    tbl = prevalence_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([tbl["sex"], tbl["param"]])    # noqa: F821
    faults = []
    for s, p in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"sex {s} param {p} is on line "
                      f"{lines[((tbl['sex'] == s) & (tbl['param'] == p)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each sex and param must have one row; "
                         + "; ".join(faults))
    absent = [f"{s} {p}" for s in ("M", "F")
              for p in ("prev_ceil", "prev_beta", "prev_x_mid")
              if not ((tbl["sex"] == s) & (tbl["param"] == p)).any()]
    if absent:
        raise ValueError(f"{name}: each sex must hold prev_ceil, prev_beta and prev_x_mid; "
                         f"no line holds {absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~(values - values == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number; it is not on line {bad}")
    ceil = (tbl["param"] == "prev_ceil").to_numpy()
    bad = lines[ceil & (~((values > 0) & (values <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: prev_ceil must be above 0 and at most 1; it is not on "
                         f"line {bad}")
    return tbl.assign(value=values).set_index(["sex", "param"])


def grade_share_table():
    """The grade composition of certified lives by age band, from *grade_share_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`grade_shares` checks the table.
    ``share_ge`` is the share of all certified lives at that 장기요양등급 **or above** [R4],
    indexed by age because the severe share is **U-shaped**.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / grade_share_file, index_col=["grade", "age"])  # noqa: F821


def grade_shares():
    """The grade share table, checked, indexed by ``grade`` and ``age``.

    ``Projection.share_ge_at`` and ``Projection.share_slope_at`` read it.  The rules, the
    first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``grade`` is g1 to g6;
    2. each ``age`` is a finite number, read by its value;
    3. no ``grade`` and ``age`` appear together twice;
    4. the six grades hold the same ages, the bands', so that the shares interpolate
       between the same points;
    5. each ``share_ge`` is a number above 0 and at most 1: the 간병연금's blend divides by
       the share at the gate, where :mod:`~.LTC_KR_S` divided by zero;
    6. at each age the shares are cumulative from the top, g1 at most g2, through g6, and
       g6 is 1, every certified life at 인지지원등급 or above: the blend of the two amounts
       is then a weighted mean of them, and a ``g6`` gate leaves no light state.
    """
    name = grade_share_file                                          # noqa: F821
    tbl = grade_share_table().reset_index()
    lines = tbl.index + 2
    grades = ("g1", "g2", "g3", "g4", "g5", "g6")
    bad = lines[(~tbl["grade"].isin(grades)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: grade must be g1 to g6; it is not on line {bad}")
    ages = pd.to_numeric(tbl["age"], errors="coerce")                # noqa: F821
    bad = lines[(~(ages - ages == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age must be a finite number; it is not on line {bad}")
    pairs = pd.MultiIndex.from_arrays([tbl["grade"], ages])          # noqa: F821
    faults = []
    for g, a in sorted(set(pairs[pairs.duplicated()])):
        faults.append(f"grade {g} age {a!r} is on line "
                      f"{lines[((tbl['grade'] == g) & (ages == a)).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each grade and age must have one row; "
                         + "; ".join(faults))
    bands = sorted(set(ages.tolist()))
    faults = []
    for g in grades:
        held = set(ages[(tbl["grade"] == g).to_numpy()].tolist())
        lacks = [a for a in bands if a not in held]
        if lacks:
            faults.append(f"no line holds grade {g} at age {lacks}")
    if faults:
        raise ValueError(f"{name}: each grade must hold every band's age, {bands}; "
                         + "; ".join(faults))
    shares = pd.to_numeric(tbl["share_ge"], errors="coerce")         # noqa: F821
    bad = lines[(~((shares > 0) & (shares <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: share_ge must be a number above 0 and at most 1; it is "
                         f"not on line {bad}")
    grid = (tbl.assign(age=ages, share_ge=shares)
            .pivot(index="age", columns="grade", values="share_ge"))
    faults = []
    for a, row in grid.iterrows():
        for lower, upper in zip(grades[:-1], grades[1:]):
            if not row[lower] <= row[upper]:
                faults.append(f"age {float(a)!r}: {lower} {float(row[lower])!r} above "
                              f"{upper} {float(row[upper])!r}")
        if not row["g6"] == 1:
            faults.append(f"age {float(a)!r}: g6 {float(row['g6'])!r} not 1")
    if faults:
        raise ValueError(f"{name}: share_ge must be cumulative from the top at each age, g1 "
                         f"at most g2 through g6, and g6 1; " + "; ".join(faults))
    return tbl.assign(age=ages, share_ge=shares).set_index(["grade", "age"])


def incidence_table():
    """The one disclosed Korean long-term-care incidence basis, from *incidence_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`incidence_rates` checks the table.  One
    carrier's 예정위험률 -- 요양(1등급) and 요양(2등급) 발생률 at 만나이 40, 50 and 60 by
    sex [S1] -- read for its sub-65 age gradient and sex ratio, never as the level.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / incidence_file, index_col=["sex", "age"])      # noqa: F821


def incidence_rates():
    """The disclosed incidence table, checked, indexed by ``sex`` and ``age``.

    ``Projection.sub65_gradient`` and ``Projection.disclosed_inc_at`` read it.  The rules,
    the first that fails raising ``ValueError`` and naming the lines, the header line 1:

    1. each ``sex`` is M or F, and each holds at least two ages, which the gradient spans;
    2. each ``age`` is a whole number, read by its value, 0 or more, below ``2**53`` in
       size;
    3. no ``sex`` and ``age`` appear together twice;
    4. ``rate_g1`` and ``rate_g2`` are each a finite number, 0 or more, and their sum, the
       combined rate, above 0: the gradient takes its logarithm, where :mod:`~.LTC_KR_S`
       divided by zero.
    """
    name = incidence_file                                            # noqa: F821
    tbl = incidence_table().reset_index()
    lines = tbl.index + 2
    bad = lines[(~tbl["sex"].isin(["M", "F"])).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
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
    short = [s for s in ("M", "F") if (tbl["sex"] == s).sum() < 2]
    if short:
        raise ValueError(f"{name}: each sex must hold two ages or more, which the sub-65 "
                         f"gradient spans; sex {' and '.join(short)} does not")
    rates = {}
    for column in ("rate_g1", "rate_g2"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a finite number, 0 or more; it is "
                             f"not on line {bad}")
        rates[column] = v
    bad = lines[(~(rates["rate_g1"] + rates["rate_g2"] > 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate_g1 and rate_g2 must sum to a rate above 0; they do "
                         f"not on line {bad}")
    out = tbl.assign(age=ages, rate_g1=rates["rate_g1"], rate_g2=rates["rate_g2"])
    return out.set_index(["sex", "age"])


def dementia_table():
    """The dementia-prevalence parameters of the optional rider, from *dementia_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`dementia_params` checks the table.  Five
    sourced band prevalences from the 2023 치매역학조사 [R7] and the three parameters of the
    logistic **[std]** fitted through them, plus the two sourced 65+ sex factors.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / dementia_file, index_col="param")              # noqa: F821


def dementia_params():
    """The dementia table, checked, indexed by ``param``.

    ``Projection.dem_param`` reads it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. no ``param`` appears twice;
    2. it holds ``dem_ceil``, ``dem_beta``, ``dem_x_mid``, ``dem_factor_m`` and
       ``dem_factor_f``, the five the rider's logistic reads;
    3. each ``value`` is a finite number, the anchors among them;
    4. ``dem_ceil`` and each sex factor are above 0, the slope dividing by both, and each
       factor times the ceiling is at most 1, so that the prevalence stays below 1, where
       :mod:`~.LTC_KR_S`'s incidence divides by ``1 - p`` and projected a ceiling of 1.1
       with every check passing.
    """
    name = dementia_file                                             # noqa: F821
    tbl = dementia_table().reset_index()
    lines = tbl.index + 2
    faults = []
    for p in sorted(set(tbl["param"][tbl["param"].duplicated()])):
        faults.append(f"param {p} is on line "
                      f"{lines[(tbl['param'] == p).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each param must have one row; " + "; ".join(faults))
    read = ("dem_ceil", "dem_beta", "dem_x_mid", "dem_factor_m", "dem_factor_f")
    absent = [p for p in read if not (tbl["param"] == p).any()]
    if absent:
        raise ValueError(f"{name}: it must hold {', '.join(read)}; no line holds "
                         f"{absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~(values - values == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number; it is not on line {bad}")
    of = dict(zip(tbl["param"], values))
    ceil = of["dem_ceil"]
    faults = []
    for p in ("dem_ceil", "dem_factor_m", "dem_factor_f"):
        if not of[p] > 0:
            faults.append(f"{p} {of[p]!r} is not above 0")
    for p in ("dem_factor_m", "dem_factor_f"):
        if not of[p] * ceil <= 1:
            faults.append(f"{p} {of[p]!r} times dem_ceil {ceil!r} is above 1")
    if faults:
        raise ValueError(f"{name}: dem_ceil and each factor must be above 0, and each "
                         f"factor times dem_ceil at most 1; " + "; ".join(faults))
    return tbl.assign(value=values).set_index("param")


def lapse_table():
    """The lapse-vector parameters, read from *lapse_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`lapse_params` checks the table.  Four
    values: the first-year rate **[std]**, the 0.1% convergence point at 납입완료 and the
    0.8% post-완납 ultimate rate of the 2024 계리가정 guidance [REG-R27], and the level rate
    of the 표준형 comparison vector **[std]**.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / lapse_table_file, index_col="param")           # noqa: F821


def lapse_params():
    """The lapse table, checked, indexed by ``param``.

    ``Projection.lapse_param`` reads it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. no ``param`` appears twice;
    2. it holds ``lapse_year1``, ``lapse_completion``, ``lapse_ultimate`` and
       ``lapse_level_std``;
    3. each ``value`` is a number from 0 to 1, an annual rate: past 1
       :mod:`~.LTC_KR_S`'s monthly rate has no real value, and its count turns complex;
    4. ``lapse_year1`` is above 0, and the curve's ratio, ``lapse_completion /
       lapse_year1``, a finite number: the log-linear curve divides by the first, where
       :mod:`~.LTC_KR_S` divided by zero, and raises the ratio to a power, which past the
       largest float would take a year's rate to infinity and its monthly rate to a
       complex number.
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table().reset_index()
    lines = tbl.index + 2
    faults = []
    for p in sorted(set(tbl["param"][tbl["param"].duplicated()])):
        faults.append(f"param {p} is on line "
                      f"{lines[(tbl['param'] == p).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each param must have one row; " + "; ".join(faults))
    read = ("lapse_year1", "lapse_completion", "lapse_ultimate", "lapse_level_std")
    absent = [p for p in read if not (tbl["param"] == p).any()]
    if absent:
        raise ValueError(f"{name}: it must hold {', '.join(read)}; no line holds "
                         f"{absent}")
    values = pd.to_numeric(tbl["value"], errors="coerce")            # noqa: F821
    bad = lines[(~((values >= 0) & (values <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    first = (tbl["param"] == "lapse_year1").to_numpy()
    of = dict(zip(tbl["param"], values))
    ratio = of["lapse_completion"] / of["lapse_year1"] if of["lapse_year1"] > 0 else 0.0
    bad = lines[first & (not (of["lapse_year1"] > 0 and ratio - ratio == 0))].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_year1 must be above 0, the log-linear curve's "
                         f"divisor, and lapse_completion over it a finite number; it is not "
                         f"on line {bad}")
    return tbl.assign(value=values).set_index("param")


def av_table():
    """The 계약자적립액 progression, read from *av_table.csv*.

    :mod:`~.LTC_KR_S`'s reader, unchanged; :func:`av_anchors` checks the table.  Four
    anchors from one carrier's published 해약환급금 미지급형 환급률 progression [S2], doubled:
    ``av_ratio`` the 계약자적립액 as a ratio to cumulative premiums, ``runoff_fraction`` the
    fraction of the way from 납입완료 to maturity.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / av_table_file, index_col="runoff_fraction")    # noqa: F821


def av_anchors():
    """The 계약자적립액 progression, checked, indexed by ``runoff_fraction``.

    ``Projection.av_ratio_at`` reads it.  The rules, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``runoff_fraction`` is a finite number, read by its value, and none appears
       twice;
    2. each ``av_ratio`` is a finite number, 0 or more, the account being no debt.
    """
    name = av_table_file                                             # noqa: F821
    tbl = av_table().reset_index()
    lines = tbl.index + 2
    keys = pd.to_numeric(tbl["runoff_fraction"], errors="coerce")    # noqa: F821
    bad = lines[(~(keys - keys == 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: runoff_fraction must be a finite number; it is not on "
                         f"line {bad}")
    faults = []
    for k in sorted(set(keys[keys.duplicated()])):
        faults.append(f"runoff_fraction {k!r} is on line "
                      f"{lines[(keys == k).to_numpy()].tolist()}")
    if faults:
        raise ValueError(f"{name}: each runoff_fraction must have one row; "
                         + "; ".join(faults))
    ratios = pd.to_numeric(tbl["av_ratio"], errors="coerce")         # noqa: F821
    bad = lines[(~((ratios >= 0) & (ratios < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: av_ratio must be a finite number, 0 or more; it is not "
                         f"on line {bad}")
    return tbl.assign(runoff_fraction=keys, av_ratio=ratios).set_index("runoff_fraction")


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

ann_cohorts_file = "ann_cohorts_sec.csv"

mort_table_file = "mort_table.csv"

prevalence_file = "prevalence_table.csv"

grade_share_file = "grade_share_table.csv"

incidence_file = "incidence_table.csv"

dementia_file = "dementia_table.csv"

lapse_table_file = "lapse_table.csv"

av_table_file = "av_table.csv"

future_horizon_mth = 120

state_sum_tol = 1e-10

pd = ("Module", "pandas")
