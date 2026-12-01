# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.WholeLife_JP_SEC` model.

The Space is parameterized by ``point_id``, so ``Projection[1]`` is an ItemSpace
projecting model point 1, the twin of :mod:`~.WholeLife_JP_S`'s anchor cell, issued at the
valuation date::

    >>> Projection[1].result_cf()          # one row per month from the valuation date
    >>> Projection[1].result_pols()        # the counts behind it
    >>> Projection.point_id = 11           # or switch the default

This is :mod:`~.WholeLife_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.3). A
formula of :mod:`~.WholeLife_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it read the anniversary key back to issue; every other formula is
:mod:`~.WholeLife_JP_S`'s own, the caps on mortality, on the lapse rate and on the cliff
surge, each with its bound second, among them. ``products/whole_life/model-sec.md`` lists
the rewritten cells with the reason for each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of cover. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the completed policy years
``duration(t) = duration_mth(t) // 12``, the contractual 1-based label
``policy_year(t) = duration(t) + 1``, the attained age ``age(t) = age_at_entry() +
duration(t)``, the lapse table, the anniversary months a 年払 premium, a premium default
and an APL test fall in, the month of 払込満了 and its surge, the last month of a dividend
year, renewal commission, the elapsed month a surrender is paid the value of, and the
month a cohort's APL or the 契約者貸付 ends. :func:`end_mth` is :mod:`~.WholeLife_JP_S`'s
frame from issue on that clock, ``12 (omega - x) + 1``, the policy month cover ends at.

The contractual values keep :mod:`~.WholeLife_JP_S`'s **anniversary key** ``d``, ``d = 0``
at issue, and read the point's own basis: :func:`prosp_val_pp`, :func:`cv_pp`,
:func:`reserve_pp` and their companions are closed forms of ``d`` that carry no state, so
they are what :mod:`~.WholeLife_JP_S` computes at every anniversary. The balances on the
same key do carry state: :func:`loan_pp` and :func:`loan_apl_pp` roll forward from the
balances the model point carries, from :func:`duration_init`, the anniversary on or before
the valuation date, and never read an anniversary before it.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date yen
for every point alike. ``i_loan`` applies to every balance from the valuation date on.
Acquisition and the initial commission are charged per policy issued, in the issue month,
and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.WholeLife_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.WholeLife_JP_S` evaluates in its sweep, but ``pols_if_init``, now the paying count
already in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

Two strands carry the count, as in :mod:`~.WholeLife_JP_S`: the **paying cohort**,
:func:`pols_if_pay`, and the **自動振替貸付 (APL) cohorts**, :func:`pols_apl_in`, one for
each anniversary ``s`` a premium default moved policies at. ``pols_if(t)`` is the count
that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``, the count carried in from ``t - 1``
(``"BEF_NB"``), the paying cohort and every APL cohort entered at an earlier anniversary,
plus the month's new business, :func:`pols_new_biz`, before the month's decrements. A
point in force at the valuation date opens its paying cohort with :func:`pols_if_init`,
its ``policy_count``, and each APL cohort it carries with :func:`pols_apl_init`; one issued
at or after the valuation date opens with none, and takes its ``policy_count`` into the
paying cohort as new business in its issue month. Each chain is based at :func:`t_entry`,
the first month on the books, and runs **one cell a month**: the paying cohort's reads the
month before first, so that :mod:`~.WholeLife_JP_S`'s two cells a month fold to one.
Nothing is counted before issue: there every count, and so every cash flow, is zero.
:mod:`~.WholeLife_JP_S`'s four timings are kept, ``"BEF_DECR"``, ``"BEF_LAPSE"``,
``"BEF_SPIKE"`` and ``"AFT_DECR"``, and ``"BEF_NB"`` is the one running in force adds. The
count carried into ``t = proj_len()``, the month after the frame, is the survivors of the
terminal month, which the table's rate of 1 at ``omega`` makes 0, as
:mod:`~.WholeLife_JP_S`'s ``pols_if(proj_len())`` is; every flow and every other count is
zero there (:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.WholeLife_JP_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event:

* the **balances** at two instants, the 契約者貸付 of the paying cohort,
  :func:`loan_pp_prev_anniv_init` and :func:`loan_pp_init`, and, in the companion
  ``apl_cohort_sec.csv``, each APL cohort's, :func:`loan_apl_pp_prev_anniv_init` and
  :func:`loan_apl_pp_init`: the balance at the anniversary on or before the valuation
  date, before that anniversary's draw or advance, which :mod:`~.WholeLife_JP_S` nets the
  year's benefits off; and the balance entering month 0, which that draw or advance has
  added to. On an anniversary the two are one;
* each APL cohort's count, :func:`pols_apl_init`, in the companion, keyed by its entry
  anniversary ``s``: :mod:`~.WholeLife_JP_S` keys each cohort by entry and never averages,
  because the APL exhausts at a duration that depends on when the loan started;
* the 払済保険金額, :func:`pua_sum_assured_init`, where the conversion was made before the
  valuation month;
* and the **basis fixed at issue**, the point's own, ``i_cv``, ``acq_dedn_rate`` and
  ``i_std``, each read by the cell of its name (JPLIB-SEC-PLAN.md H3, §9 item 11): the
  算出方法書 fixes the cash-value basis at issue, and a block holds contracts of several
  vintages, which one Reference could not project.

Each is read from the model point or the companion, never recomputed from a Reference,
which is an assumption from the valuation date on. An event that falls at the valuation
date itself is month 0's, the projection's first, made at the References of the valuation
date, as on a point issued then: on a point valued on an anniversary, that anniversary's
premium, premium default, APL test and advance, 契約者貸付 draw, loan-excess test and
払済 conversion are month 0's. Mid-year they are history, and the first anniversary the
projection makes is the next, :func:`anniv_first`.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/whole_life/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The two assumption tables are the files :mod:`~.WholeLife_JP_S` reads, read in place; the
model point table and the APL cohorts are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.WholeLife_JP_SEC.Data`, reached here
through the ``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
apl_cohort_file         data.apl_cohort()               apl_cohort_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
======================  ==============================  ==========================

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for policy counts, plural nouns for
cash flows, ``*_rate`` for rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)``
with an uppercase ``kind`` string, ``pols_if_at(t, timing)`` for the within-month
in-force reads, ``cv_pp`` rather than ``av_pp`` because this is a cash surrender value
and not an account value. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``"BEF_NB"`` timing, ``is_active``
and ``result_pols``'s new column. ``duration_mth_init``, the policy months completed at
the valuation date, takes ``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and
uklib's, and ``duration_init`` uklib's; each opening-state cell is the cell it opens with
``_init`` added, and one at the anniversary on or before the valuation date takes
``_prev_anniv_init`` before it, as uslib's ``WholeLife_US_SEC``'s do. The technical notes
use compact actuarial symbols instead. The mapping is:

=========================  ===================================  ============================
Notes symbol               Cells                                Meaning
=========================  ===================================  ============================
(row label)                model_point()                        The selected model point row
t                          (the index of result_cf)             Month from valuation, 0-based
(none)                     duration_mth_init()                  Policy months at t = 0
(none)                     duration_mth(t)                      Policy months at month t
(none)                     t_entry()                            First month on the books
(none)                     is_active(t)                         Whether month t is in cover
(none)                     end_mth()                            Policy month cover ends at
x                          age_at_entry()                       契約年齢 at issue, 満年齢
x + floor(d_m/12)          age(t)                               Attained age in month t
floor(d_m/12)              duration(t)                          Completed policy years
y(t) = 1 + floor(d_m/12)   policy_year(t)                       Contractual policy year
d_0                        duration_init()                      Anniversary on or before t=0
(none)                     anniv_first()                        First anniversary projected
omega                      omega_age()                          Terminal age of the table
T_y                        proj_years()                         Policy years, the span of d
T                          proj_len()                           Months to the end of cover
m                          prem_term(), prem_period()           保険料払込期間; 0 is 終身払
12m                        prem_period_months()                 払込満了, a policy month
(none)                     prem_end()                           Last policy year a premium is due
SA                         sum_assured(), sum_assured_at(t)     保険金額 at issue, in month t
P                          premium_pp()                         Annual premium
k                          low_cv_rate()                        解約払戻金支払割合
q(t)                       mort_rate(t)                         Mortality incl. 高度障害, annual
q_m(t)                     mort_rate_mth(t)                     The same, per month
(table q)                  mort_rate_at_age(y)                  Table rate at attained age y
(none)                     mort_rate_base(t)                    Table rate in month t, annual
(none)                     mort_be_factor()                     Multiplier on the table rate
w(t)                       lapse_rate(t)                        Surrender rate, annual
w_m(t)                     lapse_rate_mth(t)                    The same, per month
(table w)                  lapse_rate_base(t)                   Before the dynamic factor
s                          lapse_spike()                        Cliff surge, the parameter
s(t)                       lapse_spike_rate(t)                  The surge, in its one month
beta                       lapse_beta                           Dynamic-surrender slope
w_dyn(t) / w(t)            lapse_dyn_factor(t)                  Dynamic-surrender multiplier
cumprem(d)                 cum_prem_pp(d)                       Premiums paid by anniversary d
cumprem at month u         cum_prem_pp_m(u)                     The same, by elapsed month
u(t)                       default_rate(t)                      Premium-default rate
(none)                     apl_active()                         Whether any cohort can exist
(none)                     apl_cohorts_held()                   Cohorts the companion holds
(none)                     policy_count()                       Paying policies of the point
l(0)                       pols_if_init()                       Paying count in force at t=0
(none)                     pols_new_biz(t)                      Policies issued in month t
l(t)                       pols_if(t)                           In force at the start of t
(within-month)             pols_if_at(t, timing)                BEF_NB / BEF_DECR / ...
(paying cohort)            pols_if_pay(t)                       In force and paying premium
lp(t)                      pols_pay_bef_decr(t)                 Payers after the default exit
(none)                     pols_default(t)                      Movers into the APL state
(cohort s at t = 0)        pols_apl_init(s)                     APL cohort s entering t = 0
(cohort s)                 pols_apl_in(t, s)                    APL cohort s, before its test
(none)                     apl_entry_count(t)                   Entry anniversaries in force
D(t)                       pols_death(t)                        Expected deaths in month t
S(t)                       pols_lapse(t)                        Expected surrenders in month t
(ordinary part)            pols_lapse_base(t)                   Surrenders before the surge
(cliff part)               pols_lapse_spike(t)                  The surge itself
(cumulative)               pols_exit_cum(t)                     Every exit to month t
(APL failure)              pols_apl_exit(t)                     Exits on APL exhaustion
(loan excess)              pols_loan_exit(t)                    Exits on loan excess
i_cv                       i_cv()                               Cash-value basis rate
i_std                      i_std()                              Reference valuation rate
i_L                        i_loan                               APL / 契約者貸付 rate
alpha                      acq_dedn_rate()                      Acquisition-deduction rate
(none)                     disc_factor(), disc_factor_std()     1 / (1 + i)
A(y)                       epv_death(y)                         Whole-life EPV of 1 at age y
a-double-dot(y, n)         annuity_due(y, n)                    n-year annuity-due at age y
A*(y), a*(y, n)            epv_death_std(y), annuity_due_std    The same on i_std
pi                         prem_net_level_pp()                  Net level premium on i_cv
pi*                        prem_net_level_std_pp()              Net level premium on i_std
W(d)                       prosp_val_pp(d)                      Prospective policy value
SC(d)                      surr_charge_pp(d)                    解約控除
V(d)                       pol_val_pp(d)                        Ordinary surrender value
V at month u               pol_val_at_m(u)                      The same, interpolated [std]
CV(d)                      cv_pp(d)                             Payable 解約返戻金
CV at month u              cv_at_m(u)                           The same, at elapsed month u
k V(d)                     cv_pp_susp(d)                        Suppressed value at every d
k V at month u             cv_susp_at_m(u)                      The same, at elapsed month u
(none)                     cv_mult(d)                           1 or k, by anniversary
(none)                     cv_mult_at_m(u)                      1 or k, by elapsed month
(reserve)                  reserve_pp(d)                        平準純保険料式 reserve
L(d)                       loan_pp(d)                           Main-cohort balance at d
(L at d_0)                 loan_pp_prev_anniv_init()            The same at d_0, before draw
(L at t = 0)               loan_pp_init()                       The same entering t = 0
L(d) by cohort             loan_apl_pp(d, s)                    APL balance by entry year s
(L(d_0, s))                loan_apl_pp_prev_anniv_init(s)       Cohort s at d_0, pre-advance
(L at t = 0, by cohort)    loan_apl_pp_init(s)                  Cohort s entering t = 0
A(d)                       apl_advance_due(d)                   Premium advanced at d
(trigger)                  apl_fires(d, s)                      APL continuation test
CV*(d)                     apl_test_val(d)                      Value the APL test runs on
CV* at month u             apl_test_val_m(u)                    The same, at elapsed month u
(exhaustion)               apl_fail_year(s)                     Anniversary the cohort ends at
(exhaustion)               apl_fail_month(s)                    The same, as a policy month
(advances)                 apl_advances(s)                      Advances from the valuation on
(loan excess)              loan_fail_year(), loan_fail_month()  Where the loan outgrows CV
(none)                     pol_loan_year()                      Policy year the 契約者貸付 is drawn
(none)                     pua_sum_assured()                    払済保険金額 after conversion
(at t = 0)                 pua_sum_assured_init()               The same, converted before t=0
(none)                     pua_held()                           Whether it is the column's
P lp(t)                    premiums(t)                          Premium income, once a year
(SA - L)D, (CV - L)S       claims(t, kind)                      Benefit outgo by kind
ec D(t)                    claim_expenses(t)                    Claim expense
E0, e_m(t)                 expenses(t)                          Acquisition and maintenance
(none)                     inflation_factor(t)                  Expense inflation factor
c0, c_r                    commissions(t)                       Commission outgo
(dividend)                 dividends(t)                         5年ごと利差配当 outgo
CF(t)                      net_cf(t)                            Net cash flow, income positive
(none)                     result_pols()                        The counts, month by month
=========================  ===================================  ============================

