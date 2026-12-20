# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-contract projection of :mod:`~.VA_KR_SEC`.

The eight input CSVs are read here, **once per model**, and referenced from
:mod:`~.VA_KR_SEC.Projection` as ``data``. :mod:`~.VA_KR_SEC.Projection` is parameterized by
``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its own cells cache; if
the readers lived there, every model point would re-read every file. Holding them in an
unparameterized Space reads each file once no matter how many contracts are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/variable_annuity/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only, and a table can be swapped without touching a
formula. This follows ``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which
keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``VA_KR_SEC`` folder without its parent's CSVs produces a model that reads and then fails on
first evaluation.

**Seven of the tables are VA_KR_S's.** The mortality, lapse, fund, charge, risk-premium,
return and crediting tables are the files :mod:`~.VA_KR_S` reads, read here in place by
:mod:`~.VA_KR_S`'s own readers: one copy of each table serves both models, so an edit to one
reaches both. The model point table, ``model_point_table_sec.csv``, is this model's own; it
sits beside :mod:`~.VA_KR_S`'s ``model_point_table.csv``, which this model never opens.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each table has a filename Reference and
a reader Cells:

=========================  ==============================  ==========================
Reference                  Cells                           File
=========================  ==============================  ==========================
model_point_file           model_point_table()             model_point_table_sec.csv
mort_table_file            mort_lines(), mort_table()      mort_table.csv
lapse_table_file           lapse_table()                   lapse_table.csv
fund_file                  fund_table()                    fund_table.csv
charge_file                charge_table()                  charge_table.csv
risk_prem_file             risk_prem_table()               risk_prem_table.csv
return_scenario_file       return_scenario()               return_scenario.csv
crediting_file             crediting_table()               crediting_table.csv
=========================  ==============================  ==========================

**The model point table is checked as it is read.** Its in-force interface is
``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the opening
state of a contract in force: the value of each 특별계정 fund, ``fund_pp_init_<j>``, a
column for every fund the fund table holds; the 이미 납입한 보험료 (premiums paid, the
strike of both guarantees), ``prem_paid_pp_init``; the 중도인출 to date,
``wd_cum_pp_init``; and on a contract valued after its 연금개시, the 연금 연액 struck then,
``annuity_ann_pp_init``, and the count that annuitised, ``pols_annuitised_init``.
:func:`model_point_table` refuses a table that lacks a column a formula reads, repeats a
``point_id``, holds a count, a duration or a state no contract can have, or a contract
issued more than ``future_horizon_mth`` months after the valuation date, 120 as shipped:
future new business is written over a stated horizon, so that no frame runs longer than the
frame from issue plus that horizon. Set to 0, the Reference refuses future new business
altogether. It refuses, too, what :mod:`~.VA_KR_S` projects without a word or meets only
when a projection reaches it: a code that names no sex, a ``gmab`` switch that is neither 0
nor 1, which :mod:`~.VA_KR_S` reads with ``int``; an age, a term or a year that is not a
whole number below ``2**53`` in size, which :mod:`~.VA_KR_S` truncates with ``int``; a
premium that is not a number above 0; a 납입기간 the contract's menu does not write, or a
deferral after 납입완료 shorter than the contract's minimum; a 추가납입 or 중도인출 ratio
outside its range; a fund set, a return scenario or a crediting basis the tables do not
hold for the point; and an opening state that is not one :mod:`~.VA_KR_S` reaches. The
checks run in turn, and the first that fails raises, naming the missing column or every
point that fails it. Whether a point is still inside its frame at the valuation date, and
whether the contract issues its ages, its premium and its 추가납입, are rules of the
product, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``60.0`` is age 60, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, and bands out
of order or leaving the first band a projection reads uncovered. A value that is blank,
text, infinite or outside its range is refused, naming the file, the column and its lines,
whether or not a point reads it. The check of each table is in the cell a projection asks
before it reads the table: :func:`mort_age_first`, beside :func:`mort_age_last`, for the
mortality table; :func:`lapse_rates`, :func:`fund_sets`, :func:`charge_rates`,
:func:`risk_prem_rates`, :func:`return_rates` and :func:`crediting_rates` for the others. A
read beyond the mortality table's ages, below the risk-premium table's first band, or of a
crediting basis the table lacks is refused by the ``Projection`` cell that reads it, naming
the point, where :mod:`~.VA_KR_S`'s lookups raised ``KeyError`` or ``IndexError`` and named
no point.

.. rubric:: The tables

