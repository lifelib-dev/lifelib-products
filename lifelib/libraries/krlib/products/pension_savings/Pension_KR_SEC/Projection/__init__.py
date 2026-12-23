# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Pension_KR_SEC` model; holds all formulas.

The Space is parameterized by ``point_id``, as :mod:`~.Pension_KR_S`'s is:
``Projection[10]`` is an ItemSpace projecting model point 10, :mod:`~.Pension_KR_S`'s anchor
cell restated in force in its second policy year::

    >>> Projection[10].result_cf()          # one row per month from the valuation date
    >>> Projection[10].result_pols()        # the in-force, the fund and the decrements
    >>> Projection.point_id = 4             # or switch the default

This is :mod:`~.Pension_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.8). A
formula of :mod:`~.Pension_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, where it reads a basis the contract fixed at issue, or where a floor or a cap would
lose a NaN; every other formula is :mod:`~.Pension_KR_S`'s own.
``products/pension_savings/model-sec.md`` lists the rewritten cells with the reason for
each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model point,
however old the contract, month ``t`` runs from time ``t`` to time ``t + 1``, and the frame
is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the valuation
date to the end of the frame. Row ``t`` is the same month for every point, so the frames of
a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months since the 계약일 at time ``t``:
``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init` is read from
the model point — positive for a contract in force at the valuation date, 0 for one issued
at it, ``-k`` for one issued ``k`` months later, at most ten years later. Everything
contractual reads it: the 1-based label ``policy_year(t) = duration_mth(t) // 12 + 1``, the
attained 보험나이 ``age(t) = issue_age() + duration_mth(t) // 12``, the 납입기간 and the
납입유예, the charge windows, the 최저보증이율 ladder, the 해지 curve by policy year, the
보험계약대출's draw, the 연금개시일 at policy month :func:`annuitisation_t`, the
보증지급기간 and the certain period, the 연금수령한도's anniversaries and the end of the
frame. :func:`end_mth` is :mod:`~.Pension_KR_S`'s frame from issue on that clock, the policy
month the frame ends at, and :func:`switch_mth` is the 연금개시일 on the valuation clock.

Two inputs read the valuation clock (KRLIB-SEC-PLAN.md §6.8, *Decided* 1; §9 item 4). The
expense inflation, ``(1 + pi)^(t // 12)``, :mod:`~.Pension_KR_S`'s text, steps on the
anniversaries of the valuation date. And the 공시이율: :mod:`~.Pension_KR_S` reads a
scenario keyed by the policy year from issue, a path that on a block of several vintages
would declare a different rate to each contract in the same month; here each point reads its
own path, ``decl_path_id``, in ``decl_rate_table_sec.csv``, keyed by the month of the
valuation clock: :mod:`~.Pension_KR_S`'s scenario itself on a point issued at the valuation
date, whose two clocks coincide, and :mod:`~.Pension_KR_S`'s scenario re-based to the month
a point is restated at, or issued at, on every other point, as FXWholeLife's FX path is.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Pension_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Pension_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, :func:`result_pols`,
which gains the month's new business beside the count, and ``rate_scenario``, whose column
and cell :func:`decl_path_id` takes over. ``tests/test_model_conventions_kr.py`` asserts it
cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``, the
count carried in from ``t - 1`` (``"BEF_NB"``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements, as :mod:`~.Pension_KR_S`'s
``pols_if`` is: contracts with an obligation open. A point in force at the valuation date
opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the valuation
date opens with none, and takes its ``policy_count`` as new business in its issue month.
Through the deferral the count carried in gives up the previous month's deaths and then its
surrenders, in :mod:`~.Pension_KR_S`'s order, one cell a month back to :func:`t_entry`, the
first month on the books; nothing is counted before issue, where every count, and so every
cash flow, is zero. From the 연금개시일 the count is :mod:`~.Pension_KR_S`'s closed form on
the count at the 연금개시일, read at ``max(switch_mth(), t_entry())`` (R2): flat through the
certain period, or through the 보증지급기간 and then run off by the annuitant's survival,
the ratio :func:`lives_if` over :func:`lives_if_base`. :mod:`~.Pension_KR_S`'s three
timings are kept, ``"BEF_DECR"``, ``"BEF_LAPSE"`` and ``"AFT_DECR"``, and ``"BEF_NB"`` is
the one running in force adds. The count carried into ``t = proj_len()``, the month after
the frame, is 0.0, as :mod:`~.Pension_KR_S`'s ``pols_if(proj_len())`` is.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Pension_KR_S` carries into the
month a point is valued at, per policy, measured at the valuation instant, the start of
month 0, before any month-0 event:

* on every point, :func:`lives_if_init`, the annuitant's survival from issue, and
  :func:`cum_prem_pp_init`, the premiums paid, the base of the 100.1% floor;
* in the deferral, :func:`av_pp_init`, the 계약자적립액, before the month's premium; on a
  보험계약대출 point valued after the draw, :func:`loan_pp_init`, the loan balance; and on a
  배당 point, :func:`div_acc_pp_init`, the accumulated 계약자배당;
* in payment, after the 연금개시일, the history struck there (UKLIB-SEC-PLAN.md K14):
  :func:`annuity_amount_pp_init`, the 연금연액 B; :func:`annuity_fund_net_pp_init`, the
  평가액 B was bought with, which the 연금수령한도 reads in every payout year; on a
  종신연금형 point valued inside its 보증지급기간, :func:`surv_to_payout_init`, the
  annuitant's survival to the 연금개시일; and on a ``ratchet`` point,
  :func:`mort_table_struck`, the vintage B was struck on, which also runs the payout's
  decrement.

Each is read from the model point, never recomputed from a Reference or a table, which is an
assumption from the valuation date on. An event that falls at the valuation date itself is
month 0's, the projection's first, made at the References and the tables of the valuation
date, as on a point issued then: on a point valued in its 연금개시 month the 100.1% floor,
the dividend and the loan are netted and B is struck in month 0, from the opening fund.

Beside the state, **the basis fixed at issue** is the point's (KRLIB-SEC-PLAN.md §6.8,
*Decided* 2; §9 item 11): :func:`guar_ladder`, the 최저보증이율 ladder the contract was sold
under, a ladder of ``guar_rate_table_sec.csv``; and :func:`mort_table_issue`, the
연금사망률 filed at 가입. A block holds contracts of several vintages, and a contract
projected on another's ladder or table is off by up to 38% in its annuity.

Five quantities are struck at the 연금개시일 from the deferral's state and read by no cell
after it: :func:`annuity_fund_pp`, :func:`min_fund_pp`, :func:`annuity_due_factor`,
:func:`annuity_due_certain_factor` and :func:`annuity_due_factor_on`. On a point valued
after its 연금개시일 there is no fund left to strike them from, and each is NaN, as
``Annuity_JP_SEC``'s ``annuity_fund_pp()`` is, the annuity in payment and its 평가액 being
columns. So is :func:`div_acc_pp` there, whose compounding past the 연금개시일
:mod:`~.Pension_KR_S` keeps and nothing reads (§6.8, *Decided* 4).

.. rubric:: Chains, one cell a month

:mod:`~.Pension_KR_S`'s count runs three cells a month through the deferral and its fund
three, through ``av_pp_at``'s instants. Here every chain runs one cell a month back to its
base at :func:`t_entry`: the count's ``"BEF_NB"`` forms the previous month's count and takes
it through its deaths and surrenders in one product; :func:`av_pp` reads its own previous
month and makes the month's steps itself, in :mod:`~.Pension_KR_S`'s order; and the
survival, the premiums paid, the loan and the dividends each read the month before. So a
compiled model runs each on its C stack one frame a month.

.. rubric:: Floors and caps keep a NaN

:mod:`~.Pension_KR_S` writes most of its floors bound first, ``max(0.0, x)``, and ``max``
keeps its first argument unless a later one compares greater, so that a NaN would read as
the bound: a NaN fund as a surrender value of 0, a NaN survival as the guarantee's 1. Each
floor and cap here keeps a NaN of either operand, testing for it first, and is
:mod:`~.Pension_KR_S`'s expression, in :mod:`~.Pension_KR_S`'s order, wherever its operands
are numbers (KRLIB-SEC-PLAN.md §6.8): the surrender value's and the net values' floors, the
annuity fund's floor and the 100.1% floor, the surrender charge's run-off and cap and the
statutory cap's floor, the loan's cap, the credited rate's ``max`` of 공시이율 and
최저보증이율, the life factor's and the payout count's guarantee, the deaths' floor, the
tax credit's cap and the law's age, so that each check fails a NaN.

.. rubric:: The age basis

Every age in this model is **보험나이** (*boheom nai*, insurance age): the insured's exact
age at the 계약일 with a remainder under six months discarded and a remainder of six months
or more rounded up to a year, increasing on each policy anniversary, per 표준약관 제21조.
It is the contractual age, the age the rate basis is graduated on, and the age
``model_point_table_sec.csv``'s ``issue_age`` and ``annuity_start_age`` are stated in. Its
step falls on the policy clock, at ``duration_mth(t) = 12, 24, ...``, wherever the
valuation date falls.

Korea's other age convention, **만나이** (age last birthday), is not used here for any
contractual quantity. The two statutory tests that are on 만나이 — the 만 55세 minimum for
연금수령 and the withholding age bands — are read off :func:`age` in this model, as in
:mod:`~.Pension_KR_S`, a **[std]** simplification worth at most one year.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/pension_savings/``, read at run time rather than stored inside the model. Six of
the tables are :mod:`~.Pension_KR_S`'s, read in place; the model point table, the 공시이율
paths and the ladders are this model's own, each generated from :mod:`~.Pension_KR_S` and
its tables. Each table has a filename Reference and a reader Cells, both on
:mod:`~.Pension_KR_SEC.Data`, reached here through the ``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
mort_anchor_file        data.mort_anchor_table()            mort_anchor_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
decl_rate_file          data.decl_rate_table()              decl_rate_table_sec.csv
guar_rate_file          data.guar_rate_table()              guar_rate_table_sec.csv
pricing_table_file      data.pricing_table()                pricing_table.csv
expense_table_file      data.expense_table()                expense_table.csv
tax_table_file          data.tax_table()                    tax_table.csv
======================  ==================================  ==========================

.. rubric:: Naming