``d_m`` is ``duration_mth(t)``. Six names needed care in :mod:`~.WholeLife_JP_S`, and keep
their reasons here.

The notes write ``V(d)`` for the ordinary, unsuppressed surrender value and ``CV(d)`` for
the amount actually payable. :func:`pol_val_pp` is ``V`` and :func:`cv_pp` is ``CV``, and
:func:`cv_pp_susp` is the third quantity the notes need at the anniversary ``d = m``:
``k V(d)`` at *every* duration, which is both the value an instant before the step and
the value the clawed-back APL cohort keeps for life. All three are one policy value times
one multiplier — there is no second reserve run anywhere in this model.

``L`` is one symbol in the notes but two objects here. :func:`loan_pp` is the
契約者貸付 balance of the premium-paying cohort; :func:`loan_apl_pp` is the automatic
premium loan balance of a cohort indexed by the **anniversary** ``s`` it defaulted at.
They are kept apart because the APL exhausts at a duration that depends on ``s``, so
collapsing the cohorts to an average balance would let early entrants ride on late
entrants' headroom.

Every ``*_at_m`` cells is the **monthly reading of an annual contractual quantity**, and
the suffix is the warning: ``cv_pp(d)`` is the 解約返戻金 the contract defines at an
anniversary, and ``cv_at_m(u)`` is what this model pays someone who surrenders between
two, ``u`` the elapsed policy month. They agree wherever the contract has an opinion.
Where they differ — :func:`cv_mult_at_m` inside the last year of the 保険料払込期間 — the
difference is the subject of its own docstring rather than a rounding.

``lapse_rate`` no longer carries the cliff surge. :func:`lapse_spike_rate` does, and it is
a **one-off proportion in one month**, not a rate: converting it to a monthly equivalent
would spread one decision, taken on a date, over a year in which the thing that provokes
it has not yet happened.

``expenses`` is **acquisition plus maintenance only**. The claim handling expense is
:func:`claim_expenses`, a separate cells, deducted explicitly in :func:`net_cf` and
published as its own ``claim_expenses`` column in :func:`result_cf`. This is the settled
meaning across the three libraries, so an ``expenses`` column means the same thing in all
of them.

``mort_be_factor`` is the cells; ``mort_adj`` is the **model-point column** it reads. The
cells name is the library-wide one for the multiplier that turns the shipped valuation
table into the projection basis, and the column keeps the spelling it ships with.

.. rubric:: The 低解約返戻金型 cliff is a step, not a ramp

``CV(d) = k V(d)`` for ``d < m`` and ``CV(d) = V(d)`` for ``d >= m``, with ``k = 0.70``
where the suppressed form is elected. The transition at the anniversary ``d = m`` is a
**step**, and on this grid it is at the month the contract puts it: a surrender at
elapsed policy month ``12m - 1`` is still inside the 保険料払込期間 and is paid ``k V``;
one at ``12 m`` is not and is paid ``V``. On a 終身払 point (``prem_term = 0``) the
suppressed period runs for life and the step never happens. All of it is on the policy
clock, so a point valued at any month meets the step where the contract puts it.

.. rubric:: Lapse is a funded event

Where the premium is unpaid and there is a surrender value, the insurer **lends the
premium against that value and applies it to the premium**, and the contract continues.
So a premium default is not a lapse: :func:`default_rate` moves policies out of the
paying cohort into an APL state, and only the failure of the continuation test

    apl_test_val(d + 1) >= loan_apl_pp(d, s) + premium_pp() * (1 + i_loan)

terminates them — the value at the anniversary the advanced premium would carry the
contract to, against the balance at the anniversary the test is made at. The test runs on
the **suppressed** value. **The advance is not cash income**: an APL cohort produces no
:func:`premiums` entry and no renewal commission; a loan asset is created and shows up
only as growth in :func:`loan_apl_pp` and as a deduction from every later benefit.

On a point in force each cohort it carries continues from its count and its balances at
the valuation instant, and its continuation test is searched for from
:func:`anniv_first`, the first anniversary the projection makes: the tests already made
are history, which the cohort's being in force records, and are not run again at today's
``i_loan``, which may not be the rate they were made at.

.. rubric:: Modules that are off in the base run

The six optional constructions of :mod:`~.WholeLife_JP_S` are kept, and off in the base
run but on the points that switch each on: premium default and the APL (points 5 and 6),
the 契約者貸付 (point 7), dynamic surrender on the 払戻率 with the cliff spike set to zero
(point 8), 払済保険 conversion (point 4) and the 5年ごと利差配当 (point 9). Each carries its
state in force, so a point valued at any month continues as it would have from issue.

.. rubric:: The contract's bounds

:mod:`~.WholeLife_JP_S` enforces none of the product's bounds. :func:`proj_len` holds a
point to an issue age from ``issue_age_min``, 15, to ``issue_age_max``, 80, through
lower-case References, and ``Data`` holds the premium term and the sum assured to the
contract's menus (``product-spec.md``), as it holds each code to its set.

.. rubric:: 責任準備金 is not 解約返戻金

:func:`reserve_pp` is the 平準純保険料式 policy reserve, on ``i_std`` and the same table,
and it **never produces a cash flow**. It exists so that the notes' identity
``reserve_pp(d) - pol_val_pp(d) = surr_charge_pp(d)`` can be asserted — which it can only
because ``i_std`` defaults to ``i_cv``, on each point.

.. rubric:: Sign convention

The notes' ``CF(t)`` is already **income positive** — premiums less claims, expenses and
commission — which is the library-wide sign of :func:`net_cf`, so there is no
``liability_cf`` companion to publish: one stream, one sign, one name.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda point_id: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    This model's own table, which carries the in-force interface beside
    :mod:`~.WholeLife_JP_S`'s columns, checked as :mod:`~.WholeLife_JP_SEC.Data` reads it.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def sex():
    """The sex of the insured, M or F; the two are rated and tabulated separately."""
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def age_at_entry():
    """x: the 契約年齢 at issue, 15 to 80.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    満年齢 (*man-nenrei*, attained age) with the fractional year discarded at 契約日; the
    rating age then increments on each 年単位の契約応当日 rather than on the birthday, so a
    projection stepped on anniversaries steps it correctly by construction.  **The
    mortality table does not share this basis**: 生保標準生命表2018（死亡保険用）is built for
    a 保険年齢 (nearest-birthday) basis, and the table is read here at the 満年齢 attained
    age with no adjustment **[std]**, because no public mapping between the two exists.
    :func:`proj_len` refuses an issue age outside ``issue_age_min`` to ``issue_age_max``,
    15 to 80 [S5].
    """
    return int(model_point()["issue_age"])


def sum_assured():
    """SA: the 保険金額 at issue, level for life.

    One amount pays two benefits — 死亡保険金 on death and 高度障害保険金 on the disability
    state defined in the 約款's 別表 — and paying the second extinguishes the contract.
    They are one decrement on one amount, never two.  ``Data`` holds it to the contract's
    band, ¥2,000,000 to ¥50,000,000 in ¥1,000,000 units [S5].
    """
    return float(model_point()["sum_assured"])


def prem_term():
    """m: the 保険料払込期間 in years as entered, with **0 denoting 終身払**.

    On a 終身払 contract there is no 払込満了 date, the 低解約払戻期間 runs for life and the
    cliff never occurs.  Use :func:`prem_period` for the effective number of years.
    ``Data`` holds it to the contract's menu: 終身払, a 年満了 term of 5, 10, 15 or 20 years,
    or a 歳満了 term to 50, 55, 60, 65, 70, 75 or 80 of ten years or more [S5].
    """
    return int(model_point()["prem_term"])


def prem_period():
    """m: the effective 保険料払込期間 **in years**, ``proj_years()`` on a 終身払 contract.

    The suppressed period is identical to the premium-paying period, so this is also the
    anniversary at which :func:`cv_pp` steps up where it steps up at all.  It stays in
    years because the contract states it in years: ``m`` is a contractual term, and the
    policy month it converts to is ``12 m``, which is :func:`prem_period_months`.
    """
    return prem_term() if prem_term() > 0 else proj_years()


def prem_period_months():
    """12 m: the 保険料払込期間 in policy **months** — the policy month 払込満了 falls at.

    The instant the 低解約返戻金型 suppression ends and the surrender value steps up by
    ``1 / k``: on the policy clock, ``duration_mth(t) = 12 m``, wherever the frame opens.
    """
    return 12 * prem_period()


def prem_end():
    """The last policy year in which a premium is actually due.

    ``prem_period()`` normally; one year less than ``pua_year()`` where a 払済保険
    conversion is elected, because the contract stops paying at the conversion.
    """
    if pua_year() > 0:
        return min(prem_period(), pua_year() - 1)
    return prem_period()


def premium_pp():
    """P: the level annual premium per policy, payable in advance in policy years 1 to m.

    Level and guaranteed for the whole of 保険料払込期間 with no unilateral repricing
    right, and fixed at issue: the model point's ``premium_annual``, as in
    :mod:`~.WholeLife_JP_S`, on every point, in force or not.  On the anchor cell the value
    is **sourced**: ¥14,580 a month is published for exactly that cell, and the annual
    figure is 12 times it **[std]**.  ``Data`` holds it above 0.
    """
    return float(model_point()["premium_annual"])


def low_cv():
    """Whether the 低解約返戻金型 form is elected.

    A model point flag rather than a modelling switch: the suppressed and ordinary forms
    are separately priced products, and the suppression buys a materially cheaper
    premium in exchange for a 30% haircut on the value during the premium-paying period.
    ``bool`` of the column, which ``Data`` holds to True or False, 1 or 0: ``bool`` of a
    blank is True, and of any text, ``"False"`` among it, True too.
    """
    return bool(model_point()["low_cv"])


def low_cv_rate():
    """k: the 解約払戻金支払割合, 0.70 during the 低解約払戻期間 and 1.00 on the ordinary form.

    Stated identically at four carriers.  It is a **multiplier on one common policy
    value**, not a second reserve basis.  ``Data`` refuses, naming the points, what this
    cell refuses on first read, as :mod:`~.WholeLife_JP_S` does: a rate other than 1.0 on
    the ordinary form, and one outside 0 (excluded) to 1.
    """
    k = float(model_point()["low_cv_rate"])
    if not low_cv() and k != 1.0:
        raise ValueError("low_cv_rate must be 1.0 when low_cv is not elected")
    if not 0.0 < k <= 1.0:
        raise ValueError("invalid low_cv_rate")
    return k


