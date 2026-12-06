# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Endowment_JP_SEC` model.

The Space is parameterized by ``point_id``, so ``Projection[1]`` is an ItemSpace
projecting model point 1, the twin of :mod:`~.Endowment_JP_S`'s anchor cell, issued at the
valuation date::

    >>> Projection[1].result_cf()          # one row per month from the valuation date
    >>> Projection[1].result_pols()        # the counts behind it
    >>> Projection.point_id = 10           # or switch the default

This is :mod:`~.Endowment_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.4). A
formula of :mod:`~.Endowment_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, where it read the loan back to issue, or where it read a basis rate the contract
fixed at issue as a Reference; every other formula is :mod:`~.Endowment_JP_S`'s own, the
caps on both lives' mortality, on the lapse rate, on the default rate and on the waived
strand's surrender, each with its bound second, among them.
``products/endowment/model-sec.md`` lists the rewritten cells with the reason for each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the maturity date. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the completed policy years
``duration(t) = duration_mth(t) // 12``, the contractual 1-based label
``policy_year(t) = duration(t) + 1``, both lives' attained ages, the lapse table, the
anniversary months a 年払 premium and a premium default fall in, the month 払込満了 falls at,
after which the 契約者's decrement stops, the month each staged 学資金 falls in, the elapsed
month a surrender or a death is settled on, renewal commission and the maturity month.
:func:`end_mth` is :mod:`~.Endowment_JP_S`'s frame from issue on that clock, ``12 n``, and
:func:`maturity_mth` its last month, ``12 n - 1``, whose closing instant is the maturity
date.

The contractual values keep :mod:`~.Endowment_JP_S`'s **anniversary key** ``k``, ``k = 0``
at issue, and read the point's own basis: :func:`pol_val_pp`, :func:`cv_pp`,
:func:`reserve_pp` and their companions are closed forms of ``k`` that carry no state, so
they are what :mod:`~.Endowment_JP_S` computes at every anniversary. The balance on the
same key does carry state: :func:`loan_pp` rolls forward from the balances the model point
carries, from :func:`duration_init`, the anniversary on or before the valuation date, and
never reads an anniversary before it.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date yen
for every point alike. ``i_loan`` applies to the balance from the valuation date on.
Acquisition and the initial commission are charged per policy issued, in the issue month,
and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Endowment_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Endowment_JP_S` evaluates in its sweep, but ``pols_if_init``, now the paying count
already in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

Two strands carry the count, as in :mod:`~.Endowment_JP_S`: the **premium-paying**
strand, :func:`pols_if_pay`, and the **waived** strand, :func:`pols_wv`, the policies whose
premiums the 契約者's death has waived, on the education cell alone. ``pols_if(t)`` is the
count that weights row ``t``, their sum: the count carried in from ``t - 1``
(``"BEF_NB"``), plus the month's new business, :func:`pols_new_biz`, which enters the
paying strand, before the month's decrements. A point in force at the valuation date
opens its paying strand with :func:`pols_if_init`, its ``policy_count``, and its waived
strand with :func:`pols_wv_init`; one issued at or after the valuation date opens with
none, and takes its ``policy_count`` into the paying strand as new business in its issue
month. A point may be wholly waived, its ``policy_count`` 0 beside its waived count, as
uklib's ``WOL_UK_SEC`` counts its paid-up policies beside its count. Each strand is based
at :func:`t_entry`, the first month on the books, and runs **one cell a month**: each
forms the month before's decrements inline, so that :mod:`~.Endowment_JP_S`'s three cells
a month fold to one. Nothing is counted before issue: there every count, and so every
cash flow, is zero. :mod:`~.Endowment_JP_S`'s three timings are kept, ``"BEF_DECR"``,
``"BEF_LAPSE"`` and ``"AFT_DECR"``, and ``"BEF_NB"`` is the one running in force adds. The
count carried into ``t = proj_len()``, the month after the frame, is 0, as
:mod:`~.Endowment_JP_S`'s ``pols_if(proj_len())`` is: every survivor of the maturity month
has matured (:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its paying count, what :mod:`~.Endowment_JP_S` carries
into the month a point is valued at, measured at the valuation instant, the start of
month 0, before any month-0 event:

* the **waived count**, :func:`pols_wv_init`, :mod:`~.Endowment_JP_S`'s ``pols_wv``. The
  pair of counts is the second life's whole state: a paying policy has had no waiver
  event, a waived one's premiums are deemed paid to 払込満了, and no 契約者 decrement runs on
  the waived strand or after 払込満了, so the cumulative premiums the death benefit returns
  are a closed form, :func:`prem_cum_pp_m`, on both strands;
* the **契約者貸付 and APL balance** at two instants, :func:`loan_pp_prev_anniv_init` and
  :func:`loan_pp_init`: the balance at the anniversary on or before the valuation date,
  before that anniversary's APL advance, which :mod:`~.Endowment_JP_S` nets the year's
  benefits off; and the balance entering month 0, which that advance has added to and
  which the next anniversary capitalises at today's ``i_loan``. On an anniversary the two
  are one;
* and the **basis fixed at issue**, the point's own, ``i_cv``, ``alpha`` and ``i_std``,
  each read by the cell of its name (JPLIB-SEC-PLAN.md H3, §9 item 11): the 算出方法書 fixes
  the cash-value basis at issue, and a block straddling the 2025-01-02 予定利率 revision
  [S9] holds contracts of two vintages, which one Reference could not project.

Each is read from the model point, never recomputed from a Reference, which is an
assumption from the valuation date on. What the contract fixed at issue is derived, and
carries no column: the staged 学資金 already paid, which the death benefit deducts, from the
schedule [S7]; the deemed-paid premiums; and the values W, Wb, SC, CV and the reserve, on
the point's basis. A real extract at a carrier that defers an unclaimed 学資金 would carry
the deferred balance (``product-spec.md``, note 15); this model carries none. An event
that falls at the valuation date itself is month 0's, the projection's first, made at the
References of the valuation date, as on a point issued then: on a point valued on an
anniversary, that anniversary's premium, premium default and APL advance are month 0's.
Mid-year they are history, and the first anniversary the projection makes is the next,
:func:`anniv_first`.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/endowment/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The three assumption tables are the files :mod:`~.Endowment_JP_S` reads, read in place;
the model point table is this model's own. Each table has a filename Reference and a
reader Cells, both on :mod:`~.Endowment_JP_SEC.Data`, reached here through the ``data``
Reference:

========================  ====================================  ==========================
Reference                 Cells                                 File
========================  ====================================  ==========================
model_point_file          data.model_point_table()              model_point_table_sec.csv
mort_table_file           data.mort_table()                     mort_table.csv
lapse_table_file          data.lapse_table()                    lapse_table.csv
benefit_schedule_file     data.benefit_schedule_table()         benefit_schedule_table.csv
========================  ====================================  ==========================

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for policy counts, plural nouns for
cash flows, ``*_rate`` for rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)``
with an uppercase ``kind`` string, ``pols_if_pay_at(t, timing)`` for the within-month
in-force reads, and the annual / ``*_mth`` pair for a rate quoted per annum and applied
per month. What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``, the
``"BEF_NB"`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's, and
``duration_init`` uklib's; each opening-state cell is the cell it opens with ``_init``
added, and one at the anniversary on or before the valuation date takes
``_prev_anniv_init`` before it, as uslib's ``WholeLife_US_SEC``'s do; and a schedule
:mod:`~.Endowment_JP_S` read at a policy month passed as ``t`` is a cell of the
anniversary ``k`` with ``_py`` added (R1a). The technical notes use compact actuarial
symbols instead. ``t`` in the mapping below is the 0-based **month** from the valuation
date, ``d_m`` the policy month ``duration_mth(t)``, ``u`` an elapsed policy month and ``k``
the anniversary:

