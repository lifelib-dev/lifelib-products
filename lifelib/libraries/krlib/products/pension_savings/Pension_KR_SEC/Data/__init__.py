# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""Input data shared by every by-policy projection of :mod:`~.Pension_KR_SEC`.

The nine input CSVs are read here, **once per model**, and referenced from
:mod:`~.Pension_KR_SEC.Projection` as ``data``. :mod:`~.Pension_KR_SEC.Projection` is
parameterized by ``point_id``, so each ``Projection[N]`` is a separate ItemSpace with its
own cells cache; if the readers lived there, every model point would re-read every file.
Holding them in an unparameterized Space reads each file once no matter how many policies
are projected.

Inputs are **external files**: plain CSVs in the model folder's parent directory,
``products/pension_savings/``, rather than data stored inside the model. The model folder
therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded values — so a
diff of the model shows logic changes only. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Pension_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

**Six of the tables are Pension_KR_S's**, read in place: the mortality and anchor tables,
the lapse table, and the pricing, expense and tax bases. One copy of each serves both
models, so an edit to one reaches both. Three are this model's own, generated from
:mod:`~.Pension_KR_S` and its tables by ``tools/gen_sec_points.py``: the model point table,
``model_point_table_sec.csv``; the 공시이율 paths on the valuation clock,
``decl_rate_table_sec.csv``, :mod:`~.Pension_KR_S`'s scenarios and each restated or future
row's copy re-based to its month, each row keeping the scenario's ``provenance``; and the
최저보증이율 ladders, ``guar_rate_table_sec.csv``, :mod:`~.Pension_KR_S`'s ladder under a
key of its own, ``modal``, its ``provenance`` kept (KRLIB-SEC-PLAN.md KR5).
:mod:`~.Pension_KR_S`'s ``model_point_table.csv``, ``decl_rate_table.csv`` and
``guar_rate_table.csv`` sit beside them, and this model never opens them.

:func:`input_dir` resolves the directory from ``_model.path.parent`` at run time, so the
model works wherever the repository is checked out. Each file has a filename Reference, a
reader that reads it once, as the file holds it, and a cell that checks it before a value
of it is read:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        model_point_table()             model_point_table_sec.csv
mort_table_file         mort_table(), mort_rates(),     mort_table.csv
                        mort_ages()
mort_anchor_file        mort_anchor_table(),            mort_anchor_table.csv
                        mort_anchors()
lapse_table_file        lapse_table(), lapse_rates()    lapse_table.csv
decl_rate_file          decl_rate_table(),              decl_rate_table_sec.csv
                        decl_paths()
guar_rate_file          guar_rate_table(),              guar_rate_table_sec.csv
                        guar_ladders()
pricing_table_file      pricing_table(),                pricing_table.csv
                        pricing_values()
expense_table_file      expense_table(),                expense_table.csv
                        expense_values()
tax_table_file          tax_table(), tax_values()       tax_table.csv
======================  ==============================  ==========================

**The model point table is checked as it is read.** Its in-force interface is
``policy_count`` and ``duration_mth``, as in ``basiclife.BasicTerm_SE``, and the opening
state of a contract in force: the annuitant's survival and the premiums paid on every
point in force; the 계약자적립액, the loan and the dividends in the deferral; and in payment
the 연금연액 struck at the 연금개시일, its 평가액, the survival to the 연금개시일 and the
vintage struck. Beside them, the basis the contract was issued on: its 공시이율 path, its
최저보증이율 ladder and its 연금사망률. :func:`model_point_table` refuses a table that lacks
a column a formula reads, repeats a ``point_id``, holds a count, a duration or a state no
contract can have, or a contract issued more than ``future_horizon_mth`` months after the
valuation date, 120 as shipped: future new business is written over a stated horizon, so
that no frame runs longer than the frame from issue plus that horizon. Set to 0, the
Reference refuses future new business altogether. It refuses, too, what
:mod:`~.Pension_KR_S` projects without a word, or refuses naming no point: a flag that is
not 0 or 1, which :mod:`~.Pension_KR_S` reads with ``bool``, a blank or a text ``"0"``
reading as on; a code outside its set; an age, a term or a count of years that is not a
whole number below ``2**53`` in size, which :mod:`~.Pension_KR_S` truncates with ``int``;
a 연금개시나이 that is not ``x + m + d``; a 납입기간, a certain period or a 보증지급기간 the
contract's menu does not write; a premium that is not a number above 0; a 추가납입 past its
200% cap or the contribution ceiling; a negative 해약공제액 or dividend, or a dividend on a
무배당 contract; a 납입유예 past its maximum or outside the premium term; and a path, a
ladder or a table the files do not hold. The checks run in turn, and the first that fails
raises, naming the missing column or every point that fails it. Whether a point is still
inside its frame at the valuation date, and whether the contract issues its ages, are rules
of the product, which ``Projection.proj_len`` checks against its own References.

**Each assumption table is checked before a value of it is read.** Its keys are read by
their value, so an age written ``60.0`` is age 60, and a key that is not whole, text among
them, or that is ``2**53`` or more in size, which an int64 key cannot hold whole, is
refused, naming the file, the column and its lines; so are keys that repeat, and a table
that leaves a key a projection reads uncovered. A value that is blank, text, infinite or
outside its range is refused, naming the file, the column and its lines, on every row a
formula can read, whether or not a shipped point reads it. A read below the mortality
table's first age, or of a 공시이율 path before its first month, is refused by the
``Projection`` cell that reads it, naming the point, where :mod:`~.Pension_KR_S`'s lookups
raised ``KeyError`` or an empty ``max()`` and named no point.

.. rubric:: The mortality table is a construction, not a copy