def apl_elected():
    """Whether the 自動振替貸付 is elected; the default at four of the seven carriers.

    Election varies more than any other feature in the source set — opt-out at four,
    opt-in at one, absent at two — so this is a genuine product variable.  ``bool`` of the
    column, which ``Data`` holds to True or False, 1 or 0.
    """
    return bool(model_point()["apl_elected"])


def default_rate(t):
    """u(t): the premium-default rate in month t; **0 in the base run**.

    A decrement out of the premium-paying cohort into the APL state, **not** a lapse:
    a policy does not lapse while the cash value can carry the premium.  Zero where the
    APL is not elected, outside cover, and once no premium is due — the last premium falls
    at the anniversary opening policy year ``prem_end()``.

    **It is non-zero only in a premium due month**, an anniversary month on the policy
    clock, ``duration_mth(t) % 12 == 0``: a premium default is the failure to pay a
    *particular* premium on a *particular* date, so the annual rate is applied once, at the
    anniversary the premium falls due, and never converted to a monthly equivalent.  On a
    point valued on an anniversary that is month 0, at today's rate.  ``Data`` holds the
    column from 0 to 1.
    """
    if (not apl_elected() or not is_active(t) or duration_mth(t) % 12 != 0
            or policy_year(t) > prem_end()):
        return 0.0
    return float(model_point()["default_rate"])


def apl_active():
    """Whether any policy can be in the APL state on this model point.

    ``apl_elected()`` and either a positive ``default_rate`` column, under which a
    premium default can open a cohort from the valuation date on, or a cohort carried in,
    :func:`apl_cohorts_held` above 0, which a point in force may hold whatever the default
    rate is now.  It keeps :func:`apl_entry_count` at 0 on the points that can have no
    cohort, which is exact — no cohort can be non-empty without it.
    """
    return apl_elected() and (float(model_point()["default_rate"]) > 0.0
                              or apl_cohorts_held() > 0)


def apl_cohorts_held():
    """The number of APL cohorts ``apl_cohort_sec.csv`` holds for this point.

    0 on a point issued at or after the valuation date, and on one in force that carries
    none.  Read from ``Data.apl_cohort_count``, which checks the companion first;
    :func:`proj_len` holds a point that carries any to every entry anniversary it can have
    reached.
    """
    return int(data.apl_cohort_count().get(point_id, 0))             # noqa: F821


def pol_loan_util():
    """The fraction of :func:`cv_pp` drawn as a 契約者貸付; 0 in the base run.

    There is no public take-up data of any kind, so the level is a **[std]** model point
    input.  The contractual caps in :func:`loan_cap_rate` bind it whatever it is set to.
    ``Data`` holds it from 0 to 1.
    """
    return float(model_point()["pol_loan_util"])


def dividend_type():
    """The participation basis: ``none`` (the composite) or ``five_year``.

    無配当 is the composite default; ``five_year`` is the 5年ごと利差配当 variant, declared
    out of investment margin every fifth policy year; see :func:`dividends`.
    """
    v = model_point()["dividend_type"]
    if v not in ("none", "five_year"):
        raise ValueError("invalid dividend_type")
    return v


def lapse_spike():
    """s: the extra surrender rate applied at 払込満了 **[std]**, 15% in the base run.

    The step in :func:`cv_pp` at 払込満了 is contractual; the surge in surrenders at the
    step is a behavioural assumption and nothing in any retrieved document quantifies it.
    ``Data`` holds it from 0 to 1: a blank read here would be NaN, and a negative surge
    would raise the count in force.
    """
    return float(model_point()["lapse_spike"])


def dyn_lapse():
    """Whether the dynamic-surrender module is on; off in the base run.

    ``bool`` of the column, which ``Data`` holds to True or False, 1 or 0.
    """
    return bool(model_point()["dyn_lapse"])


def mort_be_factor():
    """The multiplier on the table mortality rate; **1.00 in the base run**.

    1.00 is a choice, not a default: it means the base run is a **valuation-table run,
    not a best estimate**.  Read from the model point's ``mort_adj`` column, which keeps
    that spelling; the cells carries the library-wide name for the factor.  ``Data`` holds
    it to a finite number, 0 or more.
    """
    return float(model_point()["mort_adj"])


def pua_year():
    """The policy year at which 払済保険 is elected, or 0 for no conversion.

    Off on every model point but one.  The conversion is made at the anniversary
    ``pua_year() - 1``, so the earliest meaningful value is 2, and ``Data`` refuses 1.
    """
    v = int(model_point()["pua_year"])
    if v == 1:
        raise ValueError("pua_year must be 0 or at least 2")
    return v


def is_paid_up(t):
    """Whether the contract is on the 払済保険 basis in month t.

    The election takes effect from policy year ``pua_year()``, on the policy clock, from
    policy month ``12 (pua_year() - 1)``; the anniversary it is made at is
    ``pua_year() - 1``.
    """
    return pua_year() > 0 and policy_year(t) >= pua_year()


def omega_age():
    """omega: the terminal age of the mortality table, the first age at which q = 1.

    109 for males and 113 for females on 生保標準生命表2018（死亡保険用）.  It is a hard model
    parameter and not a rounding.  ``Data.mort_age_first`` checks the table first, which
    holds each sex to one rate of 1, at its last age.
    """
    data.mort_age_first()                                            # noqa: F821
    tbl = data.mort_table().loc[sex()]                               # noqa: F821
    return int(tbl.index[tbl["mort_rate"] >= 1.0][0])


def proj_years():
    """T_y = omega - x + 1: the number of policy **years** the contract can run.

    The span of the **anniversary** index ``d``, counted from issue, which stays in years
    because every contractual value in the product is defined at an anniversary and quoted
    by policy year.  ``d`` runs ``0 .. proj_years()``, on every point, in force or not.
    """
    return omega_age() - age_at_entry() + 1


def end_mth():
    """The policy month cover ends at: :mod:`~.WholeLife_JP_S`'s frame from issue.

    ``12 (omega - x) + 1``: the frame stops in the **first** month of the terminal policy
    year, where the table's rate is 1 and so is its monthly equivalent, so every life still
    in force dies there.  The last covered month is ``duration_mth(t) = end_mth() - 1``,
    and :func:`is_active` is false from ``end_mth()`` on.  It is also the never-reached
    sentinel :func:`apl_fail_month` and :func:`loan_fail_month` return, a policy month.
    """
    return 12 * (omega_age() - age_at_entry()) + 1


def proj_len():
    """T: the number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 949 for the anchor cell issued at ``t = 0``, 781
    for it in force 168 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.  There is
    no maturity date, so the horizon is the table's, not the contract's.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * a point the contract does not issue: an issue age below ``issue_age_min``, 15, or
      above ``issue_age_max``, 80 [S5].  ``Data`` refuses a premium term or a sum assured
      the contract does not write, as it refuses a code outside its set;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a References' value off its domain, on the points that read it: ``i_loan`` not a
      finite number on any point, since every point reads it, the 契約者貸付's roll reading it
      at a balance of 0, which a NaN or an infinity turns to NaN past the first anniversary
      the projection makes, and every benefit net of the balance with it, where
      :mod:`~.WholeLife_JP_S`'s floors, their bound first, read each as 0; ``i_loan``
      outside 0 to ``i_loan_max``, the 年8% the 約款 caps the rate at [S1] [S7] [S10], on a
      point with the APL or a 契約者貸付; ``loan_cap_pay`` or ``loan_cap_paidup`` outside 0 to 1
      on a point that draws a loan; ``lapse_beta`` or ``lapse_dyn_cap`` not finite on a
      dynamic-surrender point, whose clamp, ``min(cap, max(1, ...))``, keeps no NaN in
      either order; and ``div_period`` not a whole number of years above 0, or
      ``div_spread`` outside 0 to 1, on a 5年ごと利差配当 point.  ``div_period`` is a float,
      so that a value of 2.5 is refused rather than read as a five-year period cut short;
    * the APL cohorts a point in force carries in ``apl_cohort_sec.csv`` other than one
      for each entry anniversary ``s`` it can have reached, ``0`` to
      ``min(anniv_first(), prem_end()) - 1``, where the point can hold a cohort at all
      (:func:`apl_active`), and none elsewhere: ``prem_end()`` is a rule of the product,
      which ``Data`` cannot see;
    * a mid-year history the contract does not give: an APL cohort in force entering month
      0 with a balance other than the year-opening balance plus that anniversary's
      advance, :func:`apl_advance_due`, the premium then due, to a cent; an APL cohort in
      force whose year-opening balance and that advance together pass the value at the
      next anniversary, ``cv_pp(d_0 + 1)``, by more than a cent, which the continuation
      test it passed at ``d_0`` would have refused at any loan rate from 0 to 8%, read on
      the unsuppressed value, the larger the test can run on, so that the clawback
      switched at the valuation date refuses no history; a cohort entered at that
      anniversary whose year-opening balance is not 0; a 契約者貸付 drawn at that
      anniversary above the elected share of the value there, ``pol_loan_util() CV(d_0)``,
      to a cent, the most a draw can be under any cap, since the cap it was made under is
      history no Reference gives; and a paying cohort in force whose 契約者貸付 at that
      anniversary exceeds the value there, which the loan-excess test made there would
      have ended;
    * a 払済保険金額 carried from before the valuation month that is not, to a cent, the
      value the conversion buys on the point's own basis, ``CV(p - 1) / A(x + p - 1)``:
      the 契約者貸付 that alone could make it history is refused before a conversion
      (``Data``).

    Every report reads this cell first, so no point outside them is projected.
    """
    pid = point_id                                                   # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {pid}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {pid}: duration_mth {duration_mth_init()} is at or past the end of "
            f"cover, policy month {end_mth()}")
    if not (i_loan > -float("inf") and i_loan < float("inf")):        # noqa: F821
        raise ValueError(f"point_id {pid}: i_loan must be a finite number, not "
                         f"{float(i_loan)}")                         # noqa: F821
    loan = pol_loan_util() > 0.0 and pol_loan_year() > 0
    if apl_active() or loan:
        if not (i_loan >= 0.0 and i_loan <= i_loan_max):             # noqa: F821
            raise ValueError(f"point_id {pid}: i_loan must be a number from 0 to "
                             f"i_loan_max, {float(i_loan_max)}, not {float(i_loan)}")  # noqa: F821
    if loan:
        for name, value in (("loan_cap_pay", loan_cap_pay),          # noqa: F821
                            ("loan_cap_paidup", loan_cap_paidup)):   # noqa: F821
            if not (value >= 0.0 and value <= 1.0):
                raise ValueError(f"point_id {pid}: {name} must be a number from 0 to 1, "
                                 f"not {float(value)}")
    if dyn_lapse():
        for name, value in (("lapse_beta", lapse_beta),              # noqa: F821
                            ("lapse_dyn_cap", lapse_dyn_cap)):       # noqa: F821
            if not (value > -float("inf") and value < float("inf")):
                raise ValueError(f"point_id {pid}: {name} must be a finite number, not "
                                 f"{float(value)}")
    if dividend_type() == "five_year":
        if not (div_period > 0 and div_period % 1 == 0):             # noqa: F821
            raise ValueError(f"point_id {pid}: div_period must be a whole number of "
                             f"years above 0, not {float(div_period)}")  # noqa: F821
        if not (div_spread >= 0.0 and div_spread <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {pid}: div_spread must be a number from 0 to 1, "
                             f"not {float(div_spread)}")             # noqa: F821
    dm = duration_mth_init()
    held = apl_cohorts_held()
    last = int(data.apl_cohort_last().get(pid, -1))                  # noqa: F821
    want = min(anniv_first(), prem_end()) if apl_active() and dm > 0 else 0
    if held != want or last != want - 1:
        raise ValueError(
            f"point_id {pid}: apl_cohort_sec.csv holds {held} cohorts, its last at s = "
            f"{last}, where this point holds one for each entry anniversary s from 0 to "
            f"{want - 1}, min(anniv_first(), prem_end()) - 1 on a point in force that can "
            f"hold a cohort, and none on any other")
    d0 = duration_init()
    if dm > 0 and anniv_first() > d0:
        cohorts = data.apl_cohort()                                  # noqa: F821
        for s in range(held):
            count = float(cohorts.loc[(pid, s), "pols_apl_init"])
            prev = float(cohorts.loc[(pid, s), "loan_apl_pp_prev_anniv_init"])
            init = float(cohorts.loc[(pid, s), "loan_apl_pp_init"])
            if s == d0 and prev != 0.0:
                raise ValueError(
                    f"point_id {pid}: APL cohort s = {s} entered at the anniversary that "
                    f"opened the year under way, so its balance there is 0, not {prev}")
            if count > 0.0 and not abs(init - prev - apl_advance_due(d0)) <= 0.01:
                raise ValueError(
                    f"point_id {pid}: APL cohort s = {s} enters month 0 with a balance of "
                    f"{init}, where its balance at anniversary {d0}, {prev}, and the "
                    f"premium advanced there, {apl_advance_due(d0)}, give "
                    f"{prev + apl_advance_due(d0)}")
            if count > 0.0 and not prev + apl_advance_due(d0) <= cv_pp(d0 + 1) + 0.01:
                raise ValueError(
                    f"point_id {pid}: APL cohort s = {s} is in force with a balance at "
                    f"anniversary {d0}, {prev}, and the premium advanced there, "
                    f"{apl_advance_due(d0)}, together {prev + apl_advance_due(d0)}, above "
                    f"the value at anniversary {d0 + 1}, {cv_pp(d0 + 1)}, which the "
                    f"continuation test made at {d0} would have refused")
        prev, init = loan_pp_prev_anniv_init(), loan_pp_init()
        if loan and d0 == pol_loan_year() - 1:
            most = pol_loan_util() * cv_pp(d0)
            if not init - prev <= most + 0.01:
                raise ValueError(
                    f"point_id {pid}: the 契約者貸付 enters month 0 at {init}, where its "
                    f"balance at anniversary {d0}, {prev}, and the draw made there, at most "
                    f"the elected {pol_loan_util()} of the value, {cv_pp(d0)}, give at most "
                    f"{prev + most}")
        if prev > 0.0 and policy_count() > 0.0 and prev > cv_pp(d0):
            raise ValueError(
                f"point_id {pid}: a paying cohort is in force with a 契約者貸付 of {prev} at "
                f"anniversary {d0}, above the value there, {cv_pp(d0)}, which the "
                f"loan-excess test made there would have ended")
    if pua_held():
        p = pua_year()
        due = max(cv_base_pp(p - 1), 0.0) / epv_death(age_at_entry() + p - 1)
        if not abs(pua_sum_assured_init() - due) <= 0.01:
            raise ValueError(
                f"point_id {pid}: the 払済保険金額 carried, {pua_sum_assured_init()}, is not "
                f"the {due} the conversion at anniversary {p - 1} buys on the point's basis")
    return n