``mort_table.csv`` is :mod:`~.VA_KR_S`'s **[std]** Makeham construction of the two bases,
the 보험사망률 of the 연금개시 전 보험기간 and the 연금사망률 proxy of the payout, fitted to
the 제10회 경험생명표 65세 기대여명 [REG-R33]; the 경험생명표 itself is not published
[REG-R34], and this file must never be presented as it. ``fund_table.csv`` is the
특별계정 fund menu by allocation set, on the rungs of the mandatory 채권형 ladder [S1] [R1];
``return_scenario.csv`` one constant annual gross return per scenario and fund, with no
month, so that it reads the same on either clock; ``charge_table.csv`` the 수수료 안내표, one
row per charge line [R2]; ``risk_prem_table.csv`` the 위험보험료 scale by attained 보험나이;
``lapse_table.csv`` the 해지율 by policy year; and ``crediting_table.csv`` the payout's
공시이율 and 최저보증이율 ladder. Each is :mod:`~.VA_KR_S`'s, sourced as its ``Data``
docstring says.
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

    Inputs are *external* files, not data stored inside the model, so the model folder
    is pure formulas.  The path is resolved at run time from where the model was read,
    following ``annuallife.TradLife_A``.
    """
    return _model.path.parent                                        # noqa: F821


def model_point_table():
    """The model point table, read from *model_point_table_sec.csv* and checked.

    Indexed by ``point_id``.  The in-force interface is ``policy_count``, the contracts the
    point stands for at the valuation date, and ``duration_mth``, the completed policy
    months then, as in ``basiclife.BasicTerm_SE``, and the opening state of a contract in
    force, per contract, measured at the valuation instant, the start of month 0, before
    any month-0 event: ``fund_pp_init_<j>``, the value of fund ``j``, a column for each fund
    the fund table holds; ``prem_paid_pp_init``, the 이미 납입한 보험료 (premiums paid, the
    strike of both guarantees, re-based by each 중도인출); ``wd_cum_pp_init``, the
    중도인출 to date; and on a contract valued after its 연금개시, ``annuity_ann_pp_init``,
    the 연금 연액 struck then, and ``pols_annuitised_init``, the contracts that annuitised,
    a count beside ``policy_count``.  The rest are :mod:`~.VA_KR_S`'s, but
    ``pols_if_init``, which ``policy_count`` replaces, and ``row_kind``,
    ``source_policy_id`` and ``source_mth``, which record where the generator took each
    shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` and
       ``policy_id``, which ``Projection.policy_id`` reads, among them, but the fund values,
       which rule 20 asks for by the funds each point's set holds;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a contract in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no contract is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a negative horizon is itself
       refused, and so is one that is not a finite number, at which no comparison would
       hold, or the message's ``int()`` raise, and one that is not a whole number of
       months (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the review of
       M12*);
    6. ``gmab`` is 0 or 1, read by value: :mod:`~.VA_KR_S` reads it with ``int``, which
       raises naming nothing on a blank and reads 0.5 as the 미보증형 and 2 as the
       보증형, every check passing;
    7. ``sex`` is M or F;
    8. ``age_at_entry``, ``annuity_age``, ``pay_term`` and ``wd_start_year`` are whole
       numbers, 0 or more, below ``2**53`` in size: :mod:`~.VA_KR_S` reads each with
       ``int``, which truncates 40.6 to 40;
    9. ``pay_term`` is one the contract writes, 5, 7, 10, 12, 15 or 20 years
       (``product-spec.md``), as a code is one of its set: at 0 :mod:`~.VA_KR_S` charges
       nothing and pays nothing, every check passing;
    10. the deferral after 납입완료, ``annuity_age - age_at_entry - pay_term``, is at
        least the contract's minimum 거치기간, seven years, or five on a 5년납 contract
        (``product-spec.md``), so that the premiums end before the 연금개시;
    11. ``basic_prem_pp`` is a number above 0, the 기본보험료 every contract pays;
    12. ``addl_prem_ratio``, the 추가납입 as a multiple of the 기본보험료, is a number, 0
        or more;
    13. ``wd_ratio``, the 중도인출 as a share of the 해약환급금, is a number from 0 to 1;
    14. ``prem_paid_pp_init`` and ``wd_cum_pp_init`` are each a number, 0 or more, on a
        contract in force, ``duration_mth`` above 0, the premiums paid and the withdrawals
        to date entering the valuation month; and blank on a contract not yet in force,
        whose premiums paid and withdrawals open at nil at issue;
    15. ``wd_cum_pp_init`` is 0 on a contract whose 중도인출 is off, ``wd_ratio`` 0: no
        withdrawal has been taken;
    16. ``pols_annuitised_init`` is a number, 0 or more and at least ``policy_count``, on
        a contract valued after its 연금개시, ``duration_mth`` above ``12 (annuity_age -
        age_at_entry)``: the contracts that annuitised, each owed the instalments of the
        보증기간 whether its annuitant lives or not, of whom ``policy_count`` are alive.
        It is required on every such row, since whether a formula reads it turns on the
        보증기간, ``Projection.guar_period_years``, a Reference ``Data`` cannot see
        (KRLIB-SEC-PLAN.md §6.9); a guarantee whose annuitant has died is a
        ``policy_count`` of 0 beside it.  It is blank on every other point, whose
        annuitised count, if any, is the projection's own;
    17. ``annuity_ann_pp_init``, the 연금 연액 struck at the 연금개시, is a number, 0 or
        more, on a contract valued after its 연금개시, history no table of today rebuilds
        (UKLIB-SEC-PLAN.md K14), and blank on every other point, whose annuity, if any, is
        struck in the projection at the valuation date's tables;
    18. each point's ``fund_set`` is a set of :func:`fund_sets`;
    19. each point's ``scenario_id`` is a scenario of :func:`return_rates` that sets a
        return for each fund of its set, and its ``crediting_basis`` a basis of
        :func:`crediting_rates`;
    20. each fund the point's set holds has its ``fund_pp_init_<j>`` column, and on a
        contract in force a number in it, 0 or more within a cent: a depletion closes on a
        rounding of either sign about 0, which an extract carries to the cent as 0.00
        (KRLIB-SEC-PLAN.md §6.9, *Decided* 9); on a contract valued after its 연금개시 each
        is 0, the account having moved to the 일반계정; and on a contract not yet in force
        each is blank, the funds opening at nil at issue; and a fund the set does not hold
        is blank on every point.  So reading the table reads the fund, return and
        crediting tables, each checked.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_id", "policy_count", "duration_mth", "prem_paid_pp_init",
            "wd_cum_pp_init", "annuity_ann_pp_init", "pols_annuitised_init", "sex",
            "age_at_entry", "basic_prem_pp", "pay_term", "annuity_age", "gmab",
            "fund_set", "scenario_id", "crediting_basis", "addl_prem_ratio", "wd_ratio",
            "wd_start_year")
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
                         f"contract issued at most {int(horizon)} months after the "
                         f"valuation date; it is not at point_id {bad}")
    gmab = pd.to_numeric(table["gmab"], errors="coerce")             # noqa: F821
    bad = table.index[~((gmab == 0) | (gmab == 1))].tolist()
    if bad:
        raise ValueError(f"{name}: gmab must be 0 or 1; it is not at point_id {bad}")
    bad = table.index[~table["sex"].isin(("M", "F"))].tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not at point_id {bad}")
    ints = {}
    for column in ("age_at_entry", "annuity_age", "pay_term", "wd_start_year"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v % 1 == 0))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a whole number, 0 or more; it is "
                             f"not at point_id {bad}")
        bad = table.index[~(v < 2.0 ** 53)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be below 2**53 in size; it is not at "
                             f"point_id {bad}")
        ints[column] = v.astype("int64")
    term = ints["pay_term"]
    bad = table.index[~term.isin((5, 7, 10, 12, 15, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: pay_term must be 5, 7, 10, 12, 15 or 20 years; it is "
                         f"not at point_id {bad}")
    gap = ints["annuity_age"] - ints["age_at_entry"] - term
    bad = table.index[~(gap >= 7) & ~((term == 5) & (gap >= 5))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_age - age_at_entry - pay_term, the deferral "
                         f"after napip wallyo, must be 7 years or more, or 5 or more on a "
                         f"5-year pay_term; it is not at point_id {bad}")
    premium = pd.to_numeric(table["basic_prem_pp"], errors="coerce")  # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: basic_prem_pp must be a number above 0; it is not at "
                         f"point_id {bad}")
    ratio = pd.to_numeric(table["addl_prem_ratio"], errors="coerce")  # noqa: F821
    bad = table.index[~((ratio >= 0) & (ratio < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: addl_prem_ratio must be a number, 0 or more; it is not "
                         f"at point_id {bad}")
    wd = pd.to_numeric(table["wd_ratio"], errors="coerce")           # noqa: F821
    bad = table.index[~((wd >= 0) & (wd <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: wd_ratio must be a number from 0 to 1; it is not at "
                         f"point_id {bad}")
    in_force = months > 0
    for column in ("prem_paid_pp_init", "wd_cum_pp_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[in_force & ~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more, on a "
                             f"contract in force; it is not at point_id {bad}")
        bad = table.index[~in_force & table[column].notna()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be blank on a contract not yet in "
                             f"force, whose premiums paid and withdrawals open at nil; it "
                             f"is not at point_id {bad}")
    taken = pd.to_numeric(table["wd_cum_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & (wd == 0) & (taken != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: wd_cum_pp_init must be 0 on a contract whose "
                         f"jungdo inchul is off, wd_ratio 0; it is not at point_id {bad}")
    paid_out = months > 12 * (ints["annuity_age"] - ints["age_at_entry"])
    annuitised = pd.to_numeric(table["pols_annuitised_init"],         # noqa: F821
                               errors="coerce")
    bad = table.index[paid_out & ~((annuitised >= count)
                                   & (annuitised < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: pols_annuitised_init must be a number, at least "
                         f"policy_count, on a contract valued after its yeongeum gaesi, "
                         f"the contracts that annuitised; it is not at point_id {bad}")
    bad = table.index[~paid_out & table["pols_annuitised_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: pols_annuitised_init must be blank but on a contract "
                         f"valued after its yeongeum gaesi; it is not at point_id {bad}")
    annuity = pd.to_numeric(table["annuity_ann_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[paid_out & ~((annuity >= 0)
                                   & (annuity < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_ann_pp_init must be a number, 0 or more, on a "
                         f"contract valued after its yeongeum gaesi, the annuity struck "
                         f"then; it is not at point_id {bad}")
    bad = table.index[~paid_out & table["annuity_ann_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_ann_pp_init must be blank but on a contract "
                         f"valued after its yeongeum gaesi; it is not at point_id {bad}")
    # join keys, last
    sets = fund_sets()
    held = set(sets.index.get_level_values("fund_set"))
    bad = table.index[~table["fund_set"].isin(held)].tolist()
    if bad:
        raise ValueError(f"{name}: fund_set must be a fund set of {fund_file}; it is not "
                         f"at point_id {bad}")                       # noqa: F821
    returns = return_rates()
    bad = [label for label in table.index
           if not all((table.at[label, "scenario_id"], j) in returns.index
                      for j in sets.loc[table.at[label, "fund_set"]].index)]
    if bad:
        raise ValueError(f"{name}: scenario_id must be a scenario of "
                         f"{return_scenario_file} that sets a return for each fund of the "
                         f"point's fund set; it is not at point_id {bad}")  # noqa: F821
    bases = set(crediting_rates()["basis"])
    bad = table.index[~table["crediting_basis"].isin(bases)].tolist()
    if bad:
        raise ValueError(f"{name}: crediting_basis must be a basis of {crediting_file}; "
                         f"it is not at point_id {bad}")             # noqa: F821
    for j in sorted(set(int(i) for i in sets.index.get_level_values("fund_id"))):
        column = f"fund_pp_init_{j}"
        users = table["fund_set"].map(lambda f, j=j: (f, j) in sets.index).astype(bool)
        if column not in table.columns:
            bad = table.index[users].tolist()
            if bad:
                raise ValueError(f"{name} has no {column} column, which point_id {bad} "
                                 f"needs: its fund set holds fund {j}")
            continue
        v = pd.to_numeric(table[column], errors="coerce")           # noqa: F821
        bad = table.index[users & in_force & ~((v >= -0.01)
                                               & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more within a "
                             f"cent, on a contract in force; it is not at point_id {bad}")
        bad = table.index[users & paid_out & (v != 0)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 on a contract valued after its "
                             f"yeongeum gaesi, the account having moved to the ilban "
                             f"gyejeong; it is not at point_id {bad}")
        bad = table.index[(~users | ~in_force) & table[column].notna()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be blank on a contract not yet in "
                             f"force and on one whose fund set does not hold fund {j}; it "
                             f"is not at point_id {bad}")
    return table


def fund_values_init():
    """The value of each 특별계정 fund entering the valuation month, by point and fund.

    A frame indexed by ``point_id`` with a column for each fund the fund table holds, its
    ``fund_id``, read from the ``fund_pp_init_<j>`` columns of :func:`model_point_table`,
    which checks them first: a number on a contract in force whose set holds the fund, and
    blank elsewhere.  A fund no point's set holds, whose column the table may lack, reads as
    blank.  ``Projection.fund_pp_init`` reads it, on a point in force alone.
    """
    table = model_point_table()
    ids = sorted(set(int(i) for i in fund_sets().index.get_level_values("fund_id")))
    values = {}
    for j in ids:
        column = f"fund_pp_init_{j}"
        if column in table.columns:
            values[j] = pd.to_numeric(table[column], errors="coerce")  # noqa: F821
        else:
            values[j] = pd.Series(float("nan"), index=table.index)  # noqa: F821
    return pd.DataFrame(values, index=table.index)                   # noqa: F821


def mort_lines():
    """*mort_table.csv* as the file holds it, unsorted, on a default index.

    Row ``n`` is the file's line ``n + 2``, the header line 1, so that
    :func:`mort_age_first` names a fault by the file's own lines.  The file is read here,
    once, and :func:`mort_table` is built from it.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_table():
    """Annual mortality by sex and attained 보험나이, from *mort_table.csv*.

    :mod:`~.VA_KR_S`'s table, indexed by ``sex`` and ``age`` in the file's order, as
    :mod:`~.VA_KR_S` reads it, built from :func:`mort_lines`, which reads the file;
    :func:`mort_age_first` checks it.  Two bases on one file: ``mort_rate``, the 보험사망률
    of the 연금개시 전 보험기간, against which the GMDB is written, and ``ann_mort_rate``,
    the 연금사망률 proxy of the annuity factor and the payout.  Both are **[std]** Makeham
    constructions fitted to the 제10회 경험생명표 65세 기대여명 [REG-R33]; the
    경험생명표 qx table is **not published** [REG-R34], and this file must never be
    presented as it.
    """
    return mort_lines().set_index(["sex", "age"])


def mort_age_first():
    """The first attained age *mort_table.csv* gives a rate for, the table checked first.

    ``Projection.mort_rate_at_age`` and ``Projection.ann_mort_rate_at_age`` ask it, and
    :func:`mort_age_last`, before they read the table, so a table they cannot read is
    refused before any value of it is.  The rules, each over the whole table as the file
    holds it, unsorted, the first that fails raising ``ValueError`` and naming the file's
    lines, the header line 1:

    1. each age is a whole number, read by its value, so ``60.0`` is 60, below ``2**53``
       in size, which an int64 age cannot hold whole;
    2. each sex is M or F, the codes the model point table holds;
    3. each sex runs over the table's ages from the first to the last, one row an age, none
       below 0: the projection reads a rate at each attained age a contract reaches, and
       the annuity factor at each age of the payout.  Every fault is named in one message:
       an age below 0 and an age a sex repeats each with its lines, and each span of ages a
       sex lacks, found from the ages it holds, so that a stray age far past the others is
       named at once;
    4. each ``mort_rate`` and ``ann_mort_rate`` is a number from 0 to 1, a probability:
       past 1 :mod:`~.VA_KR_S`'s monthly rate has no real value, which it projects as a
       complex number with every check passing, and below 0 survival grows
       (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*).
    """
    name = mort_table_file                                           # noqa: F821
    tbl = mort_lines()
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
    for column in ("mort_rate", "ann_mort_rate"):
        rates = pd.to_numeric(tbl[column], errors="coerce")          # noqa: F821
        bad = (tbl.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not "
                             f"on line {bad}")
    return first


def mort_age_last():
    """The last attained age *mort_table.csv* gives a rate for, read once
    :func:`mort_age_first` has checked the table."""
    mort_age_first()
    ages = pd.to_numeric(mort_lines()["age"], errors="coerce")       # noqa: F821
    return int(ages.max())


def lapse_table():
    """The annual 해지율 scale by policy year, from *lapse_table.csv*.

    Read **without** an index, as :mod:`~.VA_KR_S` reads it: the lookup is a band test,
    each row giving the rate that holds from the policy year ``dur_from`` until the next
    row.  The scale is calibrated so the seven-year persistency is 28.9%, against the only
    published Korean figure for this product — 「변액보험의 7년 평균 유지율은 30% 미만」,
    itself second-hand inside [R1].  :mod:`~.VA_KR_S`'s reader, unchanged;
    :func:`lapse_rates` checks the table.
    """
    return pd.read_csv(input_dir() / lapse_table_file)               # noqa: F821


def lapse_rates():
    """The lapse table, on a default index, the table checked first.

    ``Projection.lapse_rate`` reads it, so a table it cannot read is refused before any
    rate of it is.  :mod:`~.VA_KR_S` takes the last row at or below the policy year, in
    the file's order, and raises ``IndexError`` naming nothing where no row is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each ``dur_from`` is a whole number, 0 or more, read by its value, below ``2**53``
       in size;
    2. the ``dur_from`` rise down the file, each above the one before, and the first is 1
       or less, so that every policy year from the first finds one band, the last at or
       below it, whatever :mod:`~.VA_KR_S`'s scan reads;
    3. each ``lapse_rate`` is a number from 0 to 1, an annual probability: past 1 the
       monthly rate has no real value, which :mod:`~.VA_KR_S` projects as a complex number
       with every check passing (KRLIB-SEC-PLAN.md §6.9).
    """
    name = lapse_table_file                                          # noqa: F821
    tbl = lapse_table()
    lines = tbl.index + 2
    keys = pd.to_numeric(tbl["dur_from"], errors="coerce")           # noqa: F821
    bad = lines[(~((keys >= 0) & (keys % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_from must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = lines[(~(keys < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_from must be below 2**53 in size; it is not on "
                         f"line {bad}")
    if len(tbl) == 0:
        raise ValueError(f"{name}: no line holds a band")
    keys = keys.astype("int64")
    bad = lines[1:][(~(keys.diff().iloc[1:] > 0)).to_numpy()].tolist()
    if bad or int(keys.iloc[0]) > 1:
        raise ValueError(f"{name}: dur_from must rise down the file from 1 or less, each "
                         f"band above the one before; it does not "
                         + (f"on line {bad}" if bad else "on line 2, the first"))
    rates = pd.to_numeric(tbl["lapse_rate"], errors="coerce")        # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return tbl


def fund_table():
    """The 특별계정 fund menu and its allocations, from *fund_table.csv*.

    Indexed by ``(fund_set, fund_id)``, as :mod:`~.VA_KR_S` reads it.  Two funds — 채권형
    and 주식형 — are the minimum that exercises a pro-rata allocation, a per-fund 운용보수
    and the mandatory bond floor at once; real Korean menus run from 5 to 51 funds [S4]
    [S10].  The three sets shipped sit on the three rungs of the mandatory 채권형 ladder
    [S1] [R1], ``asset_class`` naming which fund the floor is measured on.
    :mod:`~.VA_KR_S`'s reader, unchanged; :func:`fund_sets` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / fund_file, index_col=["fund_set", "fund_id"])  # noqa: F821


def fund_sets():
    """The fund table, indexed by ``(fund_set, fund_id)``, the table checked first.

    ``Projection.fund_ids`` and the fund cells read it, and so does the model point table's
    check, so a table they cannot read is refused before any value of it is.  The rules,
    each over the whole table, the first that fails raising ``ValueError`` and naming the
    lines, the header line 1:

    1. each ``fund_id`` is a whole number, 1 or more, read by its value, below ``2**53``
       in size, so that it names a column ``fund_pp_init_<j>``;
    2. no ``(fund_set, fund_id)`` pair repeats;
    3. each ``asset_class`` is bond or equity: the de-risking and the mandatory floor read
       ``bond`` exactly, so that a ``Bond`` would leave its set with no 채권형 fund
       (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*);
    4. each set holds a bond fund: without one the de-risking cancels 80% of the account
       three times into nothing, :mod:`~.VA_KR_S`'s ``check_av_roll_fwd`` failing;
    5. each ``alloc`` is a number from 0 to 1, a share of the premium, and each
       ``mgmt_fee``, the 운용보수 a year, a number from 0 to 1;
    6. each set's allocations sum to 1, to within 1e-9, so that the premium is invested
       whole: allocations summing to 1.2 invest 120% of it.
    """
    name = fund_file                                                 # noqa: F821
    tbl = fund_table().reset_index()
    lines = tbl.index + 2
    ids = pd.to_numeric(tbl["fund_id"], errors="coerce")             # noqa: F821
    bad = lines[(~((ids >= 1) & (ids % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fund_id must be a whole number, 1 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(ids < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fund_id must be below 2**53 in size; it is not on line "
                         f"{bad}")
    ids = ids.astype("int64")
    pairs = pd.Series(list(zip(tbl["fund_set"], ids)))               # noqa: F821
    bad = lines[pairs.duplicated(keep=False).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each (fund_set, fund_id) pair must be on one line; a "
                         f"pair repeats on lines {bad}")
    bad = lines[(~tbl["asset_class"].isin(("bond", "equity"))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: asset_class must be bond or equity; it is not on line "
                         f"{bad}")
    faults = [str(s) for s in sorted(set(tbl["fund_set"]))
              if not (tbl.loc[tbl["fund_set"] == s, "asset_class"] == "bond").any()]
    if faults:
        raise ValueError(f"{name}: each fund set must hold a bond fund; {faults} do not")
    for column in ("alloc", "mgmt_fee"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v >= 0) & (v <= 1))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number from 0 to 1; it is not on "
                             f"line {bad}")
    alloc = pd.to_numeric(tbl["alloc"], errors="coerce")             # noqa: F821
    faults = [str(s) for s in sorted(set(tbl["fund_set"]))
              if not abs(float(alloc[tbl["fund_set"] == s].sum()) - 1.0) <= 1e-9]
    if faults:
        raise ValueError(f"{name}: each fund set's allocations must sum to 1; {faults} do "
                         f"not")
    return fund_table()


def charge_table():
    """The 상품요약서 fee stack, one row per charge line, from *charge_table.csv*.

    Indexed by ``line``, as :mod:`~.VA_KR_S` reads it.  ``value`` is a rate or an amount
    and the ``base`` column says which; ``timing`` says when it is taken and ``account``
    which side of the 특별계정 / 일반계정 boundary it lands on [R2].  :mod:`~.VA_KR_S`'s
    reader, unchanged; :func:`charge_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / charge_file, index_col="line")                 # noqa: F821