=========================  =====================================  ===============================
Notes symbol               Cells                                  Meaning
=========================  =====================================  ===============================
(row label)                model_point()                          The selected model point row
cell                       cell()                                 endowment or education
t                          (the index of result_cf)               Month from valuation, 0-based
(none)                     duration_mth_init()                    Policy months at t = 0
(none)                     duration_mth(t)                        Policy months at month t
(none)                     t_entry()                              First month on the books
(none)                     is_active(t)                           Whether month t is in cover
12n                        end_mth()                              Policy month cover ends at
12n - 1                    maturity_mth()                         The maturity month
x                          issue_age()                            契約年齢 of the 被保険者
y                          ph_issue_age()                         契約年齢 of the 契約者
x + floor(d_m/12)          age(t)                                 Attained age of the 被保険者
y + floor(d_m/12)          age_ph(t)                              Attained age of the 契約者
floor(d_m/12)              duration(t)                            Completed policy years
y(t)                       policy_year(t)                         Contractual policy year
d_0                        duration_init()                        Anniversary on or before t=0
(none)                     anniv_first()                          First anniversary projected
n                          policy_term(), proj_years()            保険期間 in years, span of k
m                          prem_term()                            保険料払込期間 in years
12m                        prem_period_months()                   払込満了, in policy months
T                          proj_len()                             Months to the maturity date
S                          sum_assured()                          基準保険金額
P                          premium_pp()                           Level annual premium
P x min(k, m)              prem_cum_pp(k)                         Cumulative premiums by anniv k
(same, by month)           prem_cum_pp_m(u)                       The same, by elapsed month u
(table)                    mort_rate_at_age(sx, z)                Raw table rate, sex and age
q(t)                       mort_rate(t)                           被保険者 rate, annual
q_m(t)                     mort_rate_mth(t)                       The same, per month
q_p(t)                     mort_rate_ph(t)                        契約者 rate, annual; 0 from 12m
q_p,m(t)                   mort_rate_ph_mth(t)                    The same, per month
mort_be_factor             mort_be_factor()                       被保険者 mortality multiplier
wv_load                    wv_load()                              契約者 mortality multiplier
wv_frac                    wv_frac()                              Fraction of 契約者 deaths waived
wv_lapse_mult              wv_lapse_mult()                        Surrender multiplier, waived
(table)                    lapse_rate_base(t)                     Table surrender rate
(dynamic form)             dyn_lapse_factor(t)                    Value-to-premium multiplier
w(t)                       lapse_rate(t)                          Surrender rate, annual
w_m(t)                     lapse_rate_mth(t)                      The same, per month
u(k)                       default_rate_py(k)                     Default rate at anniversary k
u(t)                       default_rate(t)                        The same, in its month
g(k)                       benefit_pct(k)                         Staged 学資金 at anniversary k
G(k)                       benefit_pct_cum(k)                     Cumulative staged fraction
(schedule)                 benefit_schedule()                     The whole grid as a dict
k p z                      surv_prob(z, k)                        Table survival probability
A(z, k)                    endow_epv(z, k, i)                     Endowment assurance EPV of 1
a-due(z, k)                annuity_due(z, k, i)                   Annuity-due of 1
EPV(k)                     edu_epv(k, i)                          Survival-benefit EPV, 学資
i_cv                       i_cv()                                 Cash-value basis rate
i_std                      i_std()                                Reference valuation rate
alpha                      alpha()                                Acquisition-deduction rate
pi, pi_g                   prem_net_level_pp()                    Net level premium on i_cv
(solved rate)              implied_rate()                         Rate at which net = gross
W(k)                       pol_val_pp(k)                          保険料積立金 after any 学資金
W at month u               pol_val_at_m(u)                        The same, interpolated [std]
Wb(k)                      pol_val_pre_pp(k)                      The same value before it
Wb at month u              pol_val_pre_at_m(u)                    The same, interpolated [std]
(EPV limb)                 pol_val_db_pp(k)                       Death benefit inside the EPV
SC(k)                      surr_charge_pp(k)                      Acquisition deduction
SC at month u              surr_charge_at_m(u)                    The same, at elapsed month u
V(k)                       surr_val_pp(k)                         Ordinary surrender value
CV(k)                      cv_pp(k)                               Payable 解約返戻金
CV at month u              cv_at_m(u)                             The same, at elapsed month u
(reserve)                  reserve_pp(k)                          平準純保険料式 reserve on i_std
DB(t)                      death_ben_pp(t)                        Death benefit for a death in t
L(k)                       loan_pp(k)                             Loan and APL balance at k
(L at d_0)                 loan_pp_prev_anniv_init()              The same at d_0, pre-advance
(L at t = 0)               loan_pp_init()                         The same entering t = 0
A(k)                       apl_advance_py(k)                      APL advance at anniversary k
(advance)                  apl_advance_pp(t)                      The same, in its month
(none)                     loan_active()                          Whether a balance can arise
(none)                     policy_count()                         Paying policies of the point
l_p(0)                     pols_if_init()                         Paying count in force at t=0
h(0)                       pols_wv_init()                         Waived count in force at t=0
(none)                     pols_new_biz(t)                        Policies issued in month t
l(t)                       pols_if(t)                             In force, total
l_p(t)                     pols_if_pay(t)                         In force, premium-paying
h(t)                       pols_wv(t)                             In force, waived
l_p_after(t)               pols_if_pay_at(t, timing)              BEF_NB / BEF_DECR / ...
h_after(t)                 pols_wv_at(t, timing)                  BEF_NB / BEF_DECR / ...
l_after(t)                 pols_if_at(t, timing)                  BEF_NB / BEF_DECR / ...
D(t)                       pols_death(t)                          Expected 被保険者 deaths
Dp(t)                      pols_ph_decr(t)                        Expected 契約者 decrements
wv_frac x Dp(t)            pols_waived(t)                         Moves into the waived state
(1 - wv_frac) x Dp(t)      pols_ph_term(t)                        Terminations, waiver refused
R(t)                       pols_surv(t)                           In force at the end of month t
Sr(t)                      pols_lapse(t)                          Expected surrenders in month t
R                          pols_maturity(t)                       Survivors who mature
P x l_p(t)                 premiums(t)                            Premium income, once a year
DB(t) x D(t) etc.          claims(t, kind)                        Benefit outgo by kind
ec x D(t)                  claim_expenses(t)                      Claim expense outgo
e_m(t)                     maint_expenses(t)                      Maintenance expense, a month
(none)                     inflation_factor(t)                    Expense inflation factor
E0                         acq_expenses(t)                        Acquisition expense
E0 + e(t)                  expenses(t)                            Acquisition and maintenance
c0, c_r                    commissions(t)                         Commission outgo
CF(t)                      net_cf(t)                              Net cash flow, income positive
rho                        henreiritsu()                          返戻率, the contractual ratio
(none)                     result_pols()                          The counts, month by month
=========================  =====================================  ===============================

Six names needed care in :mod:`~.Endowment_JP_S`, and keep their reasons here.

The notes' ``W(k)`` and ``Wb(k)`` differ only on the education cell, where a staged
benefit falls due at anniversary ``k``: ``Wb`` is the value **before** that payment and
``W`` the value after it, which is the sourced fact that each 祝金 reduces the surrender
value. :func:`pol_val_pre_pp` and :func:`pol_val_pp` keep them apart because the two feed
different things — the death benefit and the refused-waiver termination read ``Wb``, the
surrender value reads ``W``.

``CV`` and ``V`` are the same series on this product. There is no 低解約返戻金型 form of
either cell in any retrieved document, so there is no suppression multiplier, no step at
払込満了 and no surrender spike; :func:`surr_val_pp` and :func:`cv_pp` are both published
anyway, so that the absence of the multiplier is stated rather than left to inference.

Every ``*_at_m`` cell is the **monthly reading of an annual contractual quantity**, and
the suffix is the warning: ``cv_pp(k)`` is the 解約返戻金 the contract defines at an
anniversary, and ``cv_at_m(u)`` is what this model pays someone who surrenders between
two, ``u`` the elapsed policy month. They agree at every anniversary by construction.

``mort_rate`` is the projection decrement and carries :func:`mort_be_factor`; the
cash-value construction reads :func:`mort_rate_at_age` directly, unadjusted. The policy
value is a contractual quantity on the pricing basis, so a best-estimate adjustment to
the projection must not move it.

:func:`pols_maturity` has no symbol of its own in the notes, which write the closing
payment as ``S x R``. It is named so that the in-force roll-forward closes in the
maturity month, where the survivors neither die nor surrender: they mature.

:func:`pols_if` is the **total** in force, ``l(t) = l_p(t) + h(t)``, and it is the weight
on that ``result_cf()`` row: the death, staged and maturity benefits and the maintenance
expense all run on it. The premium-paying subset is :func:`pols_if_pay`, and only the
premium and the renewal commission read it.

.. rubric:: Two lives, two decrements, one policy

The waiver runs on the **契約者's** mortality at ``y + duration(t)``; every benefit runs on
the **被保険者's** at ``x + duration(t)``, both on the policy clock. ``q_p(t) = 0`` from the
policy month ``12m`` on is a modelling ruling, not an approximation: every waiver trigger
in the retrieved 約款 is conditional on the event falling *during* 保険料払込期間. The
waiver itself produces **no outgo line at all**; what it produces is the absence of
premium income. Premiums on a waived policy are **deemed paid**: :func:`prem_cum_pp`
keeps growing on a policy that pays nothing, and :func:`cv_pp` is identical in both
states.

.. rubric:: The staged schedule is data

:func:`benefit_schedule` reads the whole grid from a table keyed by ``schedule_id``, in
the order of its anniversaries whatever the table's row order, and :func:`benefit_pct` is
a lookup into it. ``schedule_id = "none"`` on the endowment cell is a product fact and not
a missing value. The staged benefit is **not a claim and not a decrement**: it is paid on
survival at a fixed anniversary to a policy still in force, in **both** states, in the
month whose closing instant is that anniversary on the policy clock.

.. rubric:: Modules that are off in the base run

The five optional constructions of :mod:`~.Endowment_JP_S` are kept, and off in the base
run but on the points that switch each on: the automatic premium loan (point 8), the
policy loan drawn at issue (point 9), the refused waiver (point 4), dynamic surrender
(point 6) and the mortality margins (point 4). Each carries its state in force, so a point
valued at any month continues as it would have from issue. ``dividend_type`` is held to
``none`` by ``Data``, where :mod:`~.Endowment_JP_S` rejects ``five_year`` by name at its
first cash flow.

.. rubric:: The contract's bounds

:mod:`~.Endowment_JP_S` enforces none of the product's bounds but ``m <= n``.
:func:`proj_len` holds a point to them through lower-case References, each refused by
name: the 養老 issue age from ``issue_age_min``, 6, to ``issue_age_max``, 75 [S15], and its
term from ``term_y_min``, 10, to ``term_y_max``, 60 years [S4]; the 学資 child's issue age
from 0 to ``child_age_max``, 12, and the 契約者's from ``ph_age_min``, 18, to ``ph_age_max``,
65 [S5] [S14]. ``Data`` holds the 学資 term to the maturity ages the contract writes, 17,
18, 20, 21 or 22 [S1] [S5] [S10] [S14] [S16], as it holds each code to its set. And a point
whose cover reads the mortality table past its last age is refused by :func:`proj_len`, so
that no frame it admits stops part way.

.. rubric:: Sign convention

The notes' ``CF(t)`` is already **income positive** — premiums less every outgo — which
is the library-wide sign of :func:`net_cf`, so there is no ``liability_cf`` companion to
publish here: one stream, one sign, one name.

.. rubric:: 返戻率 is a contractual ratio, not a model output

:func:`henreiritsu` returns ``(S x sum of g(k) + S) / (P x m)``: contractual amounts on
one policy that survives, pays every premium, takes every benefit in cash and receives no
dividend. It is not probability-weighted, not discounted, not net of tax and not net of
expenses, so it is **not** the ratio the cash-flow statement produces.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda point_id: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells


# --- the model point


def model_point():
    """The selected model point's row of ``model_point_table_sec.csv``, as a Series."""
    return data.model_point_table().loc[point_id]                    # noqa: F821


def policy_id():
    """The model point's label, the ``policy_id`` column; nothing reads it."""
    return str(model_point()["policy_id"])


def cell():
    """The product cell: ``endowment`` or ``education``.

    ``endowment`` is 養老保険, a finite term whose 満期保険金 equals the death benefit;
    ``education`` is 学資保険, whose benefits are a staged 学資金 schedule plus a maturity
    payment, whose death payment is a return of premiums, and which carries the waiver.
    ``Data`` refuses any other code, so the refusal here is never met.
    """
    v = str(model_point()["cell"])
    if v not in ("endowment", "education"):
        raise ValueError("invalid cell: " + v)
    return v


def sex():
    """The 被保険者's sex, ``M`` or ``F``, which ``Data`` holds to that set."""
    return str(model_point()["sex"])


def issue_age():
    """x: the 被保険者's 契約年齢, 満年齢 at issue.

    The fractional year is discarded at 契約日 and the age increments on each
    年単位の契約応当日 rather than on the birthday, so the attained age in month ``t`` is
    ``x + duration(t)`` on the policy clock.  The shipped table is built on a
    nearest-birthday basis and is read here at the attained age with no adjustment
    **[std]**.
    """
    return int(model_point()["issue_age"])


def ph_sex():
    """The 契約者's sex: the second life, on the education cell only.

    Reading it on the endowment cell is an error, not a missing value: there is no waiver
    there and nothing for a second life to do.
    """
    if cell() != "education":
        raise ValueError("the endowment cell has no 契約者 life")
    return str(model_point()["ph_sex"])