def policy_count():
    """The number of paying policies the model point stands for, its ``policy_count``.

    A point in force at the valuation date counts the paying cohort in force then, before
    any month-0 event, :mod:`~.WholeLife_JP_S`'s ``pols_if_pay``; its APL cohorts are
    counted beside it, in the companion (:func:`pols_apl_init`), as uklib's
    ``WOL_UK_SEC`` counts its paid-up policies beside its count, so that a point whose
    payers have all left holds its cohorts alone.  Any other point counts the policies it
    issues, which enter the paying cohort as :func:`pols_new_biz` in the issue month.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 168 for the APL point valued in its fifteenth
    policy year, 0 for a point issued at the valuation date, and -13 for one to be issued
    13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    It is the one fact the policy clock takes from the model point.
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


def duration_init():
    """d_0: the anniversary on or before the valuation date, ``duration_mth_init() // 12``.

    The policy years completed at the valuation date, 0 on a point issued at or after it.
    The balances the model point carries at two instants are measured at it and entering
    month 0, and :func:`result_val` starts at it.
    """
    return max(duration_mth_init(), 0) // 12


def anniv_first():
    """The first anniversary whose events the projection makes.

    :func:`duration_init` on a point valued on an anniversary, or issued at or after the
    valuation date, whose anniversary at ``d_0`` is month 0's event, and the next one,
    ``d_0 + 1``, on a point valued mid-year, whose ``d_0`` is history: ``ceil(d_m / 12)``
    of the months in force, 0 on new business.  The searches for an APL cohort's
    exhaustion and the loan's excess start at it, each balance rolls forward from it, and
    an APL cohort that entered before it is carried in (:func:`pols_apl_init`).
    """
    return -(-max(duration_mth_init(), 0) // 12)


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion over the month: the paying
    cohort, each APL cohort and the cumulative exits open there, from the opening state,
    and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet past the terminal month.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside cover every flow is zero, and no count cell evaluates a rate there: no
    table is read at a policy year or an attained age the policy does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def duration(t):
    """The number of **completed** policy years at the start of month t,
    ``duration_mth(t) // 12``.

    The bridge between the policy clock and the anniversary index ``d``: month ``t`` opens
    inside policy year ``duration(t) + 1``, which runs from anniversary ``duration(t)`` to
    anniversary ``duration(t) + 1``.  Negative before issue.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y(t) = 1 + duration(t): the contractual policy year of month t, a 1-based label.

    The label exists because the contract's own schedules are quoted in policy years — the
    保険料払込期間 ``m``, the ``policy_year`` column of ``lapse_table.csv``, ``pua_year`` and
    ``pol_loan_year`` — and it is **derived, never indexed by**.  0 or less before issue,
    where nothing reads a table by it.
    """
    return 1 + duration(t)


def age(t):
    """x + duration(t): the attained age during month t.

    The 契約年齢 holds for the first twelve policy months, and the rating age increments
    at each 年単位の契約応当日 rather than at the birthday, on the policy clock.
    """
    return age_at_entry() + duration(t)


def mort_rate_at_age(y):
    """The shipped table's mortality rate at attained age y, before ``mort_be_factor``.

    Read from ``mort_table.csv``, a **[std]** construction anchored on quoted rates of
    生保標準生命表2018（死亡保険用）rather than a copy of it; see
    :mod:`~.WholeLife_JP_SEC.Data`.  The rate already **includes 高度障害**.  This is the
    rate the contractual cash-value construction uses, unadjusted.  ``Data.mort_age_first``
    checks the table first, and an age outside the table, below its first age or past the
    sex's terminal age, is refused, naming the point and the age, where
    :mod:`~.WholeLife_JP_S`'s lookup raised ``KeyError``.
    """
    a = int(y)
    if a < data.mort_age_first() or a > omega_age():                 # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {a}")                                 # noqa: F821
    return float(data.mort_table().loc[(sex(), a), "mort_rate"])     # noqa: F821


def mort_rate_base(t):
    """The **annual** table mortality rate in month t, at attained age ``age(t)``.

    Level across the twelve months of a policy year.  0 outside cover, where ``age(t)`` is
    not an age the policy reaches in force: before issue it is below the issue age, which
    the table may not hold.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(age(t))


def mort_rate(t):
    """q(t): the **annual** mortality rate in month t, 高度障害 included.

    The table rate times :func:`mort_be_factor`, capped at 1 with the bound second,
    ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN where ``min(1.0, q)`` would
    read it as certain death: :mod:`~.WholeLife_JP_S`'s cap, and no departure.  At the
    table's terminal age the rate is held at 1 whatever ``mort_be_factor`` is.  0 outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if age(t) >= omega_age():
        return 1.0
    return min(mort_rate_base(t) * mort_be_factor(), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly mortality decrement, ``1 - (1 - q(t))^(1/12)`` **[std]**.

    The **effective** convention, not a nominal ``q / 12``: twelve months of it compound
    back to the annual rate exactly.  At the terminal age ``q = 1`` and this is 1 as well,
    which is why the frame ends in the first month of the terminal policy year.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The base **annual** voluntary surrender rate in month t **[std]**.

    ``lapse_table.csv`` is keyed by the **contractual** ``policy_year``, a 1-based label,
    read at :func:`policy_year` on the policy clock; policy years beyond the table take its
    last row, ``Data.lapse_last_year``, which checks the table first.  0 outside cover,
    where the month has no policy year.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table().loc[y, "lapse_rate"])            # noqa: F821


def cum_prem_pp(d):
    """cumprem(d): premiums paid per policy by the anniversary d.

    ``P min(d, prem_end())`` — the premiums falling due at anniversaries ``0 … d - 1``.  A
    closed form of the anniversary, like the surrender value it is compared with.
    """
    return premium_pp() * min(d, prem_end())


def cum_prem_pp_m(u):
    """cumprem at **elapsed policy month u**: premiums paid per policy by that instant.

    The premium is annual and falls at the anniversaries, so the count paid by elapsed
    month ``u`` is ``ceil(u / 12)`` capped at ``prem_end()`` — a **step** function of
    ``u``.  It agrees with :func:`cum_prem_pp` at every anniversary.
    """
    return premium_pp() * min(-(-u // 12), prem_end())


def lapse_dyn_factor(t):
    """The dynamic-surrender multiplier on the lapse rate **[std]**; 1 in the base run.

    ``min(3, max(1, 1 + beta max(0, CV/cumprem - 1)))``, read at the **end of month t**,
    which is where the surrender is paid: the elapsed policy month ``duration_mth(t) + 1``.
    The clamp keeps :mod:`~.WholeLife_JP_S`'s order, the cap first, since no order keeps
    every NaN; :func:`proj_len` refuses a non-finite ``lapse_beta`` or ``lapse_dyn_cap``
    on a dynamic-surrender point instead.  1 outside cover, where no value is read.
    """
    if not dyn_lapse() or not is_active(t):
        return 1.0
    u = duration_mth(t) + 1
    cp = cum_prem_pp_m(u)
    if cp <= 0.0:
        return 1.0
    return min(lapse_dyn_cap,                                        # noqa: F821
               max(1.0, 1.0 + lapse_beta * max(0.0, cv_at_m(u) / cp - 1.0)))  # noqa: F821


def lapse_rate(t):
    """w(t): the **annual** voluntary surrender rate of the policy year containing month t.

    The table rate times the dynamic multiplier, capped at 1 with the bound second.  A
    surrender is not a pure decrement here: it pays :func:`cv_at_m` net of any loan.  The
    cliff spike is not inside it; :func:`lapse_spike_rate` is.  0 outside cover.
    """
    return min(lapse_rate_base(t) * lapse_dyn_factor(t), 1.0)


def lapse_rate_mth(t):
    """w_m(t): the monthly ordinary surrender rate, ``1 - (1 - w(t))^(1/12)`` **[std]**.

    The same effective convention as :func:`mort_rate_mth`.  It excludes the cliff spike,
    which is :func:`lapse_spike_rate`.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_spike_rate(t):
    """s: the one-off surrender surge at 払込満了 **[std]**, 15% in the base run.

    Non-zero in exactly one month of the contract — policy month ``prem_period_months()``,
    ``duration_mth(t) = 12 m`` on the policy clock, the first month **after** the last
    premium, the month the 解約返戻金 steps up by ``1 / k`` — wherever the frame opens.
    Zero on a 終身払 contract and once the contract is on the 払済保険 basis.  **It is not
    annualized and never converted to a monthly rate.**  Capped at 1 with the bound second.
    """
    if prem_term() <= 0 or is_paid_up(t) or duration_mth(t) != prem_period_months():
        return 0.0
    return min(lapse_spike(), 1.0)


def i_cv():
    """i_cv: the cash-value basis rate, the point's own, its ``i_cv`` column.

    Fixed at issue by the 算出方法書, which a block of several vintages holds at several
    values, so read from the model point (JPLIB-SEC-PLAN.md H3, §9 item 11), where
    :mod:`~.WholeLife_JP_S` holds one Reference, ``i_cv``, of which every generated row
    carries the value.  **[std]** and derived rather than asserted: calibrated to one
    carrier's complete published surrender-value run.  ``Data`` holds it at 0 or more,
    where the value never passes the sum assured.
    """
    return float(model_point()["i_cv"])


def i_std():
    """i_std: the reference valuation rate of the 平準純保険料式 reserve, the point's own.

    Its ``i_std`` column, fixed at issue as :func:`i_cv` is, and equal to it on every
    generated row, as :mod:`~.WholeLife_JP_S`'s Reference is to its ``i_cv`` **[std]**,
    which is what makes the reserve identity exactly testable.  ``Data`` holds it at 0 or
    more, as :func:`i_cv`.
    """
    return float(model_point()["i_std"])


def acq_dedn_rate():
    """alpha: the acquisition-deduction rate of the 解約控除, the point's own.

    Its ``acq_dedn_rate`` column, 0.90% of the sum assured **[std]** on every generated
    row, :mod:`~.WholeLife_JP_S`'s Reference, fixed at issue with the rest of the basis.
    ``Data`` holds it from 0 to 1.
    """
    return float(model_point()["acq_dedn_rate"])