def charge_rates():
    """The charge table, indexed by ``line``, the table checked first.

    ``Projection.charge_rate`` reads it, so a table it cannot read is refused before any
    value of it is.  The rules, each over the whole table, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each line a formula reads is on exactly one line of the file, every fault named in
       one message: the acquisition, maintenance and other charges, the guarantee charges,
       the surrender charge and its cap, the annuity charge, the fund expense, the five
       years of commission and the two unit expenses;
    2. each ``value`` is a number, read by its value, and a rate of a premium, an account
       or an annuity a number from 0 to 1: a blank surrender charge pays every surrender
       nil, and a blank cap leaves it uncapped, :mod:`~.VA_KR_S`'s ``check_surr_chg_cap``
       passing (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*); the surrender charge, a
       multiple of the annualized 기본보험료, and the two unit expenses, amounts of won,
       are numbers, 0 or more;
    3. the three charges taken from the premium, the acquisition, maintenance and other
       charges, sum below 1, so that some of the premium reaches the 특별계정, in
       ``Projection.loading_rate``'s own order.
    """
    name = charge_file                                               # noqa: F821
    tbl = charge_table().reset_index()
    lines = tbl.index + 2
    shares = ("acq_charge", "maint_charge_in", "maint_charge_after", "other_charge",
              "gmdb_charge", "gmab_charge_asset", "gmab_charge_prem", "surr_charge_cap",
              "annuity_charge", "fund_expense", "comm_yr1", "comm_yr2", "comm_yr3",
              "comm_yr4", "comm_yr5")
    amounts = ("surr_charge", "expense_acq", "expense_maint")
    faults = []
    for line in shares + amounts:
        at = (tbl["line"] == line).to_numpy()
        if at.sum() != 1:
            faults.append(f"{line} is on {int(at.sum())} lines"
                          + (f", {lines[at].tolist()}" if at.sum() else ""))
    if faults:
        raise ValueError(f"{name}: each charge line a formula reads must be on one line; "
                         + "; ".join(faults))
    v = pd.to_numeric(tbl["value"], errors="coerce")                 # noqa: F821
    share = tbl["line"].isin(shares).to_numpy()
    bad = lines[share & (~((v >= 0) & (v <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a number from 0 to 1 on a rate's line; it "
                         f"is not on line {bad}")
    bad = lines[~share & (~((v >= 0) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: value must be a number, 0 or more, on the surrender "
                         f"charge's and the two expenses' lines; it is not on line {bad}")
    value = dict(zip(tbl["line"], v))
    load = (value["acq_charge"] + value["maint_charge_in"]) + value["other_charge"]
    if not load < 1.0:
        at = tbl["line"].isin(("acq_charge", "maint_charge_in", "other_charge"))
        raise ValueError(f"{name}: acq_charge, maint_charge_in and other_charge must sum "
                         f"below 1, leaving some of the premium for the teukbyeol "
                         f"gyejeong; they do not on lines {lines[at.to_numpy()].tolist()}")
    return charge_table()


def risk_prem_table():
    """The 위험보험료 scale by attained 보험나이 band, from *risk_prem_table.csv*.

    Read **without** an index, as :mod:`~.VA_KR_S` reads it, the lookup being a band test on
    ``age_from``.  The rate is a fraction of the 기본보험료 and the applicable row is the
    highest ``age_from`` at or below the attained age.  The published band is
    0.004%–0.011% (₩12–₩32 a month on the anchor cell) [S2] [S4]; the grading across it by
    age is **[std]**.  :mod:`~.VA_KR_S`'s reader, unchanged; :func:`risk_prem_rates` checks
    the table.
    """
    return pd.read_csv(input_dir() / risk_prem_file)                 # noqa: F821


def risk_prem_rates():
    """The risk-premium table, on a default index, the table checked first.

    ``Projection.risk_prem_rate`` reads it, so a table it cannot read is refused before any
    rate of it is.  The rules, each over the whole table, the first that fails raising
    ``ValueError`` and naming the lines, the header line 1:

    1. each ``age_from`` is a whole number, 0 or more, read by its value, below ``2**53``
       in size;
    2. the ``age_from`` rise down the file, each above the one before, so that the last
       band at or below an age, which :mod:`~.VA_KR_S`'s scan reads, is the one whose band
       holds it;
    3. each ``rate`` is a number from 0 to 1, a share of the 기본보험료.

    An age below the first band is refused by ``Projection.risk_prem_rate``, naming the
    point, where :mod:`~.VA_KR_S` raised ``IndexError``.
    """
    name = risk_prem_file                                            # noqa: F821
    tbl = risk_prem_table()
    lines = tbl.index + 2
    keys = pd.to_numeric(tbl["age_from"], errors="coerce")           # noqa: F821
    bad = lines[(~((keys >= 0) & (keys % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_from must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = lines[(~(keys < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_from must be below 2**53 in size; it is not on line "
                         f"{bad}")
    if len(tbl) == 0:
        raise ValueError(f"{name}: no line holds a band")
    keys = keys.astype("int64")
    bad = lines[1:][(~(keys.diff().iloc[1:] > 0)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: age_from must rise down the file, each band above the "
                         f"one before; it does not on line {bad}")
    rates = pd.to_numeric(tbl["rate"], errors="coerce")              # noqa: F821
    bad = lines[(~((rates >= 0) & (rates <= 1))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: rate must be a number from 0 to 1; it is not on line "
                         f"{bad}")
    return tbl


def return_scenario():
    """The deterministic gross asset returns, from *return_scenario.csv*.

    Indexed by ``(scenario_id, fund_id)``, as :mod:`~.VA_KR_S` reads it: one annual
    **gross** 특별계정 asset return per fund, held constant for the whole projection, with
    no month, so that it reads the same on the valuation clock as on the policy clock and
    needs no copy re-based to each row (KRLIB-SEC-PLAN.md §6.9, *Decided* 1).  Three
    scenarios are shipped, the base one and the two other returns a Korean variable
    illustration must show [R2] [REG-R48].  :mod:`~.VA_KR_S`'s reader, unchanged;
    :func:`return_rates` checks the table.
    """
    return pd.read_csv(                                              # noqa: F821
        input_dir() / return_scenario_file,                          # noqa: F821
        index_col=["scenario_id", "fund_id"])


def return_rates():
    """The return table, indexed by ``(scenario_id, fund_id)``, the table checked first.

    ``Projection.gross_return`` reads it, and so does the model point table's check, so a
    table they cannot read is refused before any value of it is.  The rules, each over the
    whole table, the first that fails raising ``ValueError`` and naming the lines, the
    header line 1:

    1. each ``fund_id`` is a whole number, 1 or more, read by its value, below ``2**53``
       in size;
    2. no ``(scenario_id, fund_id)`` pair repeats;
    3. each ``gross_return`` is a number above -1, a domain chosen: at -1 the fund is
       lost in a month and below it ``(1 + i)^(1/12)`` has no real value.
    """
    name = return_scenario_file                                      # noqa: F821
    tbl = return_scenario().reset_index()
    lines = tbl.index + 2
    ids = pd.to_numeric(tbl["fund_id"], errors="coerce")             # noqa: F821
    bad = lines[(~((ids >= 1) & (ids % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fund_id must be a whole number, 1 or more; it is not on "
                         f"line {bad}")
    bad = lines[(~(ids < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: fund_id must be below 2**53 in size; it is not on line "
                         f"{bad}")
    pairs = pd.Series(list(zip(tbl["scenario_id"], ids.astype("int64"))))  # noqa: F821
    bad = lines[pairs.duplicated(keep=False).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: each (scenario_id, fund_id) pair must be on one line; a "
                         f"pair repeats on lines {bad}")
    v = pd.to_numeric(tbl["gross_return"], errors="coerce")          # noqa: F821
    bad = lines[(~((v > -1) & (v < float("inf")))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: gross_return must be a number above -1; it is not on "
                         f"line {bad}")
    return return_scenario()


def crediting_table():
    """The payout-phase 공시이율 and 최저보증이율 ladder, from *crediting_table.csv*.

    Read **without** an index, as :mod:`~.VA_KR_S` reads it, the lookup being a band test
    on completed years since annuitisation.  Two bases are shipped: ``decl_2026``, on which
    the declared rate is the 2026 평균공시이율 of 2.50% [REG-R48] and the 최저보증이율
    floor of 1.00% / 0.75% / 0.50% [S1] never binds, and ``min_guar``, on which the
    declared rate is nil, so that ``Max[공시이율, 최저보증이율]`` resolves to the floor.
    :mod:`~.VA_KR_S`'s reader, unchanged; :func:`crediting_rates` checks the table.
    """
    return pd.read_csv(input_dir() / crediting_file)                 # noqa: F821


def crediting_rates():
    """The crediting table, on a default index, the table checked first.

    ``Projection.decl_rate`` and ``Projection.min_guar_rate`` read it, and so does the
    model point table's check, so a table they cannot read is refused before any rate of it
    is.  The rules, each over the whole table, the first that fails raising ``ValueError``
    and naming the lines, the header line 1:

    1. each ``basis`` is text, a key a model point names;
    2. each ``dur_from`` is a whole number, 0 or more, read by its value, below ``2**53``
       in size;
    3. each basis's ``dur_from`` rise down the file, each above the one before, from 0, so
       that every year from the 연금개시 finds one band, the last at or below it, which
       :mod:`~.VA_KR_S`'s scan reads;
    4. each ``decl_rate`` and ``min_guar_rate`` is a number above -1, a domain chosen: at -1
       or below the annuity factor's discount ``1 / (1 + i)`` divides by zero or turns
       negative; a blank floor would be lost in ``Max[공시이율, 최저보증이율]``
       (KRLIB-SEC-PLAN.md §6.9, *S's own defects met*).
    """
    name = crediting_file                                            # noqa: F821
    tbl = crediting_table()
    lines = tbl.index + 2
    bad = lines[(~tbl["basis"].map(lambda v: isinstance(v, str))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: basis must be text; it is not on line {bad}")
    keys = pd.to_numeric(tbl["dur_from"], errors="coerce")           # noqa: F821
    bad = lines[(~((keys >= 0) & (keys % 1 == 0))).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_from must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = lines[(~(keys < 2.0 ** 53)).to_numpy()].tolist()
    if bad:
        raise ValueError(f"{name}: dur_from must be below 2**53 in size; it is not on line "
                         f"{bad}")
    faults = []
    for basis in sorted(set(tbl["basis"])):
        at = (tbl["basis"] == basis).to_numpy()
        run = keys[at].astype("int64").tolist()
        rows = lines[at].tolist()
        if run[0] != 0:
            faults.append(f"basis {basis} starts at {run[0]} on line {rows[0]}")
        for i in range(1, len(run)):
            if not run[i] > run[i - 1]:
                faults.append(f"basis {basis}'s band on line {rows[i]} is not above the "
                              f"one before")
    if faults:
        raise ValueError(f"{name}: each basis's dur_from must rise down the file from 0; "
                         + "; ".join(faults))
    for column in ("decl_rate", "min_guar_rate"):
        v = pd.to_numeric(tbl[column], errors="coerce")              # noqa: F821
        bad = lines[(~((v > -1) & (v < float("inf")))).to_numpy()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number above -1; it is not on "
                             f"line {bad}")
    return tbl


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

lapse_table_file = "lapse_table.csv"

fund_file = "fund_table.csv"

charge_file = "charge_table.csv"

risk_prem_file = "risk_prem_table.csv"

return_scenario_file = "return_scenario.csv"

crediting_file = "crediting_table.csv"

future_horizon_mth = 120

pd = ("Module", "pandas")