def ph_issue_age():
    """y: the 契約者's 契約年齢, on the education cell only.

    The second life of the education cell, whose decrement drives the waiver and runs over
    the policy months ``0 .. 12 m - 1`` only — the premium-paying months.
    """
    if cell() != "education":
        raise ValueError("the endowment cell has no 契約者 life")
    return int(model_point()["ph_issue_age"])


def sum_assured():
    """S: 基準保険金額.

    On the endowment cell it is a sum assured in the ordinary sense: the death benefit,
    and the 満期保険金 paid on survival to anniversary ``n``, are both exactly ``S``.  On the
    education cell it is a **benefit-scaling unit and not a sum assured** — total
    premiums run to nearly twice it — which is why the acquisition deduction is re-based
    on one annual premium rather than on ``S``.
    """
    return float(model_point()["sum_assured"])


def policy_term():
    """n: 保険期間 in years, 30 on the endowment anchor cell and 22 on the education one."""
    return int(model_point()["policy_term"])


def prem_term():
    """m: 保険料払込期間 in years, at most ``n``.

    Premiums are level and guaranteed for years 1 .. m and there is none thereafter.
    ``Data`` refuses a term past ``n``, so the refusal here is never met.
    """
    m = int(model_point()["prem_term"])
    if m > policy_term():
        raise ValueError("prem_term exceeds policy_term")
    return m


def premium_pp():
    """P: the level **annual** gross premium per policy, the ``premium_annual`` column.

    On the two anchor cells this is 12 times a monthly premium published for exactly that
    cell **[std]**.  On the other model points the premium is the net premium grossed at
    the anchor cell's implied loading **[std]**.
    """
    return float(model_point()["premium_annual"])


def schedule_id():
    """The staged 学資金 grid this model point carries; ``none`` on the endowment cell.

    The type, once elected, cannot be changed after issue, so this is a model point
    attribute and never a projected decision.  ``Data`` holds it to ``none`` on the
    endowment cell and to a schedule of ``benefit_schedule_table.csv`` on the education
    cell.
    """
    return str(model_point()["schedule_id"])


def waiver():
    """Whether 保険料払込免除 on the 契約者's death is in force: the education cell only.

    The trigger is the 契約者's death, 高度障害, or 身体障害 from a listed accident within 180
    days, during 保険料払込期間.  ``Data`` holds the column to True or False, and False on
    the endowment cell, so the refusal here is never met.
    """
    v = bool(model_point()["waiver"])
    if v and cell() != "education":
        raise ValueError("the waiver is written on the education cell only")
    return v


def apl_elected():
    """Whether the 自動振替貸付 is elected, the ``apl_elected`` column.

    Election alone advances nothing: the module also needs a non-zero premium-default
    rate, which :func:`apl_default_mult` supplies and which is zero in the base run.
    """
    return bool(model_point()["apl_elected"])


def apl_default_mult():
    """The multiplier on the table premium-default rate; 0 but on point 8.

    The switch that turns the automatic premium loan module on.  ``Data`` holds it to a
    finite number, 0 or more.
    """
    return float(model_point()["apl_default_mult"])


def pol_loan_util():
    """The share of the first anniversary's surrender value drawn as a 契約者貸付 at issue.

    Zero in the base run.  Model point 9 draws half.  ``Data`` holds it to 0 to 1.
    """
    return float(model_point()["pol_loan_util"])


def dividend_type():
    """The dividend basis: ``none``, the only one this model projects.

    ``five_year`` — the ５年ごと利差配当 variant two carriers write — is out of scope, as in
    :mod:`~.Endowment_JP_S`, which rejects it by name at its first cash flow; ``Data``
    holds the column to ``none``, so the refusals here are never met.  :func:`net_cf`
    evaluates it, as :mod:`~.Endowment_JP_S`'s does.
    """
    v = str(model_point()["dividend_type"])
    if v == "five_year":
        raise ValueError(
            "dividend_type 'five_year' is out of scope: the ５年ごと利差配当 variant needs "
            "a 配当基準 no retrieved source publishes")
    if v != "none":
        raise ValueError("invalid dividend_type: " + v)
    return v


def dyn_lapse():
    """Whether dynamic surrender on the value-to-premium ratio is elected.

    True on model point 6 only, where it is **inert** — the surrender value never reaches
    cumulative premiums on either cell, so the multiplier never leaves 1.
    """
    return bool(model_point()["dyn_lapse"])


def mort_be_factor():
    """The multiplier on the 被保険者's table rate, the model point's ``mort_adj`` column.

    It moves the projection decrement and **not** the policy value, which is a
    contractual quantity on the pricing basis.  ``Data`` holds it to a finite number, 0 or
    more.
    """
    return float(model_point()["mort_adj"])


def wv_load():
    """The multiplier on the 契約者's table rate; 1.00 but on point 4.

    The waiver's third trigger, 身体障害 from a listed accident within 180 days, is outside
    the table rate, so holding ``wv_load`` at 1.00 understates the waiver.  ``Data`` holds
    it to a finite number, 0 or more.
    """
    return float(model_point()["wv_load"])


def wv_frac():
    """The share of 契約者 decrements the waiver takes; 1 but on point 4.

    The complement is not "no waiver" but **termination**, against the 責任準備金 paid to
    the 契約者's heirs, which :func:`claims` ``(t, "PH_DEATH")`` pays.  ``Data`` holds it
    to 0 to 1.
    """
    return float(model_point()["wv_frac"])


def wv_lapse_mult():
    """The surrender multiplier on the waived strand; 1.00 but on point 5, which halves it.

    ``Data`` holds it to a finite number, 0 or more.
    """
    return float(model_point()["wv_lapse_mult"])


# --- the basis fixed at issue


def i_cv():
    """i_cv: the cash-value basis rate the point was issued on, its ``i_cv`` column.

    :mod:`~.Endowment_JP_S` holds it as a Reference, 1.00%, the 予定利率 its 2025 revision
    published [S9]; the 算出方法書 fixes it at issue, and a block straddling the revision
    holds two vintages, so each point carries its own (JPLIB-SEC-PLAN.md H3, §9 item 11).
    ``Data`` holds it to a finite number, 0 or more: at a negative rate the value can pass
    the death benefit, a state no contract reaches.
    """
    return float(model_point()["i_cv"])


def alpha():
    """alpha: the acquisition-deduction rate the point was issued on, its ``alpha`` column.

    :mod:`~.Endowment_JP_S`'s Reference, 0.25 of one annual premium at issue, fixed at
    issue with the rest of the cash-value basis.  ``Data`` holds it to 0 to 1.
    """
    return float(model_point()["alpha"])


def i_std():
    """i_std: the reference valuation rate the point was issued on, its ``i_std`` column.

    :mod:`~.Endowment_JP_S`'s Reference, defaulting to ``i_cv``, so that
    ``reserve_pp(k) - cv_pp(k) = surr_charge_pp(k)`` is exactly testable on each point.
    ``Data`` holds it to a finite number, 0 or more.
    """
    return float(model_point()["i_std"])


# --- running in force


def policy_count():
    """The number of premium-paying policies the model point stands for, its
    ``policy_count``.

    A point in force at the valuation date counts the paying strand in force then, before
    any month-0 event, :mod:`~.Endowment_JP_S`'s ``pols_if_pay``; its waived strand is
    counted beside it, :func:`pols_wv_init`, so that a point wholly waived counts 0 here.
    Any other point counts the policies it issues, which enter the paying strand as
    :func:`pols_new_biz` in the issue month.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 125 for the anchor cell valued in its
    eleventh policy year, 0 for a point issued at the valuation date, and -13 for one to be
    issued 13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months
    ahead.  It is the one fact the policy clock takes from the model point.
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
    The balance the model point carries at two instants is measured at it and entering
    month 0, and :func:`result_val` starts at it.
    """
    return max(duration_mth_init(), 0) // 12