def disc_factor():
    """v = 1 / (1 + i_cv): the discount factor of the cash-value basis, the point's own."""
    return 1.0 / (1.0 + i_cv())


def disc_factor_std():
    """v* = 1 / (1 + i_std): the discount factor of the reference valuation basis."""
    return 1.0 / (1.0 + i_std())


def epv_death(y):
    """A(y): the expected present value at age y of 1 payable at the end of the year of death.

    On ``i_cv`` and the shipped table, unadjusted by ``mort_be_factor``:
    ``A(y) = v [q(y) + (1 - q(y)) A(y + 1)]``, with ``A(omega + 1) = 0`` and
    ``q(omega) = 1``, so ``A(omega) = v``.  Computed as one loop in this cell, from
    ``omega`` down to ``y``, the same products in :mod:`~.WholeLife_JP_S`'s order, so the
    same floats, where :mod:`~.WholeLife_JP_S` recursed through ``A(y + 1)``: a chain as
    deep as the ages to ``omega``, 100 levels at age 15, under the first month of any
    chain that first reads a value (R2).
    """
    if y > omega_age():
        return 0.0
    v = disc_factor()
    value = 0.0
    for a in range(omega_age(), y - 1, -1):
        q = mort_rate_at_age(a)
        value = v * (q + (1.0 - q) * value)
    return value


def annuity_due(y, n):
    """a-double-dot(y, n): the n-year annuity-due of 1 per year at age y, on ``i_cv``.

    ``1 + v p(y) a(y + 1, n - 1)``, zero for ``n <= 0``.  Measured in years of premium.
    One loop in this cell, from the last year inward, :mod:`~.WholeLife_JP_S`'s products
    in its order, as :func:`epv_death` is.
    """
    if n <= 0:
        return 0.0
    v = disc_factor()
    value = 0.0
    for k in range(n - 1, -1, -1):
        value = 1.0 + v * (1.0 - mort_rate_at_age(y + k)) * value
    return value


def epv_death_std(y):
    """A*(y): :func:`epv_death` on the reference valuation rate ``i_std``, one loop."""
    if y > omega_age():
        return 0.0
    v = disc_factor_std()
    value = 0.0
    for a in range(omega_age(), y - 1, -1):
        q = mort_rate_at_age(a)
        value = v * (q + (1.0 - q) * value)
    return value


def annuity_due_std(y, n):
    """a*(y, n): :func:`annuity_due` on the reference valuation rate ``i_std``, one loop."""
    if n <= 0:
        return 0.0
    v = disc_factor_std()
    value = 0.0
    for k in range(n - 1, -1, -1):
        value = 1.0 + v * (1.0 - mort_rate_at_age(y + k)) * value
    return value


def prem_net_level_pp():
    """pi = SA A(x) / a(x, m): the net level premium of the cash-value construction.

    **This is not the priced net premium and must not be read as one.**  It reproduces the
    contractual **value** on the point's basis; it is not a pricing model.
    """
    return sum_assured() * epv_death(age_at_entry()) / annuity_due(
        age_at_entry(), prem_period())


def prem_net_level_std_pp():
    """pi*: the net level premium of the 平準純保険料式 reserve, on ``i_std``."""
    return sum_assured() * epv_death_std(age_at_entry()) / annuity_due_std(
        age_at_entry(), prem_period())


def prosp_val_base_pp(d):
    """W(d) on the premium-paying construction, before any 払済保険 conversion.

    ``SA A(x + d) - pi a(x + d, max(m - d, 0))``: the prospective net level premium
    policy value **at anniversary d**, ``d = 0`` at issue.  A closed form of the
    anniversary, which carries no state.
    """
    return (sum_assured() * epv_death(age_at_entry() + d)
            - prem_net_level_pp() * annuity_due(
                age_at_entry() + d, max(prem_period() - d, 0)))


def pua_held():
    """Whether the 払済保険金額 is the model point's, :func:`pua_sum_assured_init`.

    True on a point in force whose conversion, at anniversary ``pua_year() - 1``, was made
    before the valuation month, ``duration_mth_init() > 12 (pua_year() - 1)``: history.
    False where no conversion is elected, where it is month 0's event, on a point valued
    on its conversion anniversary, and where it is still to come.
    """
    return bool(pua_year() > 0 and duration_mth_init() > 12 * (pua_year() - 1))


def pua_sum_assured_init():
    """The 払済保険金額 the contract converted to, where it was converted before the
    valuation month: the ``pua_sum_assured_init`` column.

    History, read and not recomputed: :func:`pua_sum_assured` returns it where
    :func:`pua_held`.  ``Data`` holds it present exactly there, and blank on every other
    point, and :func:`proj_len` to the value the conversion buys on the point's own basis,
    to a cent.  NaN where blank, which no formula reads.
    """
    return float(model_point()["pua_sum_assured_init"])


def pua_sum_assured():
    """The 払済保険金額 the contract converts to, or 0 where no conversion is elected.

    :func:`pua_sum_assured_init` where the conversion was made before the valuation month
    (:func:`pua_held`).  Otherwise :mod:`~.WholeLife_JP_S`'s formula,
    ``(CV(p - 1) - L(p - 1)) / A(x + p - 1)`` at the conversion anniversary ``d = p - 1``,
    on the insurer's own single-premium net basis and the point's: on a point issued at
    or after the valuation date, on one valued on its conversion anniversary, the
    conversion being month 0's event, and on one whose conversion is still to come.  The
    conversion is made on the **suppressed** value, floored at 0 with the value first, so
    that a NaN reaches the checks.
    """
    p = pua_year()
    if p <= 0:
        return 0.0
    if pua_held():
        return pua_sum_assured_init()
    return (max(cv_base_pp(p - 1) - loan_pp(p - 1), 0.0)
            / epv_death(age_at_entry() + p - 1))


def sum_assured_at(t):
    """The sum assured in force in month t: ``SA``, or the 払済保険金額 after conversion."""
    return pua_sum_assured() if is_paid_up(t) else sum_assured()


def prosp_val_pp(d):
    """W(d): the prospective policy value at anniversary d, conversion included.

    The premium-paying construction until the 払済保険 election, then the single-premium
    value ``pua_sum_assured() A(x + d)`` of the reduced paid-up contract.
    """
    if pua_year() > 0 and d >= pua_year() - 1:
        return pua_sum_assured() * epv_death(age_at_entry() + d)
    return prosp_val_base_pp(d)


def surr_charge_base_pp(d):
    """SC(d) on the premium-paying construction: the 解約控除 grading to zero at m.

    ``alpha SA max(0, m - d) / m`` **[std]**, ``alpha`` the point's
    :func:`acq_dedn_rate`; on a 終身払 contract held flat at ``alpha SA`` for life.
    """
    if prem_term() == 0:
        return acq_dedn_rate() * sum_assured()
    m = prem_period()
    return acq_dedn_rate() * sum_assured() * max(0, m - d) / m


def surr_charge_pp(d):
    """SC(d): the 解約控除 embedded in the surrender value at anniversary d.

    Zero once the contract is on the 払済保険 basis.
    """
    if pua_year() > 0 and d >= pua_year() - 1:
        return 0.0
    return surr_charge_base_pp(d)


def pol_val_pp(d):
    """V(d): the ordinary, **unsuppressed** surrender value at anniversary d.

    ``max(W(d) - SC(d), 0)``: the one policy value from which the suppressed value, the
    払済保険 conversion amount, the 契約者貸付 limit and the APL headroom are all derived.
    :mod:`~.WholeLife_JP_S`'s floor, written with the value first, so that a NaN value
    reaches the checks where ``max(0.0, ...)`` would read it as 0; the order moves no
    number.
    """
    return max(prosp_val_pp(d) - surr_charge_pp(d), 0.0)


def pol_val_base_pp(d):
    """V(d) on the premium-paying construction, before any 払済保険 conversion; floored
    with the value first, as :func:`pol_val_pp`."""
    return max(prosp_val_base_pp(d) - surr_charge_base_pp(d), 0.0)


def cv_mult(d):
    """The 解約払戻金支払割合 applying at anniversary d: ``k`` before the step, 1 after it.

    ``k`` for ``d < m`` and 1 for ``d >= m``, and the transition is a **step**.  Always 1
    on the ordinary form and from the anniversary the contract is paid up at, and always
    ``k`` on a 終身払 contract, where the suppressed period runs for life.
    """
    if not low_cv() or (pua_year() > 0 and d >= pua_year()):
        return 1.0
    if prem_term() == 0:
        return low_cv_rate()
    return low_cv_rate() if d < prem_period() else 1.0


def cv_base_pp(d):
    """CV(d) on the premium-paying construction, before any 払済保険 conversion."""
    if not low_cv():
        mult = 1.0
    elif prem_term() == 0 or d < prem_period():
        mult = low_cv_rate()
    else:
        mult = 1.0
    return mult * pol_val_base_pp(d)


def cv_pp(d):
    """CV(d): the 解約返戻金 actually payable at anniversary d, per policy.

    ``cv_mult(d) V(d)``.
    """
    return cv_mult(d) * pol_val_pp(d)


def pol_val_at_m(u):
    """V at **elapsed policy month u**: the ordinary surrender value between anniversaries
    **[std]**.

    ``V(d)`` at every anniversary — ``u = 12 d`` reproduces :func:`pol_val_pp` exactly —
    and **linear in the elapsed months** between two anniversaries::

        V(u) = (1 - f) V(d) + f V(d + 1),   d = u // 12,  f = (u mod 12) / 12

    ``u`` is a policy month, which a caller in month ``t`` reads as ``duration_mth(t) +
    1``, the end of the month.
    """
    d, r = u // 12, u % 12
    if r == 0:
        return pol_val_pp(d)
    f = r / 12.0
    return (1.0 - f) * pol_val_pp(d) + f * pol_val_pp(d + 1)


def cv_mult_at_m(u):
    """The 解約払戻金支払割合 applying at elapsed policy month u: ``k`` before 払込満了, 1
    from it.

    The monthly statement of :func:`cv_mult`: the suppression ends at the policy month the
    contract ends it, ``u = 12 m``.
    """
    if not low_cv() or (pua_year() > 0 and u >= 12 * pua_year()):
        return 1.0
    if prem_term() == 0:
        return low_cv_rate()
    return low_cv_rate() if u < prem_period_months() else 1.0


def cv_at_m(u):
    """CV at elapsed policy month u: the 解約返戻金 actually payable, per policy.

    ``cv_mult_at_m(u) pol_val_at_m(u)``.  This is what a surrender in month ``t`` is paid,
    read at ``u = duration_mth(t) + 1`` because the surrender falls at the end of the
    month.
    """
    return cv_mult_at_m(u) * pol_val_at_m(u)


def cv_susp_at_m(u):
    """k V at elapsed policy month u: the suppressed value between anniversaries."""
    return low_cv_rate() * pol_val_at_m(u)


def cv_pp_susp(d):
    """k V(d): the suppressed value at **every** anniversary, step or no step.

    The value an instant before the step at ``d = m``, and the value a **clawed-back** APL
    cohort keeps for life.
    """
    return low_cv_rate() * pol_val_pp(d)


def reserve_pp(d):
    """The 平準純保険料式 policy reserve at anniversary d — a reference quantity only.

    Accumulated net level premium with **no Zillmer adjustment**, on ``i_std`` and the
    same table.  **It never produces a cash flow.**
    """
    if pua_year() > 0 and d >= pua_year() - 1:
        return pua_sum_assured() * epv_death_std(age_at_entry() + d)
    return (sum_assured() * epv_death_std(age_at_entry() + d)
            - prem_net_level_std_pp() * annuity_due_std(
                age_at_entry() + d, max(prem_period() - d, 0)))


def loan_cap_rate(d):
    """The contractual 契約者貸付 limit at anniversary d: 9/10 while paying, 8/10 once 払込済.

    Stated identically at three carriers, with the existing balance deducted first.
    """
    return (loan_cap_pay if d + 1 <= prem_end()                      # noqa: F821
            else loan_cap_paidup)                                    # noqa: F821


def pol_loan_year():
    """The policy year at which the 契約者貸付 is drawn, or 0 for no drawdown.

    A model point column.  ``Data`` refuses 1, as this cell does on first read, and a
    draw before a 払済保険 conversion, which :mod:`~.WholeLife_JP_S` nets twice.
    """
    v = int(model_point()["pol_loan_year"])
    if v == 1:
        raise ValueError("pol_loan_year must be 0 or at least 2")
    return v