Cells names follow :mod:`~.Pension_KR_S`, which follows lifelib wherever it has an
analogue. What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``"BEF_NB"`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init`` takes ``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and
uklib's; each opening-state cell is the cell it opens with ``_init`` added; and a cell keyed
by the policy month rather than by ``t`` takes ``_pm``. The technical notes use compact
actuarial symbols instead. The mapping is:

=================  ============================  =====================================
Notes symbol       Cells                         Meaning
=================  ============================  =====================================
(model point row)  model_point()                 The selected model point
t                  (the index of result_cf)      Month from the valuation, 0-based
(none)             duration_mth_init()           Policy months at t = 0
(none)             duration_mth(t)               Policy months at month t
(none)             t_entry()                     First month on the books
(none)             is_active(t)                  Whether month t is in cover
(none)             end_mth()                     Policy month the frame ends
n - d0             switch_mth()                  연금개시일 on the valuation clock
x                  issue_age()                   가입나이 (보험나이) at issue
x + d//12          age(t)                        Attained 보험나이 in month t
(none)             policy_year(t)                1-based policy year label of month t
(none)             sex()                         Rating factor on the annuitant table
m                  premium_term_y()              납입기간 in years
h                  holiday_years()               납입유예 length, module
12(m + h)          prem_end_t()                  Policy month the premium term ends
d                  defer_gap_y()                 Gap between 납입완료 and 연금개시
n = 12(m + h + d)  annuitisation_t()             Policy month of the 연금개시일
Y                  annuity_start_age()           Elected 연금개시나이
x + n              annuity_age_eff()             보험나이 at the actual 연금개시일
k                  payout_term_y()               확정기간연금형 term in years
g                  guar_term_y()                 보증지급기간 of the 종신연금형
proj_years         proj_years()                  Policy years of the frame from issue
proj_len           proj_len()                    Months from the valuation date
P                  prem_pp()                     Annual 기본보험료
P^m                prem_mth_pp()                 The monthly instalment, P / 12
P_a                addl_prem_pp()                Annual 추가납입보험료, module
P_a^m              addl_prem_mth_pp()            Its monthly instalment
alpha(d)           acq_charge_rate_pm(d)         계약체결비용 rate, policy month d
alpha(t)           acq_charge_rate(t)            The same in month t
beta(d)            maint_charge_rate_pm(d)       계약관리비용 rate, policy month d
beta(t)            maint_charge_rate(t)          The same in month t
(path)             decl_path_id()                The point's 공시이율 path
i(t)               decl_rate(t)                  공시이율, the declared rate
(ladder)           guar_ladder()                 The point's 최저보증이율 ladder
i_min(t)           min_guar_rate(t)              최저보증이율, the guaranteed floor
i_c(t)             credit_rate(t)                Annual rate credited, max of the two
j_c(t)             credit_rate_mth(t)            Its monthly equivalent, what the fund uses
i'                 prem_int_rate()               예정이율, a pricing rate, not a guarantee
NP(t)              prem_to_av_pp(t)              Premium credited to the fund
C(t)               charge_from_av_pp(t)          Charge taken from the fund, not a premium
AV at t = 0        av_pp_init()                  The fund entering the valuation month
AV(t)              av_pp(t)                      계약자적립액 at the start of month t
(within month)     av_pp_at(t, timing)           BEF_PREM / AFT_PREM / AFT_INT
SC(t)              surr_chg_pp(t)                해약공제액 in month t
SC_max             surr_chg_cap_pp()             표준해약공제액, the statutory cap
CV(t)              cv_pp(t)                      해약환급금 in month t
(net of loans)     cv_pp_net(t)                  해약환급금 less any 보험계약대출
DB(t)              db_pp(t)                      Death benefit: the fund, and nothing more
(net of loans)     db_pp_net(t)                  Death benefit less any 보험계약대출
G                  min_fund_pp()                 100.1% of premiums paid, the fund floor
sum P at t = 0     cum_prem_pp_init()            Premiums paid entering month 0
sum P              cum_prem_pp(t)                Cumulative premiums paid to month t
F = AV(n)          annuity_fund_pp()             연금개시시점 계약자적립액, after the floor
(net)              annuity_fund_net_pp()         F plus dividend less loan, the 평가액
(net) at t = 0     annuity_fund_net_pp_init()    The 평가액, valued after the switch
adue               annuity_due_factor()          The factor the annuity is bought at
adue(k)            annuity_due_certain_factor()  확정기간연금형 factor, 공시이율 only
adue_life          annuity_due_factor_on(table)  종신연금형 factor on a stated vintage
B                  annuity_amount_pp()           연금연액, struck once at the 연금개시일
B at t = 0         annuity_amount_pp_init()      The 연금연액 in payment
B x 1{in payment}  annuity_pp(t)                 Instalment payable at the start of t
(dividend)         div_credit_pp(t)              계약자배당 declared in month t
(dividend)         div_acc_pp(t)                 Accumulated 계약자배당 at time t
(dividend) t = 0   div_acc_pp_init()             The same entering month 0
(loan)             loan_pp(t)                    보험계약대출 balance per policy
(loan) at t = 0    loan_pp_init()                The same entering month 0
q(x+d//12)         mort_rate(t)                  Annual best-estimate death rate
q^m(t)             mort_rate_mth(t)              Its monthly conversion, what is applied
(table)            mort_rate_base(t)             Table rate before the [std] factor
q(x) by age        mort_rate_at_age(table, x)    Table lookup keyed by attained age
(vintage)          mort_table_issue()            The 연금사망률 filed at 가입
(vintage)          mort_table_struck()           The vintage B was struck on
(1.15)             mort_be_factor()              Best-estimate uplift on a loaded table
w(t)               lapse_rate(t)                 Annual 해지 rate of the policy year
w^m(t)             lapse_rate_mth(t)             Its monthly conversion, what is applied
(none)             policy_count()                Contracts the point stands for
l(0)               pols_if_init()                Count in force at t = 0
(none)             pols_new_biz(t)               Contracts issued in month t
l(t)               pols_if(t)                    Contracts with an obligation open
(within month)     pols_if_at(t, timing)         BEF_NB / BEF_DECR / BEF_LAPSE / ...
L(t)               lives_if(t)                   Probability the annuitant is alive
L at t = 0         lives_if_init()               The same entering month 0
L(n)               surv_to_payout_init()         The same at the 연금개시일, in payout
(ratio base)       lives_if_base()               What the payout count's ratio divides by
D(t)               pols_death(t)                 Expected deaths in month t
W(t)               pols_lapse(t)                 Expected surrenders at the end of month t
(none)             pols_maturity(t)              Contracts whose last instalment is paid
P x l(t)           premiums(t)                   Premium income
DB, CV, B          claims(t, kind)               Benefit outgo by kind
ec x D(t)          claim_expenses(t)             Claim expense, its own column
E0, e(t)           expenses(t)                   Acquisition + maintenance cash expense
(none)             inflation_factor(t)           Expense inflation factor
c0, c_r            commissions(t)                Commission outgo, nil on this composite
(loan advance)     policy_loans(t)               보험계약대출 advanced, an outflow
CF(t)              net_cf(t)                     Net cash flow, income positive
(tax)              tax_credit_pp(t)              세액공제 the saver receives, not a cash flow
(tax)              surr_tax_pp(t)                16.5% 기타소득세 on a surrender at t
(tax)              annuity_tax_pp(t)             연금소득세 withheld on the instalment
(tax)              annuity_limit_pp(t)           연금수령한도, an annual figure
=================  ============================  =====================================

.. rubric:: The contract's bounds

:mod:`~.Pension_KR_S` enforces two of the product's bounds, the 연금개시나이 envelope and the
five-year 납입기간, raising a message that names no point. :func:`proj_len` holds a point to
the contract through lower-case References: a 가입나이 of ``issue_age_min``, 0, or more, the
composite's ``0 ~ (Y - m)`` (KRLIB-SEC-PLAN.md §6.8, *Decided* 5); a 연금개시나이 from
``annuity_start_age_min``, 55, to ``annuity_start_age_max``, 80; and an annuitant table
whose terminal age is at most ``omega_age_max``, 120, the oldest age the contract is
projected to. ``Data`` holds the menus to their sets, as it holds each code: a 납입기간 of 5,
10, 15 or 20 years or 전기납, a certain period of 10, 15 or 20 years and a 보증지급기간 of 10
or 20 (``product-spec.md``), and premium and annuity frequencies of 12 (§6.8, *Decided* 8).
Each bound is an int: set each as a whole number. No formula but :func:`proj_len`'s
refusals and :func:`omega_age`'s reads a bound.

.. rubric:: Sign convention

:func:`net_cf` is **income positive**, the library-wide sign, as in :mod:`~.Pension_KR_S`.

.. rubric:: The absences are product facts

As in :mod:`~.Pension_KR_S`: there is no death cover above the fund, no premium waiver, no
maturity benefit and no commission on the composite. **부활 and 간편부활 are not
implemented [std scope]**, nor are 계약이전, 의료비인출, the six 부득이한 사유 withdrawals and
배우자 승계.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda point_id: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells
# --- Model point attributes ------------------------------------------------

def model_point():
    """The selected model point as a Series, a row of ``model_point_table_sec.csv``."""
    return data.model_point_table().loc[point_id]                    # noqa: F821


def sex():
    """The insured's sex, ``M`` or ``F``; a rating factor on the annuitant table.

    It is a rating factor on the **annuity** and on nothing else: the deferral phase of this
    contract carries no mortality risk, so sex changes the factor struck at the 연금개시일
    and the speed at which the in-force runs off, and no benefit amount anywhere.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def issue_age():
    """x: the 가입나이 at issue, on **보험나이** (insurance age) [S6 제20조] [REG-R25 제21조].

    The composite's envelope is 0 to (연금개시나이 - 납입기간); ``Data`` holds it whole and
    :func:`proj_len` at ``issue_age_min`` or more.
    """
    return int(model_point()["issue_age"])


def premium_term_y():
    """m: the 납입기간 in years, before any 납입유예.

    Menus of 5 / 10 / 15 / 20년 / 전기납 are observed, which ``Data`` holds; at least five
    years is what clears the statutory account-age limb of the 연금수령 test, 소득세법
    시행령 제40조의2제3항제2호.
    """
    v = int(model_point()["premium_term_y"])
    if v < 5:
        raise ValueError("premium_term_y below the five-year statutory minimum")
    return v


def defer_gap_y():
    """d: the gap in years between 납입완료 and the 연금개시일.

    Zero is a valid model point and a different contract shape: the five-year gap of the
    composite is a real contractual state in which premiums have stopped, the maintenance
    charge has not, and the fund is still accumulating.
    """
    return int(model_point()["defer_gap_y"])


def annuity_start_age():
    """Y: the elected 연금개시나이, in 보험나이; 만 55 to 80 on every retrieved contract.

    Derived rather than free: it must equal ``x + m + d``, which ``Data`` holds, naming the
    point, as :mod:`~.Pension_KR_S` refuses it here naming none, and :func:`proj_len` holds
    it from ``annuity_start_age_min`` to ``annuity_start_age_max``.  A 납입유예 defers the
    *actual* start date beyond it; see :func:`annuity_age_eff`.
    """
    return int(model_point()["annuity_start_age"])


def prem_pp():
    """P: the annual 기본보험료, level and guaranteed for the whole 납입기간.

    ₩6,000,000 at the anchor cell — ₩500,000 a month, which is exactly the ₩6,000,000
    세액공제 ceiling.  There is no review right on this chassis, so every premium is inside
    the contract boundary.
    """
    return float(model_point()["premium_pp"])


def addl_prem_pp():
    """P_a: the annual 추가납입보험료 under the 연금저축추가납입특약; zero in the base run.

    Capped at 200% of the year's basic premiums and, with the basic premium, inside the
    ₩18,000,000 aggregate contribution ceiling, both of which ``Data`` holds, naming the
    point, where :mod:`~.Pension_KR_S` raises here naming none.  It bears **계약관리비용
    only** — the additional premium is not loaded for 계약체결비용 — which is why it is a
    model point field rather than an addition to :func:`prem_pp`.
    """
    return float(model_point()["addl_prem_pp"])


def payout_form():
    """The annuity form elected at the 연금개시일: ``life_guar`` or ``certain``.

    ``life_guar`` is 종신연금형 (정액형) with a 보증지급기간, computed on the 연금사망률 and
    the 공시이율; ``certain`` is 확정기간연금형, computed on the 공시이율 **alone**, whose
    instalments are paid to the count whether or not the annuitant lives.
    """
    v = model_point()["payout_form"]
    if v not in ("life_guar", "certain"):
        raise ValueError("invalid payout_form")
    return v


def payout_term_y():
    """k: the 확정기간연금형 term in years; 10 / 15 / 20 on the composite's menu."""
    return int(model_point()["payout_term_y"])


def guar_term_y():
    """g: the 보증지급기간 of the 종신연금형, in years; 10 on the composite, 20 observed."""
    return int(model_point()["guar_term_y"])


def mort_vintage():
    """Which vintage of the 연금사망률 the annuity factor is struck on.

    ``issue``
        the table filed in the 산출방법서 at 가입, the point's :func:`mort_table_issue`.
        This is the composite's reading and the base run.

    ``commencement``
        the table in force at the 연금개시일, ``annuitant_revised``.

    ``ratchet``
        the clause every retrieved 약관 actually carries, a **one-way ratchet in the
        policyholder's favour**: whichever vintage produces the larger annuity, decided at
        the 연금개시일.
    """
    v = model_point()["mort_vintage"]
    if v not in ("issue", "commencement", "ratchet"):
        raise ValueError("invalid mort_vintage")
    return v


def min_fund_on():
    """Whether the 100.1%-of-premiums minimum fund applies at the 연금개시일.

    On in the base run, and withdrawn where a payment holiday or a one-instalment
    reinstatement caused the shortfall.  ``Data`` holds the column to 0 or 1, so ``bool``
    reads no blank or text as on.
    """
    return bool(model_point()["min_fund_on"])


def surr_chg_rate():
    """The first-year 해약공제액 as a fraction of the annual premium; nil on the composite.

    The composite adopts a published schedule with 「해약공제액 0.0%」 at every duration, so
    the surrender value is the fund.  The alternative — one carrier's ₩104,000 on a
    ₩1,200,000 annual premium, 8.67%, running off to zero over four years [S7] — is a model
    point value, not a rewrite.
    """
    return float(model_point()["surr_chg_rate"])


def holiday_years():
    """h: the length of the modelled 납입유예 in years; zero in the base run.

    Up to three spells of one year is what the retrieved contracts allow, which ``Data``
    holds, naming the point, where :mod:`~.Pension_KR_S` raises here naming none.
    """
    return int(model_point()["holiday_years"])


def loan_on():
    """Whether the 보험계약대출 module is on; off in the base run.

    Off because **no retrieved document gives a numeric 보험계약대출이율 for a
    연금저축보험**.  ``Data`` holds the column to 0 or 1.
    """
    return bool(model_point()["loan_on"])


def par():
    """Whether the contract is 배당 (participating); the composite is 무배당.

    별표 14 주5 gives a participating 연금저축보험 a 표준해약공제액 coefficient of 4% of the
    연납순보험료 and a 무배당 one 3%, so :func:`surr_chg_cap_pp` reads this.  ``Data`` holds
    the column to 0 or 1.
    """
    return bool(model_point()["par"])


def div_rate():
    """The declared 계약자배당 rate on the fund; zero in the base run.

    A dividend declared on a 무배당 contract is refused by ``Data``, naming the point, where
    :mod:`~.Pension_KR_S` raises here naming none, and reads a blank as declared.
    """
    return float(model_point()["div_rate"])


def lapse_basis():
    """Which 해지 vector applies: ``pension`` or the ``savings`` comparison vector."""
    v = model_point()["lapse_basis"]
    if v not in ("pension", "savings"):
        raise ValueError("invalid lapse_basis")
    return v


def decl_path_id():
    """The point's 공시이율 path, a path of ``decl_rate_table_sec.csv`` (D7, D8).

    :mod:`~.Pension_KR_S`'s ``rate_scenario``, its column and its cell, renamed for what it
    now names: a path of declared rates on the valuation clock.  On a point issued at the
    valuation date it is :mod:`~.Pension_KR_S`'s scenario itself, ``base``, ``floor`` or
    ``hybrid``, whose months coincide with the policy months; on a point restated at policy
    month ``d``, that scenario re-based to ``d``, ``base-M125``; and on a point issued ``k``
    months on, re-based to ``-k``, ``hybrid-F13``.  ``Data`` holds it to a path the file
    holds.
    """
    return model_point()["decl_path_id"]


def guar_ladder():
    """The 최저보증이율 ladder the contract was sold under, a ladder of
    ``guar_rate_table_sec.csv`` (KRLIB-SEC-PLAN.md §6.8, *Decided* 2).

    The ladder goes by the product's 판매개시일, not by the carrier: one carrier's shelf runs
    two side by side [S13], and seven are observed.  :mod:`~.Pension_KR_S` reads one ladder
    for the whole block; here it is the point's, ``modal``, :mod:`~.Pension_KR_S`'s own, on
    every generated row.
    """
    return model_point()["guar_ladder"]


def mort_table_issue():
    """The 연금사망률 filed in the 산출방법서 at 가입, a table of ``mort_table.csv``.

    :mod:`~.Pension_KR_S` strikes the ``issue`` vintage on ``annuitant_issue`` for the whole
    block; here the table is the point's, ``annuitant_issue`` on every generated row
    (KRLIB-SEC-PLAN.md §6.8, *Decided* 2).  A contract struck on the other vintage pays
    2.97% less on the anchor cell.
    """
    return model_point()["mort_table_issue"]


# --- The clocks and the count ----------------------------------------------

def policy_count():
    """The number of contracts the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the contracts with an obligation open
    then, before any month-0 event; any other point counts the contracts it issues.  Either
    way the count enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  Every other opening-state
    column is per policy.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The contract's age in months at ``t = 0``: 12 for the anchor cell in force in its second
    policy year, 0 for a point issued at the valuation date, and -13 for one to be issued 13
    months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It is
    read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes
    from the model point.
    """
    return int(model_point()["duration_mth"])


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from issue, and the two move together.  A closed form, where
    ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers, without a
    call chain as long as the frame.  Negative before issue.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion: the count, the survival, the fund, the
    premiums paid, the loan and the dividends open there, from the opening state, and none
    reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month the frame ends at: :mod:`~.Pension_KR_S`'s frame from issue,
    ``12 proj_years()``.

    ``n + 12 k`` on the 확정기간연금형 and ``12 (omega - x + 1)`` on the 종신연금형, its last
    row the last month of the terminal age.  :func:`is_active` is false from ``end_mth()``
    on.  It reads no cell of ``t``: on a ``ratchet`` point valued at or before its
    연금개시일 the terminal age is the struck vintage's, which the annuity factors decide, at
    the 공시이율 and 최저보증이율 of the switch, so those rates answer before issue alone and
    not by :func:`is_active`, which would read the frame they decide.
    """
    return 12 * proj_years()


def is_active(t):
    """Whether month t is inside the frame: issued, and not yet at the frame's end.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month the frame
    has ended, ``t = proj_len()``.  Outside it every flow is zero, and no cell reads a rate
    by the policy year or the attained age there.
    """
    return 0 <= duration_mth(t) < end_mth()


def switch_mth():
    """The 연금개시일 on the valuation clock: ``annuitisation_t() - duration_mth_init()``.

    ``n`` on a point issued at the valuation date, ``n - d`` on one restated at ``d``, and
    ``n + k`` on one issued ``k`` months on.  It is 0 on a point valued at its 연금개시일,
    which strikes the annuity in month 0, and negative on one valued after it, whose struck
    quantities are columns: no cell reads a month this gives there.
    """
    return annuitisation_t() - duration_mth_init()


def pols_new_biz(t):
    """The number of contracts issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  The acquisition expense and the initial
    commission fall in that month, on these contracts.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


# --- The opening state -----------------------------------------------------

def lives_if_init():
    """L entering month 0: the annuitant's survival from issue, the ``lives_if_init``
    column.

    :mod:`~.Pension_KR_S`'s ``lives_if(d)`` on a point restated at ``d``, and 1 on a point
    not yet in force.  Every point carries it.  In the deferral only the published survival
    reads it; in the payout it opens the survival whose ratio runs the 종신연금형 off, and
    past the 보증지급기간 it is that ratio's denominator (:func:`lives_if_base`).
    """
    return float(model_point()["lives_if_init"])


def av_pp_init():
    """AV entering month 0: the 계약자적립액 per policy at the valuation instant.

    The ``av_pp_init`` column, :mod:`~.Pension_KR_S`'s ``av_pp(d)``, the fund at the start
    of month ``d`` before its premium, on a point valued in the deferral or at its
    연금개시일.  The fund rolls monthly, so no anniversary instant is needed.  Blank on every
    other point, where it reads as NaN, and read by no formula there: a point not yet in
    force opens its fund at nil at issue, and one valued after its 연금개시일 holds none.
    """
    return float(model_point()["av_pp_init"])


def cum_prem_pp_init():
    """The premiums paid per policy entering month 0, basic and additional together.

    The ``cum_prem_pp_init`` column, :mod:`~.Pension_KR_S`'s ``cum_prem_pp(d)``, on every
    point in force, in the deferral and in payment: the base of the 100.1% floor, and a
    column :func:`result_pols` publishes in both phases.  It is history: the months a
    납입유예 suspended come from the model-wide ``holiday_start_year``, and a start moved
    after the fact would rebuild a different total.  Blank on a point not yet in force,
    whose premiums paid open at nil.
    """
    return float(model_point()["cum_prem_pp_init"])


def loan_pp_init():
    """The 보험계약대출 balance per policy entering month 0.

    The ``loan_pp_init`` column, :mod:`~.Pension_KR_S`'s ``loan_pp(d)``, on a loan point
    valued after the draw and at or before its 연금개시일: the balance drawn against the
    해약환급금 of that day and compounded since, history.  A point valued in the draw month
    draws in month 0.  Blank on every other point, where it reads as NaN, and read by no
    formula there.
    """
    return float(model_point()["loan_pp_init"])


def div_acc_pp_init():
    """The accumulated 계약자배당 per policy entering month 0.

    The ``div_acc_pp_init`` column, :mod:`~.Pension_KR_S`'s ``div_acc_pp(d)``, on a 배당
    point valued in the deferral or at its 연금개시일: the declared-dividend history added
    to the fund as an 증액연금 at the 연금개시일 (K14).  Blank on every other point, where it
    reads as NaN: a 무배당 point accumulates none, and on one valued after its 연금개시일
    the dividends are inside the 평가액.
    """
    return float(model_point()["div_acc_pp_init"])


def annuity_amount_pp_init():
    """B in payment: the 연금연액 struck at the 연금개시일, on a point valued after it.

    The ``annuity_amount_pp_init`` column, :mod:`~.Pension_KR_S`'s ``annuity_amount_pp()``:
    struck from the 평가액 at the 공시이율 of that day, the vintage's table and the
    0.5% charge, history which today's tables need not rebuild (UKLIB-SEC-PLAN.md K14;
    KRLIB-SEC-PLAN.md §6.8).  Blank on every other point, where it reads as NaN, and read by
    no formula there.
    """
    return float(model_point()["annuity_amount_pp_init"])


def annuity_fund_net_pp_init():
    """The 평가액 B was bought with, on a point valued after its 연금개시일.

    The ``annuity_fund_net_pp_init`` column, :mod:`~.Pension_KR_S`'s
    ``annuity_fund_net_pp()``: the fund at the 연금개시일 after the 100.1% floor, plus the
    dividends, less the loan.  A formula reads it in payout: :func:`annuity_limit_pp`, the
    연금수령한도, in every payout year.  Blank on every other point, where it reads as NaN.
    """
    return float(model_point()["annuity_fund_net_pp_init"])


def surv_to_payout_init():
    """L(n): the annuitant's survival to the 연금개시일, on a 종신연금형 point valued inside
    its 보증지급기간.

    The ``surv_to_payout_init`` column, :mod:`~.Pension_KR_S`'s ``lives_if(n)``: past the
    guarantee the count is ``max(1, L(t) / L(n))`` times the count at the 연금개시일, and
    on a point valued inside the guarantee that denominator lies before the valuation date.
    Past the guarantee the ratio reads :func:`lives_if_init` instead, ``policy_count`` being
    the survivors (``Annuity_JP_SEC``'s form).  Blank on every other point, where it reads
    as NaN.
    """
    return float(model_point()["surv_to_payout_init"])


def mort_table_struck():
    """The vintage B was struck on, on a ``ratchet`` 종신연금형 point valued after its
    연금개시일.

    :mod:`~.Pension_KR_S` re-runs the ratchet from today's tables and the 공시이율 at the
    연금개시일, which on the valuation clock lies before ``t = 0``; the vintage struck is
    history, and runs the payout's decrement too.  Blank on every other point, where it
    reads as NaN, and read by no formula there.
    """
    return model_point()["mort_table_struck"]


# --- Derived model point quantities ----------------------------------------

def prem_end_t():
    """The **policy month** at which the premium term ends, ``12 (m + h)``.

    A 납입유예 does not shorten the premium term, it postpones it: the same ``12 m``
    instalments are paid, ``h`` years later.
    """
    return 12 * (premium_term_y() + holiday_years())


def annuitisation_t():
    """n = 12 (m + h + d): the **policy month** of the 연금개시일.

    The join between the two contracts this product really is.  Almost nothing survives it:
    surrender, transfer, policy loans, contributions and the annuity-form election all stop
    there.  The 연금개시일 is a 계약해당일 by construction, so ``n`` is a multiple of
    twelve.  On the valuation clock it is month :func:`switch_mth`.
    """
    return 12 * (annuity_start_age() - issue_age() + holiday_years())


def annuity_age_eff():
    """The 보험나이 at the 연금개시일 actually reached: ``x + n / 12``.

    Equal to :func:`annuity_start_age` in the base run and later than it by ``h`` where a
    payment holiday has deferred the date.
    """
    return issue_age() + annuitisation_t() // 12


def proj_years():
    """The **number** of policy years of the frame from issue, the contract's own clock.

    ``m + h + d + k`` on the 확정기간연금형 form and ``omega - x + 1`` on the 종신연금형 one,
    where the horizon is the terminal age of the annuitant table the annuity is struck on.
    """
    if payout_form() == "certain":
        return annuitisation_t() // 12 + payout_term_y()
    return omega_age(mort_table_name()) - issue_age() + 1


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 972 for the anchor cell issued at ``t = 0``, 960
    for it in force 12 months, 1 in its last month, and the frame from issue plus ``k`` for
    a point issued ``k`` months after the valuation date.  The frame is ``t = 0, 1, ...,
    proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
      reviews of M10, M4 and Term's pool*, *of M5* and *of M7*): a contract bound,
      ``issue_age_min``, ``annuity_start_age_min``, ``annuity_start_age_max`` or
      ``omega_age_max``, which only refusals and :func:`omega_age` read, not a finite
      number, at NaN bounding nothing and at an infinity bounding nothing or its refusal's
      ``int()`` raising ``OverflowError`` in place of the message; and ``roll_fwd_tol``
      not a finite number, at which the checks would pass every residual or fail them all;
    * on every point alike, a bound that is not a whole number, which the compiled model's
      int would cut (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*);
    * a point the contract does not issue: an issue age below ``issue_age_min``, 0; a
      연금개시나이 below ``annuity_start_age_min``, 55, or above ``annuity_start_age_max``,
      80; an annuitant table the point reads whose terminal age is above ``omega_age_max``,
      120, which :func:`omega_age` refuses; and on a 종신연금형 point a 보증지급기간 that runs
      past the table's terminal age, ``annuity_age_eff() + g > omega + 1``, where
      :mod:`~.Pension_KR_S`'s roll-forward fails.  ``Data`` refuses a 납입기간, a certain
      period or a 보증지급기간 off its menu, as it refuses a code outside its set;
    * one whose frame ended at or before the valuation date, which an in-force extract
      should not carry;
    * on a 보험계약대출 point valued after the draw, a loan above the 해약환급금 it is capped
      at, by more than a cent: the cap the draw was held to is history no table gives.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a frame of at most
    ``omega_age_max - issue_age_min + 1`` years from issue, 1,452 months, and
    ``Data.future_horizon_mth``, 120 months; and attained ages to 120.  A refusal prints a
    Reference as the compiled model will hold it, an age as an int, so that the message is
    the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not annuity_start_age_min - annuity_start_age_min == 0.0:     # noqa: F821
        raise ValueError(f"point_id {point_id}: annuity_start_age_min must be a finite "
                         f"number, not {float(annuity_start_age_min)}")  # noqa: F821
    if not annuity_start_age_max - annuity_start_age_max == 0.0:     # noqa: F821
        raise ValueError(f"point_id {point_id}: annuity_start_age_max must be a finite "
                         f"number, not {float(annuity_start_age_max)}")  # noqa: F821
    if not omega_age_max - omega_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age_max must be a finite number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not annuity_start_age_min % 1 == 0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: annuity_start_age_min must be a whole "
                         f"number, not {float(annuity_start_age_min)}")  # noqa: F821
    if not annuity_start_age_max % 1 == 0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: annuity_start_age_max must be a whole "
                         f"number, not {float(annuity_start_age_max)}")  # noqa: F821
    if not omega_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age_max must be a whole number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    x = issue_age()
    if x < issue_age_min:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the issue age, {x}, is below issue_age_min, "
            f"{int(issue_age_min)}")                                 # noqa: F821
    y = annuity_start_age()
    if y < annuity_start_age_min or y > annuity_start_age_max:       # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the yeongeum gaesi nai, {y}, is outside "
            f"annuity_start_age_min to annuity_start_age_max, "
            f"{int(annuity_start_age_min)} to {int(annuity_start_age_max)}")  # noqa: F821
    omega_age(mort_table_issue())
    if mort_vintage() != "issue":
        omega_age("annuitant_revised")
    if (mort_vintage() == "ratchet" and payout_form() == "life_guar"
            and duration_mth_init() > annuitisation_t()):
        omega_age(mort_table_struck())
    if payout_form() == "life_guar":
        omega = omega_age(mort_table_name())
        if annuity_age_eff() + guar_term_y() > omega + 1:
            raise ValueError(
                f"point_id {point_id}: the bojeung jigeup gigan, {guar_term_y()} years "
                f"from the yeongeum gaesi nai {annuity_age_eff()}, runs past the terminal "
                f"age, {omega}")
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id}: duration_mth {duration_mth_init()} is at or past the "
            f"end of the frame, policy month {end_mth()}")
    if (loan_on() and duration_mth_init() <= annuitisation_t()
            and duration_mth_init() > 12 * int(pricing_basis("loan_draw_year"))):
        cap = cv_pp(0)
        if loan_pp_init() > cap + 0.01:
            raise ValueError(
                f"point_id {point_id}: loan_pp_init, {loan_pp_init()}, is above the "
                f"haeyak hwangeupgeum it is capped at, {cap}")
    return n


def policy_year(t):
    """The contractual, 1-based policy year label of month t: ``duration_mth(t) // 12 + 1``.

    Derived and never indexed by, on the policy clock.  It is 0 or less before issue, where
    nothing reads a table by it.
    """
    return duration_mth(t) // 12 + 1


def age(t):
    """The attained 보험나이 in month t: ``x + duration_mth(t) // 12``.

    보험나이 increases on the 계약해당일, so the floor division is the contract's own rule:
    one age holds for the twelve months of a policy year, on the policy clock, wherever the
    valuation date falls.
    """
    return issue_age() + duration_mth(t) // 12


# --- Assumption basis ------------------------------------------------------

def pricing_basis(item):
    """One row of the pricing, charge and module basis table, as a float.

    ``Data.pricing_values`` checks the table first, every item a formula reads present and
    each value a number in its range, so that no item reads as another.
    """
    return float(data.pricing_values().loc[item, "value"])           # noqa: F821


def expense_basis(item):
    """One row of the best-estimate cash expense and commission table, as a float.

    ``Data.expense_values`` checks the table first.
    """
    return float(data.expense_values().loc[item, "value"])           # noqa: F821


def tax_basis(item):
    """One row of the 연금저축 tax parameter table, as a float.

    Nothing read through here is an insurer cash flow.  ``Data.tax_values`` checks the table
    first.
    """
    return float(data.tax_values().loc[item, "value"])               # noqa: F821


def prem_freq():
    """The number of premium instalments a year; 12, which ``Data`` holds (§6.8,
    *Decided* 8).  Read by no report or check."""
    return int(pricing_basis("prem_freq"))


def annuity_freq():
    """The number of annuity instalments a year; 12, which ``Data`` holds (§6.8,
    *Decided* 8).

    The frequency prices the factor's ``(f - 1) / (2f)`` correction, while
    :func:`annuity_pp` always pays ``B / 12``, as in :mod:`~.Pension_KR_S`; at 12 the two
    agree, and ``Data`` refuses any other.
    """
    return int(pricing_basis("annuity_freq"))


def prem_int_rate():
    """i': the 예정이율, 2.50% 연복리, used to price the charge and benefit structure.

    It is **not a guarantee** and **not a crediting rate**, and it appears nowhere in the
    fund recursion.  Read by no report or check.
    """
    return pricing_basis("prem_int_rate")


def avg_decl_rate():
    """The 평균공시이율, 2.50% for 2026; a supervisory average, not a crediting rate.

    It enters this product only as a constraint: the 별표 14 주6 discount inside
    :func:`surr_chg_cap_pp`.
    """
    return pricing_basis("avg_decl_rate")


def decl_rate(t):
    """i(t): the **annual** 공시이율 (declared crediting rate) applying in month t.

    Read from the point's path, :func:`decl_path_id`, in ``decl_rate_table_sec.csv``: the
    rate of the last row at or before month ``t`` of the **valuation clock** (D7), a step
    function, so that every contract of a block is credited one declared rate in one month,
    whatever its vintage.  :mod:`~.Pension_KR_S` reads a scenario by the policy year from
    issue; on a point issued at the valuation date the two coincide, and a restated row's
    path is :mod:`~.Pension_KR_S`'s scenario re-based to its month, so the hybrid design's
    3.5% 확정이율 for five contract years travels inside the copy [S11].

    It is 0 before issue, and answers there without asking :func:`is_active`, since the
    frame of a ``ratchet`` point reads the rate at the 연금개시일 (:func:`end_mth`).  A
    read in cover before the path's first month is refused, naming the point: a path must
    hold a rate from the month the point comes on the books.
    """
    if duration_mth(t) < 0:
        return 0.0
    path = data.decl_paths().loc[decl_path_id()]                     # noqa: F821
    months = [m for m in path.index if m <= t]
    if not months:
        raise ValueError(f"point_id {point_id}: decl_path_id {decl_path_id()} holds no "
                         f"gongsi iyul at or before month {t}")
    return float(path.loc[max(months), "decl_rate"])


def min_guar_rate(t):
    """i_min(t): the **annual** 최저보증이율 applying in month t.

    The point's ladder, :func:`guar_ladder`, at the policy year of month ``t``,
    ``duration_mth(t) // 12``: a schedule fixed at issue, on the policy clock.  1.25% to
    five years, 1.00% to ten, 0.50% after on the modal ladder, stepping **down** with
    elapsed duration.  It is 0 before issue, answering there without asking
    :func:`is_active`, as :func:`decl_rate` does.
    """
    if duration_mth(t) < 0:
        return 0.0
    tbl = data.guar_ladders().loc[guar_ladder()]                     # noqa: F821
    y = duration_mth(t) // 12
    return float(tbl.loc[max(k for k in tbl.index if k <= y), "min_guar_rate"])


def credit_rate(t):
    """i_c(t): the **annual** rate the 계약자적립액 is credited with in month t.

    ``max(decl_rate(t), min_guar_rate(t))``, the floor a guarantee on the **credited
    rate**, not on the return.  :mod:`~.Pension_KR_S`'s ``max`` keeps a NaN declared rate
    and loses a NaN guarantee, reading the declared rate in its place; here a NaN of either
    is the rate.
    """
    i = decl_rate(t)
    g = min_guar_rate(t)
    if not i == i:
        return i
    if not g == g:
        return g
    return max(i, g)


def credit_rate_mth(t):
    """j_c(t): the monthly equivalent of the credited rate, ``(1 + i_c)^(1/12) - 1``.

    Twelve months compound back to exactly the declared annual rate.  Each instalment is
    credited in the month it arrives.
    """
    return (1.0 + credit_rate(t)) ** (1.0 / 12.0) - 1.0


def acq_charge_rate_pm(m):
    """alpha(m): the 계약체결비용 rate on the instalment of **policy month** ``m``.

    1.50% of the monthly 기본보험료 for the first seven policy years and nothing after:
    :mod:`~.Pension_KR_S`'s ``acq_charge_rate`` keyed by the policy month, which
    :func:`surr_chg_cap_pp` reads over the premium term from issue, whatever the valuation
    date.
    """
    if m < 12 * pricing_basis("acq_charge_years"):
        return pricing_basis("acq_charge_rate")
    return 0.0


def acq_charge_rate(t):
    """alpha(t): the 계약체결비용 rate in month t, :func:`acq_charge_rate_pm` at
    ``duration_mth(t)``; 0 outside the frame."""
    if not is_active(t):
        return 0.0
    return acq_charge_rate_pm(duration_mth(t))


def maint_charge_rate_pm(m):
    """beta(m): the 계약관리비용 rate in **policy month** ``m``, on the monthly 기본보험료.

    3.00% a month while premiums are being paid and 0.67% a month after 납입완료:
    :mod:`~.Pension_KR_S`'s ``maint_charge_rate`` keyed by the policy month.  **The
    maintenance charge does not stop at 납입완료.**
    """
    if m < prem_end_t():
        return pricing_basis("maint_charge_rate")
    return pricing_basis("maint_charge_rate_paid_up")


def maint_charge_rate(t):
    """beta(t): the 계약관리비용 rate in month t, :func:`maint_charge_rate_pm` at
    ``duration_mth(t)``; 0 outside the frame."""
    if not is_active(t):
        return 0.0
    return maint_charge_rate_pm(duration_mth(t))


def mort_table_name():
    """The annuitant table the annuity factor and the in-force decrement are read from.

    The point's :func:`mort_table_issue` on the ``issue`` vintage; ``annuitant_revised``,
    the table in force at the 연금개시일, on ``commencement``; and under ``ratchet`` the
    vintage giving the **smaller factor**, which is the larger annuity, decided at the
    연금개시일: on a 확정기간연금형 point the issue table, as in :mod:`~.Pension_KR_S`; on a
    종신연금형 point valued after its 연금개시일, the vintage struck, :func:`mort_table_struck`,
    history; and on one valued at or before it, the comparison :mod:`~.Pension_KR_S` makes,
    at the 공시이율 of the 연금개시일 on the point's path.
    """
    v = mort_vintage()
    if v == "issue":
        return mort_table_issue()
    if v == "commencement":
        return "annuitant_revised"
    if payout_form() != "life_guar":
        return mort_table_issue()
    if duration_mth_init() > annuitisation_t():
        return mort_table_struck()
    if annuity_due_factor_on(mort_table_issue()) <= annuity_due_factor_on(
            "annuitant_revised"):
        return mort_table_issue()
    return "annuitant_revised"


def omega_age(table):
    """The terminal age of an annuitant table; 120 on both shipped vintages.

    Read from ``Data.mort_anchors``, which checks the anchor table first.  It is refused,
    naming the point, above ``omega_age_max``, the oldest age the contract is projected to:
    an input that lengthens cover is bounded by a Reference (JPLIB-SEC-PLAN.md §4, *Decided
    at the reviews of M10, M4 and Term's pool*).  ``q`` is truncated to 1 there.
    """
    v = int(data.mort_anchors().loc[(table, sex(), "omega_age"), "value"])  # noqa: F821
    if v > omega_age_max:                                            # noqa: F821
        raise ValueError(f"point_id {point_id}: the terminal age of {table}, {v}, is "
                         f"above omega_age_max, {int(omega_age_max)}")  # noqa: F821
    return v


def mort_anchor(table, item):
    """One parameter of a shipped table's [std] construction, as a float.

    ``law_a`` / ``law_b`` / ``law_c`` are the Makeham parameters, ``age_setback`` the female
    setback and ``improve_factor`` the scaling that makes the revised vintage.  Read from
    ``Data.mort_anchors``, checked.
    """
    return float(data.mort_anchors().loc[(table, sex(), item), "value"])  # noqa: F821


def mort_rate_law(table, x):
    """The rate the stated [std] construction produces at attained age x.

    ``round(round(1 - exp(-(A + B c**y)), 8) * kappa, 8)`` with ``y = max(0, x - setback)``,
    :mod:`~.Pension_KR_S`'s; its ``max`` keeps a NaN age here.
    """
    a = x - mort_anchor(table, "age_setback")
    y = a if not a == a else max(0.0, a)
    q = round(1.0 - math.exp(-(mort_anchor(table, "law_a")           # noqa: F821
                               + mort_anchor(table, "law_b")
                               * mort_anchor(table, "law_c") ** y)), 8)
    return round(q * mort_anchor(table, "improve_factor"), 8)


def mort_rate_at_age(table, x):
    """The shipped [std] rate of ``table`` at attained age ``x``, truncated to 1 at omega.

    ``Data.mort_rates`` checks the table first: each table and sex's ages run without a
    gap from its first age, to its terminal age less one (``Data.mort_anchors``).  A read
    below a table's first age is refused, naming the point, where :mod:`~.Pension_KR_S`'s
    lookup raised ``KeyError``.
    """
    if x >= omega_age(table):
        return 1.0
    first = int(data.mort_ages().loc[(table, sex()), "first"])       # noqa: F821
    if x < first:
        raise ValueError(f"point_id {point_id}: mort_table.csv gives no rate for {table} "
                         f"{sex()} at age {x}, below its first age, {first}")
    return float(data.mort_rates().loc[(table, sex(), x), "mort_rate"])  # noqa: F821


def mort_rate_base(t):
    """The **annual** table rate applying in month t, before the best-estimate factor; 0
    outside the frame."""
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(mort_table_name(), age(t))


def mort_be_factor():
    """The best-estimate uplift on the annuitant table; 1.15 **[std]**."""
    return pricing_basis("mort_be_factor")


def mort_rate(t):
    """q(x + d//12): the **annual** best-estimate mortality rate of the policy year of t.

    The table rate times :func:`mort_be_factor`, capped at 1, the bound second, as
    :mod:`~.Pension_KR_S` writes it since M0, so that a NaN stays NaN.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    return min(mort_be_factor() * mort_rate_base(t), 1.0)


def mort_rate_mth(t):
    """q^m(t): the death decrement applied in month t, ``1 - (1 - q)^(1/12)`` **[std]**.

    At the terminal age ``q = 1`` admits no twelfth root, and the certain death is spread
    uniformly over the policy year as ``1 / (12 - j)``, ``j = duration_mth(t) mod 12`` on
    the policy clock.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    q = mort_rate(t)
    if q >= 1.0:
        return 1.0 / (12 - duration_mth(t) % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def lapse_rate(t):
    """w(t): the **annual** 해지 rate of the policy year month t falls in.

    Read from the model point's basis, on the policy clock: a duration curve while premiums
    are due, keyed by the policy year from issue, a single flat rate between 납입완료 and
    연금개시, and the ``in_payment`` rate once the annuity is in payment, where no surrender
    is taken.  ``Data.lapse_rates`` checks the table first.  0 outside the frame, where
    :mod:`~.Pension_KR_S`'s lookup raised an empty ``max()``.
    """
    if not is_active(t):
        return 0.0
    tbl = data.lapse_rates()                                         # noqa: F821
    m = duration_mth(t)
    if m >= annuitisation_t():
        return float(tbl.loc[(lapse_basis(), "in_payment", 0), "lapse_rate"])
    if m >= prem_end_t():
        return float(tbl.loc[(lapse_basis(), "paid_up", 0), "lapse_rate"])
    seg = tbl.loc[(lapse_basis(), "premium_paying")]
    y = m // 12
    return float(seg.loc[max(k for k in seg.index if k <= y), "lapse_rate"])


def lapse_rate_mth(t):
    """w^m(t): the surrender decrement applied in month t, ``1 - (1 - w)^(1/12)``
    **[std]**."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


# --- The 계약자적립액 recursion -------------------------------------------------

def on_holiday(t):
    """Whether the 납입유예 is running in month t; false in the base run.

    ``12 s <= duration_mth(t) < 12 (s + h)`` on the policy clock, ``s`` the model-wide
    ``holiday_start_year`` (KRLIB-SEC-PLAN.md §6.8, *Decided* 7).
    """
    if holiday_years() <= 0:
        return False
    start = 12 * int(pricing_basis("holiday_start_year"))
    m = duration_mth(t)
    return bool(start <= m < start + 12 * holiday_years())


def prem_paying(t):
    """Whether a premium instalment is due in month t.

    Issued, before the premium term's end, ``duration_mth(t) < 12 (m + h)``, and not inside
    the payment holiday, so the contract collects exactly ``12 m`` instalments.  False
    before issue, where :mod:`~.Pension_KR_S`'s test read true.
    """
    m = duration_mth(t)
    return bool(0 <= m < prem_end_t() and not on_holiday(t))


def prem_mth_pp():
    """G^m: the 기본보험료 instalment, ``prem_pp() / 12``."""
    return prem_pp() / 12.0


def addl_prem_mth_pp():
    """The 추가납입보험료 instalment, ``addl_prem_pp() / 12``; zero in the base run."""
    return addl_prem_pp() / 12.0


def prem_to_av_pp(t):
    """NP(t): the 순보험료 credited to the fund in month t.

    The 기본보험료 less **both** published charges, plus any 추가납입보험료 less the lighter
    charge that one bears, credited in the month the instalment arrives, as in
    :mod:`~.Pension_KR_S`.  0 where no premium is due, before issue among them.
    """
    if not prem_paying(t):
        return 0.0
    basic = prem_mth_pp() * (1.0 - acq_charge_rate(t) - maint_charge_rate(t))
    addl = addl_prem_mth_pp() * (1.0 - pricing_basis("addl_charge_rate"))
    return basic + addl


def charge_from_av_pp(t):
    """C(t): the charge taken from the fund in month t, where no premium bears it.

    After 납입완료 the 계약관리비용 continues at 0.67% of the notional monthly 기본보험료;
    during a 납입유예 the acquisition **and** management charges are both still deducted
    from the fund.  Zero from the 연금개시일, and outside the frame.  On the policy clock.
    """
    if not is_active(t) or duration_mth(t) >= annuitisation_t():
        return 0.0
    if on_holiday(t):
        rate = acq_charge_rate(t) + pricing_basis("maint_charge_rate")
    elif duration_mth(t) >= prem_end_t():
        rate = pricing_basis("maint_charge_rate_paid_up")
    else:
        return 0.0
    return prem_mth_pp() * rate


def av_pp(t):
    """AV(t): the 계약자적립액 per policy at the start of month t, before that month's premium.

    A plain account roll-forward, a month at a time, one cell a month::

        AV(t_entry) = av_pp_init()   in force,   0 at issue
        AV(t+1)     = ( AV(t) + NP(t) - C(t) ) ( 1 + j_c(t) )

    the month's steps made here, on :mod:`~.Pension_KR_S`'s operands in its order, which
    ``av_pp_at`` makes instant by instant.  There is **no mortality in it**.  Zero after the
    연금개시일, policy month ``n``, where the fund has been converted into the annuity, and
    before issue.
    """
    if t < t_entry() or duration_mth(t) > annuitisation_t():
        return 0.0
    if duration_mth(t) <= 0:
        return 0.0
    if t == t_entry():
        return av_pp_init()
    return ((av_pp(t - 1) + prem_to_av_pp(t - 1) - charge_from_av_pp(t - 1))
            * (1.0 + credit_rate_mth(t - 1)))


def av_pp_at(t, timing):
    """The 계약자적립액 per policy at a point inside month t.

    ``"BEF_PREM"``
        AV(t), the start of the month before anything is credited; the same number
        as :func:`av_pp`.

    ``"AFT_PREM"``
        after the month's 순보험료 is credited and any charge on the fund is taken,
        before interest.

    ``"AFT_INT"``
        after the credited rate is applied; the same number as ``AV(t+1)``.
    """
    if timing == "BEF_PREM":
        return av_pp(t)
    if timing == "AFT_PREM":
        return av_pp(t) + prem_to_av_pp(t) - charge_from_av_pp(t)
    if timing == "AFT_INT":
        return av_pp_at(t, "AFT_PREM") * (1.0 + credit_rate_mth(t))
    raise ValueError("invalid timing")


def cum_prem_pp(t):
    """The cumulative premiums paid per policy up to the start of month t.

    Basic and additional together, the base of the 100.1% floor.  :func:`cum_prem_pp_init`
    at :func:`t_entry` on a point in force, 0 at issue, and each month's instalment added to
    the month before, one cell a month.  0 before issue.
    """
    if t < t_entry():
        return 0.0
    if duration_mth(t) <= 0:
        return 0.0
    if t == t_entry():
        return cum_prem_pp_init()
    paid = prem_mth_pp() + addl_prem_mth_pp() if prem_paying(t - 1) else 0.0
    return cum_prem_pp(t - 1) + paid


# --- Deferral-phase benefit amounts ----------------------------------------

def surr_chg_cap_pp():
    """SC_max: the 표준해약공제액 of 별표 14, the statutory cap on the surrender charge.

    ``coeff x (P - levelled loading) x min(m, 12)``, less 주6's deduction of the acquisition
    amount loaded into the premium discounted at the 평균공시이율, :mod:`~.Pension_KR_S`'s.
    The loading is summed over the policy months of the premium term from issue,
    :func:`acq_charge_rate_pm` and :func:`maint_charge_rate_pm`, whatever the valuation
    date.  The floor at 0 keeps a NaN.
    """
    m = premium_term_y()
    lvl_years = min(m, pricing_basis("surr_chg_cap_level_years"))
    loading = sum(prem_mth_pp() * (acq_charge_rate_pm(s) + maint_charge_rate_pm(s))
                  for s in range(12 * m))
    net_prem = prem_pp() - loading / lvl_years
    coeff = (pricing_basis("surr_chg_cap_rate_par") if par()
             else pricing_basis("surr_chg_cap_rate"))
    gross = coeff * net_prem * min(m, pricing_basis("surr_chg_cap_term_cap"))
    yrs = int(min(m, pricing_basis("acq_charge_years")))
    i = avg_decl_rate()
    acq = prem_pp() * pricing_basis("acq_charge_rate")
    deduct = sum(acq / (1.0 + i) ** s for s in range(yrs))
    v = gross - deduct
    if not v == v:
        return v
    return max(0.0, v)


def surr_chg_pp(t):
    """SC(t): the 해약공제액 in month t; **zero at every duration** on the composite.

    A non-zero :func:`surr_chg_rate` reproduces one carrier's shape [S7]: the first-year
    amount running off linearly to zero at the fifth policy year, a month at a time on the
    policy clock.  Held inside :func:`surr_chg_cap_pp`.  The run-off's floor and the cap
    keep a NaN.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    yrs = pricing_basis("surr_chg_years")
    base = surr_chg_rate() * prem_pp()
    dur = max(duration_mth(t) / 12.0, 1.0)
    r = (yrs - dur) / (yrs - 1.0)
    raw = base * r if not r == r else base * max(0.0, r)
    cap = surr_chg_cap_pp()
    if not cap == cap:
        return cap
    return min(raw, cap)


def cv_pp(t):
    """CV(t): the 해약환급금 per policy in month t.

    ``max(0, AV(t) - SC(t))``, 감독규정 제7-66조제1항제1호's floor, which keeps a NaN here,
    and **zero after the 연금개시일**, because a 종신연금형 may not be surrendered once
    payment has begun.  0 outside the frame.
    """
    if not is_active(t) or duration_mth(t) > annuitisation_t():
        return 0.0
    v = av_pp(t) - surr_chg_pp(t)
    if not v == v:
        return v
    return max(0.0, v)


def cv_pp_net(t):
    """The 해약환급금 actually paid on surrender: :func:`cv_pp` less any loan balance; its
    floor keeps a NaN."""
    v = cv_pp(t) - loan_pp(t)
    if not v == v:
        return v
    return max(0.0, v)


def db_pp(t):
    """DB(t): the death benefit for a death in month t - 1, paid at t — **the fund**.

    Zero after the 연금개시일, and outside the frame.
    """
    if not is_active(t) or duration_mth(t) > annuitisation_t():
        return 0.0
    return av_pp(t)


def db_pp_net(t):
    """The death benefit actually paid: :func:`db_pp` less any loan principal and interest;
    its floor keeps a NaN."""
    v = db_pp(t) - loan_pp(t)
    if not v == v:
        return v
    return max(0.0, v)


def min_fund_pp():
    """G: the guaranteed minimum 계약자적립액 at the 연금개시일, 100.1% of premiums paid.

    ``1.001 x cum_prem_pp`` at :func:`switch_mth`, on a point valued at or before the
    연금개시일; zero where the guarantee has been withdrawn.  Struck at the 연금개시일 and
    read by no cell after it, so NaN on a point valued after it, which holds no switch to
    strike it at.
    """
    if duration_mth_init() > annuitisation_t():
        return float("nan")
    if not min_fund_on():
        return 0.0
    return pricing_basis("min_fund_ratio") * cum_prem_pp(switch_mth())


# --- The loan and dividend modules -----------------------------------------

def loan_pp(t):
    """The 보험계약대출 balance per policy in month t; zero in the base run.

    Half the 해약환급금 drawn at the 계약해당일 closing policy year 15 **[std]**, on the
    policy clock, compounding at the monthly equivalent of a **[std]** 4.00% and capped at
    the 해약환급금, the cap keeping a NaN.  On a point valued after the draw the balance
    opens at :func:`loan_pp_init` at :func:`t_entry` and runs one cell a month; a point
    valued in the draw month draws in month 0.  Zero after the 연금개시일, and outside the
    frame.
    """
    if not loan_on() or not is_active(t) or duration_mth(t) > annuitisation_t():
        return 0.0
    draw = 12 * int(pricing_basis("loan_draw_year"))
    m = duration_mth(t)
    if m < draw:
        return 0.0
    if m == draw:
        return pricing_basis("loan_draw_frac") * cv_pp(t)
    if t == t_entry():
        return loan_pp_init()
    monthly = (1.0 + pricing_basis("loan_rate")) ** (1.0 / 12.0) - 1.0
    grown = loan_pp(t - 1) * (1.0 + monthly)
    cap = cv_pp(t)
    if not cap == cap:
        return cap
    return min(grown, cap)


def div_credit_pp(t):
    """The 계약자배당 declared on the fund in month t; zero on the 무배당 composite.

    A twelfth of the annual rate on the fund each month, before the 연금개시일, on the policy
    clock; 0 outside the frame.
    """
    if not is_active(t) or duration_mth(t) >= annuitisation_t():
        return 0.0
    return div_rate() / 12.0 * av_pp(t)


def div_acc_pp(t):
    """The accumulated 계약자배당 at time t, credited at ``div_int_rate``.

    Applied at the 연금개시일 as an **증액연금**, so it enters :func:`annuity_fund_net_pp`
    and nowhere else.  :func:`div_acc_pp_init` at :func:`t_entry` on a 배당 point in force
    in the deferral, 0 on a 무배당 one and at issue, then one cell a month.
    :mod:`~.Pension_KR_S` compounds it on past the 연금개시일, read by nothing; so does this
    model on a point valued at or before it (KRLIB-SEC-PLAN.md §6.8, *Decided* 4).  On a
    point valued after it the column is blank and this is NaN, the dividends being inside
    the 평가액.  0 before issue.
    """
    if t < t_entry():
        return 0.0
    if duration_mth(t) <= 0:
        return 0.0
    if t == t_entry():
        if duration_mth_init() <= annuitisation_t() and not par():
            return 0.0
        return div_acc_pp_init()
    monthly = (1.0 + pricing_basis("div_int_rate")) ** (1.0 / 12.0) - 1.0
    return ((div_acc_pp(t - 1) + div_credit_pp(t - 1)) * (1.0 + monthly))


# --- The annuitisation transition ------------------------------------------

def annuity_fund_pp():
    """F: the 계약자적립액 at the 연금개시일, after the 100.1% floor.

    ``max(AV, G)`` at :func:`switch_mth`, :mod:`~.Pension_KR_S`'s, the ``max`` keeping a NaN
    floor.  Struck once; NaN on a point valued after the 연금개시일, which holds no fund to
    strike it from, and where no formula reads it.
    """
    if duration_mth_init() > annuitisation_t():
        return float("nan")
    av = av_pp(switch_mth())
    g = min_fund_pp()
    if not g == g:
        return g
    return max(av, g)


def annuity_fund_net_pp():
    """The amount actually converted into the annuity, the 평가액: F plus dividend, less any
    loan.

    On a point valued at or before the 연금개시일, :mod:`~.Pension_KR_S`'s ``max(0, F + div
    - loan)`` at :func:`switch_mth`, the floor keeping a NaN; on a point valued after it,
    the column :func:`annuity_fund_net_pp_init`, which :func:`annuity_limit_pp` reads in
    every payout year.
    """
    if duration_mth_init() > annuitisation_t():
        return annuity_fund_net_pp_init()
    n = switch_mth()
    v = annuity_fund_pp() + div_acc_pp(n) - loan_pp(n)
    if not v == v:
        return v
    return max(0.0, v)


def annuity_due_certain_factor():
    """adue(k): the 확정기간연금형 factor, the annuity-due payable ``f`` times a year.

    ``(1 - v**k) / d**(f)`` at the credited rate at the 연금개시일, month
    :func:`switch_mth` of the point's path, :mod:`~.Pension_KR_S`'s.  **Mortality does not
    enter it.**  NaN on a point valued after the 연금개시일, where B is a column and no
    formula reads the factor.
    """
    if duration_mth_init() > annuitisation_t():
        return float("nan")
    i = credit_rate(switch_mth())
    k = payout_term_y()
    f = annuity_freq()
    if i <= 0.0:
        return float(k)
    d = i / (1.0 + i)
    df = f * (1.0 - (1.0 - d) ** (1.0 / f))
    return (1.0 - (1.0 + i) ** (-k)) / df


def annuity_due_factor_on(table):
    """adue_life: the 종신연금형 factor on a stated annuitant vintage.

    ``sum_j max(1{j < g}, jp_x) v**j`` on ``table`` at **100%**, less the ``(f - 1) / (2f)``
    correction, at the credited rate at the 연금개시일, month :func:`switch_mth` of the
    point's path, :mod:`~.Pension_KR_S`'s; the guarantee's ``max`` keeps a NaN survival.  On
    the 확정기간연금형 form it falls through to :func:`annuity_due_certain_factor`.  NaN on a
    point valued after the 연금개시일.
    """
    if duration_mth_init() > annuitisation_t():
        return float("nan")
    if payout_form() == "certain":
        return annuity_due_certain_factor()
    i = credit_rate(switch_mth())
    g = guar_term_y()
    x0 = annuity_age_eff()
    om = omega_age(table)
    total = 0.0
    surv = 1.0
    j = 0
    while x0 + j <= om:
        w = surv if not surv == surv else max(1.0 if j < g else 0.0, surv)
        total += w / (1.0 + i) ** j
        surv = surv * (1.0 - mort_rate_at_age(table, x0 + j))
        j = j + 1
    f = annuity_freq()
    return total - (f - 1.0) / (2.0 * f)


def annuity_due_factor():
    """The factor the annuity is actually bought at, on the vintage in force.

    :func:`annuity_due_certain_factor` on the 확정기간연금형 form and
    :func:`annuity_due_factor_on` at :func:`mort_table_name` on the 종신연금형 form; NaN on
    a point valued after the 연금개시일.
    """
    if payout_form() == "certain":
        return annuity_due_certain_factor()
    return annuity_due_factor_on(mort_table_name())


def annuity_amount_pp():
    """B: the 연금연액, struck once at the 연금개시일 and never recomputed.

    ``F_net / adue x (1 - 0.005)`` on a point valued at or before the 연금개시일, struck at
    the valuation date's tables, in month 0 on a point valued at it; on a point valued after
    it, the annuity in payment, :func:`annuity_amount_pp_init`, history.
    """
    if duration_mth_init() > annuitisation_t():
        return annuity_amount_pp_init()
    return (annuity_fund_net_pp() / annuity_due_factor()
            * (1.0 - pricing_basis("annuity_charge_rate")))


def annuity_pp(t):
    """The annuity **instalment** per contract payable at the start of month t.

    ``B / 12`` from the 연금개시일, on the policy clock: on the 확정기간연금형 form exactly
    ``12 k`` of them; on the 종신연금형 form as long as the contract is in force, the
    count carrying the life contingency.  0 outside the frame.
    """
    if not is_active(t) or duration_mth(t) < annuitisation_t():
        return 0.0
    if (payout_form() == "certain"
            and duration_mth(t) >= annuitisation_t() + 12 * payout_term_y()):
        return 0.0
    return annuity_amount_pp() / 12.0


# --- In-force and decrements -----------------------------------------------

def pols_if_init():
    """Contracts in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0`` (``duration_mth_init() >
    0``), and 0 for one issued at or after it, whose contracts enter through
    :func:`pols_new_biz` in the issue month instead, as in ``basiclife.BasicTerm_SE``.  So
    on a point issued at ``t = 0`` this is 0, where :mod:`~.Pension_KR_S`'s is the count
    issued; on either model the count that weights row 0 is the same, here ``pols_if(0)``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_if(t):
    """l(t): contracts with an obligation open at the **start** of month t, the count that
    weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the count carried in from month ``t - 1``, plus month
    ``t``'s new business, before month ``t``'s decrements.  On a point issued at ``t = 0``
    that is exactly :mod:`~.Pension_KR_S`'s ``pols_if``.  0 before issue and from
    ``t = proj_len()``.
    """
    return pols_if_at(t, "BEF_DECR")


def lives_if_base():
    """What the 종신연금형's count after the 보증지급기간 divides the survival by.

    The annuitant's survival at the 연금개시일, ``lives_if(switch_mth())``, on a point valued
    at or before it; :func:`surv_to_payout_init` on one valued after it inside the
    guarantee; and :func:`lives_if_init` on one valued past the guarantee, whose
    ``policy_count`` is the survivors then, so that the ratio runs from the valuation date
    (``Annuity_JP_SEC``'s form).
    """
    if duration_mth_init() <= annuitisation_t():
        return lives_if(switch_mth())
    if duration_mth_init() - annuitisation_t() < 12 * guar_term_y():
        return surv_to_payout_init()
    return lives_if_init()


def pols_if_at(t, timing):
    """The in-force count at an instant of month ``t``.

    ``"BEF_NB"``
        The count carried in from month t - 1, before month t's new business.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init` (0 for a
        point issued at or after the valuation date), and the recursion reads no earlier
        month.  Through the deferral, month t - 1's ``"BEF_DECR"`` count taken through its
        deaths and then its surrenders, ``(l - l q^m)(1 - w^m)``, :mod:`~.Pension_KR_S`'s
        product in its order; month t - 1's count is formed here, ``"BEF_NB"`` plus the new
        business, rather than called for, so the chain is one cell a month.  From the
        연금개시일, :mod:`~.Pension_KR_S`'s closed form on the count at the 연금개시일, read
        at ``max(switch_mth(), t_entry())``: flat until the last certain instalment, or
        ``max(1{guarantee}, L(t) / L_base)`` times it on the 종신연금형, the ``max`` keeping a
        NaN.  ``L_base`` is never 0 where the tables and the point decide it, ``Data``
        refusing a survival of 0 there and a table that takes it to 0 before the
        연금개시일 (its rules 14, 20 and 23); where the projection alone decides it, on a
        ``ratchet`` point whose table the 연금개시일 decides or a survival that underflows,
        the ratio divides by 0 and raises :mod:`~.Pension_KR_S`'s own
        ``ZeroDivisionError``, in every payout month as :mod:`~.Pension_KR_S`'s does
        (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).  It is 0 before
        ``t_entry()`` and from ``t = proj_len()``, as :mod:`~.Pension_KR_S`'s
        ``pols_if(proj_len())`` is.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the count that weights month t, which
        :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after deaths, before surrenders: death before lapse **[std order]**.

    ``"AFT_DECR"``
        the end-of-month state: the surrenders' survivors in the deferral, the next month's
        ``"BEF_NB"`` count from the 연금개시일.

    The last two are 0 outside the frame.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or t >= proj_len():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        n = annuitisation_t()
        if duration_mth(t - 1) < n:
            c = pols_if_at(t - 1, "BEF_NB") + pols_new_biz(t - 1)
            return (c - c * mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
        base = pols_if(max(switch_mth(), t_entry()))
        if payout_form() == "certain":
            return base if duration_mth(t) < n + 12 * payout_term_y() else 0.0
        guaranteed = 1.0 if duration_mth(t) - n < 12 * guar_term_y() else 0.0
        lives = lives_if_base()
        ratio = lives_if(t) / lives
        if not ratio == ratio:
            return base * ratio
        return base * max(guaranteed, ratio)
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return pols_if(t) - pols_death(t)
    if timing == "AFT_DECR":
        if not is_active(t):
            return 0.0
        if duration_mth(t) < annuitisation_t():
            return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
        return pols_if_at(t + 1, "BEF_NB")
    raise ValueError("invalid timing")


def lives_if(t):
    """L(t): the probability the annuitant is alive at the start of month t.

    ``L(t+1) = L(t)(1 - q^m(t))``, one cell a month from :func:`lives_if_init` at
    :func:`t_entry`, 1 at issue.  Carried separately from :func:`pols_if`: a surrender
    removes a contract without removing a life, and a 확정기간연금형 obligation survives the
    annuitant.  0 before issue.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lives_if_init()
    return lives_if(t - 1) * (1.0 - mort_rate_mth(t - 1))


def pols_death(t):
    """D(t): expected deaths in month t, taken at the **end** of the month.

    ``l(t) q^m(t)`` in the deferral, on the policy clock.  **Zero** inside a certain or
    guaranteed period; on the 종신연금형 after the guarantee, the run-off of the count itself,
    ``max(0, l(t) - l'(t+1))``, the floor keeping a NaN, ``l'`` the count carried into the
    next month before its new business.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    n = annuitisation_t()
    if duration_mth(t) < n:
        return pols_if(t) * mort_rate_mth(t)
    if payout_form() == "certain":
        return 0.0
    if duration_mth(t) - n < 12 * guar_term_y() - 1:
        return 0.0
    v = pols_if(t) - pols_if_at(t + 1, "BEF_NB")
    if not v == v:
        return v
    return max(0.0, v)


def pols_lapse(t):
    """W(t): expected surrenders at the end of month t, from the survivors of mortality.

    ``l(t)(1 - q^m(t)) w^m(t)``, and zero from the 연금개시일 and outside the frame.
    """
    if not is_active(t) or duration_mth(t) >= annuitisation_t():
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * lapse_rate_mth(t)


def pols_maturity(t):
    """The count whose cover ends at the scheduled end of the contract, paid for or not.

    Non-zero only in the month of the last 확정기간연금형 instalment, policy month
    ``n + 12 k - 1``, and zero on the 종신연금형 form and outside the frame.
    """
    if payout_form() != "certain" or not is_active(t):
        return 0.0
    if duration_mth(t) != annuitisation_t() + 12 * payout_term_y() - 1:
        return 0.0
    return pols_if(t)


# --- Cash flows ------------------------------------------------------------

def premiums(t):
    """Premium income at the start of month t, an inflow.

    The 기본보험료 and any 추가납입보험료 together, weighted by the in-force, while
    :func:`prem_paying`.
    """
    if not prem_paying(t):
        return 0.0
    return (prem_mth_pp() + addl_prem_mth_pp()) * pols_if(t)


def claims(t, kind=None):
    """Benefit outgo in month t, by kind; the total when kind is omitted.

    ``"ANNUITY"``
        the instalment paid in advance at the start of month t, to every contract with an
        obligation open.

    ``"DEATH"``
        the 계약자적립액 paid for deaths at the end of the month, ``DB(t+1) D(t)``, net of any
        loan balance.

    ``"LAPSE"``
        surrender payments at the end of the month, ``CV(t+1) W(t)``, net of any loan.
    """
    if kind is None:
        return sum(claims(t, k) for k in ("ANNUITY", "DEATH", "LAPSE"))
    if kind == "ANNUITY":
        return annuity_pp(t) * pols_if(t)
    if kind == "DEATH":
        return db_pp_net(t + 1) * pols_death(t)
    if kind == "LAPSE":
        return cv_pp_net(t + 1) * pols_lapse(t)
    raise ValueError("invalid kind")


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)**(t // 12)`` **[std]**, pi = 2%.

    :mod:`~.Pension_KR_S`'s text, now on the **valuation clock** (D7): the factor steps on
    the anniversaries of the valuation date and is level across the twelve months of each
    year from it, 1 in the valuation year, whatever the contract's age.
    """
    return (1.0 + expense_basis("inflation_rate")) ** (t // 12)


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's death claims **[std]**.

    ₩30,000 per death claim before the 연금개시일, on the policy clock, and none on
    surrender or in payment.
    """
    if duration_mth(t) >= annuitisation_t():
        return 0.0
    return expense_basis("expense_claim") * pols_death(t)


def expenses(t):
    """E0 and e(t): acquisition and maintenance **cash** expense in month t **[std]**.

    ₩200,000 per policy issued, on :func:`pols_new_biz`, in the issue month, where
    :mod:`~.Pension_KR_S` charges the count at ``t = 0``; then ₩30,000 per policy **per
    year** before the 연금개시일 and ₩20,000 after it, on the policy clock, both inflating
    on the valuation clock and charged **a twelfth at a time**.
    """
    acq = expense_basis("expense_acq") * pols_new_biz(t)
    maint = (expense_basis("expense_maint_defer")
             if duration_mth(t) < annuitisation_t()
             else expense_basis("expense_maint_payout")) / 12.0
    return acq + maint * inflation_factor(t) * pols_if(t)


def commissions(t):
    """Commission outgo in month t; **zero in every month** on this composite.

    The initial commission on the contracts issued, :func:`pols_new_biz`, in the issue
    month, and the renewal commission from policy month 12 to the premium term's end, on
    the policy clock.
    """
    init = expense_basis("comm_init_rate") * prem_pp() * pols_new_biz(t)
    renew = (expense_basis("comm_renewal_rate") * premiums(t)
             if 12 <= duration_mth(t) < prem_end_t() else 0.0)
    return init + renew


def policy_loans(t):
    """The 보험계약대출 advanced in month t, an outflow; zero in the base run.

    Only in the draw month, policy month ``12 loan_draw_year``, in the frame.
    """
    if not loan_on() or not is_active(t):
        return 0.0
    if duration_mth(t) != 12 * int(pricing_basis("loan_draw_year")):
        return 0.0
    return loan_pp(t) * pols_if(t)


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less annuity instalments, death and surrender benefits, acquisition and
    maintenance expense, claim expense, commission and any loan advanced.  Nothing in the
    tax layer appears here.
    """
    return (premiums(t) - claims(t) - expenses(t) - claim_expenses(t)
            - commissions(t) - policy_loans(t))


# --- The tax layer, which is not a cash flow -------------------------------

def tax_credit_rate():
    """The 세액공제 rate: 16.5% at the anchor cell **[std income band]**."""
    return tax_basis("credit_rate_low_income")


def tax_credit_pp(t):
    """The month's share of the 세액공제; not an insurer cash flow.

    ``min(contribution, ₩6,000,000) x 16.5% / 12`` in each month a premium is paid, the cap
    keeping a NaN.
    """
    if not prem_paying(t):
        return 0.0
    cap = tax_basis("credit_cap")
    if not cap == cap:
        return cap
    contrib = min(prem_pp() + addl_prem_pp(), cap)
    return contrib * tax_credit_rate() / 12.0


def surr_tax_pp(t):
    """The 16.5% 기타소득세 withheld on a surrender in month t — **not an insurer cash flow**."""
    return tax_basis("other_income_tax_rate") * cv_pp(t)


def pension_tax_rate(t):
    """The 연금소득세 withholding rate applying to an instalment paid in month t.

    Banded by the attained age — 5.5% under 70, 4.4% from 70 to 79, 3.3% from 80 — with a
    flat **3.3% at every age for a 종신계약**; 0 before the 연금개시일 and outside the frame.
    """
    if not is_active(t) or duration_mth(t) < annuitisation_t():
        return 0.0
    if payout_form() == "life_guar":
        return tax_basis("pension_tax_rate_life")
    if age(t) >= 80:
        return tax_basis("pension_tax_rate_80plus")
    if age(t) >= 70:
        return tax_basis("pension_tax_rate_70to79")
    return tax_basis("pension_tax_rate_under70")


def annuity_tax_pp(t):
    """The 연금소득세 withheld from the instalment in month t; not an insurer cash flow."""
    return annuity_pp(t) * pension_tax_rate(t)


def annuity_year_no(t):
    """연금수령연차: the payment-year counter the 연금수령한도 formula is indexed by.

    It runs from the tax year in which drawing first became possible — the later of 만 55세
    and five years from the 계약일 — read off :func:`age`, as in :mod:`~.Pension_KR_S`.  0
    outside the frame.
    """
    if not is_active(t):
        return 0
    first = max(tax_basis("min_annuity_age"),
                issue_age() + tax_basis("min_account_years"))
    return max(1, int(age(t) - first + 1))


def annuity_limit_pp(t):
    """연금수령한도: the most that may be drawn in payment year t and still be 연금수령.

    ``평가액 / (11 - 연금수령연차) x 120/100``, disapplied from 연금수령연차 11, where the whole
    평가액 is returned.  The 평가액 is :func:`annuity_fund_net_pp` throughout, which on a point
    valued after the 연금개시일 is its column.  0 before the 연금개시일 and outside the
    frame.
    """
    if not is_active(t) or duration_mth(t) < annuitisation_t():
        return 0.0
    yr = annuity_year_no(t)
    base = tax_basis("limit_denominator_base")
    if yr >= base:
        return annuity_fund_net_pp()
    return annuity_fund_net_pp() / (base - yr) * tax_basis("limit_uplift")


# --- Roll-forward and ledger checks ----------------------------------------

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero to floating point.

    ``l(t) - l'(t+1) - deaths - surrenders - expiries``, where ``l'(t+1)`` is the count
    carried into month t + 1 before its new business, ``pols_if_at(t + 1, "BEF_NB")``,
    which is no part of month t's movement.  On a point issued at the valuation date it is
    :mod:`~.Pension_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB") - pols_death(t)
            - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    To ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual accumulates
    rounding on that many contracts; at one contract or fewer it is
    :mod:`~.Pension_KR_S`'s.
    """
    tol = roll_fwd_tol * max(policy_count(), 1.0)                     # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol
               for t in range(proj_len()))


def check_av_roll_fwd_resid(t):
    """The 계약자적립액 recursion residual in month t; zero over the deferral.

    ``(AV(t) + NP(t) - C(t))(1 + j_c(t)) - AV(t+1)``.  Zero from the 연금개시일 and outside
    the frame.
    """
    if not is_active(t) or duration_mth(t) >= annuitisation_t():
        return 0.0
    return av_pp_at(t, "AFT_INT") - av_pp(t + 1)


def check_av_roll_fwd():
    """True when the 계약자적립액 recursion closes in every deferral month, to
    ``roll_fwd_tol`` times ``max(1, F)``, as in :mod:`~.Pension_KR_S`.

    On a point valued after the 연금개시일, where F is NaN, the scale reads 1 and every
    residual is 0.
    """
    scale = max(1.0, annuity_fund_pp())
    return all(abs(check_av_roll_fwd_resid(t)) <= roll_fwd_tol * scale  # noqa: F821
               for t in range(proj_len()))


def check_cv_floor_resid(t):
    """The 해약환급금 identity residual in month t; zero everywhere.

    ``CV(t) - max(0, AV(t) - SC(t))`` before the 연금개시일, the floor keeping a NaN.
    """
    if not is_active(t) or duration_mth(t) > annuitisation_t():
        return 0.0
    v = av_pp(t) - surr_chg_pp(t)
    floor = v if not v == v else max(0.0, v)
    return cv_pp(t) - floor


def check_cv_floor():
    """True when the 해약환급금 is the fund net of the deduction, floored at zero, throughout.

    It restates :func:`cv_pp`, as :mod:`~.Pension_KR_S`'s does, and so fails only on a NaN.
    """
    scale = max(1.0, annuity_fund_pp())
    return all(abs(check_cv_floor_resid(t)) <= roll_fwd_tol * scale   # noqa: F821
               for t in range(proj_len()))


def check_surr_chg_cap_resid(t):
    """The 표준해약공제액 headroom in month t; negative is the breach.  ``SC_max - SC(t)``."""
    return surr_chg_cap_pp() - surr_chg_pp(t)


def check_surr_chg_cap():
    """True when the 해약공제액 never exceeds 별표 14's 표준해약공제액 in any month."""
    return all(check_surr_chg_cap_resid(t) >= -roll_fwd_tol * max(    # noqa: F821
        1.0, prem_pp()) for t in range(proj_len()))


def check_min_fund_resid(t):
    """The 100.1% minimum-fund headroom at the 연금개시일; negative is the breach.

    ``F - G`` in month :func:`switch_mth`, zero in every other month and throughout where
    the guarantee has been withdrawn.
    """
    if t != switch_mth() or not min_fund_on():
        return 0.0
    return annuity_fund_pp() - min_fund_pp()


def check_min_fund():
    """True when the fund at the 연금개시일 is at least 100.1% of premiums paid.

    To ``roll_fwd_tol`` times the premiums paid at the 연금개시일, or from the valuation
    date on a point valued after it, which holds no 연금개시일 in its frame.
    """
    scale = max(1.0, cum_prem_pp(max(switch_mth(), t_entry())))
    return all(check_min_fund_resid(t) >= -roll_fwd_tol * scale      # noqa: F821
               for t in range(proj_len()))


def check_annuity_total_resid(t):
    """The guaranteed-instalment residual in month t; zero everywhere.

    The instalment payable less ``B / 12`` over the certain period of the 확정기간연금형 or
    the 보증지급기간 of the 종신연금형, on the policy clock; zero outside that window.
    """
    if not is_active(t):
        return 0.0
    n = annuitisation_t()
    guaranteed = 12 * (payout_term_y() if payout_form() == "certain"
                       else guar_term_y())
    if duration_mth(t) < n or duration_mth(t) >= n + guaranteed:
        return 0.0
    return annuity_pp(t) - annuity_amount_pp() / 12.0


def check_annuity_total():
    """True when the guaranteed instalments due sum to their number times ``B / 12``.

    The instalments of the certain or guaranteed window due from the later of the
    연금개시일 and the valuation date, against their count, ``c``, times ``B``: ``c / 12 x B``,
    which on a point issued at the valuation date is :mod:`~.Pension_KR_S`'s ``k B`` or
    ``g B``.
    """
    n = switch_mth()
    years = (payout_term_y() if payout_form() == "certain" else guar_term_y())
    first = max(n, t_entry())
    last = n + 12 * years
    count = last - first if last > first else 0
    total = sum(annuity_pp(t) for t in range(first, last))
    scale = max(1.0, annuity_amount_pp())
    return (all(abs(check_annuity_total_resid(t)) <= roll_fwd_tol * scale  # noqa: F821
                for t in range(proj_len()))
            and abs(total - count / 12.0 * annuity_amount_pp())
            <= roll_fwd_tol * scale * count)                         # noqa: F821


def check_annuity_limit_resid(t):
    """The 연금수령한도 headroom in payment year t; negative would mean 연금외수령.

    ``limit(t)`` less the **policy year's** twelve instalments, read at each anniversary of
    the 연금개시일 on the policy clock and zero in the eleven months between; the
    instalments read reach ``t + 11``, the one read beyond ``t + 1`` this model makes.
    """
    n = annuitisation_t()
    if not is_active(t) or duration_mth(t) < n or duration_mth(t) % 12 != n % 12:
        return 0.0
    drawn = sum(annuity_pp(u) for u in range(t, min(t + 12, proj_len())))
    return annuity_limit_pp(t) - drawn


def check_annuity_limit():
    """True when no payment year's instalments exceed the 연금수령한도."""
    return all(check_annuity_limit_resid(t) >= -roll_fwd_tol * max(   # noqa: F821
        1.0, annuity_amount_pp()) for t in range(proj_len()))


def check_mort_law_resid(t):
    """The shipped-rate residual against the stated [std] construction at ``age(t)``; 0
    outside the frame."""
    if not is_active(t):
        return 0.0
    table = mort_table_name()
    x = age(t)
    if x >= omega_age(table):
        return 0.0
    return mort_rate_at_age(table, x) - mort_rate_law(table, x)


def check_mort_law():
    """True when every rate the projection reads is the one the stated construction
    produces."""
    return all(abs(check_mort_law_resid(t)) <= 1e-15
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The cash flow ledger residual in month t; zero everywhere."""
    return (net_cf(t) - premiums(t) + claims(t, "ANNUITY") + claims(t, "DEATH")
            + claims(t, "LAPSE") + expenses(t) + claim_expenses(t)
            + commissions(t) + policy_loans(t))


def check_net_cf():
    """True when the published cash flow columns add up to :func:`net_cf` in every month.

    To ``roll_fwd_tol`` times ``max(1, P)`` times ``max(policy_count(), 1)``, since the
    residual rounds on that many policies' flows; at one policy or fewer it is
    :mod:`~.Pension_KR_S`'s.
    """
    scale = max(1.0, prem_pp()) * max(policy_count(), 1.0)
    return all(abs(check_net_cf_resid(t)) <= roll_fwd_tol * scale     # noqa: F821
               for t in range(proj_len()))


# --- Results ---------------------------------------------------------------

def result_cf():
    """Result table of cash flows, indexed by the month ``t`` from the valuation date.

    :mod:`~.Pension_KR_S`'s columns.  ``pols_if`` is the start-of-month count, which is the
    weight applied to every cash flow on the same row.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_annuity": [claims(t, "ANNUITY") for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "policy_loans": [policy_loans(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of in-force, decrements and per-policy amounts, indexed by ``t``.

    :mod:`~.Pension_KR_S`'s columns, with ``pols_new_biz``, the contracts issued in month t,
    second, as ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if``
    at ``t + 1`` is ``pols_if`` less the month's deaths, surrenders and maturities, plus the
    new business of month ``t + 1``.  The rates are read in cover alone, 0 before issue,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "lives_if": [lives_if(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "credit_rate": [credit_rate(t) if is_active(t) else 0.0 for t in ts],
            "cum_prem_pp": [cum_prem_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "loan_pp": [loan_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_tax():
    """Result table of the tax layer, indexed by ``t`` — **none of it an insurer cash
    flow**: :mod:`~.Pension_KR_S`'s columns."""
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "tax_credit_pp": [tax_credit_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "surr_tax_pp": [surr_tax_pp(t) for t in ts],
            "annuity_pp": [annuity_pp(t) for t in ts],
            "pension_tax_rate": [pension_tax_rate(t) for t in ts],
            "annuity_tax_pp": [annuity_tax_pp(t) for t in ts],
            "annuity_year_no": [annuity_year_no(t) for t in ts],
            "annuity_limit_pp": [annuity_limit_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

roll_fwd_tol = 1e-10

issue_age_min = 0

annuity_start_age_min = 55

annuity_start_age_max = 80

omega_age_max = 120

math = ("Module", "math")

pd = ("Module", "pandas")