As in :mod:`~.Pension_KR_S`: **no Korean industry mortality table is public.** The
경험생명표 is produced by 보험개발원 and released only as summary statistics
[REG-R33], so ``mort_table.csv`` is a **[std]** Makeham construction on the annuitant basis,
fitted to the six annuitant rates two carriers publish in their 상품요약서 [S1] [S7] and to
the annuity factors one published illustration implies [S2], with a female table set back
four years and a revised vintage at 0.85 times the issue one. Its recipe is
``mort_anchor_table.csv``, which ``Projection.check_mort_law`` re-derives the rates from;
:func:`mort_anchors` holds the recipe to the domain on which that law yields a number at
every age a point reads.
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

    Indexed by ``point_id``.  The in-force interface is ``policy_count``, the contracts the
    point stands for at the valuation date, and ``duration_mth``, the completed policy
    months then, as in ``basiclife.BasicTerm_SE``, and the opening state of a contract in
    force, per policy, measured at the valuation instant, the start of month 0, before any
    month-0 event.  ``n`` below is the 연금개시일's policy month, ``12 (annuity_start_age -
    issue_age + holiday_years)``, and ``g`` the 보증지급기간 in years.  The rest are
    :mod:`~.Pension_KR_S`'s columns, ``rate_scenario`` renamed ``decl_path_id`` for the path
    it now names, but ``pols_if_init``, which ``policy_count`` replaces; and ``policy_id``,
    ``row_kind``, ``source_policy_id`` and ``source_mth``, which label the point or record
    where the generator took each shipped row from and which no formula reads.

    The checks run over the whole table at once, and the first that fails raises
    ``ValueError``, naming the missing column or every point it fails on:

    1. every column a formula or a check reads is present, ``point_id`` first;
    2. no ``point_id`` appears twice;
    3. ``policy_count`` is a number, zero or more;
    4. ``duration_mth`` is a whole number of months, below ``2**53`` in size: positive for
       a contract in force, 0 for one issued at the valuation date, negative for one issued
       later;
    5. no contract is issued more than ``future_horizon_mth`` months after the valuation
       date, so ``duration_mth`` is ``-future_horizon_mth`` or more.  At 0 the model takes
       no future new business, and the message says so; a horizon that is not a finite
       whole number of months, 0 or more, is itself refused (KRLIB-SEC-PLAN.md §4, after
       JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    6. ``min_fund_on``, ``loan_on`` and ``par`` are each 0 or 1, read by value:
       :mod:`~.Pension_KR_S` reads each with ``bool``, which reads a blank as on, and one
       text value in a column makes ``"0"`` read as on;
    7. ``sex`` is M or F, ``payout_form`` ``life_guar`` or ``certain``, ``mort_vintage``
       ``issue``, ``commencement`` or ``ratchet``, and ``lapse_basis`` ``pension`` or
       ``savings``;
    8. ``issue_age``, ``premium_term_y``, ``defer_gap_y``, ``annuity_start_age``,
       ``payout_term_y``, ``guar_term_y`` and ``holiday_years`` are whole numbers, 0 or
       more, below ``2**53`` in size: :mod:`~.Pension_KR_S` reads each with ``int``, which
       truncates 40.5 to 40;
    9. ``annuity_start_age`` is ``issue_age + premium_term_y + defer_gap_y``, which
       :mod:`~.Pension_KR_S` refuses otherwise naming no point;
    10. the menus (``product-spec.md``): a ``premium_term_y`` of 5, 10, 15 or 20 years, or
        전기납, the whole deferral, ``defer_gap_y`` 0, of at least 5 years; on a
        확정기간연금형 point a ``payout_term_y`` of 10, 15 or 20 years, which at 0 divides by
        zero in :mod:`~.Pension_KR_S`; and on a 종신연금형 point a ``guar_term_y`` of 10 or
        20 years;
    11. ``premium_pp`` is a number above 0 and ``addl_prem_pp`` a number, 0 or more, at
        most ``addl_prem_cap_ratio`` times ``premium_pp``, and the two together at most
        the ``contribution_ceiling``, both of which :mod:`~.Pension_KR_S` refuses naming
        no point;
    12. ``surr_chg_rate`` and ``div_rate`` are each a number, 0 or more, and ``div_rate``
        is 0 on a 무배당 point, ``par`` 0, which :mod:`~.Pension_KR_S` refuses naming no
        point, and on a blank reads as declared;
    13. ``holiday_years`` is at most ``holiday_max_years``, which :mod:`~.Pension_KR_S`
        refuses naming no point, and on a point with a 납입유예 the holiday falls inside
        the premium term, ``holiday_start_year`` at most ``premium_term_y``, where
        :mod:`~.Pension_KR_S` would collect premiums past the term;
    14. ``lives_if_init`` is a number from 0 to 1 on every point, exactly 1 on a point not
        yet in force, and above 0 on a 종신연금형 point valued past its 보증지급기간,
        ``duration_mth >= n + 12 g``, whose count the survival is divided by there: an
        annuitant dead past the guarantee owes nothing; and above 0 on a contract in force
        at or before its 연금개시일, ``0 < duration_mth <= n``, on a 종신연금형 point, whose
        count :mod:`~.Pension_KR_S` divides by the survival to the 연금개시일 in every month
        from it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*), and on any point
        counting contracts, a survival of 0 holding none in :mod:`~.Pension_KR_S`, whose
        count through the deferral is the survival times the surrenders' survival: only a
        확정기간연금형 point counting none may carry a survival of 0 there, which its
        instalments do not divide by;
    15. ``cum_prem_pp_init`` is a number, 0 or more, on a contract in force,
        ``duration_mth`` above 0, and blank on one not yet in force; and it lies, to 1e-12
        of itself, between the premiums of the months a 납입유예 cannot have suspended,
        ``(P + Pa) / 12 x max(0, min(d, 12 (m + h)) - 12 h)``, and those of every month
        since issue within the premium term, ``(P + Pa) / 12 x min(d, 12 m)``: no state
        :mod:`~.Pension_KR_S` reaches lies outside, whatever year the model-wide
        ``holiday_start_year`` puts the 납입유예 in;
    16. ``av_pp_init`` is a finite number on a contract in force at or before its
        연금개시일, ``0 < duration_mth <= n``, and blank on every other: a 납입유예 the fund
        cannot bear takes it below 0 in :mod:`~.Pension_KR_S`, which does not end the
        holiday early, and the state is accepted as reached;
    17. ``loan_pp_init`` is a number, 0 or more, on a 보험계약대출 point valued after the
        draw and at or before its 연금개시일, ``12 loan_draw_year < duration_mth <= n``,
        and blank on every other;
    18. ``div_acc_pp_init`` is a finite number on a 배당 point in force at or before its
        연금개시일, and blank on every other; and 0 where its ``div_rate`` is 0, which
        declares none, or where it has been in force one month, the dividend of month 0
        being declared on a fund that opens at nil;
    19. ``annuity_amount_pp_init`` and ``annuity_fund_net_pp_init`` are each a number, 0
        or more, on a contract valued after its 연금개시일, ``duration_mth > n``, history no
        table of today rebuilds (UKLIB-SEC-PLAN.md K14), and blank on every other; and the
        annuity is 0 where its 평가액 is 0, the 연금연액 being struck from the 평가액 by a
        factor (:mod:`~.Pension_KR_S`'s ``F_net / adue x (1 - c)``); an annuity of 0 on a
        평가액 above 0 is history S reaches, under an annuity charge of 1 or a credited rate
        at the switch near -1, whose factor overflows.  The 평가액 is at least
        ``min_fund_ratio`` times ``cum_prem_pp_init``, less 1e-12 of it, on a point whose
        100.1% floor applies, ``min_fund_on`` 1, and that carries no loan and no dividend,
        ``loan_on`` 0 and ``par`` 0: :mod:`~.Pension_KR_S` strikes it there as the fund at
        its floor, ``max(av, min_fund_ratio x cum_prem)``, and no premium moves the
        premiums paid after the 연금개시일; on a 배당 or a loan point no such bound holds,
        a 납입유예's charges taking the dividends below 0 and the loan netting against the
        fund.  And the annuity is at most what its 평가액 can strike, ``12 (1 - c)`` times
        it on a 확정기간연금형 point and ``24/13 (1 - c)`` times it on a 종신연금형 point,
        ``c`` the ``annuity_charge_rate``, to 1e-12 of it: the certain factor is at least
        a twelfth, its first instalment's term, and the life factor at least 13/24, its
        first year less the ``(f - 1) / (2f)`` correction, each met only as the credited
        rate at the switch grows without bound;
    20. ``surv_to_payout_init`` is a number above 0 and at most 1, and at least
        ``lives_if_init``, survival only falling, on a 종신연금형 point valued after its
        연금개시일 inside its 보증지급기간, ``n < duration_mth < n + 12 g``, and blank on
        every other;
    21. ``mort_table_struck`` is set on a ``ratchet`` 종신연금형 point valued after its
        연금개시일, to ``mort_table_issue`` or ``annuitant_revised``, the two the ratchet
        strikes between, and blank on every other;
    22. each point's ``lapse_basis`` is a basis of :func:`lapse_rates`; its
        ``decl_path_id`` a path of :func:`decl_paths`; its ``guar_ladder`` a ladder of
        :func:`guar_ladders`; and each annuitant table it reads, ``mort_table_issue``,
        ``annuitant_revised`` on a ``commencement`` or ``ratchet`` point and
        ``mort_table_struck`` where set, a table :func:`mort_anchors` holds for its sex.
        So reading the table reads the lapse, path, ladder, mortality and anchor tables,
        each checked, and the pricing and tax tables, which rules 11, 13, 17, 19, 23 and 24
        read;
    23. on a 종신연금형 point valued at or before its 연금개시일, on the ``issue`` vintage
        or the ``commencement`` one, ``mort_be_factor`` times the rate of the table its
        deferral reads, ``mort_table_issue`` or ``annuitant_revised``, is below 1 at every
        age the deferral reads, from the attained age at the valuation date to the one
        before ``annuity_age_eff()``: at 1 or more the survival falls to 0 by the
        연금개시일, which :mod:`~.Pension_KR_S` divides every payout month's count by,
        raising its unnamed ``ZeroDivisionError`` (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M18*).  On a ``ratchet`` point the projection decides the table at the
        연금개시일, and on a survival that underflows there the projection alone decides
        it, so each keeps :mod:`~.Pension_KR_S`'s own words, raised by
        ``Projection.pols_if_at``;
    24. on a point valued at or before its 연금개시일, the credited rate there, the
        greater of its path's 공시이율 at month ``n - duration_mth`` and its ladder's
        floor at policy year ``n / 12``, leaves each annuity factor's divisor above 0, as
        :mod:`~.Pension_KR_S` divides by it naming nothing: on a 확정기간연금형 point a rate
        above 0 at which ``d^(12) = f (1 - (1 - i / (1 + i)) ** (1 / f))`` rounds to 0,
        and on a 종신연금형 point one at which ``(1 + i) ** j`` underflows to 0 by the
        table's terminal age, ``j`` to ``omega - annuity_age_eff()``, on each table the
        factor reads, both on a ``ratchet`` point, are refused.
    """
    name = model_point_file                                          # noqa: F821
    table = pd.read_csv(input_dir() / name)                          # noqa: F821
    read = ("point_id", "policy_count", "duration_mth", "sex", "issue_age",
            "premium_term_y", "defer_gap_y", "annuity_start_age", "premium_pp",
            "addl_prem_pp", "payout_form", "payout_term_y", "guar_term_y", "mort_vintage",
            "min_fund_on", "surr_chg_rate", "holiday_years", "loan_on", "par", "div_rate",
            "lapse_basis", "decl_path_id", "guar_ladder", "mort_table_issue",
            "lives_if_init", "cum_prem_pp_init", "av_pp_init", "loan_pp_init",
            "div_acc_pp_init", "annuity_amount_pp_init", "annuity_fund_net_pp_init",
            "surv_to_payout_init", "mort_table_struck")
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
    for column in ("min_fund_on", "loan_on", "par"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v == 0) | (v == 1))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be 0 or 1; it is not at point_id "
                             f"{bad}")
    for column, codes in (("sex", ("M", "F")),
                          ("payout_form", ("life_guar", "certain")),
                          ("mort_vintage", ("issue", "commencement", "ratchet")),
                          ("lapse_basis", ("pension", "savings"))):
        bad = table.index[~table[column].isin(codes)].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be {' or '.join(codes)}; it is not "
                             f"at point_id {bad}")
    ints = {}
    for column in ("issue_age", "premium_term_y", "defer_gap_y", "annuity_start_age",
                   "payout_term_y", "guar_term_y", "holiday_years"):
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
    x, m, d = ints["issue_age"], ints["premium_term_y"], ints["defer_gap_y"]
    bad = table.index[~(ints["annuity_start_age"] == x + m + d)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_start_age must be issue_age + premium_term_y + "
                         f"defer_gap_y; it is not at point_id {bad}")
    bad = table.index[~(m.isin((5, 10, 15, 20)) | ((d == 0) & (m >= 5)))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_term_y must be 5, 10, 15 or 20 years, or the "
                         f"whole deferral, jeongi nap, defer_gap_y 0, of 5 years or more; "
                         f"it is not at point_id {bad}")
    certain = table["payout_form"] == "certain"
    bad = table.index[certain & ~ints["payout_term_y"].isin((10, 15, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: payout_term_y must be 10, 15 or 20 years on a "
                         f"hwakjeong gigan yeongeum-hyeong point; it is not at point_id "
                         f"{bad}")
    g = ints["guar_term_y"]
    bad = table.index[~certain & ~g.isin((10, 20))].tolist()
    if bad:
        raise ValueError(f"{name}: guar_term_y must be 10 or 20 years on a jongsin "
                         f"yeongeum-hyeong point; it is not at point_id {bad}")
    pricing = pricing_values()
    taxes = tax_values()
    premium = pd.to_numeric(table["premium_pp"], errors="coerce")    # noqa: F821
    bad = table.index[~((premium > 0) & (premium < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: premium_pp must be a number above 0; it is not at "
                         f"point_id {bad}")
    addl = pd.to_numeric(table["addl_prem_pp"], errors="coerce")     # noqa: F821
    bad = table.index[~((addl >= 0) & (addl < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: addl_prem_pp must be a number, 0 or more; it is not at "
                         f"point_id {bad}")
    cap = float(pricing.loc["addl_prem_cap_ratio", "value"])
    bad = table.index[addl > cap * premium].tolist()
    if bad:
        raise ValueError(f"{name}: addl_prem_pp must be at most addl_prem_cap_ratio, "
                         f"{cap}, times premium_pp; it is not at point_id {bad}")
    ceiling = float(taxes.loc["contribution_ceiling", "value"])
    bad = table.index[addl + premium > ceiling].tolist()
    if bad:
        raise ValueError(f"{name}: premium_pp + addl_prem_pp must be at most the "
                         f"contribution_ceiling, {ceiling}; it is not at point_id {bad}")
    for column in ("surr_chg_rate", "div_rate"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more; it is not "
                             f"at point_id {bad}")
    div = pd.to_numeric(table["div_rate"], errors="coerce")          # noqa: F821
    par = pd.to_numeric(table["par"], errors="coerce") == 1          # noqa: F821
    bad = table.index[~par & (div != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_rate must be 0 on a mubaedang point, par 0; it is "
                         f"not at point_id {bad}")
    h = ints["holiday_years"]
    most = float(pricing.loc["holiday_max_years", "value"])
    bad = table.index[h > most].tolist()
    if bad:
        raise ValueError(f"{name}: holiday_years must be at most holiday_max_years, "
                         f"{int(most)}; it is not at point_id {bad}")
    start = float(pricing.loc["holiday_start_year", "value"])
    bad = table.index[(h > 0) & (m < start)].tolist()
    if bad:
        raise ValueError(f"{name}: a napip yuye must fall inside the premium term, "
                         f"holiday_start_year, {int(start)}, at most premium_term_y; it "
                         f"does not at point_id {bad}")
    n = 12 * (ints["annuity_start_age"] - x + h)
    in_force = months > 0
    deferral = in_force & (months <= n)
    payout = months > n
    life = ~certain
    lives = pd.to_numeric(table["lives_if_init"], errors="coerce")   # noqa: F821
    bad = table.index[~((lives >= 0) & (lives <= 1))].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be a number from 0 to 1; it is not "
                         f"at point_id {bad}")
    bad = table.index[~in_force & (lives != 1)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be 1 on a contract not yet in "
                         f"force; it is not at point_id {bad}")
    bad = table.index[life & (months >= n + 12 * g) & ~(lives > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be above 0 on a jongsin "
                         f"yeongeum-hyeong point valued past its bojeung jigeup gigan, "
                         f"whose count it divides; it is not at point_id {bad}")
    bad = table.index[deferral & (life | (count > 0)) & ~(lives > 0)].tolist()
    if bad:
        raise ValueError(f"{name}: lives_if_init must be above 0 on a contract in force at "
                         f"or before its yeongeum gaesiil, on a jongsin yeongeum-hyeong "
                         f"point, whose count is divided by the survival to the yeongeum "
                         f"gaesiil, and on any point counting contracts, a survival of 0 "
                         f"holding none; it is not at point_id {bad}")
    paid = pd.to_numeric(table["cum_prem_pp_init"], errors="coerce")  # noqa: F821
    bad = table.index[in_force & ~((paid >= 0) & (paid < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must be a number, 0 or more, on a "
                         f"contract in force; it is not at point_id {bad}")
    instalment = (premium + addl) / 12.0
    most = instalment * months.clip(upper=12 * m)
    least = instalment * (months.clip(upper=12 * (m + h)) - 12 * h).clip(lower=0)
    bad = table.index[in_force & ~((paid <= most * (1.0 + 1e-12))
                                   & (paid >= least * (1.0 - 1e-12)))].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must lie between the premiums of the "
                         f"months a napip yuye cannot have suspended and those of every "
                         f"month since issue within the premium term, to 1e-12; it does "
                         f"not at point_id {bad}")
    bad = table.index[~in_force & table["cum_prem_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: cum_prem_pp_init must be blank on a contract not yet "
                         f"in force, whose premiums paid open at nil; it is not at "
                         f"point_id {bad}")
    fund = pd.to_numeric(table["av_pp_init"], errors="coerce")       # noqa: F821
    bad = table.index[deferral & ~(fund - fund == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be a finite number on a contract in "
                         f"force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    bad = table.index[~deferral & table["av_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: av_pp_init must be blank but on a contract in force at "
                         f"or before its yeongeum gaesiil; it is not at point_id {bad}")
    draw = 12 * int(float(pricing.loc["loan_draw_year", "value"]))
    loan_on = pd.to_numeric(table["loan_on"], errors="coerce") == 1  # noqa: F821
    drawn = loan_on & (months > draw) & (months <= n)
    loan = pd.to_numeric(table["loan_pp_init"], errors="coerce")     # noqa: F821
    bad = table.index[drawn & ~((loan >= 0) & (loan < float("inf")))].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be a number, 0 or more, on a loan "
                         f"point valued after the draw and at or before its yeongeum "
                         f"gaesiil; it is not at point_id {bad}")
    bad = table.index[~drawn & table["loan_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: loan_pp_init must be blank but on a loan point valued "
                         f"after the draw and at or before its yeongeum gaesiil; it is "
                         f"not at point_id {bad}")
    declared = par & deferral
    acc = pd.to_numeric(table["div_acc_pp_init"], errors="coerce")   # noqa: F821
    bad = table.index[declared & ~(acc - acc == 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be a finite number on a baedang "
                         f"point in force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    bad = table.index[declared & ((div == 0) | (months == 1)) & (acc != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be 0 on a baedang point whose "
                         f"div_rate is 0, which declares none, or in force one month, "
                         f"whose fund opened at nil; it is not at point_id {bad}")
    bad = table.index[~declared & table["div_acc_pp_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: div_acc_pp_init must be blank but on a baedang point "
                         f"in force at or before its yeongeum gaesiil; it is not at "
                         f"point_id {bad}")
    for column in ("annuity_amount_pp_init", "annuity_fund_net_pp_init"):
        v = pd.to_numeric(table[column], errors="coerce")            # noqa: F821
        bad = table.index[payout & ~((v >= 0) & (v < float("inf")))].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be a number, 0 or more, on a "
                             f"contract valued after its yeongeum gaesiil; it is not at "
                             f"point_id {bad}")
        bad = table.index[~payout & table[column].notna()].tolist()
        if bad:
            raise ValueError(f"{name}: {column} must be blank but on a contract valued "
                             f"after its yeongeum gaesiil; it is not at point_id {bad}")
    amount = pd.to_numeric(table["annuity_amount_pp_init"], errors="coerce")  # noqa: F821
    net = pd.to_numeric(table["annuity_fund_net_pp_init"], errors="coerce")   # noqa: F821
    bad = table.index[payout & (net == 0) & (amount != 0)].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_amount_pp_init must be 0 where "
                         f"annuity_fund_net_pp_init is 0, the yeongeon-aek being struck "
                         f"from the pyeonggaaek; it is not at point_id {bad}")
    floor_on = pd.to_numeric(table["min_fund_on"], errors="coerce") == 1  # noqa: F821
    ratio = float(pricing.loc["min_fund_ratio", "value"])
    bad = table.index[payout & floor_on & ~loan_on & ~par
                      & (net < ratio * paid * (1.0 - 1e-12))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_fund_net_pp_init must be at least "
                         f"min_fund_ratio, {ratio}, times cum_prem_pp_init, to 1e-12, on a "
                         f"contract valued after its yeongeum gaesiil whose floor applies, "
                         f"min_fund_on 1, with no loan and no dividend, loan_on 0 and par "
                         f"0; it is not at point_id {bad}")
    charge = float(pricing.loc["annuity_charge_rate", "value"])
    scale = certain.map({True: 12.0, False: 24.0 / 13.0})
    bad = table.index[payout & (amount > net * (scale * (1.0 - charge))
                                * (1.0 + 1e-12))].tolist()
    if bad:
        raise ValueError(f"{name}: annuity_amount_pp_init must be at most what its "
                         f"annuity_fund_net_pp_init can strike, 12 times it on a hwakjeong "
                         f"gigan yeongeum-hyeong point and 24/13 times it on a jongsin "
                         f"yeongeum-hyeong point, less the annuity_charge_rate, {charge}, "
                         f"to 1e-12; it is not at point_id {bad}")
    guaranteed = life & payout & (months < n + 12 * g)
    surv = pd.to_numeric(table["surv_to_payout_init"], errors="coerce")  # noqa: F821
    bad = table.index[guaranteed & ~((surv > 0) & (surv <= 1)
                                     & (surv >= lives))].tolist()
    if bad:
        raise ValueError(f"{name}: surv_to_payout_init must be a number above 0, at most "
                         f"1 and at least lives_if_init on a jongsin yeongeum-hyeong point "
                         f"valued inside its bojeung jigeup gigan; it is not at point_id "
                         f"{bad}")
    bad = table.index[~guaranteed & table["surv_to_payout_init"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: surv_to_payout_init must be blank but on a jongsin "
                         f"yeongeum-hyeong point valued inside its bojeung jigeup gigan; "
                         f"it is not at point_id {bad}")
    ratchet = (table["mort_vintage"] == "ratchet") & life & payout
    bad = table.index[ratchet & table["mort_table_struck"].isna()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be set on a ratchet jongsin "
                         f"yeongeum-hyeong point valued after its yeongeum gaesiil; it is "
                         f"not at point_id {bad}")
    struck = table["mort_table_struck"]
    bad = table.index[ratchet & ~((struck == table["mort_table_issue"])
                                  | (struck == "annuitant_revised"))].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be mort_table_issue or "
                         f"annuitant_revised, the two the ratchet strikes between; it is "
                         f"not at point_id {bad}")
    bad = table.index[~ratchet & table["mort_table_struck"].notna()].tolist()
    if bad:
        raise ValueError(f"{name}: mort_table_struck must be blank but on a ratchet "
                         f"jongsin yeongeum-hyeong point valued after its yeongeum "
                         f"gaesiil; it is not at point_id {bad}")
    # join keys, last
    bases = set(lapse_rates().index.get_level_values("basis"))
    bad = table.index[~table["lapse_basis"].isin(bases)].tolist()
    if bad:
        raise ValueError(f"{name}: lapse_basis must be a basis of {lapse_table_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    paths = set(decl_paths().index.get_level_values("decl_path_id"))
    bad = table.index[~table["decl_path_id"].isin(paths)].tolist()
    if bad:
        raise ValueError(f"{name}: decl_path_id must be a path of {decl_rate_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    ladders = set(guar_ladders().index.get_level_values("guar_ladder"))
    bad = table.index[~table["guar_ladder"].isin(ladders)].tolist()
    if bad:
        raise ValueError(f"{name}: guar_ladder must be a ladder of {guar_rate_file}; it "
                         f"is not at point_id {bad}")                # noqa: F821
    held = set(mort_ages().index) & {(t, s) for t, s, _ in mort_anchors().index}
    revised = table["mort_vintage"] != "issue"
    bad = [label for label in table.index
           if (table.at[label, "mort_table_issue"], table.at[label, "sex"]) not in held
           or (revised[label]
               and ("annuitant_revised", table.at[label, "sex"]) not in held)
           or (ratchet[label]
               and (table.at[label, "mort_table_struck"], table.at[label, "sex"])
               not in held)]
    if bad:
        raise ValueError(f"{name}: each annuitant table a point reads, mort_table_issue, "
                         f"annuitant_revised on a commencement or ratchet point and "
                         f"mort_table_struck where set, must be a table of "
                         f"{mort_table_file} and {mort_anchor_file} for the point's sex; "
                         f"it is not at point_id {bad}")             # noqa: F821
    # the zero divisors the tables and the point decide, which Pension_KR_S raises unnamed
    factor = float(pricing.loc["mort_be_factor", "value"])
    rates = {key: float(v) for key, v in mort_rates()["mort_rate"].items()}
    omegas = {(t, s): int(v) for (t, s, item), v in mort_anchors()["value"].items()
              if item == "omega_age"}
    vintage = table["mort_vintage"]
    deferred = months <= n
    bad = []
    for label in table.index[life & deferred & (vintage != "ratchet")]:
        tbl = (table.at[label, "mort_table_issue"] if vintage[label] == "issue"
               else "annuitant_revised")
        sex = table.at[label, "sex"]
        start = int(x[label]) + max(int(months[label]), 0) // 12
        stop = min(int(x[label]) + int(n[label]) // 12, omegas[(tbl, sex)])
        if any(factor * rates[(tbl, sex, age)] >= 1.0 for age in range(start, stop)
               if (tbl, sex, age) in rates):
            bad.append(label)
    if bad:
        raise ValueError(f"{name}: mort_be_factor, {factor}, times the rate of the table "
                         f"a jongsin yeongeum-hyeong point's deferral reads must be below "
                         f"1 at every age it reads, the survival to the yeongeum gaesiil, "
                         f"which its count is divided by from there, falling to 0 "
                         f"otherwise; it is not at point_id {bad}")
    path_of, ladder_of = {}, {}
    for (path, month), rate in decl_paths()["decl_rate"].items():
        path_of.setdefault(path, []).append((month, float(rate)))
    for (ladder, year), rate in guar_ladders()["min_guar_rate"].items():
        ladder_of.setdefault(ladder, []).append((year, float(rate)))
    f = int(float(pricing.loc["annuity_freq", "value"]))
    certain_bad, life_bad = [], []
    for label in table.index[deferred]:
        at = int(n[label]) - int(months[label])
        held = [(month, rate) for month, rate in path_of[table.at[label, "decl_path_id"]]
                if month <= at]
        if not held:
            continue
        year = int(n[label]) // 12
        floor = max((y, rate) for y, rate in ladder_of[table.at[label, "guar_ladder"]]
                    if y <= year)[1]
        i = max(max(held)[1], floor)
        if certain[label]:
            if i > 0.0 and f * (1.0 - (1.0 - i / (1.0 + i)) ** (1.0 / f)) == 0.0:
                certain_bad.append(label)
            continue
        x0 = int(x[label]) + int(n[label]) // 12
        sex = table.at[label, "sex"]
        read = {"issue": [table.at[label, "mort_table_issue"]],
                "commencement": ["annuitant_revised"],
                "ratchet": [table.at[label, "mort_table_issue"], "annuitant_revised"]}
        if any(omegas[(tbl, sex)] >= x0 and (1.0 + i) ** (omegas[(tbl, sex)] - x0) == 0.0
               for tbl in read[vintage[label]]):
            life_bad.append(label)
    if certain_bad:
        raise ValueError(f"{name}: the credited rate at the yeongeum gaesiil, the greater "
                         f"of the decl_path_id's gongsi iyul and the guar_ladder's floor "
                         f"there, must leave the hwakjeong gigan yeongeum-hyeong factor's "
                         f"d^(12), which it divides by, above 0 where the rate is above 0; "
                         f"it does not at point_id {certain_bad}")
    if life_bad:
        raise ValueError(f"{name}: the credited rate at the yeongeum gaesiil, the greater "
                         f"of the decl_path_id's gongsi iyul and the guar_ladder's floor "
                         f"there, must leave (1 + i) ** j, which the jongsin "
                         f"yeongeum-hyeong factor divides by, above 0 at every year j to "
                         f"the terminal age of each table it reads; it does not at "
                         f"point_id {life_bad}")
    return table


def mort_table():
    """*mort_table.csv* as the file holds it, unsorted, on a default index.

    Row ``r`` is the file's line ``r + 2``, the header line 1, so that :func:`mort_rates`
    names a fault by the file's own lines.  The file is read here, once.
    """
    return pd.read_csv(input_dir() / mort_table_file)                # noqa: F821


def mort_rates():
    """The [std] annuitant mortality rates by table, sex and age, checked, indexed by
    ``table``, ``sex`` and ``age`` and sorted, as :mod:`~.Pension_KR_S` reads them.

    Two vintages live in the file under the ``table`` key: ``annuitant_issue``, the basis
    filed at 가입, and ``annuitant_revised``, the lighter table a 경험생명표 revision would
    produce.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``table``, ``sex``, ``age`` and ``mort_rate`` are present;
    2. ``table`` is text and ``sex`` M or F;
    3. ``age`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(table, sex, age)`` appears twice;
    5. each table and sex's ages run without a gap from its first, the first age missing
       named;
    6. ``mort_rate`` is a number from 0 to 1.
    """
    name = mort_table_file                                           # noqa: F821
    lines = mort_table()
    for column in ("table", "sex", "age", "mort_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["table"].map(lambda v: isinstance(v, str))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: table must be text; it is not on line {bad}")
    bad = (lines.index[~lines["sex"].isin(("M", "F"))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: sex must be M or F; it is not on line {bad}")
    ages = pd.to_numeric(lines["age"], errors="coerce")              # noqa: F821
    bad = (lines.index[~((ages >= 0) & (ages % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: age must be a whole number, 0 or more; it is not on "
                         f"line {bad}")
    bad = (lines.index[~(ages < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: age must be below 2**53; it is not on line {bad}")
    keyed = lines.assign(age=ages.astype("int64"))
    twice = keyed.duplicated(["table", "sex", "age"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (table, sex, age) must appear once; one appears "
                         f"twice on line {bad}")
    for (table, sex), group in keyed.groupby(["table", "sex"], sort=True):
        held = set(group["age"].tolist())
        first = min(held)
        gap = min(age for age in range(first, first + len(held) + 1) if age not in held)
        if gap < max(held):
            raise ValueError(f"{name}: the ages of {table} {sex} must run without a gap "
                             f"from its first, {first}; no line holds age {gap}")
    rates = pd.to_numeric(lines["mort_rate"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: mort_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["table", "sex", "age"]).sort_index()


def mort_ages():
    """The first and last age :func:`mort_rates` holds for each table and sex, indexed by
    ``table`` and ``sex``, as int64 columns ``first`` and ``last``.

    ``Projection.mort_rate_at_age`` reads the first to refuse a read below it, naming the
    point; :func:`mort_anchors` holds the last to the terminal age less one.
    """
    ages = mort_rates().reset_index()
    first = ages.groupby(["table", "sex"])["age"].min()
    last = ages.groupby(["table", "sex"])["age"].max()
    return pd.DataFrame({"first": first, "last": last})              # noqa: F821


def mort_anchor_table():
    """*mort_anchor_table.csv* as the file holds it, unsorted, on a default index.

    The law parameters, the terminal age and the published anchor rates, by table and sex,
    read here, once; :func:`mort_anchors` checks it.
    """
    return pd.read_csv(input_dir() / mort_anchor_file)               # noqa: F821


def mort_anchors():
    """The [std] construction's parameters by table, sex and item, checked, indexed by
    ``table``, ``sex`` and ``item`` and sorted, as :mod:`~.Pension_KR_S` reads them.

    The ``law_a``, ``law_b``, ``law_c``, ``age_setback`` and ``improve_factor`` rows are
    what ``Projection.check_mort_law`` re-derives the rates from, and ``omega_age`` is the
    terminal age; the ``pub_q_*`` rows quote the published anchor rates and no formula
    reads them.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``table``, ``sex``, ``item`` and ``value`` are present;
    2. no ``(table, sex, item)`` appears twice;
    3. each table and sex of :func:`mort_rates` holds the six items a formula reads, and
       each table and sex that holds a terminal age has rates;
    4. each of the six is a finite number, ``law_c`` above 0, ``improve_factor`` 0 or
       more, and ``omega_age`` a whole number of at least 1, below ``2**53`` in size;
    5. the rates of each table and sex run to its terminal age less one, the last age a
       projection reads a rate at, ``q`` being 1 from it;
    6. the law, ``A + B c**y``, ``y = max(0, x - setback)``, is a number whose
       ``exp(-mu)`` is one at each age from the table's first to its terminal age: where it
       is not, :mod:`~.Pension_KR_S`'s ``mort_rate_law`` raises ``OverflowError`` or
       ``TypeError`` naming nothing, which ``Projection.check_mort_law`` would meet.
    """
    name = mort_anchor_file                                          # noqa: F821
    lines = mort_anchor_table()
    for column in ("table", "sex", "item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["table", "sex", "item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (table, sex, item) must appear once; one appears "
                         f"twice on line {bad}")
    items = ("law_a", "law_b", "law_c", "age_setback", "improve_factor", "omega_age")
    ages = mort_ages()
    keys = set(zip(lines["table"], lines["sex"], lines["item"]))
    for table, sex in ages.index:
        missing = [item for item in items if (table, sex, item) not in keys]
        if missing:
            raise ValueError(f"{name}: {table} {sex} must hold {', '.join(items)}; it "
                             f"lacks {', '.join(missing)}")
    held = set(ages.index)
    bad = (lines.index[(lines["item"] == "omega_age")
                       & ~pd.Series([(a, b) in held for a, b in               # noqa: F821
                                     zip(lines["table"], lines["sex"])],
                                    index=lines.index)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each table and sex given a terminal age must have "
                         f"rates in {mort_table_file}; it has none on line {bad}")  # noqa
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    read = lines["item"].isin(items)
    bad = (lines.index[read & ~(values - values == 0)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: value must be a finite number on each item a formula "
                         f"reads; it is not on line {bad}")
    bad = (lines.index[(lines["item"] == "law_c") & ~(values > 0)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: law_c must be above 0; it is not on line {bad}")
    bad = (lines.index[(lines["item"] == "improve_factor") & ~(values >= 0)]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: improve_factor must be 0 or more; it is not on line "
                         f"{bad}")
    omega = lines["item"] == "omega_age"
    bad = (lines.index[omega & ~((values >= 1) & (values % 1 == 0)
                                 & (values < 2.0 ** 53))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: omega_age must be a whole number, 1 or more, below "
                         f"2**53; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index(["table", "sex", "item"]).sort_index()
    for table, sex in ages.index:
        top = int(keyed.loc[(table, sex, "omega_age"), "value"])
        if ages.loc[(table, sex), "last"] < top - 1:
            raise ValueError(
                f"{name}: {table} {sex} has terminal age {top}, but {mort_table_file} "
                f"gives its rates only to age {int(ages.loc[(table, sex), 'last'])}, "
                f"short of {top - 1}")                               # noqa: F821
        a = float(keyed.loc[(table, sex, "law_a"), "value"])
        b = float(keyed.loc[(table, sex, "law_b"), "value"])
        c = float(keyed.loc[(table, sex, "law_c"), "value"])
        setback = float(keyed.loc[(table, sex, "age_setback"), "value"])
        for x in range(int(ages.loc[(table, sex), "first"]), top):
            y = max(0.0, x - setback)
            try:
                q = 1.0 - math.exp(-(a + b * c ** y))                # noqa: F821
            except (OverflowError, TypeError):
                q = float("nan")
            if not q - q == 0.0:
                raise ValueError(
                    f"{name}: the law of {table} {sex}, A + B c**y, yields no rate at age "
                    f"{x}, which a projection reads; its parameters are outside the "
                    f"law's domain")
    return keyed


def lapse_table():
    """*lapse_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`lapse_rates` checks it."""
    return pd.read_csv(input_dir() / lapse_table_file)               # noqa: F821


def lapse_rates():
    """The [std] 해지 rates by basis, segment and policy year, checked, indexed by
    ``basis``, ``segment`` and ``from_year`` and sorted, as :mod:`~.Pension_KR_S` reads
    them.

    ``from_year`` is the first **0-based** policy year index the rate applies from, on the
    policy clock.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``basis``, ``segment``, ``from_year`` and ``lapse_rate`` are present;
    2. ``segment`` is ``premium_paying``, ``paid_up`` or ``in_payment``;
    3. ``from_year`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(basis, segment, from_year)`` appears twice;
    5. each basis holds a ``premium_paying`` rate from year 0, and a ``paid_up`` and an
       ``in_payment`` rate at year 0, the keys ``Projection.lapse_rate`` reads;
    6. ``lapse_rate`` is a number from 0 to 1: past 1 the monthly rate is complex.
    """
    name = lapse_table_file                                          # noqa: F821
    lines = lapse_table()
    for column in ("basis", "segment", "from_year", "lapse_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    segments = ("premium_paying", "paid_up", "in_payment")
    bad = (lines.index[~lines["segment"].isin(segments)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: segment must be premium_paying, paid_up or "
                         f"in_payment; it is not on line {bad}")
    years = pd.to_numeric(lines["from_year"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((years >= 0) & (years % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(years < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be below 2**53; it is not on line "
                         f"{bad}")
    keyed = lines.assign(from_year=years.astype("int64"))
    twice = keyed.duplicated(["basis", "segment", "from_year"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (basis, segment, from_year) must appear once; one "
                         f"appears twice on line {bad}")
    keys = set(zip(keyed["basis"], keyed["segment"], keyed["from_year"]))
    for basis in sorted(set(keyed["basis"])):
        missing = [segment for segment in segments if (basis, segment, 0) not in keys]
        if missing:
            raise ValueError(f"{name}: basis {basis} must hold a rate at from_year 0 in "
                             f"each segment; it lacks {', '.join(missing)}")
    rates = pd.to_numeric(lines["lapse_rate"], errors="coerce")      # noqa: F821
    bad = (lines.index[~((rates >= 0) & (rates <= 1))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: lapse_rate must be a number from 0 to 1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["basis", "segment", "from_year"]).sort_index()


def decl_rate_table():
    """*decl_rate_table_sec.csv* as the file holds it, unsorted, on a default index; read
    here, once.  :func:`decl_paths` checks it."""
    return pd.read_csv(input_dir() / decl_rate_file)                 # noqa: F821


def decl_paths():
    """The 공시이율 paths on the valuation clock, checked, indexed by ``decl_path_id`` and
    ``from_mth`` and sorted.

    This model's own file (D7, D8): :mod:`~.Pension_KR_S`'s scenarios, ``base``, ``floor``
    and ``hybrid``, at ``from_mth = 12 from_year``, which a point issued at the valuation
    date reads, and each restated or future row's copy re-based to its month, ``base-M125``
    or ``hybrid-F13``, by ``kr_sec_support.shift_months``, each keeping the scenario's
    ``provenance`` (KRLIB-SEC-PLAN.md KR5).  A path's rate at month ``t`` is its last row's
    at or before ``t``.  The checks, in turn, each naming the file, the column and its
    lines:

    1. the columns ``decl_path_id``, ``from_mth`` and ``decl_rate`` are present;
    2. ``decl_path_id`` is text;
    3. ``from_mth`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(decl_path_id, from_mth)`` appears twice;
    5. ``decl_rate`` is a number above -1, the domain of a real credited rate: at or below
       -1 the monthly rate is complex or the account divides by zero (a domain chosen, as
       ``reinst_int_rate``'s is, JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*).
    """
    name = decl_rate_file                                            # noqa: F821
    lines = decl_rate_table()
    for column in ("decl_path_id", "from_mth", "decl_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["decl_path_id"].map(lambda v: isinstance(v, str))]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: decl_path_id must be text; it is not on line {bad}")
    months = pd.to_numeric(lines["from_mth"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((months >= 0) & (months % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_mth must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(months < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_mth must be below 2**53; it is not on line {bad}")
    keyed = lines.assign(from_mth=months.astype("int64"))
    twice = keyed.duplicated(["decl_path_id", "from_mth"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (decl_path_id, from_mth) must appear once; one "
                         f"appears twice on line {bad}")
    rates = pd.to_numeric(lines["decl_rate"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((rates > -1) & (rates < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: decl_rate must be a number above -1; it is not on line "
                         f"{bad}")
    return keyed.set_index(["decl_path_id", "from_mth"]).sort_index()


def guar_rate_table():
    """*guar_rate_table_sec.csv* as the file holds it, unsorted, on a default index; read
    here, once.  :func:`guar_ladders` checks it."""
    return pd.read_csv(input_dir() / guar_rate_file)                 # noqa: F821


def guar_ladders():
    """The 최저보증이율 ladders by ladder and policy year, checked, indexed by
    ``guar_ladder`` and ``from_year`` and sorted.

    This model's own file (KRLIB-SEC-PLAN.md §6.8, *Decided* 2): :mod:`~.Pension_KR_S`'s
    ladder under the key ``modal``, the modal current ladder [S1] [S2] [S13], each row
    keeping its ``provenance`` (KR5); a contract sold under another ladder names its own.
    ``from_year`` is the first **0-based** policy year index the floor applies from, on the
    policy clock.  The checks, in turn, each naming the file, the column and its lines:

    1. the columns ``guar_ladder``, ``from_year`` and ``min_guar_rate`` are present;
    2. ``guar_ladder`` is text;
    3. ``from_year`` is a whole number, 0 or more, below ``2**53`` in size;
    4. no ``(guar_ladder, from_year)`` appears twice;
    5. each ladder holds a floor from year 0, which ``Projection.min_guar_rate`` reads
       first;
    6. ``min_guar_rate`` is a number above -1, the domain of a real credited rate, as the
       paths' (a domain chosen).
    """
    name = guar_rate_file                                            # noqa: F821
    lines = guar_rate_table()
    for column in ("guar_ladder", "from_year", "min_guar_rate"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    bad = (lines.index[~lines["guar_ladder"].map(lambda v: isinstance(v, str))]
           + 2).tolist()
    if bad:
        raise ValueError(f"{name}: guar_ladder must be text; it is not on line {bad}")
    years = pd.to_numeric(lines["from_year"], errors="coerce")       # noqa: F821
    bad = (lines.index[~((years >= 0) & (years % 1 == 0))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be a whole number, 0 or more; it is not "
                         f"on line {bad}")
    bad = (lines.index[~(years < 2.0 ** 53)] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: from_year must be below 2**53; it is not on line "
                         f"{bad}")
    keyed = lines.assign(from_year=years.astype("int64"))
    twice = keyed.duplicated(["guar_ladder", "from_year"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each (guar_ladder, from_year) must appear once; one "
                         f"appears twice on line {bad}")
    for ladder, group in keyed.groupby("guar_ladder", sort=True):
        if 0 not in set(group["from_year"]):
            bad = (group.index + 2).tolist()
            raise ValueError(f"{name}: ladder {ladder} must hold a floor from year 0; it "
                             f"does not on line {bad}")
    rates = pd.to_numeric(lines["min_guar_rate"], errors="coerce")   # noqa: F821
    bad = (lines.index[~((rates > -1) & (rates < float("inf")))] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: min_guar_rate must be a number above -1; it is not on "
                         f"line {bad}")
    return keyed.set_index(["guar_ladder", "from_year"]).sort_index()


def pricing_table():
    """*pricing_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`pricing_values` checks it."""
    return pd.read_csv(input_dir() / pricing_table_file)             # noqa: F821


def pricing_values():
    """The pricing, charge and module basis, checked, indexed by ``item``.

    Every item a formula reads is present and a number in its range, each naming the file's
    lines where it is not:

    * ``prem_freq`` and ``annuity_freq`` exactly 12: the instalments are monthly, and
      :mod:`~.Pension_KR_S` prices the factor at the frequency while it always pays ``B /
      12`` (KRLIB-SEC-PLAN.md §6.8, *Decided* 8);
    * the charge rates, ``acq_charge_rate``, ``maint_charge_rate``,
      ``maint_charge_rate_paid_up``, ``addl_charge_rate`` and ``annuity_charge_rate``, the
      별표 14 coefficients ``surr_chg_cap_rate`` and ``surr_chg_cap_rate_par``, and
      ``loan_draw_frac``, a share of the 해약환급금, each from 0 to 1; and
      ``acq_charge_rate`` and ``maint_charge_rate`` together at most 1, the 기본보험료
      bearing both: past it the premium credits the fund less than nothing;
    * the rates ``prem_int_rate``, ``avg_decl_rate``, ``div_int_rate`` and ``loan_rate``
      each above -1, the domain of a real compounding rate (a domain chosen);
    * the counts of years ``acq_charge_years``, ``loan_draw_year``, ``holiday_start_year``,
      ``holiday_max_years`` and ``surr_chg_cap_term_cap`` each a whole number, 0 or more,
      below ``2**53``, which :mod:`~.Pension_KR_S` reads with ``int`` or compares with
      months, and the C step's int would cut; ``surr_chg_cap_level_years`` a whole number
      of at least 1, a divisor; and ``surr_chg_years`` a whole number of at least 2, the
      run-off dividing by ``surr_chg_years - 1``, which at 1 divides by zero in
      :mod:`~.Pension_KR_S`;
    * ``addl_prem_cap_ratio``, ``min_fund_ratio`` and ``mort_be_factor`` each a number, 0
      or more.
    """
    name = pricing_table_file                                        # noqa: F821
    lines = pricing_table()
    tests = {"share": lambda v: bool(v >= 0 and v <= 1),
             "rate": lambda v: bool(v > -1 and v < float("inf")),
             "years": lambda v: bool(v >= 0 and v % 1 == 0 and v < 2.0 ** 53),
             "positive": lambda v: bool(v >= 0 and v < float("inf")),
             "twelve": lambda v: bool(v == 12),
             "divisor": lambda v: bool(v >= 1 and v % 1 == 0 and v < 2.0 ** 53),
             "runoff": lambda v: bool(v >= 2 and v % 1 == 0 and v < 2.0 ** 53)}
    share = ("share", "a number from 0 to 1")
    rate = ("rate", "a number above -1")
    years = ("years", "a whole number, 0 or more, below 2**53")
    positive = ("positive", "a number, 0 or more")
    domains = {
        "prem_freq": ("twelve", "12"),
        "annuity_freq": ("twelve", "12"),
        "prem_int_rate": rate,
        "avg_decl_rate": rate,
        "acq_charge_rate": share,
        "acq_charge_years": years,
        "maint_charge_rate": share,
        "maint_charge_rate_paid_up": share,
        "addl_charge_rate": share,
        "addl_prem_cap_ratio": positive,
        "annuity_charge_rate": share,
        "min_fund_ratio": positive,
        "mort_be_factor": positive,
        "surr_chg_years": ("runoff", "a whole number, 2 or more, below 2**53"),
        "surr_chg_cap_rate": share,
        "surr_chg_cap_rate_par": share,
        "surr_chg_cap_term_cap": years,
        "surr_chg_cap_level_years": ("divisor", "a whole number, 1 or more, below 2**53"),
        "loan_rate": rate,
        "loan_draw_frac": share,
        "loan_draw_year": years,
        "holiday_start_year": years,
        "holiday_max_years": years,
        "div_int_rate": rate,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    charges = (float(keyed.loc["acq_charge_rate", "value"])
               + float(keyed.loc["maint_charge_rate", "value"]))
    if charges > 1:
        bad = (lines.index[lines["item"].isin(("acq_charge_rate", "maint_charge_rate"))]
               + 2).tolist()
        raise ValueError(f"{name}: acq_charge_rate + maint_charge_rate must be at most 1, "
                         f"the gibon boheomnyo bearing both; it is {charges} on line "
                         f"{bad}")
    return keyed


def expense_table():
    """*expense_table.csv* as the file holds it, unsorted, on a default index; read here,
    once.  :func:`expense_values` checks it."""
    return pd.read_csv(input_dir() / expense_table_file)             # noqa: F821


def expense_values():
    """The best-estimate cash expense and commission levels, checked, indexed by ``item``.

    These are **cash flows**, separate from the 계약체결비용 and 계약관리비용 of
    :func:`pricing_values`.  Every item a formula reads is present and a number in its
    range, each naming the file's lines where it is not: the four expense amounts and the
    two commission rates each a number, 0 or more, and ``inflation_rate`` a number above
    -1 (a domain chosen).
    """
    name = expense_table_file                                        # noqa: F821
    lines = expense_table()
    tests = {"rate": lambda v: bool(v > -1 and v < float("inf")),
             "positive": lambda v: bool(v >= 0 and v < float("inf"))}
    positive = ("positive", "a number, 0 or more")
    domains = {
        "expense_acq": positive,
        "expense_maint_defer": positive,
        "expense_maint_payout": positive,
        "expense_claim": positive,
        "inflation_rate": ("rate", "a number above -1"),
        "comm_init_rate": positive,
        "comm_renewal_rate": positive,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    return keyed


def tax_table():
    """*tax_table.csv* as the file holds it, unsorted, on a default index; read here, once.
    :func:`tax_values` checks it."""
    return pd.read_csv(input_dir() / tax_table_file)                 # noqa: F821


def tax_values():
    """The 연금저축 tax parameters, checked, indexed by ``item``.

    **None of these is an insurer cash flow.**  Every item a formula reads is present and a
    number in its range, each naming the file's lines where it is not: the five rates, the
    세액공제's and the four withholding bands', each from 0 to 1, as is the 기타소득세 rate;
    the 세액공제 cap and the contribution ceiling each a number, 0 or more; the three limbs
    of the 연금수령 test, ``min_annuity_age``, ``min_account_years`` and
    ``limit_denominator_base``, each a whole number, 0 or more, below ``2**53``; and
    ``limit_uplift`` a number, 0 or more.  ``credit_rate_high_income``,
    ``credit_income_threshold`` and ``aggregation_threshold`` are read by no formula and
    held to nothing.
    """
    name = tax_table_file                                            # noqa: F821
    lines = tax_table()
    tests = {"share": lambda v: bool(v >= 0 and v <= 1),
             "years": lambda v: bool(v >= 0 and v % 1 == 0 and v < 2.0 ** 53),
             "positive": lambda v: bool(v >= 0 and v < float("inf"))}
    share = ("share", "a number from 0 to 1")
    positive = ("positive", "a number, 0 or more")
    years = ("years", "a whole number, 0 or more, below 2**53")
    domains = {
        "credit_rate_low_income": share,
        "credit_cap": positive,
        "contribution_ceiling": positive,
        "other_income_tax_rate": share,
        "pension_tax_rate_under70": share,
        "pension_tax_rate_70to79": share,
        "pension_tax_rate_80plus": share,
        "pension_tax_rate_life": share,
        "min_annuity_age": years,
        "min_account_years": years,
        "limit_denominator_base": years,
        "limit_uplift": positive,
    }
    for column in ("item", "value"):
        if column not in lines.columns:
            raise ValueError(f"{name} has no {column} column")
    twice = lines.duplicated(["item"], keep=False)
    bad = (lines.index[twice] + 2).tolist()
    if bad:
        raise ValueError(f"{name}: each item must appear once; one appears twice on line "
                         f"{bad}")
    missing = [item for item in domains if item not in set(lines["item"])]
    if missing:
        raise ValueError(f"{name}: each item a formula reads must be present; "
                         f"{', '.join(missing)} is not")
    values = pd.to_numeric(lines["value"], errors="coerce")          # noqa: F821
    for item, (kind, words) in domains.items():
        test = tests[kind]
        at = lines["item"] == item
        bad = (lines.index[at & ~values.map(test)] + 2).tolist()
        if bad:
            raise ValueError(f"{name}: {item} must be {words}; it is not on line {bad}")
    keyed = lines.assign(value=values).set_index("item")
    return keyed


# ---------------------------------------------------------------------------
# References

model_point_file = "model_point_table_sec.csv"

mort_table_file = "mort_table.csv"

mort_anchor_file = "mort_anchor_table.csv"

lapse_table_file = "lapse_table.csv"

decl_rate_file = "decl_rate_table_sec.csv"

guar_rate_file = "guar_rate_table_sec.csv"

pricing_table_file = "pricing_table.csv"

expense_table_file = "expense_table.csv"

tax_table_file = "tax_table.csv"

future_horizon_mth = 120

math = ("Module", "math")

pd = ("Module", "pandas")