def pol_loan_draw(d):
    """The 契約者貸付 drawn at anniversary d; zero in the base run.

    A single drawdown at the anniversary opening policy year :func:`pol_loan_year` —
    ``d = pol_loan_year() - 1`` **[std]** — of the elected fraction of the value there,
    capped by :func:`loan_cap_rate`.  A closed form of the anniversary: on a point valued
    after it the draw is history, in the balances the point carries.
    """
    if (pol_loan_util() <= 0.0 or pol_loan_year() <= 0
            or d != pol_loan_year() - 1):
        return 0.0
    return min(pol_loan_util(), loan_cap_rate(d)) * cv_pp(d)


def loan_pp_prev_anniv_init():
    """L at d_0: the 契約者貸付 at the anniversary on or before the valuation date, before
    that anniversary's draw.

    :mod:`~.WholeLife_JP_S`'s ``loan_pp(d_0)``, the balance every benefit of the policy
    year under way is netted off, interest to ``d_0`` capitalised.  History, read from the
    model point: :mod:`~.WholeLife_JP_S` compounds it from issue at today's ``i_loan``,
    which carriers revise on existing loans [S7] [S11].  0 on a point not yet in force,
    and equal to :func:`loan_pp_init` on an anniversary, which ``Data`` requires.
    """
    return float(model_point()["loan_pp_prev_anniv_init"])


def loan_pp_init():
    """L at t = 0: the 契約者貸付 entering month 0.

    The year-opening balance, :func:`loan_pp_prev_anniv_init`, plus the draw made at
    ``d_0`` where the valuation month is after it, history: the balance the next
    anniversary capitalises a year's interest on.  On an anniversary the draw is month 0's
    event and the two are one.  ``Data`` holds it to 0 on a point not yet in force, and
    :func:`proj_len` to the year-opening balance plus the draw, to a cent.
    """
    return float(model_point()["loan_pp_init"])


def loan_pp(d):
    """L(d): the 契約者貸付 principal and interest of the paying cohort at anniversary d.

    ``L(d + 1) = (L(d) + draw(d)) (1 + i_L)``, compound, with interest capitalised into
    principal, as in :mod:`~.WholeLife_JP_S`, but rolled forward from the balances the
    model point carries, not from issue.  At :func:`anniv_first`, the first anniversary the
    projection makes, it is :func:`loan_pp_init` with the year's interest on it where the
    valuation month is mid-year, and :func:`loan_pp_init` itself on an anniversary and on
    new business, where it is 0; past it, the recursion.  Before it, at ``d_0`` on a point
    valued mid-year, :func:`loan_pp_prev_anniv_init`, which the valuation year's benefits
    are netted off: no earlier anniversary is read.  ``i_loan`` applies from the valuation
    date on.

    **It stays an annual quantity on the monthly grid, and that is the contract's own
    convention.**  A benefit falling in month ``t`` is settled net of ``loan_pp`` read at
    ``duration(t)``, the anniversary that opened the policy year.
    """
    a = anniv_first()
    if d < a:
        return loan_pp_prev_anniv_init()
    if d == a:
        if a > duration_init():
            return loan_pp_init() * (1.0 + i_loan)                   # noqa: F821
        return loan_pp_init()
    return (loan_pp(d - 1) + pol_loan_draw(d - 1)) * (1.0 + i_loan)   # noqa: F821


def loan_fail_year():
    """The **anniversary** d at which the loan outgrows the value, or ``proj_years()``.

    The 約款's loan-excess termination, the balance at anniversary ``d`` tested against
    the value at that same instant.  Searched for from :func:`anniv_first`, the first
    anniversary the projection makes: one before it is history, which the paying cohort's
    being in force records (:func:`proj_len` refuses one in force past it).  A loop in one
    cell over the annual schedule, reading no count.
    """
    for d in range(anniv_first(), proj_years()):
        if loan_pp(d) > cv_pp(d):
            return d
    return proj_years()


def loan_fail_month():
    """The policy month the loan-excess termination takes effect in,
    ``12 loan_fail_year()``.

    :func:`end_mth` where it never happens, so that a comparison against
    ``duration_mth(t)`` is safe over the whole frame.  A policy month, as
    :mod:`~.WholeLife_JP_S`'s is.
    """
    d = loan_fail_year()
    return end_mth() if d >= proj_years() else 12 * d


def apl_advance_due(d):
    """A(d): the premium the APL would advance at anniversary d, zero once none is due."""
    return premium_pp() if 0 <= d and d + 1 <= prem_end() else 0.0


def apl_test_val(d):
    """CV*(d): the surrender value the APL continuation test is run against, at
    anniversary d.

    The **suppressed** value at every duration with the clawback on, else :func:`cv_pp`.
    """
    return cv_pp_susp(d) if apl_clawback else cv_pp(d)               # noqa: F821


def apl_test_val_m(u):
    """CV* at elapsed policy month u: the same quantity between anniversaries."""
    return cv_susp_at_m(u) if apl_clawback else cv_at_m(u)           # noqa: F821


def apl_fires(d, s):
    """Whether the APL continuation test passes at anniversary d for the cohort entering
    at s.

    ``CV*(d + 1) >= L(d, s) + P (1 + i_L)`` while a premium is due, and
    ``CV*(d + 1) >= L(d, s)`` once none is.  Asked by the projection at the anniversaries
    it makes, from :func:`anniv_first`: a test made before is history.
    """
    if d < s or d >= proj_years():
        return False
    adv = apl_advance_due(d)
    return bool(apl_test_val(d + 1)
                >= loan_apl_pp(d, s) + adv * (1.0 + i_loan))         # noqa: F821


def pols_apl_init(s):
    """APL cohort s at the valuation instant: the count of the cohort that entered at
    anniversary s, entering month 0 before any month-0 event.

    :mod:`~.WholeLife_JP_S`'s ``pols_apl_in(d_m, s)``, the cohort carried into the month a
    point is valued at, a count beside :func:`policy_count`, not a share of it.  History,
    read from the companion ``apl_cohort_sec.csv``, keyed ``(point_id, s)``, which holds
    each entry anniversary a point in force can have reached, ``12 s`` before the
    valuation month, a cohort already exhausted at 0.  ``Data.apl_cohort`` at this point
    and ``s``, after :func:`proj_len`, which refuses a point whose companion does not hold
    exactly the cohorts it reads.
    """
    proj_len()
    return float(data.apl_cohort().loc[(point_id, s), "pols_apl_init"])  # noqa: F821


def loan_apl_pp_prev_anniv_init(s):
    """L(d_0, s): APL cohort s's balance at the anniversary on or before the valuation
    date, before that anniversary's advance.

    :mod:`~.WholeLife_JP_S`'s ``loan_apl_pp(d_0, s)``, which the year's benefits of the
    cohort are netted off.  History, from the companion, after :func:`proj_len`.
    """
    proj_len()
    return float(data.apl_cohort().loc[                              # noqa: F821
        (point_id, s), "loan_apl_pp_prev_anniv_init"])               # noqa: F821


def loan_apl_pp_init(s):
    """APL cohort s's balance entering month 0.

    The year-opening balance plus the premium advanced at ``d_0`` where the valuation
    month is after it; on an anniversary the advance is month 0's event and the two are
    one, which ``Data`` requires.  History, from the companion, after :func:`proj_len`,
    which holds it to the year-opening balance plus the advance, to a cent.
    """
    proj_len()
    return float(data.apl_cohort().loc[(point_id, s), "loan_apl_pp_init"])  # noqa: F821


def loan_apl_pp(d, s):
    """L(d, s): the APL balance at anniversary d of the cohort entering at anniversary s.

    ``L(d + 1, s) = (L(d, s) + A(d)) (1 + i_L)``, with the advance made only where the
    test fired.  Indexed by the entry anniversary and **not** collapsed to a cohort
    average.  A cohort entering on the books, at ``s`` from :func:`anniv_first` on, opens
    at 0 at ``s``, as in :mod:`~.WholeLife_JP_S`.  One carried in rolls forward from its
    balances at the valuation instant, as :func:`loan_pp` does: at :func:`anniv_first`,
    :func:`loan_apl_pp_init` with the year's interest on it where the valuation month is
    mid-year, and itself on an anniversary; at ``d_0`` mid-year,
    :func:`loan_apl_pp_prev_anniv_init`, which the valuation year's benefits are netted
    off; no earlier anniversary is read.
    """
    a = anniv_first()
    if s >= a:
        if d <= s:
            return 0.0
    elif d < a:
        return loan_apl_pp_prev_anniv_init(s)
    elif d == a:
        if a > duration_init():
            return loan_apl_pp_init(s) * (1.0 + i_loan)              # noqa: F821
        return loan_apl_pp_init(s)
    prev = loan_apl_pp(d - 1, s)
    adv = apl_advance_due(d - 1) if apl_fires(d - 1, s) else 0.0
    return (prev + adv) * (1.0 + i_loan)                             # noqa: F821


def apl_fail_year(s):
    """The anniversary d at which the APL cohort entering at anniversary s exhausts.

    ``proj_years()`` where it never does.  Searched for from the cohort's entry, or, for a
    cohort carried in, from :func:`anniv_first`, the first anniversary the projection
    makes: the tests before it passed, which the cohort's being in force records, and are
    not run again at today's ``i_loan``.  A loop in one cell over the annual schedule,
    reading no count.
    """
    for d in range(max(s, anniv_first()), proj_years()):
        if not apl_fires(d, s):
            return d
    return proj_years()


def apl_fail_month(s):
    """The policy month the APL cohort entering at anniversary s terminates in.

    ``12 apl_fail_year(s)``, or :func:`end_mth` where the cohort never exhausts, so that
    a comparison against ``duration_mth(t)`` is safe over the whole frame.
    """
    d = apl_fail_year(s)
    return end_mth() if d >= proj_years() else 12 * d


def apl_advances(s):
    """The number of premium advances the APL makes for the cohort entering at anniversary
    s, from the valuation date on.

    :mod:`~.WholeLife_JP_S`'s count of the advances from the cohort's entry on a point
    issued at or after the valuation date; on one in force, of those from
    :func:`anniv_first` on, the earlier ones being history the balance carries.  On the
    anchor cell a default at ``s = 1`` buys **one** advance on the suppressed form and
    **thirteen** on the ordinary one.  No report reads it.
    """
    return sum(1 for d in range(max(s, anniv_first()), min(apl_fail_year(s), prem_end()))
               if apl_fires(d, s))


def pols_default(t):
    """Policies moving out of the paying cohort into the APL state at the start of month t.

    ``pols_if_pay(t) u(t)``, and non-zero only in a premium due month, because
    :func:`default_rate` is.  Zero in the base run, and zero in the month a loan-excess
    termination takes the whole paying cohort, ``duration_mth(t) = loan_fail_month()``.
    """
    if default_rate(t) <= 0.0 or duration_mth(t) == loan_fail_month():
        return 0.0
    return pols_if_pay(t) * default_rate(t)


def pols_pay_bef_decr(t):
    """The paying cohort exposed to the month-t decrements, after defaults and loan exit.

    0 outside cover.  :func:`pols_if_pay` forms the same quantity for the month before
    itself, in the same operations, rather than calling for it, so that its chain runs one
    cell a month.
    """
    if not is_active(t) or duration_mth(t) == loan_fail_month():
        return 0.0
    return pols_if_pay(t) - pols_default(t)


def pols_if_init():
    """l at t = 0: the paying policies in force at the valuation date, before any month-0
    event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter the paying cohort through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  The APL cohorts a point in force carries are counted
    beside it, by :func:`pols_apl_init`.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters the paying cohort.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if_pay(t):
    """The premium-paying cohort in force at the **start** of month t, new business in.

    At :func:`t_entry`, :func:`pols_if_init` plus the month's new business, one of which is
    0; after it ``pols_if_pay(t + 1) = lp(t)(1 - q_m)(1 - w_m)(1 - s)``, the monthly
    decrements plus the one-off cliff spike in the month it fires, ``lp`` the payers after
    the month's defaults, 0 in the month the loan-excess termination takes the cohort.
    It reads the month before **first** and then forms ``lp`` of it, as
    :func:`pols_pay_bef_decr` does, in the same operations, so the same floats: the chain
    runs one cell a month, where :mod:`~.WholeLife_JP_S`'s ran two, ``pols_if_pay`` and
    ``pols_pay_bef_decr``.  It runs to ``t = proj_len()``, the survivors of the terminal
    month, 0, and is 0 before ``t_entry()`` and after ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        return pols_if_init() + pols_new_biz(t)
    carried = pols_if_pay(t - 1)
    if duration_mth(t - 1) == loan_fail_month():
        carried = 0.0
    else:
        carried = carried - pols_default(t - 1)
    return (carried * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1))
            * (1.0 - lapse_spike_rate(t - 1)))