def anniv_first():
    """The first anniversary whose events the projection makes.

    :func:`duration_init` on a point valued on an anniversary, or issued at or after the
    valuation date, whose anniversary at ``d_0`` is month 0's event, and the next one,
    ``d_0 + 1``, on a point valued mid-year, whose ``d_0`` is history: ``ceil(d_m / 12)``
    of the months in force, 0 on new business.  The loan rolls forward from it.
    """
    return -(-max(duration_mth_init(), 0) // 12)


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of both strands' recursions: each opens there,
    from the opening state, and neither reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """12 n: the policy month cover ends at, :mod:`~.Endowment_JP_S`'s frame from issue.

    The maturity date closes the policy month ``12 n - 1``, :func:`maturity_mth`, so
    :func:`is_active` is false from ``end_mth()`` on, where every survivor has matured.
    """
    return 12 * policy_term()


def maturity_mth():
    """12 n - 1: the policy month whose closing instant is the maturity date.

    :mod:`~.Endowment_JP_S`'s ``proj_len() - 1`` on the policy clock.  In it the survivors
    of both mortality decrements mature, surrender is suppressed and nothing is carried
    out: :func:`lapse_rate`, :func:`pols_maturity` and both strands' ``"AFT_DECR"`` test
    it.
    """
    return end_mth() - 1


def is_active(t):
    """Whether month t is inside cover: issued, and not yet matured.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside cover every flow is zero, and no count cell evaluates a rate there: no
    table is read at a policy year or an attained age the policy does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def pols_wv_init():
    """h at t = 0: the waived policies in force at the valuation date, its
    ``pols_wv_init``.

    :mod:`~.Endowment_JP_S`'s ``pols_wv`` at the valuation month, before any month-0
    event: the policies whose 契約者 decrement the waiver took during the premium term,
    deemed paid since, on the education cell.  ``Data`` holds it to 0 on the endowment
    cell, without the waiver, and on a point not yet in force, whose waived strand opens
    empty.
    """
    return float(model_point()["pols_wv_init"])


def loan_pp_prev_anniv_init():
    """L(d_0): the 契約者貸付 and APL balance at the anniversary on or before the valuation
    date, the ``loan_pp_prev_anniv_init`` column.

    :mod:`~.Endowment_JP_S`'s ``loan_pp(d_0)``: the policy loan drawn at issue and every APL
    advance capitalised to that anniversary, at the loan rates of their years, before the
    advance made there.  The balance the year's death and surrender benefits are netted
    off.  History: a block holds loans made at rates other than today's ``i_loan``, which
    rose from 2.00% to 2.40% in 2025 [S9], so it is read and never recompounded.
    """
    return float(model_point()["loan_pp_prev_anniv_init"])


def loan_pp_init():
    """The 契約者貸付 and APL balance entering month 0, the ``loan_pp_init`` column.

    :func:`loan_pp_prev_anniv_init` plus the APL advance made at that anniversary, which
    :mod:`~.Endowment_JP_S` adds to the balance the next anniversary capitalises, where the
    point is valued mid-year; the same balance on a point valued on an anniversary, whose
    advance there is month 0's event, which ``Data`` checks.
    """
    return float(model_point()["loan_pp_init"])


# --- structure


def proj_years():
    """n: the 保険期間 in years — the span of the **anniversary** index ``k``.

    ``k`` runs ``0 .. proj_years()`` and stays in years on this grid, because every
    contractual value in the product is defined at an anniversary: the 保険料積立金, the
    解約返戻金, the 解約控除, the staged 学資金 grid and the 満期保険金 all fall on a
    年単位の契約応当日 and are quoted by policy year.
    """
    return policy_term()




def proj_len():
    """T: the number of months from the valuation date to the maturity date.

    ``end_mth() - duration_mth_init()``: 360 for the endowment anchor cell issued at
    ``t = 0``, 235 for it in force 125 months, 1 in its maturity month, and the frame from
    issue plus ``k`` for a point issued ``k`` months after the valuation date.  The frame
    is ``t = 0, 1, ..., proj_len() - 1``; ``proj_len()`` is its exclusive end and the row
    count of :func:`result_cf`.  There is no tail and no terminal age: everything closes at
    the end of the maturity month.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference read by refusals alone, or by the checks alone,
      that is not a finite number (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10,
      M4 and Term's pool*): a bound of the contract, ``issue_age_min``,
      ``issue_age_max``, ``term_y_min``, ``term_y_max``, ``child_age_max``,
      ``ph_age_min`` or ``ph_age_max``, which bounds nothing at NaN, no comparison with
      NaN holding, nor at one infinity, and at the other refuses its cell's points with
      ``OverflowError`` from the message's ``int()``; ``i_loan_max``, which bounds nothing
      at +inf, and at NaN or -inf refuses the points that can hold a balance in words that
      blame ``i_loan``; and a tolerance, ``roll_fwd_tol`` or ``val_tol``, at infinity
      passing every check whatever it compares, and at NaN or minus infinity failing it
      whatever it compares, every check reading this cell first.  Each is refused on every
      point, the bounds of the cell a point is not and ``i_loan_max`` on a point that can
      hold no balance among them, so that a value one point refuses every point refuses;
    * a point the contract does not issue: on the endowment cell an issue age below
      ``issue_age_min``, 6, or above ``issue_age_max``, 75 [S15], or a term below
      ``term_y_min``, 10, or above ``term_y_max``, 60 years [S4]; on the education cell a
      child's issue age above ``child_age_max``, 12, or a 契約者's issue age below
      ``ph_age_min``, 18, or above ``ph_age_max``, 65 [S5] [S14].  ``Data`` refuses a
      negative age and an education term off the maturity ages the contract writes, as it
      refuses a code outside its set;
    * one whose cover reads ``mort_table.csv`` outside its ages: the insured's from the
      issue age to the last year of the term, and, where the waiver is written, the
      契約者's from its issue age to the last year of the premium term;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a Reference's value off its domain, on the points that read it: ``i_loan`` not a
      finite number on any point, since every point reads it, the balance's roll reading
      it at a balance of 0, which a NaN or an infinity turns to NaN past the first
      anniversary the projection makes, and every benefit net of the balance with it;
      ``i_loan`` outside 0 to ``i_loan_max``, the 年8% the 約款 caps the APL's interest at
      [S1] [S10], on a point that can hold a balance, :func:`loan_active`; and
      ``dyn_lapse_beta`` or ``dyn_lapse_cap`` not finite on a dynamic-surrender point,
      whose clamp keeps no NaN and absorbs an infinity in either order;
    * a mid-year history the contract does not give: a 契約者貸付 drawn at issue above the
      elected share of the first anniversary's value, ``pol_loan_util() CV(1)``, to a cent,
      the most the draw can be, since the value it was drawn against is the point's own;
      and an APL advance made at the anniversary that opened the year under way above the
      premium then due, or above the value at the next anniversary free of the balance
      at that one, ``max(CV(d_0 + 1) - L(d_0), 0)``, to a cent, the most the advance can
      be at any default rate.

    Every report reads this cell first, so no point outside them is projected.
    """
    pid = point_id                                                   # noqa: F821
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {pid}: issue_age_min must be a finite number, not "
                         f"{float(issue_age_min)}")                  # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {pid}: issue_age_max must be a finite number, not "
                         f"{float(issue_age_max)}")                  # noqa: F821
    if not term_y_min - term_y_min == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {pid}: term_y_min must be a finite number, not "
                         f"{float(term_y_min)}")                     # noqa: F821
    if not term_y_max - term_y_max == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {pid}: term_y_max must be a finite number, not "
                         f"{float(term_y_max)}")                     # noqa: F821
    if not child_age_max - child_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {pid}: child_age_max must be a finite number, not "
                         f"{float(child_age_max)}")                  # noqa: F821
    if not ph_age_min - ph_age_min == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {pid}: ph_age_min must be a finite number, not "
                         f"{float(ph_age_min)}")                     # noqa: F821
    if not ph_age_max - ph_age_max == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {pid}: ph_age_max must be a finite number, not "
                         f"{float(ph_age_max)}")                     # noqa: F821
    if not i_loan_max - i_loan_max == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {pid}: i_loan_max must be a finite number, not "
                         f"{float(i_loan_max)}")                     # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {pid}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {pid}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    x = issue_age()
    n = policy_term()
    if cell() == "endowment":
        if x < issue_age_min or x > issue_age_max:                   # noqa: F821
            raise ValueError(
                f"point_id {pid}: the issue age, {x}, is outside issue_age_min to "
                f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
        if n < term_y_min or n > term_y_max:                         # noqa: F821
            raise ValueError(
                f"point_id {pid}: the term, {n} years, is outside term_y_min to "
                f"term_y_max, {int(term_y_min)} to {int(term_y_max)}")  # noqa: F821
    else:
        if x > child_age_max:                                        # noqa: F821
            raise ValueError(
                f"point_id {pid}: the child's issue age, {x}, is above child_age_max, "
                f"{int(child_age_max)}")                             # noqa: F821
        y = ph_issue_age()
        if y < ph_age_min or y > ph_age_max:                         # noqa: F821
            raise ValueError(
                f"point_id {pid}: the 契約者's issue age, {y}, is outside ph_age_min to "
                f"ph_age_max, {int(ph_age_min)} to {int(ph_age_max)}")  # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    last = data.mort_age_last()                                      # noqa: F821
    if x < first or x + n - 1 > last:
        raise ValueError(
            f"point_id {pid}: mort_table.csv gives rates at ages {first} to {last}, and the "
            f"insured's cover reads ages {x} to {x + n - 1}")
    if waiver():
        y = ph_issue_age()
        if y < first or y + prem_term() - 1 > last:
            raise ValueError(
                f"point_id {pid}: mort_table.csv gives rates at ages {first} to {last}, and "
                f"the 契約者's premium term reads ages {y} to {y + prem_term() - 1}")
    months = end_mth() - duration_mth_init()
    if months <= 0:
        raise ValueError(
            f"point_id {pid}: duration_mth {duration_mth_init()} is at or past the end of "
            f"cover, policy month {end_mth()}")
    if not i_loan - i_loan == 0.0:                                   # noqa: F821
        raise ValueError(f"point_id {pid}: i_loan must be a finite number, not "
                         f"{float(i_loan)}")                         # noqa: F821
    if loan_active():
        if not (i_loan >= 0.0 and i_loan <= i_loan_max):             # noqa: F821
            raise ValueError(f"point_id {pid}: i_loan must be a number from 0 to "
                             f"i_loan_max, {float(i_loan_max)}, not {float(i_loan)}")  # noqa: F821
    if dyn_lapse():
        if not dyn_lapse_beta - dyn_lapse_beta == 0.0:               # noqa: F821
            raise ValueError(f"point_id {pid}: dyn_lapse_beta must be a finite number, "
                             f"not {float(dyn_lapse_beta)}")         # noqa: F821
        if not dyn_lapse_cap - dyn_lapse_cap == 0.0:                 # noqa: F821
            raise ValueError(f"point_id {pid}: dyn_lapse_cap must be a finite number, "
                             f"not {float(dyn_lapse_cap)}")          # noqa: F821
    d0 = duration_init()
    if duration_mth_init() > 0 and anniv_first() > d0:
        prev = loan_pp_prev_anniv_init()
        init = loan_pp_init()
        if d0 == 0:
            most = pol_loan_util() * cv_pp(1)
            if not prev <= most + 0.01:
                raise ValueError(
                    f"point_id {pid}: the 契約者貸付 drawn at issue, {prev}, is above the "
                    f"elected {pol_loan_util()} of the value at anniversary 1, {cv_pp(1)}, "
                    f"which is {most}")
        room = min(premium_pp(), max(cv_pp(d0 + 1) - prev, 0.0))
        if not init - prev <= room + 0.01:
            raise ValueError(
                f"point_id {pid}: the APL advance made at anniversary {d0}, {init - prev}, "
                f"is above the premium, {premium_pp()}, or the value at anniversary "
                f"{d0 + 1} free of the balance at {d0}, {max(cv_pp(d0 + 1) - prev, 0.0)}")
    return months


def duration(t):
    """The number of **completed** policy years at the start of month t,
    ``duration_mth(t) // 12``.

    The bridge between the policy clock and the anniversary index ``k``: month ``t`` opens
    inside policy year ``duration(t) + 1``, which runs from anniversary ``duration(t)`` to
    anniversary ``duration(t) + 1``.  Negative before issue.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y(t) = 1 + duration(t): the contractual policy year of month t, a 1-based label.

    The key into ``lapse_table.csv``, whose ``policy_year`` column is 1-based, and the
    label the 保険料払込期間 and the staged grid are quoted against.  **Derived, never
    indexed by**.  0 or less before issue, where nothing reads a table by it.
    """
    return 1 + duration(t)


def age(t):
    """x + duration(t): the attained age of the 被保険者 in month t, on the policy clock.

    The 契約年齢 holds for the twelve months of policy year 1; the table is graduated by
    整数年齢 and the rating age steps on the 契約応当日.
    """
    return issue_age() + duration(t)


def age_ph(t):
    """y + duration(t): the attained age of the 契約者 in month t, on the policy clock.

    Defined on the education cell only, and read only while premiums are still due: after
    払込満了 there is no premium to waive and the second decrement is dropped entirely.
    """
    return ph_issue_age() + duration(t)


def prem_period_months():
    """12 m: the 保険料払込期間 in policy months — the policy month 払込満了 falls at.

    Premiums fall at the policy months ``0, 12, …, 12(m - 1)`` and none falls at ``12 m``
    or after, so this is the exclusive end of the premium-paying months on the policy
    clock and the anniversary the 解約控除 has graded to zero at.
    """
    return 12 * prem_term()


def prem_cum_pp(k):
    """P x min(k, m): cumulative premiums **due** over the first k policy years.

    An anniversary quantity, ``k = 0`` at issue: ``prem_cum_pp(0) = 0``.  Deemed-paid, not
    cash-paid: on a waived policy this keeps growing although the policy pays nothing.
    """
    return premium_pp() * min(k, prem_term())


def prem_cum_pp_m(u):
    """Cumulative premiums **due** by elapsed policy month u.

    ``ceil(u / 12)`` premiums capped at ``m`` — a **step** function of ``u``, because that
    is what paying once a year is.  It agrees with :func:`prem_cum_pp` at every
    anniversary, and it is what the education cell's return-of-premiums death benefit reads
    for a death between two, on both strands: a closed form, which is why no
    "premiums waived so far" is carried in force.
    """
    return premium_pp() * min(-(-u // 12), prem_term())


def loan_active():
    """Whether the point can hold a 契約者貸付 or APL balance at all.

    A 契約者貸付 drawn at issue, ``pol_loan_util() > 0``, or the APL elected with a default
    rate that can be above 0, ``apl_default_mult() > 0``.  On any other point the balance is
    0 at every anniversary, which ``Data`` holds of its two columns, and ``i_loan`` changes
    no number but where it is not finite.
    """
    return bool(pol_loan_util() > 0.0 or (apl_elected() and apl_default_mult() > 0.0))


# --- decrement rates


def mort_rate_at_age(sx, z):
    """The raw table mortality rate for sex ``sx`` at attained age ``z``.

    A **[std]** construction anchored to 生保標準生命表2018（死亡保険用）and never a copy of
    it; the rate **includes 高度障害**.  Read unadjusted by the cash-value construction;
    :func:`mort_rate` and :func:`mort_rate_ph` apply the projection's own multipliers on
    top.  ``Data.mort_age_first`` checks the table first, and an age outside it is refused,
    naming the point and the age, where :mod:`~.Endowment_JP_S`'s lookup raised
    ``KeyError``; :func:`proj_len` refuses a point whose cover reaches one first.
    """
    if z < data.mort_age_first() or z > data.mort_age_last():       # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {z}")                                 # noqa: F821
    return float(data.mort_table().loc[(sx, z), "mort_rate"])        # noqa: F821


def mort_rate(t):
    """q(t): the **annual** 被保険者 mortality rate in month t.

    The table rate at ``x + duration(t)`` times :func:`mort_be_factor`, capped at 1 with
    the bound second, ``min(q, 1.0)``, so that a NaN stays NaN: :mod:`~.Endowment_JP_S`'s
    cap.  It runs on **both** strands: a waived policy is still insured.  0 outside cover,
    where the age is not one the policy reaches in force.
    """
    if not is_active(t):
        return 0.0
    return min(mort_rate_at_age(sex(), age(t)) * mort_be_factor(), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly 被保険者 decrement, ``1 - (1 - q(t))^(1/12)`` **[std]**.

    The **effective** convention, not a nominal ``q / 12``, so twelve months compound back
    to the annual rate exactly.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_ph(t):
    """q_p(t): the **annual** 契約者 decrement driving the waiver in month t.

    The table rate at ``y + duration(t)`` times :func:`wv_load`, capped at 1 with the
    bound second, and **zero from the policy month ``12 m`` on** — every waiver trigger is
    conditional on the event falling during 保険料払込期間.  Zero throughout on a point
    without the waiver, the endowment cell among them, and outside cover.
    """
    if (not is_active(t) or not waiver()
            or duration_mth(t) >= prem_period_months()):
        return 0.0
    return min(mort_rate_at_age(ph_sex(), age_ph(t)) * wv_load(), 1.0)


def mort_rate_ph_mth(t):
    """q_p,m(t): the monthly 契約者 decrement, ``1 - (1 - q_p(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - mort_rate_ph(t)) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The table voluntary surrender rate in month t **[std]**.

    The table is keyed by the **contractual policy year** ``policy_year(t)``, a 1-based
    label on the policy clock, and the rates are **annual**; policy years beyond the table
    take its last row, ``Data.lapse_last_year``, which checks the table first.  0 outside
    cover, where the month has no policy year.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table().loc[y, "lapse_rate"])            # noqa: F821


def dyn_lapse_factor(t):
    """The dynamic surrender multiplier in month t **[std]**; 1 in the base run.

    ``min(max(1 + beta max(CV / cumprem - 1, 0), 1), 3)`` with ``beta = 2``, both read at
    the **end of month t**, elapsed policy month ``duration_mth(t) + 1``, where the
    surrender is paid; each floor and the cap with the value first.  On this product it
    never leaves 1 at the shipped premiums, because the surrender value stays below
    cumulative premiums.  1 outside cover.
    """
    if not dyn_lapse() or not is_active(t):
        return 1.0
    u = duration_mth(t) + 1
    base = prem_cum_pp_m(u)
    if base <= 0.0:
        return 1.0
    return min(max(1.0 + dyn_lapse_beta * max(cv_at_m(u) / base - 1.0, 0.0),  # noqa: F821
                   1.0), dyn_lapse_cap)                              # noqa: F821


def lapse_rate(t):
    """w(t): the **annual** voluntary surrender rate of the policy year containing month t.

    The table rate times the dynamic multiplier, capped at 1 with the bound second, and
    **zero in the maturity month**, :func:`maturity_mth` on the policy clock **[std]**: a
    surrender at the end of that month and the maturity payment fall on the same
    anniversary at the same amount.  0 outside cover.
    """
    if not is_active(t) or duration_mth(t) >= maturity_mth():
        return 0.0
    return min(lapse_rate_base(t) * dyn_lapse_factor(t), 1.0)


def lapse_rate_mth(t):
    """w_m(t): the monthly voluntary surrender rate, ``1 - (1 - w(t))^(1/12)`` **[std]**."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def default_rate_py(k):
    """u(k): the premium-default rate at anniversary k, feeding the APL; 0 in the base run.

    The table rate of policy year ``k + 1``, keyed like :func:`lapse_rate_base`, times
    :func:`apl_default_mult`, capped at 1 with the bound second, and zero without the APL
    and from 払込満了, ``k >= m``, on.  Keyed by the anniversary the premium falls due at,
    where :mod:`~.Endowment_JP_S`'s ``default_rate(t)`` read it at a policy month passed as
    ``t`` (R1a).  A default is the failure to pay one premium on one date, applied once and
    never converted to a monthly equivalent, and it is not a lapse.
    """
    if not apl_elected() or k >= prem_term():
        return 0.0
    y = min(k + 1, data.lapse_last_year())                           # noqa: F821
    rate = float(data.lapse_table().loc[y, "default_rate"])          # noqa: F821
    return min(rate * apl_default_mult(), 1.0)


def default_rate(t):
    """u(t): the premium-default rate in month t, :func:`default_rate_py` in its month.

    Non-zero only in a premium due month, ``duration_mth(t) % 12 == 0`` on the policy
    clock, where it is the rate of the anniversary ``duration(t)``.  0 outside cover.
    """
    if not is_active(t) or duration_mth(t) % 12 != 0:
        return 0.0
    return default_rate_py(duration(t))


# --- the staged benefit schedule


def benefit_schedule():
    """The whole staged 学資金 grid for this model point, as ``{anniversary: fraction}``.

    Read from ``benefit_schedule_table.csv`` by :func:`schedule_id`, in the order of its
    anniversaries ``k``, ``k = 0`` at issue, whatever the order of the table's rows, so
    that each sum over it adds in one order.  An empty dict on the endowment cell, whose
    ``schedule_id`` is ``none``.  The maturity benefit is never a row here.
    """
    sid = schedule_id()
    tbl = data.benefit_schedule_table()                              # noqa: F821
    if sid not in tbl.index:
        return {}
    sub = tbl.loc[[sid]].sort_values("k", kind="stable")
    return {int(a): float(b)
            for a, b in zip(sub["k"], sub["benefit_pct"])}


def benefit_pct(k):
    """g(k): the staged 学資金 due at anniversary k, as a fraction of S.

    Zero at every anniversary the schedule does not name, and throughout on the endowment
    cell.
    """
    return benefit_schedule().get(k, 0.0)


def benefit_pct_cum(k):
    """G(k): the cumulative staged fraction paid to and including anniversary k.

    Derived from the schedule, which is fixed at issue [S7], so the 学資金 a point in force
    has already received are no column of the model point.
    """
    return sum(v for s, v in benefit_schedule().items() if s <= k)


# --- the cash-value construction


def surv_prob(z, k):
    """k p z: the probability that a life of the insured's sex survives k years from age z.

    On the **unadjusted** table, the cash-value basis.  A loop over the k years in one
    cell, where :mod:`~.Endowment_JP_S` recursed on ``k``: the same products in the same
    order, so the same floats, without a call chain ``k`` deep.  1 at ``k <= 0``.
    """
    p = 1.0
    for j in range(k):
        p = p * (1.0 - mort_rate_at_age(sex(), z + j))
    return p


def endow_epv(z, k, i):
    """A(z, k): the EPV at rate ``i`` of a k-year endowment assurance of 1 issued at age z.

    1 at the end of the year of death within k years, or 1 on survival to k.  ``k = 0``
    returns 1, which is what makes ``W(n) = S`` exact on the endowment cell.
    """
    if k <= 0:
        return 1.0
    v = 1.0 / (1.0 + i)
    total = 0.0
    for j in range(k):
        total += (v ** (j + 1)) * surv_prob(z, j) * mort_rate_at_age(sex(), z + j)
    return total + (v ** k) * surv_prob(z, k)


def annuity_due(z, k, i):
    """a-due(z, k): the EPV at rate ``i`` of a k-year annuity-due of 1 issued at age z.

    ``k = 0`` returns 0.
    """
    v = 1.0 / (1.0 + i)
    return sum((v ** j) * surv_prob(z, j) for j in range(k))


def edu_epv(k, i):
    """EPV(k): the education cell's survival-benefit EPV at anniversary k, at rate ``i``.

    ``S x [ sum over s > k of g(s) v^(s-k) (s-k)p + v^(n-k) (n-k)p ]``.  The ``s > k`` is
    what makes :func:`pol_val_pp` the value **after** the staged benefit due at ``k``.
    The death benefit is outside the EPV **[std]**.
    """
    v = 1.0 / (1.0 + i)
    z = issue_age() + k
    n = policy_term()
    total = sum(g * (v ** (s - k)) * surv_prob(z, s - k)
                for s, g in benefit_schedule().items() if s > k)
    return sum_assured() * (total + (v ** (n - k)) * surv_prob(z, n - k))


def prem_net_level_at(i):
    """The net level premium at rate ``i``: pi on the endowment cell, pi_g on the other.

    ``S x A(x, n) / a-due(x, m)`` where the death benefit is inside the EPV, and
    ``EPV(0) / a-due(x, m)`` where it is not.
    """
    if cell() == "endowment":
        return (sum_assured() * endow_epv(issue_age(), policy_term(), i)
                / annuity_due(issue_age(), prem_term(), i))
    return edu_epv(0, i) / annuity_due(issue_age(), prem_term(), i)


def prem_net_level_pp():
    """pi: the net level premium on the point's cash-value basis rate, :func:`i_cv`."""
    return prem_net_level_at(i_cv())


def implied_rate():
    """The rate at which the net level premium equals the sourced gross premium.

    Solved by bisection on :func:`prem_net_level_at`.  A derived diagnostic, never an
    input, which no other cell reads.
    """
    lo, hi = -0.20, 0.50
    target = premium_pp()
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if prem_net_level_at(mid) > target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def pol_val_at(k, i):
    """W(k) at rate ``i``: the policy value at anniversary k, after any staged benefit.

    ``S x A(x + k, n - k) - pi x a-due(x + k, m - k)`` on the endowment cell and
    ``EPV(k) - pi_g x a-due(x + k, m - k)`` on the education cell, ``S`` at ``k = n`` on
    both.  A closed form of ``k``, so a point in force reads it at any anniversary.
    """
    n, m = policy_term(), prem_term()
    ann = annuity_due(issue_age() + k, max(m - k, 0), i)
    if cell() == "endowment":
        return (sum_assured() * endow_epv(issue_age() + k, n - k, i)
                - prem_net_level_at(i) * ann)
    return edu_epv(k, i) - prem_net_level_at(i) * ann


def pol_val_pp(k):
    """W(k): 保険料積立金, the policy value at anniversary k on the point's own ``i_cv``.

    **After** any staged benefit due at ``k``.  Identical in the paying and the waived
    strands: the value is computed as if the premiums had been paid.
    """
    return pol_val_at(k, i_cv())


def pol_val_pre_pp(k):
    """Wb(k) = W(k) + S g(k): the policy value at anniversary k **before** the staged
    benefit."""
    return pol_val_pp(k) + sum_assured() * benefit_pct(k)


def pol_val_db_pp(k):
    """The death benefit **inside** the cash-value basis: S on 養老, zero on 学資.

    Not a cash flow; it lets :func:`check_pol_val_roll_fwd` state one recursion for both
    cells.
    """
    return sum_assured() if cell() == "endowment" else 0.0


def reserve_pp(k):
    """The 平準純保険料式 policy reserve at anniversary k, on the point's own ``i_std``.

    A reference quantity and **never a cash flow**; ``i_std`` defaults to ``i_cv``, which
    makes ``reserve_pp(k) - surr_val_pp(k) = surr_charge_pp(k)`` exactly testable — see
    :func:`check_surr_charge`.
    """
    return pol_val_at(k, i_std())


def surr_charge_pp(k):
    """SC(k) = alpha P (m - k) / m: the acquisition deduction inside the surrender value.

    Anniversary-indexed, at its full ``alpha P`` at issue, grading linearly to zero at
    払込満了; the grading floored at 0 with the value first.  ``alpha`` is the point's own,
    fixed at issue.
    """
    m = prem_term()
    return alpha() * premium_pp() * max(m - k, 0) / m


def surr_val_pp(k):
    """V(k) = max(W(k) - SC(k), 0): the ordinary surrender value at anniversary k, the
    floor with the value first."""
    return max(pol_val_pp(k) - surr_charge_pp(k), 0.0)


def cv_pp(k):
    """CV(k): the payable 解約返戻金 at anniversary k, :func:`surr_val_pp` on this product.

    No retrieved document offers a 低解約返戻金型 form of either cell, so there is no
    suppression multiplier; both cells are published so that the absence is stated.
    """
    return surr_val_pp(k)


def pol_val_pre_at_m(u):
    """Wb at **elapsed policy month u**: the policy value before any staged benefit due
    there.

    ``Wb(k)`` at every anniversary and linear in the elapsed months between two
    **[std]**::

        Wb(u) = (1 - f) W(k) + f Wb(k + 1),   k = u // 12,  f = (u mod 12) / 12

    from the value **after** the staged benefit at ``k`` to the value **before** the one at
    ``k + 1``, the curve the contract traces.
    """
    k, r = u // 12, u % 12
    if r == 0:
        return pol_val_pre_pp(k)
    f = r / 12.0
    return (1.0 - f) * pol_val_pp(k) + f * pol_val_pre_pp(k + 1)


def pol_val_at_m(u):
    """W at elapsed policy month u: the policy value **after** any staged benefit due
    there."""
    k, r = u // 12, u % 12
    if r == 0:
        return pol_val_pp(k)
    return pol_val_pre_at_m(u)


def surr_charge_at_m(u):
    """SC at elapsed policy month u: ``alpha P (12m - u) / 12m``, floored at zero with the
    value first."""
    mm = prem_period_months()
    return alpha() * premium_pp() * max(mm - u, 0) / mm


def cv_at_m(u):
    """CV at elapsed policy month u: ``max(W(u) - SC(u), 0)``, the floor with the value
    first.

    What a surrender in month ``t`` is paid, read at ``u = duration_mth(t) + 1`` because
    the surrender falls at the end of the month, on the policy clock.
    """
    return max(pol_val_at_m(u) - surr_charge_at_m(u), 0.0)


def death_ben_pp(t):
    """DB(t): the death benefit for a death of the 被保険者 in month t.

    Payable at the **end of the month**, elapsed policy month ``u = duration_mth(t) + 1``.
    On the endowment cell ``S`` net of the balance, ``loan_pp(duration(t))``.  On the
    education cell ``max(cumprem(u) - S G(duration(t)) - L, Wb(u))`` — a **return of
    premiums** floored at the policy value, where the premium limb is deemed-paid and the
    staged benefits already received, at anniversaries up to and including
    ``duration(t)``, are deducted: both derived from the schedule and the premium term,
    fixed at issue, on a point in force as at issue.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    k = duration(t)
    if cell() == "endowment":
        return sum_assured() - loan_pp(k)
    u = duration_mth(t) + 1
    refund = (prem_cum_pp_m(u)
              - sum_assured() * benefit_pct_cum(k)
              - loan_pp(k))
    return max(refund, pol_val_pre_at_m(u))


# --- the loan and the automatic premium loan


def apl_advance_py(k):
    """A(k): the 自動振替貸付 advance per policy at anniversary k; 0 in the base run.

    ``P u(k)``, capped at the surrender value at the next anniversary still free of the
    balance, ``max(CV(k + 1) - L(k), 0)``, the floor with the value first, and 0 from
    払込満了, ``k >= m``, on.  Keyed by the anniversary, where :mod:`~.Endowment_JP_S`'s
    ``loan_pp`` read it at a policy month passed as ``t`` (R1a).  The projection makes it
    from :func:`anniv_first` on; one made before is history, in :func:`loan_pp_init`.
    """
    if k >= prem_term():
        return 0.0
    return min(premium_pp() * default_rate_py(k),
               max(cv_pp(k + 1) - loan_pp(k), 0.0))


def apl_advance_pp(t):
    """The 自動振替貸付 advance made at the start of month t: :func:`apl_advance_py` in its
    month.

    Non-zero only in a premium due month, ``duration_mth(t) % 12 == 0`` on the policy
    clock.  The advance is applied to the premium, so the premium is not collected in cash.
    0 outside cover.
    """
    if not is_active(t) or duration_mth(t) % 12 != 0:
        return 0.0
    return apl_advance_py(duration(t))


def loan_pp(k):
    """L(k): 契約者貸付 and APL principal with interest, at anniversary k.

    Rolls forward from the opening state, ``L(k + 1) = (L(k) + A(k)) (1 + i_loan)``, as in
    :mod:`~.Endowment_JP_S`, from :func:`anniv_first`:

    * before it, :func:`loan_pp_prev_anniv_init`, the balance at ``d_0`` carried in, which
      the year's benefits are netted off;
    * at it, on a point valued mid-year, :func:`loan_pp_init` capitalised at today's
      ``i_loan``, the year's APL advance among it; on a point valued on an anniversary,
      :func:`loan_pp_init` itself, that anniversary's advance being month 0's event; and on
      a point issued at or after the valuation date, the 契約者貸付 drawn at issue,
      ``pol_loan_util x CV(1)`` **[std]**, month 0's event at issue;
    * after it, the recursion, at today's ``i_loan``.

    It produces no cash flow of its own: it nets off the death benefit and the surrender
    benefit.  The loan rate is a 年利 capitalised at the 年単位の契約応当日, so the balance
    does not move between anniversaries.
    """
    a = anniv_first()
    if k < a:
        return loan_pp_prev_anniv_init()
    if k == a:
        if a > duration_init():
            return loan_pp_init() * (1.0 + i_loan)                   # noqa: F821
        if duration_mth_init() > 0:
            return loan_pp_init()
        return pol_loan_util() * cv_pp(1)
    return (loan_pp(k - 1) + apl_advance_py(k - 1)) * (1.0 + i_loan)  # noqa: F821


# --- in force


def pols_if_init():
    """l_p at t = 0: the paying policies in force at the valuation date, before any month-0
    event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter the paying strand through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  The waived strand a point in force carries is counted
    beside it, by :func:`pols_wv_init`.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters the paying strand.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if(t):
    """l(t): the **total** in force at the start of month t, the count that weights row t.

    ``l(t) = l_p(t) + h(t)``: the paying strand, new business in, plus the waived strand,
    before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    :mod:`~.Endowment_JP_S`'s ``pols_if``.  0 before issue and from ``t = proj_len()`` on.
    """
    return pols_if_pay(t) + pols_wv(t)


def pols_if_pay(t):
    """l_p(t): the **premium-paying** strand in force at the start of month t, new business
    in.

    At :func:`t_entry`, :func:`pols_if_init` plus the month's new business, one of which is
    0; after it ``l_p(t + 1) = l_p(t) (1 - q_m(t)) (1 - q_p,m(t)) (1 - w_m(t))``, both
    lives' monthly mortality and then surrender.  It reads the month before **first** and
    forms its decrements in :mod:`~.Endowment_JP_S`'s operations, in its order, so the same
    floats: the chain runs one cell a month, where :mod:`~.Endowment_JP_S`'s ran three.  0
    before ``t_entry()`` and from the policy month :func:`end_mth` on, where every
    survivor of the maturity month has matured.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_if_init() + pols_new_biz(t)
    s = t - 1
    return (pols_if_pay(s) * (1.0 - mort_rate_mth(s)) * (1.0 - mort_rate_ph_mth(s))
            * (1.0 - lapse_rate_mth(s)))


def pols_wv(t):
    """h(t): the **waived** strand in force at the start of month t.

    At :func:`t_entry`, :func:`pols_wv_init`, 0 on a point not yet in force and throughout
    on the endowment cell; after it
    ``h(t + 1) = (h(t) (1 - q_m(t)) + wv_frac Dp(t)) (1 - min(wv_lapse_mult w_m(t), 1))``,
    the survivors of the insured's mortality plus the month's transitions in, after the
    waived strand's surrender, its cap with the bound second.  One cell a month, as
    :func:`pols_if_pay`.  0 before ``t_entry()`` and from :func:`end_mth` on.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_wv_init()
    s = t - 1
    return ((pols_wv(s) * (1.0 - mort_rate_mth(s)) + pols_waived(s))
            * (1.0 - min(wv_lapse_mult() * lapse_rate_mth(s), 1.0)))


def pols_if_pay_at(t, timing):
    """The premium-paying in-force count at a point inside month t.

    ``"BEF_NB"``
        the count carried in from month t - 1, before month t's new business:
        :func:`pols_if_pay` or, at :func:`t_entry`, :func:`pols_if_init`.  0 before
        ``t_entry()`` and from :func:`end_mth` on.

    ``"BEF_DECR"``
        l_p(t), the start of the month, new business in; the weight on that month's
        premium.

    ``"BEF_LAPSE"``
        ``l_p(t) (1 - q_m(t)) (1 - q_p,m(t))`` — after **both** monthly mortality
        decrements, the population surrenders are taken from.

    ``"AFT_DECR"``
        l_p(t + 1) before its new business, the end-of-month state, and zero in the
        maturity month because everything closes at the end of the term.

    The last two are 0 outside cover, before any rate is read.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or duration_mth(t) >= end_mth():
            return 0.0
        return pols_if_init() if t == t_entry() else pols_if_pay(t)
    if timing == "BEF_DECR":
        return pols_if_pay(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return (pols_if_pay(t) * (1.0 - mort_rate_mth(t))
                * (1.0 - mort_rate_ph_mth(t)))
    if timing == "AFT_DECR":
        if not is_active(t) or duration_mth(t) >= maturity_mth():
            return 0.0
        return pols_if_pay_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
    raise ValueError("invalid timing")


def pols_wv_at(t, timing):
    """The waived-strand in-force count at a point inside month t.

    ``"BEF_NB"`` and ``"BEF_DECR"``
        h(t), the start of the month: new business never enters the waived strand.

    ``"BEF_LAPSE"``
        ``h(t) (1 - q_m(t)) + wv_frac x Dp(t)`` — the survivors of the insured's mortality
        plus this month's transitions in.

    ``"AFT_DECR"``
        h(t + 1), after a monthly surrender rate of ``wv_lapse_mult x w_m(t)``, capped at 1
        with the bound second, and zero in the maturity month.

    The last two are 0 outside cover.  Any other timing raises.
    """
    if timing == "BEF_NB" or timing == "BEF_DECR":
        return pols_wv(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return pols_wv(t) * (1.0 - mort_rate_mth(t)) + pols_waived(t)
    if timing == "AFT_DECR":
        if not is_active(t) or duration_mth(t) >= maturity_mth():
            return 0.0
        return pols_wv_at(t, "BEF_LAPSE") * (
            1.0 - min(wv_lapse_mult() * lapse_rate_mth(t), 1.0))
    raise ValueError("invalid timing")


def pols_if_at(t, timing):
    """The **total** in-force count at a point inside month t.

    ``pols_if_pay_at(t, timing) + pols_wv_at(t, timing)``.  ``"BEF_NB"`` is the count
    carried in from month t - 1, which the roll-forward residual reads at ``t + 1``;
    ``"BEF_DECR"`` is :func:`pols_if`; ``"BEF_LAPSE"`` is :func:`pols_surv`; and
    ``"AFT_DECR"`` the end-of-month state.  An invalid ``timing`` raises from the paying
    strand's cell.
    """
    return pols_if_pay_at(t, timing) + pols_wv_at(t, timing)


def pols_death(t):
    """D(t) = l(t) q_m(t): expected 被保険者 deaths in month t, on both strands.

    Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_ph_decr(t):
    """Dp(t) = l_p(t) (1 - q_m(t)) q_p,m(t): expected 契約者 decrements in month t.

    On the **premium-paying strand only**, and zero from the policy month ``12 m`` on,
    and outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_pay(t) * (1.0 - mort_rate_mth(t)) * mort_rate_ph_mth(t)


def pols_waived(t):
    """wv_frac x Dp(t): transitions into the waived strand at the end of month t.

    A **state transition, not a benefit**: what it produces is the absence of premium
    income.
    """
    return wv_frac() * pols_ph_decr(t)


def pols_ph_term(t):
    """(1 - wv_frac) x Dp(t): contracts terminated because the waiver was refused.

    Zero in the base run, against the 責任準備金 paid to the 契約者's heirs, which
    :func:`claims` ``(t, "PH_DEATH")`` pays.
    """
    return (1.0 - wv_frac()) * pols_ph_decr(t)


def pols_surv(t):
    """R(t): the expected in force at the end of month t, after mortality, before
    surrender.

    What the staged benefit and the maturity benefit are paid to, in **both** strands.
    """
    return pols_if_pay_at(t, "BEF_LAPSE") + pols_wv_at(t, "BEF_LAPSE")


def pols_lapse(t):
    """Sr(t): expected surrenders at the end of month t.

    ``l_p_after(t) w_m(t) + h_after(t) wv_lapse_mult w_m(t)``, as in
    :mod:`~.Endowment_JP_S`, whose waived strand's surrender here is not capped as the
    strand's own is.  Zero in the maturity month, where :func:`lapse_rate` is zero, and
    outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return (pols_if_pay_at(t, "BEF_LAPSE")
            + pols_wv_at(t, "BEF_LAPSE") * wv_lapse_mult()) * lapse_rate_mth(t)


def pols_maturity(t):
    """R in the maturity month and zero elsewhere: the survivors who mature.

    The maturity benefit is **certain, not a decrement**: at the end of the policy month
    :func:`maturity_mth`, whose closing instant is the anniversary ``n``, the survivors
    are paid ``S``.  0 outside cover.
    """
    if not is_active(t) or duration_mth(t) != maturity_mth():
        return 0.0
    return pols_surv(t)


# --- cash flows


def premiums(t):
    """Premium income at the start of month t, an inflow.

    **The premium is annual (年払), so it falls in one month out of twelve** — the
    anniversary months on the policy clock, ``duration_mth(t) % 12 == 0`` below ``12 m`` —
    and is zero in the other eleven, wherever the frame opens.  ``P l_p(t)`` at those
    months, less anything advanced under the automatic premium loan, which is not collected
    in cash.  Carried on :func:`pols_if_pay` alone.  0 outside cover.
    """
    if (not is_active(t) or duration_mth(t) % 12 != 0
            or duration_mth(t) >= prem_period_months()):
        return 0.0
    return (premium_pp() - apl_advance_pp(t)) * pols_if_pay(t)


def claims(t, kind=None):
    """Benefit outgo in month t, by kind; the total when kind is omitted.

    Every limb falls at the **end of the month**, elapsed policy month
    ``u = duration_mth(t) + 1``, which is where the value family is read.

    ``"DEATH"``
        ``max(DB(t), 0) D(t)``, at the end of the month of death, on both strands.

    ``"STAGED"``
        ``S g(k) R(t)`` in the month whose end **is** the anniversary ``k`` the 学資金 falls
        on, ``u = 12 k`` on the policy clock, and zero in the other eleven.

    ``"MATURITY"``
        ``S R`` in the maturity month and zero elsewhere — a certain payment, not a rate.

    ``"LAPSE"``
        ``max(CV(u) - L, 0) Sr(t)``, on the interpolated value at the end of the month and
        net of any staged benefit just paid and of the balance, ``loan_pp(duration(t))``.

    ``"PH_DEATH"``
        ``Wb(u) (1 - wv_frac) Dp(t)``: the policy value paid to the 契約者's heirs where a
        waiver carve-out terminates the contract.  Zero in the base run.

    Each floor is written value first, ``max(x, 0.0)``, so that a NaN reaches
    :func:`check_net_cf` where :mod:`~.Endowment_JP_S`'s ``max(0.0, ...)`` would read it as
    0; the order moves no number.  The death benefit's floor binds only where the balance
    passes the sum assured on the endowment cell, or the refund and the value both fall
    below 0 on the education cell; the surrender's binds where the balance passes the value
    at an elapsed month.  A kind other than these raises, in every month; each is 0
    outside cover.
    """
    if kind is None:
        return sum(claims(t, k) for k in
                   ("DEATH", "STAGED", "MATURITY", "LAPSE", "PH_DEATH"))
    if (kind != "DEATH" and kind != "STAGED" and kind != "MATURITY"
            and kind != "LAPSE" and kind != "PH_DEATH"):
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    if kind == "DEATH":
        return max(death_ben_pp(t), 0.0) * pols_death(t)
    u = duration_mth(t) + 1
    if kind == "STAGED":
        if u % 12 != 0:
            return 0.0
        return sum_assured() * benefit_pct(u // 12) * pols_surv(t)
    if kind == "MATURITY":
        return sum_assured() * pols_maturity(t)
    if kind == "LAPSE":
        return max(cv_at_m(u) - loan_pp(duration(t)), 0.0) * pols_lapse(t)
    return pol_val_pre_at_m(u) * pols_ph_term(t)


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's death claims **[std]**.

    A flat amount per death claim, uninflated, published as its own ``claim_expenses``
    column; :func:`expenses` carries acquisition and maintenance only.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return expense_claim * pols_death(t)                             # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date yen, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date, in annual steps as :mod:`~.Endowment_JP_S`'s does.  :mod:`~.Endowment_JP_S`
    inflates from issue, ``(1 + pi)^(policy_year(t) - 1)``; on a point issued at ``t = 0``
    the two are the same.

    The exponent is a whole number of years, so the power is real whatever the base.
    Python's float power raises ``OverflowError`` past the largest float, where C's ``pow``
    gives an infinity, so where the power is infinite from a finite base the cell calls
    Python's own, which raises the platform's message in a compiled model as in modelx
    (USLIB-SEC-PLAN.md, *Record -- M22*); modelx never reaches the call, its own power
    raising first.  From a base that is not a finite number the power carries the NaN or
    the infinity on.
    """
    base = 1.0 + inflation_rate                                      # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def maint_expenses(t):
    """e_m(t): the inflating maintenance expense in month t **[std]**.

    A twelfth of the annual per-policy amount each month to the maturity date, inflating
    on the valuation clock, and carried on **both** strands.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return expense_maint / 12.0 * inflation_factor(t) * pols_if(t)   # noqa: F821


def acq_expenses(t):
    """E0: the acquisition expense, per policy issued, in the issue month **[std]**.

    ``expense_acq * pols_new_biz(t)``: never for a point already in force at the valuation
    date, and not inflated, as in ``basiclife.BasicTerm_SE``; :mod:`~.Endowment_JP_S`
    charges it on the count at ``t = 0``, which on a point issued then is the count issued.
    0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return expense_acq * pols_new_biz(t)                             # noqa: F821


def expenses(t):
    """Acquisition and maintenance expense in month t: the **policy** expenses only.

    The claim handling expense is **not** in here: it lives in :func:`claim_expenses`.
    """
    return acq_expenses(t) + maint_expenses(t)


def commissions(t):
    """Commission outgo in month t **[std]**.

    90% of the annual premium per policy issued, ``comm_init_rate * premium_pp() *
    pols_new_biz(t)``, in the issue month, never for a point already in force, where
    :mod:`~.Endowment_JP_S` charged it on the count at ``t = 0``; then 3% of the premium
    on the **paying strand** in policy years 2 .. m, in the anniversary months on the
    policy clock.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    init = comm_init_rate * premium_pp() * pols_new_biz(t)           # noqa: F821
    dm = duration_mth(t)
    renew = (comm_renewal_rate * premium_pp() * pols_if_pay(t)       # noqa: F821
             if dm % 12 == 0 and 12 <= dm < prem_period_months() else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less death claims, the refused-waiver termination, the staged benefit, the
    maturity benefit, surrender benefits, the claim handling expense, maintenance and
    acquisition expense and commission.  :func:`dividend_type` is evaluated here, as
    :mod:`~.Endowment_JP_S` evaluates it.
    """
    dividend_type()
    return (premiums(t) - claims(t) - claim_expenses(t)
            - expenses(t) - commissions(t))


def henreiritsu():
    """rho: the 返戻率, ``(S x sum of g(k) + S) / (P x m)``, a contractual ratio.

    Not a rate of return, not probability-weighted and not discounted; no other cell reads
    it.
    """
    total = sum_assured() * (sum(benefit_schedule().values()) + 1.0)
    return total / (premium_pp() * prem_term())


# --- roll-forward and cash flow statement checks


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t + 1) - D(t) - (1 - wv_frac) Dp(t) - Sr(t) - R|maturity``, on the total
    in force, where ``l'(t + 1)`` is the count carried into month t + 1 before its new
    business, ``pols_if_at(t + 1, "BEF_NB")``, which is no part of month t's movement: a
    point issued in month t + 1 would otherwise appear to gain lives in month t from
    nowhere.  On a point issued at the valuation date it is :mod:`~.Endowment_JP_S`'s
    residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB")
            - pols_death(t) - pols_ph_term(t) - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(policy_count() + pols_wv_init(), 1)``,
    the count on the books in its first month, both strands, since the residual
    accumulates rounding on that many policies; at one policy or fewer it is
    :mod:`~.Endowment_JP_S`'s.
    """
    tol = roll_fwd_tol * max(policy_count() + pols_wv_init(), 1.0)   # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_pol_val_roll_fwd_resid(k):
    """The policy-value recursion residual over the policy year opening at anniversary k.

    ``(W(k) + pi 1{k < m}) (1 + i_cv) - q_tab(k) DB_val - (1 - q_tab(k)) Wb(k + 1)``, on
    the point's own ``i_cv``, ``q_tab`` the **unadjusted** table rate at ``x + k``.
    Annual, and a closed form of ``k``, so it holds at every anniversary from issue on a
    point in force as on new business.
    """
    prev = pol_val_pp(k)
    prem = prem_net_level_pp() if k < prem_term() else 0.0
    q = mort_rate_at_age(sex(), issue_age() + k)
    return ((prev + prem) * (1.0 + i_cv())
            - q * pol_val_db_pp(k) - (1.0 - q) * pol_val_pre_pp(k + 1))


def check_pol_val_roll_fwd():
    """True when the policy-value recursion closes over every policy year of the term.

    A per-policy value, so :mod:`~.Endowment_JP_S`'s tolerance, ``val_tol`` times the sum
    assured, the floor of 1 with the value first.  It reads :func:`proj_len` first, as
    every check does, which refuses ``val_tol`` not finite.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_pol_val_roll_fwd_resid(k)) <= tol
               for k in range(proj_years()))


def check_pol_val_terminal_resid(k):
    """``W(n) - S`` at the final anniversary, zero at every other; zero everywhere."""
    if k != proj_years():
        return 0.0
    return pol_val_pp(k) - sum_assured()


def check_pol_val_terminal():
    """True when the policy value converges on the sum assured at anniversary ``n``.

    It reads :func:`proj_len` first, as every check does, which refuses ``val_tol`` not
    finite.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_pol_val_terminal_resid(k)) <= tol
               for k in range(proj_years() + 1))


def check_surr_charge_resid(k):
    """``reserve_pp - CV - SC`` at anniversary k; zero everywhere.

    Exactly testable where the point's ``i_std`` is its ``i_cv``, as on every generated
    row: on a point whose two rates differ the reserve is not the value, and
    :func:`check_surr_charge` fails, as :mod:`~.Endowment_JP_S`'s does under two References
    apart.  Where the deduction would exhaust the value the surrender value floors at zero
    and the identity is not asserted.
    """
    if pol_val_pp(k) < surr_charge_pp(k):
        return 0.0
    return reserve_pp(k) - cv_pp(k) - surr_charge_pp(k)


def check_surr_charge():
    """True when the reserve, the surrender value and the deduction reconcile everywhere.

    It reads :func:`proj_len` first, as every check does, which refuses ``val_tol`` not
    finite.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_surr_charge_resid(k)) <= tol
               for k in range(proj_years() + 1))


def check_staged_value_resid(k):
    """``Wb(k) - W(k) - S g(k)`` at anniversary k; zero everywhere."""
    return (pol_val_pre_pp(k) - pol_val_pp(k)
            - sum_assured() * benefit_pct(k))


def check_staged_value():
    """True when the staged benefit comes out of the policy value at every anniversary.

    It reads :func:`proj_len` first, as every check does, which refuses ``val_tol`` not
    finite.
    """
    proj_len()
    tol = val_tol * max(sum_assured(), 1.0)                          # noqa: F821
    return all(abs(check_staged_value_resid(k)) <= tol
               for k in range(proj_years() + 1))


def check_net_cf_resid(t):
    """The cash flow statement residual in month t; zero everywhere.

    :func:`net_cf` less an independent rebuild from the columns ``result_cf()`` publishes,
    kind by kind, as in :mod:`~.Endowment_JP_S`.  0 outside cover, where every term is.
    """
    built = (premiums(t)
             - claims(t, "DEATH") - claims(t, "STAGED") - claims(t, "MATURITY")
             - claims(t, "LAPSE") - claims(t, "PH_DEATH")
             - claim_expenses(t) - expenses(t) - commissions(t))
    return net_cf(t) - built


def check_net_cf():
    """True when the published columns reconcile to ``net_cf`` in every month of the frame.

    Tested against :mod:`~.Endowment_JP_S`'s per-policy tolerance, ``val_tol`` times the
    sum assured, times ``max(policy_count() + pols_wv_init(), 1)``: yen amounts on that
    many policies, both strands, which at 10**9 policies and more round past the unscaled
    tolerance.
    """
    tol = (val_tol * max(sum_assured(), 1.0)                         # noqa: F821
           * max(policy_count() + pols_wv_init(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol
               for t in range(proj_len()))


# --- result tables


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Endowment_JP_S`'s: ``pols_if`` is the total count that
    weights every benefit on the same row, ``pols_if_pay`` the paying strand that weights
    its premium, ``pols_wv`` the waived strand; ``net_cf`` carries the notes' own
    income-positive sign, and ``expenses`` is acquisition and maintenance, the claim
    handling expense beside it in ``claim_expenses``.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_if_pay": [pols_if_pay(t) for t in ts],
            "pols_wv": [pols_wv(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_staged": [claims(t, "STAGED") for t in ts],
            "claims_maturity": [claims(t, "MATURITY") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claims_ph_death": [claims(t, "PH_DEATH") for t in ts],
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Endowment_JP_S`'s columns, with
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
            "pols_wv": [pols_wv(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_ph_decr": [pols_ph_decr(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "pols_ph_term": [pols_ph_term(t) for t in ts],
            "pols_surv": [pols_surv(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_ph": [mort_rate_ph(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_ph_mth": [mort_rate_ph_mth(t) if is_active(t) else 0.0
                                 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_val():
    """The per-policy value construction, by anniversary k.

    **Indexed by the anniversary, not by the month**, because that is what these
    quantities are.  The frame is ``k = d_0 … proj_years()``, from :func:`duration_init`,
    the anniversary on or before the valuation date, to maturity: every value is a closed
    form, but the balance beside them is carried from the valuation instant, and no earlier
    anniversary's balance is known.  On a point issued at or after the valuation date that
    is :mod:`~.Endowment_JP_S`'s frame, from issue.
    """
    ks = list(range(duration_init(), proj_years() + 1))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pol_val_pre_pp": [pol_val_pre_pp(k) for k in ks],
            "pol_val_pp": [pol_val_pp(k) for k in ks],
            "surr_charge_pp": [surr_charge_pp(k) for k in ks],
            "cv_pp": [cv_pp(k) for k in ks],
            "reserve_pp": [reserve_pp(k) for k in ks],
            "prem_cum_pp": [prem_cum_pp(k) for k in ks],
            "loan_pp": [loan_pp(k) for k in ks],
            "benefit_pct": [benefit_pct(k) for k in ks],
        },
        index=pd.Index(ks, name="k"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 6

issue_age_max = 75

term_y_min = 10

term_y_max = 60

child_age_max = 12

ph_age_min = 18

ph_age_max = 65

i_loan = 0.024

i_loan_max = 0.08

dyn_lapse_beta = 2.0

dyn_lapse_cap = 3.0

expense_acq = 50000.0

expense_maint = 8000.0

expense_claim = 20000.0

inflation_rate = 0.01

comm_init_rate = 0.90

comm_renewal_rate = 0.03

roll_fwd_tol = 1e-10

val_tol = 1e-9

pd = ("Module", "pandas")