def pols_apl_in(t, s):
    """The APL cohort entering at anniversary s, carried into month t before its test.

    A cohort entering on the books, at ``s`` from :func:`anniv_first` on, opens as
    :mod:`~.WholeLife_JP_S`'s does: ``pols_default`` in its entry month, policy month
    ``12 s``, month ``12 s - duration_mth_init()`` on the valuation clock.  One that
    entered before the valuation month opens at ``t = 0`` with :func:`pols_apl_init`, its
    count at the valuation instant.  Either is decremented **monthly** by mortality and
    voluntary surrender like any other in-force policy, one cell a month, and is zero
    from the month after it exhausts, ``apl_fail_month(s) <= duration_mth(t - 1)``.  The
    population moves every month, the loan and its test once a year.  0 before
    ``t_entry()`` and after ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if s < anniv_first():
        if pols_apl_init(s) == 0.0:
            return 0.0
        if t == t_entry():
            return pols_apl_init(s)
    else:
        entry = 12 * s - duration_mth_init()
        if t < entry:
            return 0.0
        if pols_default(entry) == 0.0:
            return 0.0
        if t == entry:
            return pols_default(t)
    if apl_fail_month(s) <= duration_mth(t - 1):
        return 0.0
    return (pols_apl_in(t - 1, s) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1))
            * (1.0 - lapse_spike_rate(t - 1)))


def pols_if_apl(t, s):
    """The APL cohort of entry anniversary s exposed to the month-t decrements.

    The carried amount, or zero in and after the month the cohort exhausts, policy month
    ``apl_fail_month(s)``: an exhausted cohort leaves at the **start** of that month.
    """
    n = pols_apl_in(t, s)
    if n == 0.0:
        return 0.0
    return 0.0 if apl_fail_month(s) <= duration_mth(t) else n


def pols_apl_exit_at(t, s):
    """The APL cohort of entry anniversary s terminating at the start of month t."""
    n = pols_apl_in(t, s)
    if n == 0.0:
        return 0.0
    return n if apl_fail_month(s) == duration_mth(t) else 0.0


def apl_entry_count(t):
    """The number of entry anniversaries of the APL cohorts that can be in force in month t.

    ``min(duration(t), prem_end() - 1) + 1``: the cohorts entering at ``s = 0 ..`` that
    count less one, none before the first anniversary and none after the last a premium is
    due, ``prem_end() - 1``.  0 where :func:`apl_active` is False, which is exact, and
    outside cover.  :mod:`~.WholeLife_JP_S` returned the entry anniversaries themselves,
    a ``range``; the count of them is a number, which every sum over the cohorts takes as
    ``range(apl_entry_count(t))``, the same anniversaries in the same order.
    """
    if not apl_active() or not is_active(t):
        return 0
    return min(duration(t), prem_end() - 1) + 1


def pols_apl_carried(t):
    """The APL cohorts carried into month t from an **earlier** entry anniversary.

    Kept apart from the entrants of month t, which are still inside :func:`pols_if_pay` at
    the start of the month and would otherwise be counted twice.  A cohort entering at
    anniversary ``s`` enters in policy month ``12 s``, so the cohorts carried in are those
    with ``12 s < duration_mth(t)``, the ones a point in force carries among them.  It
    runs to ``t = proj_len()``, as the paying cohort does, and is 0 before issue.
    """
    if (not apl_active() or t < t_entry() or duration_mth(t) > end_mth()
            or duration_mth(t) <= 0):
        return 0.0
    return sum(pols_apl_in(t, s)
               for s in range(min((duration_mth(t) - 1) // 12, prem_end() - 1) + 1))


def pols_apl(t):
    """The APL cohorts exposed to the month-t decrements, summed over entry anniversaries.

    The float 0.0 where no cohort can be in force, the sum's start, so the cell returns a
    float in every month.
    """
    return sum((pols_if_apl(t, s) for s in range(apl_entry_count(t))), 0.0)


def pols_apl_exit(t):
    """Policies terminating at the start of month t because the APL exhausted; the float
    0.0 where no cohort can be in force, as :func:`pols_apl`."""
    return sum((pols_apl_exit_at(t, s) for s in range(apl_entry_count(t))), 0.0)


def pols_loan_exit(t):
    """Policies terminating at the start of month t on loan-excess; zero in the base run.

    The whole paying cohort, in the month ``duration_mth(t) = loan_fail_month()``.  0
    outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_pay(t) if duration_mth(t) == loan_fail_month() else 0.0


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the paying cohort and every APL cohort carried in from
    an earlier month, plus month t's new business, before month t's decrements.  On a
    point issued at ``t = 0`` that is exactly :mod:`~.WholeLife_JP_S`'s ``pols_if``.  At
    ``t = proj_len()`` it is the survivors of the terminal month, 0, as
    :mod:`~.WholeLife_JP_S`'s is; 0 before issue and after that.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``"BEF_NB"``
        The count carried in from month t - 1, before month t's new business: the paying
        cohort, :func:`pols_if_pay` or, at :func:`t_entry`, :func:`pols_if_init` (0 on a
        point issued at or after the valuation date), plus every APL cohort carried in,
        :func:`pols_apl_carried`.  It runs to ``t = proj_len()``, where it is the
        survivors of the terminal month, 0, and is 0 before ``t_entry()`` and after
        ``proj_len()``.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the start of the month, before
        anything happens; the count that weights month t, which :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after the APL and loan-excess terminations and after deaths, before surrenders —
        the notes' processing order is **death before lapse** **[std order]**.

    ``"BEF_SPIKE"``
        after ordinary surrender, before the one-off cliff surge.  Equal to
        ``"AFT_DECR"`` in every month but the one 払込満了 falls in.

    ``"AFT_DECR"``
        l(t+1) before month t + 1's new business, the end-of-month state, and zero in the
        terminal month because the table's rate there is 1.

    The last three are 0 outside cover, before any rate is read.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        pay = pols_if_init() if t == t_entry() else pols_if_pay(t)
        return pay + pols_apl_carried(t)
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return (pols_pay_bef_decr(t) + pols_apl(t)) * (1.0 - mort_rate_mth(t))
    if timing == "BEF_SPIKE":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
    if timing == "AFT_DECR":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_SPIKE") * (1.0 - lapse_spike_rate(t))
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t): expected death and 高度障害 claims in month t, at the end of the month.

    One decrement covering both benefits at one amount.  Zero outside cover, before any
    rate is read.
    """
    if not is_active(t):
        return 0.0
    return (pols_pay_bef_decr(t) + pols_apl(t)) * mort_rate_mth(t)


def pols_lapse_base(t):
    """The ordinary voluntary surrenders at the end of month t, before the cliff surge.

    Taken from the survivors of mortality — death before lapse **[std order]**.  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * lapse_rate_mth(t)


def pols_lapse_spike(t):
    """The cliff surge: surrenders taken at 払込満了 by owners who waited for the step.

    Non-zero in one month of the contract, and zero on every contract that has no
    払込満了, and outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_SPIKE") * lapse_spike_rate(t)


def pols_lapse(t):
    """S(t): total expected voluntary surrenders at the end of month t.

    Ordinary surrenders plus the cliff surge, both paid on the surrender value at the end
    of the month — ``cv_at_m(duration_mth(t) + 1)`` — net of any loan.
    """
    return pols_lapse_base(t) + pols_lapse_spike(t)


def premiums(t):
    """Premium income at the start of month t, an inflow.

    **The premium is annual (年払), so it falls in one month out of twelve** — the
    anniversary months on the policy clock, ``duration_mth(t) % 12 == 0`` — and is zero in
    the other eleven, wherever the frame opens.  Carried on :func:`pols_pay_bef_decr`,
    never on the APL cohorts: **an APL advance is not cash income.**  Zero once
    ``policy_year(t) > prem_end()``, and outside cover.
    """
    if (not is_active(t) or duration_mth(t) % 12 != 0
            or policy_year(t) > prem_end()):
        return 0.0
    return premium_pp() * pols_pay_bef_decr(t)


def claims(t, kind=None):
    """Benefit outgo in month t, by kind; the total when kind is omitted.

    ``"DEATH"``
        the 死亡保険金 / 高度障害保険金 paid at the end of the month of death,
        ``(SA - L) D(t)`` floored at zero, cohort by cohort because each APL
        cohort carries its own balance.

    ``"LAPSE"``
        the 解約返戻金 paid on voluntary surrender, ``(CV - L) S(t)`` floored at
        zero, CV the value at the **end of the month**, elapsed policy month
        ``duration_mth(t) + 1`` — **plus** the residual value paid where an APL
        cohort exhausts or a loan outgrows the value, which is settled at the
        **start** of the month it happens in, on the anniversary that opens it,
        net of the balance that broke the test.

    Every one of these is floored at zero, the value first, so that a NaN reaches
    :func:`check_net_cf` where :mod:`~.WholeLife_JP_S`'s ``max(0.0, ...)`` would read it as
    0; the order moves no number.  The death benefits' floors bind nowhere the model
    accepts: at a basis rate of 0 or more, which ``Data`` holds, the value never passes the
    sum assured in force, and every balance is held within the value, the paying
    cohort's by the loan-excess test at each anniversary and, carried in, by its history
    rule, and each APL cohort's by its continuation test and, carried in, by the rule that
    its year-opening balance and advance lie within the value its last test was made
    against (:func:`proj_len`).  The surrender's floor binds where a cohort's value at an
    elapsed month falls below its balance, and the settlement's where it exhausts owing
    more than its value.  A kind other than these raises, in every month; each is 0
    outside cover.
    """
    if kind is None:
        return sum(claims(t, k) for k in ("DEATH", "LAPSE"))
    if kind != "DEATH" and kind != "LAPSE":
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    d = duration(t)
    if kind == "DEATH":
        pay = max(sum_assured_at(t) - loan_pp(d), 0.0) * (
            pols_pay_bef_decr(t) * mort_rate_mth(t))
        apl = sum(max(sum_assured_at(t) - loan_apl_pp(d, s), 0.0)
                  * pols_if_apl(t, s) * mort_rate_mth(t)
                  for s in range(apl_entry_count(t)) if pols_if_apl(t, s) != 0.0)
        return pay + apl
    u = duration_mth(t) + 1
    surv = 1.0 - mort_rate_mth(t)
    exit_rate = 1.0 - (1.0 - lapse_rate_mth(t)) * (1.0 - lapse_spike_rate(t))
    pay = max(cv_at_m(u) - loan_pp(d), 0.0) * (
        pols_pay_bef_decr(t) * surv * exit_rate)
    apl = sum(max(apl_test_val_m(u) - loan_apl_pp(d, s), 0.0)
              * pols_if_apl(t, s) * surv * exit_rate
              for s in range(apl_entry_count(t)) if pols_if_apl(t, s) != 0.0)
    exhausted = sum(max(apl_test_val(d) - loan_apl_pp(d, s), 0.0)
                    * pols_apl_exit_at(t, s)
                    for s in range(apl_entry_count(t))
                    if pols_apl_exit_at(t, s) != 0.0)
    excess = max(cv_pp(d) - loan_pp(d), 0.0) * pols_loan_exit(t)
    return pay + apl + exhausted + excess


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's death claims **[std]**.

    ¥20,000 per claim, uninflated.  Published as its own ``claim_expenses`` column in
    :func:`result_cf` and deducted explicitly in :func:`net_cf`; it is **not** inside
    :func:`expenses`.
    """
    return expense_claim * pols_death(t)                             # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date yen, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date, in annual steps as :mod:`~.WholeLife_JP_S`'s does.  :mod:`~.WholeLife_JP_S`
    inflates from issue, ``(1 + pi)^(policy_year(t) - 1)``; on a point issued at ``t = 0``
    the two are the same.
    """
    return (1.0 + inflation_rate) ** (t // 12)                       # noqa: F821


def expenses(t):
    """E0 and e_m(t) in month t: **acquisition and maintenance only** **[std]**.

    ¥50,000 per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month, never
    for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.WholeLife_JP_S` charges it on the count at
    ``t = 0``, which on a point issued then is the count issued.  Then ¥8,000 per policy
    per year taken as ``8,000 / 12`` a month, inflating on the valuation clock, both at
    the start of the month, on every policy in force, paying or on the APL.  Maintenance
    continues **for life**, not to 払込満了.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    acq = expense_acq * pols_new_biz(t)                              # noqa: F821
    maint = expense_maint / 12.0 * inflation_factor(t) * pols_if(t)  # noqa: F821
    return acq + maint


def commissions(t):
    """Commission outgo in month t **[std]**.

    90% of the annual premium per policy issued, ``comm_init_rate * premium_pp() *
    pols_new_biz(t)``, in the issue month, never for a point already in force, where
    :mod:`~.WholeLife_JP_S` charged it on the count at ``t = 0``; then 3% of premium income
    in policy years 2 to ``prem_end()``, on the policy clock.  Renewal commission follows
    the premium **actually collected in cash**: an APL cohort produces none **[std]**, and
    none is paid after 払込満了.  0 outside cover, where the month has no policy year.
    """
    init = comm_init_rate * premium_pp() * pols_new_biz(t)           # noqa: F821
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if is_active(t) and 2 <= policy_year(t) <= prem_end() else 0.0)
    return init + renew


def dividends(t):
    """The 5年ごと利差配当 declared at the end of every fifth policy year **[std]**; 0 in base.

    Fires in the **last month** of every ``div_period``-th policy year — on the policy
    clock, ``(duration_mth(t) + 1) % 12 == 0`` and ``policy_year(t) % div_period == 0`` —
    and is declared on the policy value at the anniversary that closes it,
    ``d = policy_year(t)``: ``div_spread`` times ``div_period`` years of that value, on the
    policies surviving mortality.  Zero outside cover.
    """
    if (dividend_type() != "five_year" or not is_active(t)
            or (duration_mth(t) + 1) % 12 != 0
            or policy_year(t) % div_period != 0):                    # noqa: F821
        return 0.0
    return (div_spread * div_period * pol_val_pp(policy_year(t))     # noqa: F821
            * pols_if_at(t, "BEF_LAPSE"))


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less death and 高度障害 claims, surrender benefits, :func:`claim_expenses`,
    maintenance and acquisition expense, commission and any dividend.  On a point in
    force the cliff at 払込満了 falls where the policy clock puts it, a single violent
    negative month, if it is still to come.
    """
    return (premiums(t) - claims(t) - claim_expenses(t) - expenses(t)
            - commissions(t) - dividends(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1)`` less deaths, surrenders, APL exhaustions and loan-excess
    terminations, where ``l'(t+1)`` is the count carried into month t + 1 before its new
    business, ``pols_if_at(t + 1, "BEF_NB")``, which is no part of month t's movement: a
    point issued in month t + 1 would otherwise appear to gain lives in month t from
    nowhere.  On a point issued at the valuation date it is :mod:`~.WholeLife_JP_S`'s
    residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB") - pols_death(t) - pols_lapse(t)
            - pols_apl_exit(t) - pols_loan_exit(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(pols_if(t_entry()), 1)``, the count on
    the books in its first month, the APL cohorts carried among it, since the residual
    accumulates rounding on that many policies; at one policy or fewer it is
    :mod:`~.WholeLife_JP_S`'s.
    """
    tol = roll_fwd_tol * max(pols_if(t_entry()), 1.0)                # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def pols_exit_cum(t):
    """Every exit of every kind from the first month on the books to month t inclusive.

    A running total, based at :func:`t_entry` and defined recursively, one cell a month,
    reading no month before ``t_entry()``: 0 before it.
    """
    if t < t_entry():
        return 0.0
    before = pols_exit_cum(t - 1) if t > t_entry() else 0.0
    return (before + pols_death(t) + pols_lapse(t)
            + pols_apl_exit(t) + pols_loan_exit(t))


def check_decrement_sum_resid(t):
    """The cumulative-decrement residual at month t; zero everywhere.

    The count on the books in its first month, ``pols_if(t_entry())``, the paying cohort
    and every APL cohort carried in or the policies issued, less every exit up to and
    including month t less the count carried into ``t + 1``, ``pols_if_at(t + 1,
    "BEF_NB")``.  At ``t = proj_len() - 1`` it is the notes' statement that the decrements
    sum to the count: every policy leaves by one of them.  0 before ``t_entry()``.
    """
    if t < t_entry():
        return 0.0
    return pols_if(t_entry()) - pols_exit_cum(t) - pols_if_at(t + 1, "BEF_NB")


def check_decrement_sum():
    """True when every policy on the books leaves by a modelled decrement, in every month.

    To ``roll_fwd_tol`` times ``max(pols_if(t_entry()), 1)``.
    """
    tol = roll_fwd_tol * max(pols_if(t_entry()), 1.0)                # noqa: F821
    return all(abs(check_decrement_sum_resid(t)) <= tol for t in range(proj_len()))


def check_pol_val_roll_fwd_resid(d):
    """The policy-value recursion residual across the policy year opening at anniversary d.

    ``(W(d) + pi 1{premium due}) (1 + i_cv) - [q SA + (1 - q) W(d+1)]`` on the table
    rate and the point's basis — the roll from one anniversary to the next, a statement
    about the closed-form value from issue, which carries no state.  Defined as zero for
    the year that rolls **into** the 払済保険 conversion anniversary.
    """
    if pua_year() > 0 and d == pua_year() - 2:
        return 0.0
    pi = (prem_net_level_pp()
          if (d + 1 <= prem_period() and not (pua_year() > 0 and d + 1 >= pua_year()))
          else 0.0)
    q = mort_rate_at_age(age_at_entry() + d)
    sa = (pua_sum_assured() if (pua_year() > 0 and d + 1 >= pua_year())
          else sum_assured())
    return ((prosp_val_pp(d) + pi) * (1.0 + i_cv())
            - q * sa - (1.0 - q) * prosp_val_pp(d + 1))


def check_pol_val_roll_fwd():
    """True when the policy value rolls forward on its own basis in every policy year.

    A per-policy value, so :mod:`~.WholeLife_JP_S`'s tolerance.
    """
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_pol_val_roll_fwd_resid(d)) <= tol
               for d in range(proj_years()))


def check_reserve_identity_resid(d):
    """The 責任準備金-to-解約返戻金 residual at anniversary d; zero everywhere.

    ``reserve_pp(d) - pol_val_pp(d) - SC(d)``, with the deduction capped at the reserve
    itself, floored at 0; the reserve is written first in the floor and the floored reserve
    first in the cap, so that a NaN reaches the check, and the order moves no number.  Zero
    **by definition** where the point's two basis rates differ.
    """
    if i_std() != i_cv():
        return 0.0
    return (reserve_pp(d) - pol_val_pp(d)
            - min(max(reserve_pp(d), 0.0), surr_charge_pp(d)))


def check_reserve_identity():
    """True when the reserve exceeds the surrender value by exactly the 解約控除.

    Swept over every anniversary of the contract, ``d = 0 … proj_years()``, a statement
    about a value at a point in time.
    """
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_reserve_identity_resid(d)) <= tol
               for d in range(proj_years() + 1))


def check_loan_roll_fwd_resid(d):
    """The loan roll-forward residual across the policy year opening at anniversary d.

    The 契約者貸付 balance and every APL cohort balance in force at anniversary ``d``,
    each rolled ``L(d + 1) = (L(d) + advance) (1 + i_L)`` and compared with the balance
    the model actually carries; a cohort in force is one whose count entering the
    anniversary's month, month ``12 d - duration_mth_init()`` on the valuation clock, is
    above 0 and which has not exhausted by ``d``.  Asked from :func:`anniv_first`, the
    first anniversary the projection rolls forward from.
    """
    resid = (loan_pp(d + 1)
             - (loan_pp(d) + pol_loan_draw(d)) * (1.0 + i_loan))     # noqa: F821
    m = 12 * d - duration_mth_init()
    for s in range(apl_entry_count(m)):
        if pols_apl_in(m, s) == 0.0 or apl_fail_year(s) <= d:
            continue
        adv = apl_advance_due(d) if apl_fires(d, s) else 0.0
        resid += (loan_apl_pp(d + 1, s)
                  - (loan_apl_pp(d, s) + adv) * (1.0 + i_loan))      # noqa: F821
    return resid


def check_loan_roll_fwd():
    """True when every loan balance accumulates at ``i_loan`` in every policy year from
    the first anniversary the projection makes.

    Stops one year short of the end because the residual reads ``loan_pp(d + 1)``.  A
    per-policy balance, so :mod:`~.WholeLife_JP_S`'s tolerance.
    """
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_loan_roll_fwd_resid(d)) <= tol
               for d in range(anniv_first(), proj_years() - 1))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    :func:`net_cf` less the cells of the published ``result_cf()`` columns of the same
    row, as in :mod:`~.WholeLife_JP_S`.  0 outside cover, where every term is.
    """
    return (net_cf(t) - premiums(t) + claims(t, "DEATH") + claims(t, "LAPSE")
            + claim_expenses(t) + expenses(t) + commissions(t) + dividends(t))


def check_net_cf():
    """True when the net cash flow equals the sum of its published columns, every month.

    Tested against :mod:`~.WholeLife_JP_S`'s per-policy tolerance, ``val_tol`` times the
    sum assured, times ``max(pols_if(t_entry()), 1)``: yen amounts on that many policies,
    which at 10**9 policies and more round past the unscaled tolerance.
    """
    tol = (val_tol * max(sum_assured(), 1.0)                         # noqa: F821
           * max(pols_if(t_entry()), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol
               for t in range(proj_len()))


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.WholeLife_JP_S`'s: ``pols_if`` is the count that
    weights every cash flow on the same row, ``net_cf`` carries the notes' own
    income-positive sign, and ``expenses`` is acquisition and maintenance, the claim
    handling expense beside it in ``claim_expenses``.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "dividends": [dividends(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.WholeLife_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  The rates are 0 outside cover,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_if_pay": [pols_if_pay(t) for t in ts],
            "pols_apl": [pols_apl(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_lapse_spike": [pols_lapse_spike(t) for t in ts],
            "pols_apl_exit": [pols_apl_exit(t) for t in ts],
            "pols_loan_exit": [pols_loan_exit(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_spike_rate": [lapse_spike_rate(t) if is_active(t) else 0.0
                                 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_val():
    """Result table of the policy value, the surrender value and the reserve, by
    anniversary d.

    **Indexed by the anniversary, not by the month**, because that is what these
    quantities are.  The frame is ``d = d_0 … proj_years()``, from :func:`duration_init`,
    the anniversary on or before the valuation date, to the horizon: every value is a
    closed form, but the 契約者貸付 beside them is carried from the valuation instant, and
    no earlier anniversary's balance is known.  On a point issued at or after the
    valuation date that is :mod:`~.WholeLife_JP_S`'s frame, from issue.
    """
    ds = list(range(duration_init(), proj_years() + 1))
    return pd.DataFrame(                                             # noqa: F821
        {
            "prosp_val_pp": [prosp_val_pp(d) for d in ds],
            "surr_charge_pp": [surr_charge_pp(d) for d in ds],
            "pol_val_pp": [pol_val_pp(d) for d in ds],
            "cv_pp": [cv_pp(d) for d in ds],
            "cv_pp_susp": [cv_pp_susp(d) for d in ds],
            "reserve_pp": [reserve_pp(d) for d in ds],
            "loan_pp": [loan_pp(d) for d in ds],
        },
        index=pd.Index(ds, name="d"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 15

issue_age_max = 80

i_loan = 0.0275

i_loan_max = 0.08

lapse_beta = 2.0

lapse_dyn_cap = 3.0

expense_acq = 50000.0

expense_maint = 8000.0

expense_claim = 20000.0

inflation_rate = 0.01

comm_init_rate = 0.90

comm_renewal_rate = 0.03

apl_clawback = True

loan_cap_pay = 0.9

loan_cap_paidup = 0.8

div_spread = 0.0025

div_period = 5.0

roll_fwd_tol = 1e-10

val_tol = 1e-8

pd = ("Module", "pandas")
