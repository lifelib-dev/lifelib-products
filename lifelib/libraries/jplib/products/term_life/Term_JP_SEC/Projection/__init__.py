# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Term_JP_SEC` model.

The Space is parameterized by ``point_id``, so ``Projection[1]`` is an ItemSpace
projecting model point 1, the twin of :mod:`~.Term_JP_S`'s anchor cell, issued at the
valuation date::

    >>> Projection[1].result_cf()          # one row per month from the valuation date
    >>> Projection[1].result_pols()        # the counts behind it
    >>> Projection.point_id = 10           # or switch the default

This is :mod:`~.Term_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.1). A
formula of :mod:`~.Term_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, or where it read a policy month as
``t``; every other formula is :mod:`~.Term_JP_S`'s own, the caps on mortality and on the
renewal decline, each with its bound second, among them.
``products/term_life/model-sec.md`` lists the rewritten cells with the reason for each.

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
duration(t)``, the term index and through it the premium of each 保険期間, the lapse table,
the months the payment mode makes a premium fall due in, the boundary months of the
renewal decline, the first month of a renewed term, renewal commission from the second
policy year and the living-needs bar before a non-renewable expiry. :func:`end_mth` is
:mod:`~.Term_JP_S`'s frame from issue on that clock, the policy month cover ends at.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date yen
for every point alike. Acquisition and the initial commission are charged per policy
issued, in the issue month, and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Term_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.Term_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already in
force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``, the
count carried in from ``t - 1`` (``"BEF_NB"``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The count carried in takes the previous month's 復活 reinstatements, as
:mod:`~.Term_JP_S`'s ``pols_if`` does. The recursion's base is :func:`t_entry`, the first
month on the books, and nothing is counted before issue: there every count, and so every
cash flow, is zero. :mod:`~.Term_JP_S`'s four timings are kept, ``"BEF_DECR"``,
``"BEF_LAPSE"``, ``"BEF_DECLINE"`` and ``"AFT_DECR"``, and ``"BEF_NB"`` is the one running in
force adds. The count carried into ``t = proj_len()``, the month after the frame, is the
survivors whose cover expires at its end, :mod:`~.Term_JP_S`'s ``pols_if(proj_len())``, so
that the roll-forward closes in the frame's last month with survivors left; every flow and
every other count is zero there (:func:`is_active`).

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Term_JP_S` carries into the month
a point is valued at, measured at the valuation instant, the start of month 0, after the
previous month's reinstatements and before any month-0 event:

* :func:`premium_mth_pp_init`, the monthly premium of the 保険期間 under way, fixed at that
  term's start at the scale then in force: history, read where the term began before the
  valuation month and blank elsewhere (:func:`premium_held`);
* :func:`wop_waived_frac_init`, the share of the policies in force whose premium is waived;
* :func:`cohort_frac_init`, the share of the issued cohort still in force, from which
  :func:`cohort_frac`, a chain that holds no count, carries on the share that loads
  mortality under selective lapsation;
* and, in the companion ``lapse_pool_sec.csv``, :func:`lapse_pool_init`, the 復活 pool by
  vintage: the lives of each month's lapses still inside the window at the valuation
  instant, per policy in force, after the reinstatements already made.

Each is read from the model point or the companion, never recomputed from a Reference,
which is an assumption from the valuation date on. An event that falls at the valuation
date itself is month 0's, the projection's first, made at the References of the valuation
date, as on a point issued then: on a point valued in the first month of a renewed term,
that 更新's repricing is made at today's scale, and its commission at 更新 falls at
``t = 0``.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/term_life/``, read at run time rather than stored inside the model. The model
folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Term_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The three assumption tables are the files :mod:`~.Term_JP_S` reads, read in place; the
model point table and the 復活 pool are this model's own. Each table has a filename
Reference and a reader Cells, both on :mod:`~.Term_JP_SEC.Data`, reached here through the
``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
lapse_pool_file         data.lapse_pool()               lapse_pool_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
prem_rate_file          data.prem_rate_table()          prem_rate_table.csv
======================  ==============================  ==========================

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
rates, ``*_pp`` for per-policy amounts, ``claims(t, kind)`` with an uppercase ``kind``
string, ``pols_if_at(t, timing)`` for the within-month in-force reads, and the annual /
``*_mth`` pair for a rate that is quoted per annum and applied per month. What running in
force adds is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the
model point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``"BEF_NB"`` timing,
``is_active`` and ``result_pols``'s new column. ``duration_mth_init``, the policy months
completed at the valuation date, takes ``UL_US_S``'s name; ``t_entry``, ``end_mth`` and
``cohort_frac`` are uslib's and uklib's; each opening-state cell is the cell it opens with
``_init`` added, and a cell keyed by the term index rather than the month takes ``_k``.
The technical notes use compact actuarial symbols instead. The mapping is:

=========================  ==============================  ============================
Notes symbol               Cells                           Meaning
=========================  ==============================  ============================
(row label)                model_point()                   The selected model point row
t                          (the index of result_cf)        Month from valuation, 0-based
(none)                     duration_mth_init()             Policy months at t = 0
(none)                     duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
floor(t/12)                duration(t)                     Completed policy years
y(t) = 1 + floor(t/12)     policy_year(t)                  Contractual policy year
x                          age_at_entry()                  契約年齢, 満年齢
x + floor(t/12)            age(t)                          Attained age in month t
(none)                     sex()                           Rating factor, M or F
(none)                     term_type()                     nen (renewable) or sai
n                          policy_term()                   保険期間, in years
12n                        term_months()                   保険期間, in months
w_r                        renew_ceiling()                 Attained age renewal stops
N                          horizon_ceiling()               Years from entry to w_r
12N                        end_mth()                       Policy month cover ends at
(frame)                    proj_len()                      Months to the end of cover
(none)                     contract_boundary()             ceiling or current_term
k                          term_index(t)                   Term index, 1 in the first
x_k                        term_start_age(k)               Attained age at term k start
m_k                        term_len(k)                     Length of term k, truncated
SA                         sum_assured()                   保険金額, level
f                          policy_fee_m()                  Flat monthly element, 248
r(sex, x_k, m_k)           prem_rate_m_k(k)                Rate per 5,000,000, term k
r(sex, x, m)               prem_rate_m(t)                  The same, in month t
qbar(x, m)                 mort_table_mean(x, m)           Mean table rate over m years
P_m(k)                     premium_mth_pp_k(k)             Term k's premium, today
(P_m at t = 0)             premium_mth_pp_init()           Premium of the term under way
(none)                     premium_held(t)                 Whether month t reads it
P_m                        premium_mth_pp(t)               Monthly premium, whole yen
P_a                        prem_pp(t)                      Annualized premium
(mode)                     prem_mode_months()              1, 6 or 12
(none)                     prem_due_pp(t)                  Premium falling due in month t
(table)                    mort_rate_at_age(x)             Table rate at an age
(table)                    mort_rate_base(t)               Table rate in month t, annual
(margin removal)           mort_be_factor                  Best-estimate factor, 0.80
lambda                     sel_lapse_lambda                Selective-lapsation loading
l_ref                      sel_lapse_ref                   Selective-lapsation reference
l(t) per policy issued     cohort_frac(t)                  Share of cohort in force
(l at t = 0)               cohort_frac_init()              The share at t = 0
lap(t) per policy issued   cohort_pool_frac(t)             Pool per policy issued
(none)                     sel_lapse_factor(t)             Mortality loading on stayers
q(t)                       mort_rate(t)                    Death and 高度障害, annual
q_m(t)                     mort_rate_mth(t)                The same, per month
w(t)                       lapse_rate(t)                   Ordinary lapse rate, annual
w_m(t)                     lapse_rate_mth(t)               The same, per month
d(t)                       decline_rate(t)                 Renewal decline, not a rate
d_0                        decline_base                    Flat decline rate, 15%
beta, d_max                decline_beta, decline_max       Decline elasticity module
(none)                     policy_count()                  Policies the point stands for
l(t)                       pols_if(t)                      Count weighting month t
(l(0))                     pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
(within-month)             pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
D(t)                       pols_death(t)                   Expected claims in month t
(none)                     pols_lapse(t)                   Ordinary lapses
(none)                     pols_decline(t)                 Renewal declines
lap(t)                     pols_lapse_pool(t)              Reinstatable population
(lap at t = 0, by lag)     lapse_pool_init(k)              Pool vintage k at t = 0
rho                        reinstate_rate                  Reinstatement rate, annual
rho_m                      reinstate_rate_mth()            The same, per month
W                          reinstate_window                3 years [S1]
12W                        reinstate_window_m()            36 months
(none)                     pols_reinstate(t)               Reinstatements into l(t+1)
(none)                     pols_lapse_expire(t)            Pool leavers, window expired
(none)                     wop_waived_frac(t)              Fraction with premiums waived
(u at t = 0)               wop_waived_frac_init()          The fraction at t = 0
inc_m, rec_m               wop_inc_rate_mth(), ...         Waiver chain, per month
(none)                     pols_payer(t)                   Policies paying premium
A                          ln_amount()                     Accelerated amount
i_ln                       ln_interest_rate                Six-month discount rate
a(t)                       ln_share(t)                     Acceleration take-up
(payout formula)           ln_payout_pp(t)                 A - interest - premiums
P x l                      premiums(t)                     Premium income
SA x D(t)                  claims(t, kind)                 Benefit outgo by kind
ec                         expense_claim                   Claim expense per claim
ec x D(t)                  claim_expenses(t)               Claim expense outgo
(none)                     inflation_factor(t)             Expense inflation factor
E0                         expense_acq                     Acquisition expense, 15,000
e_m(t)                     expenses(t)                     Acquisition + maintenance
c0                         comm_init_pp()                  Initial commission per policy
c_r                        comm_renewal_rate               Renewal commission rate, 5%
(footnote 4)               comm_new_term(t)                Commission at a 更新
(none)                     commissions(t)                  Commission outgo
CF(t)                      net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
=========================  ==============================  ============================

Five names needed care in :mod:`~.Term_JP_S`, and keep their reasons here.

The notes write ``q(t)`` for the decrement and ``qbar(x, m)`` for a mean of **table**
rates used by the premium scale. Those are different quantities on different bases — one
is best-estimate and one is not — so they get different names: :func:`mort_rate` is the
decrement, and :func:`mort_table_mean` averages :func:`mort_rate_at_age`, which reads the
table unadjusted.

``P_m(k)`` and ``P_a(k)`` are indexed by the *term* in the notes and by the month here.
:func:`premium_mth_pp` and :func:`prem_pp` take ``t`` and resolve the term through
:func:`term_index`; :func:`premium_mth_pp_k` is the term-keyed premium at today's scale,
which a term starting from the valuation date on is priced at, and which
:func:`comm_init_pp` reads for the first term, where :mod:`~.Term_JP_S` read the premium of
policy month 0 passed as ``t``. The premium is level within a 保険期間, and
:func:`check_prem_level` asserts it.

``prem_pp`` is the annualized premium and is **not** the premium cash flow on this grid.
:func:`prem_due_pp` is: it is what the payment mode makes fall in month ``t``, and on a
年払 point it is zero in eleven months out of twelve.

``d(t)`` is spelled :func:`decline_rate`, not any variant of ``lapse``. It is a
different event at a different time from a different population, and the name is the
first line of defence against the two being merged.

``lap(t)`` is spelled :func:`pols_lapse_pool` because it is a **stock**, the lapsed
lives still inside the three-year 復活 window, whereas :func:`pols_lapse` is the
month's **flow** into it.

.. rubric:: 更新 reprices; it does not re-issue

As in :mod:`~.Term_JP_S`: at a renewal boundary the premium is recomputed on attained age
and on the scale then in force [S1][S4][S8][S12], and **nothing else resets** —
``pols_if`` is continuous across the boundary, no acquisition expense is paid and, in the
base run, no commission, and the suicide and contestability clocks run on from the
original 責任開始日. Only 復活 restarts them [S1]; neither is monetized. Truncation at the
ceiling shortens the **term**, not the horizon: a renewal that would carry the policy past
attained age 80 renews as an 80歳満了 term instead [S1][S2][S8], which is
:func:`term_len`.

In force, the scale **then in force** is what makes the premium of the term under way
history. It was fixed when that 保険期間 began, and rate cards are repriced, so the model
point carries it, :func:`premium_mth_pp_init`, and every month of that term reads it; the
renewals from the valuation date on are priced at today's scale, which is what the
assumption tables hold.

.. rubric:: Renewal decline is not lapse

:func:`decline_rate` is non-zero **only** in a boundary month, the last month of a
保険期間, ``(duration_mth(t) + 1) mod 12n = 0`` on the policy clock, and the exits it
produces are taken **after** mortality and after ordinary lapse, as in
:mod:`~.Term_JP_S`. With the optional elasticity on, it responds to the premium jump at
the boundary, ``P_a(k+1)/P_a(k)``, and on a point in force the first jump divides the
first renewed premium by the premium of the term under way, history.

.. rubric:: One decrement, one benefit

生保標準生命表2018（死亡保険用）**includes 高度障害** inside its death rate [REG-R20], and
the contract pays one sum assured and terminates on whichever of the two events comes first
[S1][S8]. :func:`mort_rate` is therefore the combined death-and-高度障害 decrement, and
there is no disability incidence anywhere in this model; an acceleration under
リビング・ニーズ特約 splits the decrement rather than adding to it (:func:`ln_share`).

.. rubric:: Lapse pays nothing, and there is no 自動振替貸付

There is no 解約返戻金 at any duration [S1][S4][S6][S8][S9][S10][S13][S14], so an ordinary
lapse is a pure decrement: it moves :func:`pols_if` and pays nothing.
``claims(t, "LAPSE")`` exists and returns zero, and ``result_cf()`` carries the zero
column. Grace, then 失効, then 復活-or-not is the whole persistency machinery here.

.. rubric:: The premium chassis

As in :mod:`~.Term_JP_S` [S2]::

    P_m(k) = f + r(sex, x_k, m_k) * SA / 5,000,000
    x_k    = x + (k - 1) * n
    m_k    = min(n, w_r - x_k)
    P_a(k) = 12 * P_m(k)

with ``f = 248`` per month and ``P_m`` rounded half up to the whole yen. The published cell
is used where one exists, and otherwise the **[std]** extension off the ``is_anchor`` row
of the matching sex, ``r(sex, x, m) = r_anchor * qbar(x, m) / qbar(x_a, m_a)``. The ¥248
is a **premium** component, not an expense recovery [S2].

.. rubric:: Modules that are off in the base run

The eight optional constructions of :mod:`~.Term_JP_S` are kept, and off in the base run:
リビング・ニーズ特約 (``living_needs``), 保険料の払込の免除 (``wop``) and 復活
(``reinstatement``), model point columns; the contract boundary (``contract_boundary``),
``current_term`` truncating at the end of the 保険期間 in force at the valuation date, which
on a point in force is :func:`end_mth`'s term, not the first; and selective lapsation,
the renewal-decline elasticity, the age-basis shift and the commission at 更新, References.
Each carries its state in force, so a point valued at any month continues as it would have
from issue, and a module a Reference switches on at the valuation date reads the state the
model point carries: the 復活 pool is carried on every point in force whether the module is
on or not, since :mod:`~.Term_JP_S` tracks and publishes it either way.

.. rubric:: The contract's bounds

:mod:`~.Term_JP_S` enforces none of the product's bounds. :func:`proj_len` holds a point to
them, through lower-case References: an issue age from ``issue_age_min``, 20, to
``issue_age_max``, 65; and a 年満了 term of the contract's 10 years, ``term_y_min`` to
``term_y_max``, renewing to a ceiling of ``renew_ceiling_max``, attained age 80, or less.
``Data`` holds a 歳満了 expiry to the contract's menu, 60, 65, 70 or 80, as it holds each
code to its set (``product-spec.md``).

.. rubric:: Sign convention and premium timing

The notes' ``CF(t)`` is already **income positive** — they write ``+ = inflow`` — which
is the library-wide sign of :func:`net_cf`, so there is no outgo-positive
``liability_cf`` companion to publish. Premiums fall at the **start of the month** on the
payment mode the contract carries, on the issue clock, and claims at the **end of the
month** in which they arise.

.. rubric:: What is not modelled, and why

As in :mod:`~.Term_JP_S`: 減額, クーリング・オフ, the 復活 arrears and a **partial**
acceleration under リビング・ニーズ特約 are out of scope **[std scope]** [S1][S7][S8]
[REG-R36]. A partial acceleration cannot arise inside the composite's
¥1,000,000-¥30,000,000 envelope; :func:`proj_len` refuses a living-needs point whose sum
assured exceeds ``ln_cap`` before anything is projected, where :mod:`~.Term_JP_S` raises
only when :func:`ln_amount` is first reached.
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
    :mod:`~.Term_JP_S`'s columns, checked as :mod:`~.Term_JP_SEC.Data` reads it.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def sex():
    """The sex (M / F) of the insured, a rating factor of the premium scale [S2]."""
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def age_at_entry():
    """x: the 契約年齢 (issue age), 満年齢 with fractions discarded [S1].

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  Age
    *last* birthday, not age nearest birthday; ``mort_age_shift`` is the optional
    correction for reading a 保険年齢 table at it.  :func:`proj_len` refuses an issue age
    outside ``issue_age_min`` to ``issue_age_max``, 20 to 65 [S1][S2].
    """
    return int(model_point()["issue_age"])


def term_type():
    """``nen`` for a 年満了 更新型 contract, ``sai`` for a 歳満了 one [S1][S4][S7].

    A 年満了 contract renews automatically at attained-age rates to the ceiling; a 歳満了
    contract has one term, one premium and no repricing [S1].
    """
    v = model_point()["term_type"]
    if v not in ("nen", "sai"):
        raise ValueError("invalid term_type: expected nen or sai")
    return v


def policy_term():
    """n: the 保険期間 in years — the *priced* term, not the projection horizon.

    Read from ``term_y`` on a 年満了 point and implied by ``expiry_age`` on a 歳満了 one
    [S1][S4].  :func:`proj_len` refuses a 年満了 term other than the contract's 10 years,
    ``term_y_min`` to ``term_y_max``, and ``Data`` a 歳満了 expiry other than 60, 65, 70 or
    80.
    """
    if term_type() == "nen":
        return int(model_point()["term_y"])
    return int(model_point()["expiry_age"]) - age_at_entry()


def renew_ceiling():
    """w_r: the attained age at which renewal stops, 80 on the composite [S1][S2][S8].

    :func:`proj_len` refuses a 年満了 point whose ceiling is above ``renew_ceiling_max``,
    80, the last age the shipped mortality table carries a rate for.
    """
    return int(model_point()["renew_ceiling"])


def sum_assured():
    """SA: the 保険金額, level for the whole term and unchanged through 更新.

    Paid on death **or** on a 別表3 高度障害 state, whichever becomes payable first;
    either terminates the contract and the other is then not paid [S1][S4][S8][S9][S12].
    """
    return float(model_point()["sum_assured"])


def premium_mode():
    """Monthly, semiannual or annual premium payment [S1].

    A semiannual or annual payer pays on the issue clock, in the policy months that are a
    whole number of payment periods from issue (:func:`prem_due_pp`), so a point valued
    between payments pays its next premium in the month its period next starts.
    """
    return model_point()["premium_mode"]


def contract_boundary():
    """``ceiling`` or ``current_term``: how far the liability is projected.

    ``current_term`` truncates the projection at the end of the 保険期間 in force at the
    valuation date — on a point in force, the term under way then, not the first
    (:func:`end_mth`).  The ESR coefficients that would settle where the boundary falls
    were not retrieved [REG-R16], so the model does not rule.
    """
    v = model_point()["contract_boundary"]
    if v not in ("ceiling", "current_term"):
        raise ValueError("invalid contract_boundary")
    return v


def living_needs():
    """Whether the リビング・ニーズ特約 acceleration module is on; false in the base run.

    ``bool`` of the column, which :mod:`~.Term_JP_SEC.Data` holds to 0 or 1: ``bool`` of
    a blank is True, which would switch the module on without a word.
    """
    return bool(model_point()["living_needs"])


def wop():
    """Whether the 保険料の払込の免除 module is on; false in the base run [S1][S8].

    ``bool`` of the column, which :mod:`~.Term_JP_SEC.Data` holds to 0 or 1.
    """
    return bool(model_point()["wop"])


def reinstatement():
    """Whether the 復活 module is on; false in the base run [S1].

    ``bool`` of the column, which :mod:`~.Term_JP_SEC.Data` holds to 0 or 1.  The pool is
    tracked either way (:func:`reinstate_rate_eff`), so a point in force carries its pool
    with the module off as well as on.
    """
    return bool(model_point()["reinstatement"])


def horizon_ceiling():
    """N: policy years from entry to the renewal ceiling.

    ``renew_ceiling() - age_at_entry()`` on a 年満了 point, because the contract renews
    until it gets there [S1][S2][S8]; the term itself on a 歳満了 point, which never
    renews [S1].
    """
    if term_type() == "nen":
        return renew_ceiling() - age_at_entry()
    return policy_term()


def end_mth():
    """The policy month cover ends at: :mod:`~.Term_JP_S`'s frame from issue.

    ``12 N`` to the ceiling, or under ``current_term`` the end of the 保険期間 in force at
    the valuation date, ``12 min(N, k0 n)``, where ``k0`` is the term index then: 1 on a
    point issued at or after the valuation date, and on a point in force the term under way
    at ``duration_mth_init()``.  On a 歳満了 point both are its one term.  The last covered
    month is ``duration_mth(t) = end_mth() - 1``, and :func:`is_active` is false from
    ``end_mth()`` on.
    """
    if contract_boundary() == "current_term":
        k0 = 1 + max(duration_mth_init(), 0) // 12 // policy_term()
        return 12 * min(horizon_ceiling(), k0 * policy_term())
    return 12 * horizon_ceiling()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 600 for the anchor cell issued at ``t = 0``, 470
    for it in force 130 months, and the frame from issue plus ``k`` for a point issued
    ``k`` months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * a point the contract does not issue: an issue age below ``issue_age_min``, 20, or
      above ``issue_age_max``, 65; and on a 年満了 point, a term other than the contract's
      10 years, below ``term_y_min`` or above ``term_y_max``, both 10, or a ceiling above
      ``renew_ceiling_max``, 80.  ``Data`` refuses a 歳満了 expiry the contract does not
      write, other than 60, 65, 70 or 80, as it refuses a code outside its set;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a living-needs point whose sum assured exceeds ``ln_cap``, which the contract would
      accelerate in part, out of scope (:func:`ln_amount`); a living-needs 年満了 point
      under ``current_term``, whose projection ends at the end of a term the contract
      renews, so that :mod:`~.Term_JP_S`'s bar on the frame's last twelve months would bar
      a year of a renewable term, where the clause bars only the year before a
      non-renewable expiry [S1][S7][S8]; and a living-needs point while ``ln_take_up``, a
      share of the decrement, is outside 0 to 1;
    * a waiver point while ``wop_inc_rate`` or ``wop_rec_rate``, an annual rate, is outside
      0 to 1 or not a number: past 1 the monthly rate ``1 - (1 - r)^(1/12)`` has no real
      value, which :mod:`~.Term_JP_S` projects as a complex number;
    * a reinstatement point while ``reinstate_rate`` is outside 0 to 1, likewise;
    * a 年満了 point while ``decline_base`` or ``decline_max``, a share of the survivors, is
      outside 0 to 1 or not a finite number: past 1 the decline takes more lives than are
      left, and ``decline_max`` is the cap's bound, written second, so a NaN there would be
      lost without a word, the cap reading as absent, and an infinity would cap nothing;
    * ``reinstate_window`` that is not a whole number of years, 0 or more, which no window
      of months can hold;
    * a point in force whose pool in ``lapse_pool_sec.csv`` does not hold exactly one lag
      for each of its last ``min(reinstate_window_m(), duration_mth_init())`` months, lags
      1 to that: the window is a Reference of this Space, which ``Data`` cannot see.

    Every report reads this cell first, so no point outside them is projected.  A point
    without a module reads none of its References, and projects whatever they are.
    """
    pid = point_id                                                   # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {pid}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if term_type() == "nen":
        if policy_term() < term_y_min:                               # noqa: F821
            raise ValueError(
                f"point_id {pid}: the term, {policy_term()} years, is below term_y_min, "
                f"{int(term_y_min)}")                                # noqa: F821
        if policy_term() > term_y_max:                               # noqa: F821
            raise ValueError(
                f"point_id {pid}: the term, {policy_term()} years, is above term_y_max, "
                f"{int(term_y_max)}")                                # noqa: F821
        if renew_ceiling() > renew_ceiling_max:                      # noqa: F821
            raise ValueError(
                f"point_id {pid}: the renewal ceiling, attained age {renew_ceiling()}, is "
                f"above renew_ceiling_max, {int(renew_ceiling_max)}")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {pid}: duration_mth {duration_mth_init()} is at or past the end of "
            f"cover, policy month {end_mth()}")
    if living_needs():
        if ln_cap_binds():
            raise ValueError(
                f"point_id {pid}: the sum assured, {sum_assured()}, exceeds ln_cap, "
                f"{float(ln_cap)}: a partial acceleration, which leaves a reduced "
                f"contract in force at a reduced premium, is out of scope")  # noqa: F821
        if term_type() == "nen" and contract_boundary() == "current_term":
            raise ValueError(
                f"point_id {pid}: living needs on a nen point under current_term would bar "
                f"the last twelve months of a term the contract renews; the clause bars "
                f"only the year before a non-renewable expiry")
        if not (ln_take_up >= 0.0 and ln_take_up <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {pid}: ln_take_up must be a number from 0 to 1, "
                             f"not {float(ln_take_up)}")             # noqa: F821
    if wop():
        if not (wop_inc_rate >= 0.0 and wop_inc_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {pid}: wop_inc_rate must be a number from 0 to 1, "
                             f"not {float(wop_inc_rate)}")           # noqa: F821
        if not (wop_rec_rate >= 0.0 and wop_rec_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {pid}: wop_rec_rate must be a number from 0 to 1, "
                             f"not {float(wop_rec_rate)}")           # noqa: F821
    if reinstatement():
        if not (reinstate_rate >= 0.0 and reinstate_rate <= 1.0):    # noqa: F821
            raise ValueError(f"point_id {pid}: reinstate_rate must be a number from 0 to "
                             f"1, not {float(reinstate_rate)}")      # noqa: F821
    if term_type() == "nen":
        for name, value in (("decline_base", decline_base),          # noqa: F821
                            ("decline_max", decline_max)):           # noqa: F821
            if not (value >= 0.0 and value <= 1.0):
                raise ValueError(f"point_id {pid}: {name} must be a number from 0 to 1, "
                                 f"not {float(value)}")
    if not (reinstate_window >= 0 and reinstate_window % 1 == 0):    # noqa: F821
        raise ValueError(f"point_id {pid}: reinstate_window must be a whole number of "
                         f"years, 0 or more, not {reinstate_window}")  # noqa: F821
    lags = min(reinstate_window_m(), max(duration_mth_init(), 0))
    held = int(data.lapse_pool_count().get(pid, 0))                  # noqa: F821
    last = int(data.lapse_pool_last().get(pid, 0))                   # noqa: F821
    if held != lags or last != lags:
        raise ValueError(
            f"point_id {pid}: lapse_pool_sec.csv holds {held} lags, its last {last}, where "
            f"a point in force {max(duration_mth_init(), 0)} months holds one for each of "
            f"its last {lags}, min(reinstate_window_m(), duration_mth), lags 1 to {lags}")
    return n


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow: every opening-state column is per policy in force, or a share.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 130 for the anchor cell in force in its
    second term, 0 for a point issued at the valuation date, and -13 for one to be issued
    13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock
    takes from the model point.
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
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion: the count, the waived share
    and the premium-level residual open there, from the opening state, and none reads a
    month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero, and no count cell
    evaluates a rate there: no table is read at a policy year, an attained age or a term
    the policy does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


def duration(t):
    """The number of **completed** policy years at the start of month t,
    ``duration_mth(t) // 12``.

    The bridge between the policy clock and every contractual schedule in the product,
    all of which are quoted in years: the 保険期間 ``n``, the renewal ceiling, the
    ``policy_year`` column of ``lapse_table.csv`` and the attained age the mortality table
    is read at.  Negative before issue.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``1 + duration(t)``.

    The **1-based** label, and the key into ``lapse_table.csv``, whose ``policy_year``
    column is 1-based for the same reason.  It is 0 or less before issue, where nothing
    reads a table by it.
    """
    return 1 + duration(t)


def age(t):
    """x + duration(t): the attained age (満年齢) at the start of month t.

    Steps once a policy anniversary, on the policy clock, as the table is graduated by
    整数年齢.
    """
    return age_at_entry() + duration(t)


def term_index(t):
    """k: the term index — 1 in the original 保険期間, 2 after the first 更新, and so on.

    ``1 + floor(duration(t) / n)`` on a 年満了 point; 1 on a 歳満了 one, which never
    renews [S1].  ``k`` is a contractual, **1-based** label on the policy clock, so a point
    in force in its second term is in term 2 at ``t = 0``.  0 outside cover, where the
    policy has no term.
    """
    if not is_active(t):
        return 0
    if term_type() != "nen":
        return 1
    return 1 + duration(t) // policy_term()


def term_months():
    """12 n: the length of a full 保険期間 in policy months.

    A 保険期間 *ends* in the month where ``(duration_mth(t) + 1) % term_months() == 0``,
    and that is the only month :func:`decline_rate` can be non-zero in; a term *starts*
    where ``duration_mth(t) % term_months() == 0``.
    """
    return 12 * policy_term()


def term_start_age(k):
    """x_k: the attained age at which term k starts, ``x + (k - 1) n``."""
    if term_type() != "nen":
        return age_at_entry()
    return age_at_entry() + (k - 1) * policy_term()


def term_len(k):
    """m_k: the length of term k in years, ``min(n, w_r - x_k)``.

    Truncation at the ceiling shortens the **term**, not the horizon: a renewal that
    would carry the policy past attained age 80 renews as an 80歳満了 term instead
    [S1][S2][S8].
    """
    if term_type() != "nen":
        return policy_term()
    return min(policy_term(), renew_ceiling() - term_start_age(k))


def omega_age():
    """The highest attained age the shipped mortality table carries.

    ``Data.mort_age_last()``, which checks the table first and holds every sex to the same
    ages, so that it is :mod:`~.Term_JP_S`'s highest age of the point's sex.  Used only to
    keep the optional age-basis shift from reading past the end of the table.
    """
    return int(data.mort_age_last())                                 # noqa: F821


def mort_rate_at_age(x):
    """The **table** mortality rate at attained age x, unadjusted.

    A **[std]** proxy for 生保標準生命表2018（死亡保険用）[REG-R18][R4], with its valuation
    margin still in it and 高度障害 included [REG-R20].  ``Data.mort_age_first`` and
    ``Data.mort_age_last`` check the table first, and an age outside them is refused,
    naming the point and the age, where :mod:`~.Term_JP_S`'s lookup raised ``KeyError``.
    """
    a = int(x)
    if a < data.mort_age_first() or a > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {a}")                                 # noqa: F821
    return float(data.mort_table().loc[(sex(), a), "mort_rate"])     # noqa: F821


def mort_table_mean(x, m):
    """qbar(x, m): the mean **table** rate over ages x .. x + m - 1.

    The shape parameter of the **[std]** premium extension, built on the table rate
    rather than on :func:`mort_rate`: a premium scale is not a best-estimate quantity.
    """
    return sum(mort_rate_at_age(a) for a in range(int(x), int(x) + int(m))) / float(m)


def mort_rate_base(t):
    """The table rate at the attained age of month t, before the margin removal.

    An **annual** rate, read at ``age(t)``, optionally shifted to ``sqrt(q_x q_(x+1))``
    when ``mort_age_shift`` is set, the correction for reading a 保険年齢 table
    [REG-R20] at 満年齢 [S1].  0 outside cover, where ``age(t)`` is not an age the policy
    reaches in force.
    """
    if not is_active(t):
        return 0.0
    q = mort_rate_at_age(age(t))
    if not mort_age_shift:                                           # noqa: F821
        return q
    return (q * mort_rate_at_age(min(age(t) + 1, omega_age()))) ** 0.5


def cohort_frac_init():
    """l at the valuation instant: the share of the issued cohort still in force.

    :mod:`~.Term_JP_S`'s count entering the month a point is valued at, on its one policy
    issued, which its selective lapsation compares with ``sel_lapse_ref``: what a point in
    force carries so that the loading reads the proportion of the *original* block that has
    left, not of the block in force at the valuation date.  1 on a point not yet in force,
    which ``Data`` requires.  Read from the model point.
    """
    return float(model_point()["cohort_frac_init"])


def cohort_frac(t):
    """The share of the issued cohort in force at the start of month t: l(t) per policy
    issued.

    :mod:`~.Term_JP_S`'s count ``l(t)`` on its one policy issued, which its selective
    lapsation reads, here a chain of its own that holds no count: at :func:`t_entry` it is
    :func:`cohort_frac_init`, the share in force at the valuation date, 1 on a point issued
    at or after it; then the notes' roll-forward, ``l(t+1) = l(t)(1 - q_m)(1 - w_m)(1 - d)``
    plus the month's reinstatements out of the pool, ``rho_m`` times
    :func:`cohort_pool_frac`, the pool per policy issued: :mod:`~.Term_JP_S`'s own products
    in its own order, so that on a point issued at the valuation date it is
    :mod:`~.Term_JP_S`'s ``pols_if`` to the last bit.  Held so, and not as the count over
    ``policy_count()``, the share is the same floats whatever the count, so that a count
    scaled moves no per-policy value, the mortality it loads among them, and a point that
    counts no policy loads its mortality as one that counts one.  One cell a month, as the
    count's chain is.  0 before :func:`t_entry` and after ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    return (cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)) * (1.0 - decline_rate(t - 1))
            + cohort_pool_frac(t - 1) * reinstate_rate_mth())


def cohort_pool_frac(t):
    """The 復活 pool per policy issued at the start of month t: lap(t) per policy issued.

    :func:`pols_lapse_pool`'s sum on :func:`cohort_frac` rather than on the count: the
    opening pool's vintages, :func:`lapse_pool_init` per policy in force at the valuation
    date, times :func:`cohort_frac_init`, the policies in force then per policy issued,
    carried on at ``(1 - rho_m)^t``; then the lapses of each month on the books still in
    the window, ``l(s)(1 - q_m(s)) w_m(s)``, :mod:`~.Term_JP_S`'s ``pols_lapse`` in its own
    order, carried on at ``(1 - rho_m)^(t - 1 - s)``.  It holds no count, and is what
    :func:`cohort_frac` takes its reinstatements from.  0 before :func:`t_entry` and after
    ``proj_len()``.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    rho = reinstate_rate_mth()
    w = reinstate_window_m()
    held = 0.0
    lags = min(w, max(duration_mth_init(), 0))
    for k in range(min(w - t, lags), 0, -1):
        held = held + lapse_pool_init(k) * cohort_frac_init() * (1.0 - rho) ** t
    return held + sum(cohort_frac(s) * (1.0 - mort_rate_mth(s)) * lapse_rate_mth(s)
                      * (1.0 - rho) ** (t - 1 - s)
                      for s in range(max(t_entry(), t - w), t))


def sel_lapse_factor(t):
    """The selective-lapsation loading on mortality in month t **[std]**.

    ``1 + lambda max(0, 1 - l(t)/l_ref)``, with ``l(t)`` the share of the issued cohort in
    force, :func:`cohort_frac`, and ``l_ref = sel_lapse_ref = 1.0`` **[std]** the cohort
    at issue, so the loading is driven by the proportion of the *original* block that has
    left, on a point in force as on one issued now.  Off in the base run
    (``sel_lapse_lambda = 0``), where it returns 1 in every month.  The ``max`` is written
    value first, ``max(1 - l/l_ref, 0.0)``, so that a NaN stays NaN, where
    :mod:`~.Term_JP_S`'s ``max(0.0, ...)`` would read it as 0; the value is a float, and
    ``1 - l/l_ref`` is never ``-0.0``, so the order changes no number.
    """
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        1.0 - cohort_frac(t) / sel_lapse_ref, 0.0)                   # noqa: F821


def mort_rate(t):
    """q(t): the **annual** best-estimate death-and-高度障害 rate in month t.

    ``mort_be_factor`` times the table rate, then the selective-lapsation loading, capped
    at 1 with the bound second, ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN
    where ``min(1.0, q)`` would read it as certain death: :mod:`~.Term_JP_S`'s cap, and no
    departure.  :func:`mort_rate_mth` is the decrement actually applied to the month.
    ``mort_be_factor = 0.80`` **[std]** is the model's largest single lever.
    """
    return min(mort_be_factor * mort_rate_base(t)                    # noqa: F821
               * sel_lapse_factor(t), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly death-and-高度障害 decrement, ``1 - (1 - q(t))^(1/12)`` **[std]**.

    The **effective** convention: twelve months of it compound back to exactly the annual
    rate.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate(t):
    """w(t): the **annual** ordinary lapse rate of the policy year containing month t
    **[std]**.

    From ``lapse_table.csv``, keyed by the **contractual, 1-based** policy year and so read
    at :func:`policy_year` on the policy clock; policy years beyond the table take its last
    row, ``Data.lapse_last_year``, which checks the table first.  0 outside cover, where
    the month has no policy year: before issue :func:`policy_year` is 0 or less, where
    :mod:`~.Term_JP_S`'s lookup raised ``KeyError``.  A lapse pays nothing [S1][S4][S8].
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table().loc[y, "lapse_rate"])            # noqa: F821


def lapse_rate_mth(t):
    """w_m(t): the monthly ordinary lapse rate, ``1 - (1 - w(t))^(1/12)`` **[std]**.

    The same effective convention as :func:`mort_rate_mth`.  ``Data`` holds the table's
    rates to 0 to 1, outside which this has no real value.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def decline_rate(t):
    """d(t): the renewal-decline rate — non-zero **only** in a boundary month **[std]**.

    A proportion of survivors leave at each 更新 rather than accept the repriced contract.
    It is a one-off proportion of the survivors of the month the 保険期間 ends, not a rate
    per unit time, and is never converted to a monthly rate.  Non-zero where a 保険期間
    ends, ``(duration_mth(t) + 1) mod 12n = 0`` on the policy clock; zero on a 歳満了
    point, which never renews [S1], in the last covered month, ``duration_mth(t) =
    end_mth() - 1``, where the cover ends rather than renewing, and outside cover.

    The optional elasticity ``d = min(d_0 (P_a(k+1)/P_a(k))^beta, d_max)`` responds to the
    premium jump; ``decline_beta = 0`` in the base run gives the flat 15%.  On a point in
    force, the jump at the end of the term under way divides the renewed premium, at
    today's scale, by the premium of the term under way, :func:`premium_mth_pp_init`.  The
    cap is :mod:`~.Term_JP_S`'s, with its bound second, so a NaN jump stays NaN; a NaN
    bound it would lose, ``min(x, nan)`` being ``x``, so :func:`proj_len` refuses a
    ``decline_max`` that is not a finite number from 0 to 1 on every 年満了 point, before
    this is read.
    """
    if term_type() != "nen" or not is_active(t):
        return 0.0
    if ((duration_mth(t) + 1) % term_months() != 0
            or duration_mth(t) >= end_mth() - 1):
        return 0.0
    jump = prem_pp(t + 1) / prem_pp(t)
    return min(decline_base * jump ** decline_beta, decline_max)     # noqa: F821


def policy_fee_m():
    """f: the flat monthly element inside the premium, ¥248 [S2].

    A **premium** component, not an expense recovery.  Read from the ``is_anchor`` row of
    the matching sex, ``Data.prem_anchor_table``, which checks the premium table first.
    """
    return float(data.prem_anchor_table().loc[sex(), "policy_fee_m"])  # noqa: F821


def prem_rate_m_k(k):
    """r(sex, x_k, m_k): the marginal monthly rate per ¥5,000,000 of cover of term k.

    At today's scale: the published cell where one exists [S2], and otherwise the
    **[std]** extension off the ``is_anchor`` row of the matching sex,
    ``r(sex, x, m) = r_anchor * qbar(x, m) / qbar(x_a, m_a)``.  :mod:`~.Term_JP_S`'s
    ``prem_rate_m`` keyed by the term rather than the month, so that a term can be priced
    without a month passed as ``t``.  It asks ``Data.prem_anchor_table`` first, which
    checks the premium table, before it reads a cell of it.
    """
    anchor = data.prem_anchor_table().loc[sex()]                     # noqa: F821
    x_k, m_k = term_start_age(k), term_len(k)
    tbl = data.prem_rate_table()                                     # noqa: F821
    key = (sex(), int(x_k), int(m_k))
    if key in tbl.index:
        return float(tbl.loc[key, "rate_per_5m"])
    return (float(anchor["rate_per_5m"])
            * mort_table_mean(x_k, m_k)
            / mort_table_mean(int(anchor["issue_age"]), int(anchor["term_y"])))


def prem_rate_m(t):
    """r(sex, x_k, m_k): the marginal monthly rate per ¥5,000,000 of cover in month t.

    :func:`prem_rate_m_k` of the term under way, at today's scale, as
    :mod:`~.Term_JP_S` reads it; 0 outside cover, where the policy has no term (on the
    ceiling, :mod:`~.Term_JP_S`'s ``prem_rate_m(proj_len())`` divides by zero).  In the
    months of the term under way at the valuation date that began before it, the premium
    the point pays is the column's, :func:`premium_mth_pp_init`, and this is the rate
    today's scale gives that term, which no formula reads there.
    """
    if not is_active(t):
        return 0.0
    return prem_rate_m_k(term_index(t))


def premium_mth_pp_k(k):
    """P_m(k): the monthly premium per policy of term k at today's scale, in whole yen.

    ``f + r(sex, x_k, m_k) SA / 5,000,000``, rounded half up to the yen [S2][S9][S10]:
    :mod:`~.Term_JP_S`'s ``premium_mth_pp`` keyed by the term.  Every term that starts
    from the valuation date on is priced at it, the first term of a point issued then
    among them, which :func:`comm_init_pp` reads.
    """
    return float(int(policy_fee_m()
                     + prem_rate_m_k(k) * sum_assured() / 5000000.0 + 0.5))


def premium_mth_pp_init():
    """P_m at the valuation instant: the monthly premium of the 保険期間 under way.

    History, in whole yen: fixed when that term began, at the scale then in force — at
    issue for the first term and for every 歳満了 point, at the 更新 for a renewed term —
    and rate cards are repriced, so it is read from the model point, never recomputed from
    today's ``prem_rate_table.csv`` and ``mort_table.csv`` as :mod:`~.Term_JP_S` would.  It
    takes DIA's frozen-weight shape: ``Data`` holds it present exactly where it is read,
    on a point in force whose term under way began before the valuation month
    (:func:`premium_held`), and blank on every other point, whose term under way, if any,
    starts at the valuation date or later and is priced at today's scale.  ``Data`` holds
    it above 0, since every premium holds the ¥248 policy fee [S2], and the decline at the
    end of the term divides by it (:func:`decline_rate`).
    """
    return float(model_point()["premium_mth_pp_init"])


def premium_held(t):
    """Whether month t's premium is :func:`premium_mth_pp_init`, the column's.

    True in the months of the 保険期間 under way at the valuation date, where that term
    began before the valuation month: on a point in force, ``duration_mth_init() > 0``,
    not valued in a term's first month, ``duration_mth_init() % term_months() != 0``, and
    in a month of that term, ``term_index(t) == term_index(0)``.  False on a point issued
    at or after the valuation date, in a term's first month, which is month 0's 更新 at
    today's scale, in every later term, and outside cover.
    """
    d = duration_mth_init()
    if d <= 0 or d % term_months() == 0:
        return False
    return bool(term_index(t) == term_index(0))


def premium_mth_pp(t):
    """P_m: the monthly premium per policy in month t, in whole yen.

    The premium of the 保険期間 under way: :func:`premium_mth_pp_init`, history, in the
    months of the term under way at the valuation date that began before it
    (:func:`premium_held`), and otherwise :func:`premium_mth_pp_k` of the month's term, at
    today's scale.  Level within a 保険期間 and recomputed at each 更新 on attained age
    [S1][S4][S8][S12].  0 outside cover.  On the anchor cell issued at the valuation date
    this reproduces the published ¥974: ``248 + 2 x 363``.
    """
    if not is_active(t):
        return 0.0
    if premium_held(t):
        return premium_mth_pp_init()
    return premium_mth_pp_k(term_index(t))


def prem_mode_months():
    """The number of months between premium payments: 1, 6 or 12 [S1].

    月払 pays every month, 半年払 every sixth and 年払 every twelfth, on the issue clock.
    Mode discounts are insurer-set and unpublished [S1][S7][S9][S14], so a 年払 policy pays
    ``12 P_m`` once rather than a discounted annual premium **[std]**.
    """
    mode = premium_mode()
    if mode == "monthly":
        return 1
    if mode == "semiannual":
        return 6
    if mode == "annual":
        return 12
    raise ValueError("invalid premium_mode")


def prem_due_pp(t):
    """The premium falling due per paying policy at the start of month t.

    ``P_m`` every month on 月払; ``prem_mode_months()`` months' premium in the policy
    months that are a whole number of payment periods from issue,
    ``duration_mth(t) % prem_mode_months() == 0``, and nothing in between on 半年払 and
    年払: the payment clock runs from **issue**, as in :mod:`~.Term_JP_S`, so a point
    valued between payments pays its next premium where its period next starts.  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    p = prem_mode_months()
    return premium_mth_pp(t) * p if duration_mth(t) % p == 0 else 0.0


def prem_pp(t):
    """P_a: the annualized gross premium per policy in month t, ``12 P_m``.

    **Not a cash flow on this grid** — :func:`prem_due_pp` is — but the pricing quantity
    the contract is repriced on and the base the commission scale is quoted against.
    """
    return 12.0 * premium_mth_pp(t)


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the count carried in from month t - 1, plus month t's
    new business, before month t's decrements.  On a point issued at ``t = 0`` that is
    exactly :mod:`~.Term_JP_S`'s ``pols_if``.  It is continuous across a renewal boundary.
    At ``t = proj_len()`` it is the survivors whose cover expires at the end of the frame,
    as :mod:`~.Term_JP_S`'s is; 0 before issue and after that.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``"BEF_NB"``
        The count carried in from month t - 1, before month t's new business: the
        survivors of month t - 1's deaths, lapses and declines, out of month t - 1's
        ``"BEF_DECR"`` count, plus month t - 1's 復活 reinstatements, as
        :mod:`~.Term_JP_S`'s ``pols_if`` adds them.  At :func:`t_entry`, the first month
        on the books, it is :func:`pols_if_init` (0 for a point issued at or after the
        valuation date), and the recursion reads no earlier month.  It runs to ``t =
        proj_len()``, where it is the survivors whose cover expires, and is 0 before
        ``t_entry()`` and after ``proj_len()``.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the count that weights month t,
        which :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after deaths, before ordinary lapse.

    ``"BEF_DECLINE"``
        after ordinary lapse, before the renewal decline.

    ``"AFT_DECR"``
        after all three decrements — the end-of-month state, before any 復活
        reinstatement is added back.

    The last three are 0 outside cover, before any rate is read.  ``"BEF_NB"`` forms
    month t - 1's ``"BEF_DECR"`` count itself, as ``"BEF_NB"`` plus :func:`pols_new_biz`
    at t - 1, and takes it through the three decrements in one product, in
    :mod:`~.Term_JP_S`'s order, rather than calling for them: the same products in the same
    order, so the same numbers, and the chain of calls from month t back to
    :func:`t_entry` is one cell a month, where :mod:`~.Term_JP_S`'s ``pols_if`` chain runs
    four.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, "BEF_NB") + pols_new_biz(t - 1))
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                * (1.0 - decline_rate(t - 1)) + pols_reinstate(t - 1))
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == "BEF_DECLINE":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
    if timing == "AFT_DECR":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_DECLINE") * (1.0 - decline_rate(t))
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t) = l(t) q_m(t): expected death and 高度障害 claims in month t.

    One decrement covering both [REG-R20][S1][S8].  Zero outside cover, before any rate is
    read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECR") * mort_rate_mth(t)


def pols_lapse(t):
    """Ordinary lapses at the end of month t, from the survivors of mortality.

    Pays nothing; with or without the 復活 module these lives flow into
    :func:`pols_lapse_pool`.  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * lapse_rate_mth(t)


def pols_decline(t):
    """Renewal declines at the end of a boundary month, after ordinary lapse.

    Zero in every month that is not the last month of a 保険期間, on a 歳満了 point and
    outside cover.  Nothing is paid.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECLINE") * decline_rate(t)


def reinstate_rate_eff():
    """rho: the 復活 reinstatement rate actually applied — zero unless the module is on.

    With the module off the pool still tracks the lapsed-but-reinstatable population, and
    nothing is reinstated out of it.
    """
    return reinstate_rate if reinstatement() else 0.0                # noqa: F821


def reinstate_window_m():
    """W: the 復活 window in policy **months**, ``12 reinstate_window``.

    Three years [S1], 36 months.  It is also the number of lags a point in force carries
    in ``lapse_pool_sec.csv``, up to its months in force, which :func:`proj_len` checks.
    ``int`` of the Reference, so that a whole number of years written as a float, 3.0,
    counts the months a ``range`` takes; :func:`proj_len` refuses a window that is not a
    whole number of years first.
    """
    return 12 * int(reinstate_window)                                # noqa: F821


def lapse_pool_init(k):
    """Pool vintage k at the valuation instant: the lives of the lapses of the policy
    month ``k`` months before the valuation date still in the 復活 window, per policy in
    force.

    :mod:`~.Term_JP_S`'s pool at the start of the month a point is valued at holds each
    month's lapses, ``L``, less the reinstatements made out of them since, at the rates of
    those months: vintage ``k`` holds ``L(d - k)(1 - rho_m)^(k - 1)``, for ``k`` from 1 to
    ``min(W, d)``, ``d`` the months in force.  Measured at the instant, not at incidence,
    so that a reinstatement rate changed at the valuation date reaches back over no month
    already run.  History, read from the companion ``lapse_pool_sec.csv``, keyed
    ``(point_id, lag)``, carried on every point in force with the module on or off, since
    :mod:`~.Term_JP_S` tracks the pool either way.

    ``Data.lapse_pool`` at this point and lag ``k``, after :func:`proj_len`, which refuses a
    point whose pool does not hold exactly the lags it reads, naming it.
    """
    proj_len()
    return float(data.lapse_pool().loc[(point_id, k), "lapse_pool_init"])  # noqa: F821


def pols_lapse_pool(t):
    """lap(t): lapsed lives still inside the three-year 復活 window at the start of month t.

    A **stock**, where :func:`pols_lapse` is the flow into it, tracked by vintage because
    the window runs from each life's own 失効::

        lap(t) = sum over vintages s in the window of pols_lapse(s) (1 - rho_m)^(t - 1 - s)

    with ``W = reinstate_window_m() = 36`` months [S1].  The vintages are of two kinds.
    Those of the months on the books from :func:`t_entry`, ``s`` from
    ``max(t_entry(), t - W)`` to ``t - 1``, are :mod:`~.Term_JP_S`'s sum.  Those that lapsed
    before the valuation date are the opening pool: vintage ``k``, :func:`lapse_pool_init`,
    on the count in force at the valuation date, carried on at ``(1 - rho_m)^t``, while it
    is in the window, ``k <= W - t``; summed first, oldest first, as :mod:`~.Term_JP_S`'s
    sum takes its vintages, so that on a point issued at or after the valuation date, which
    has none, this is :mod:`~.Term_JP_S`'s sum itself.  Renewal declines never enter it.
    Defined to ``t = proj_len()``, which the pool's roll-forward reads; 0 before
    ``t_entry()`` and after that.
    """
    if t < t_entry() or duration_mth(t) > end_mth():
        return 0.0
    rho = reinstate_rate_mth()
    w = reinstate_window_m()
    held = 0.0
    lags = min(w, max(duration_mth_init(), 0))
    for k in range(min(w - t, lags), 0, -1):
        held = held + lapse_pool_init(k) * pols_if_init() * (1.0 - rho) ** t
    return held + sum(pols_lapse(s) * (1.0 - rho) ** (t - 1 - s)
                      for s in range(max(t_entry(), t - w), t))


def reinstate_rate_mth():
    """rho_m: the monthly reinstatement rate, ``1 - (1 - rho)^(1/12)`` **[std]**.

    Zero unless the module is on.  :func:`proj_len` holds ``reinstate_rate`` to 0 to 1 on
    a reinstatement point, outside which this has no real value.
    """
    return 1.0 - (1.0 - reinstate_rate_eff()) ** (1.0 / 12.0)


def pols_reinstate(t):
    """Reinstatements out of the pool into ``pols_if(t + 1)``: ``lap(t) rho_m``.

    復活 is available for three years against arrears at 年6% compound [S1], on evidence
    of health [S8]; the arrears are not monetized.  Zero in the base run, and outside
    cover, where there is no contract to reinstate into.
    """
    if not is_active(t):
        return 0.0
    return pols_lapse_pool(t) * reinstate_rate_mth()


def pols_lapse_expire(t):
    """Lives leaving the pool in month t because their three-year window has run out.

    The vintage that lapsed ``W`` months before month t, net of the reinstatements taken
    out of it along the way: :mod:`~.Term_JP_S`'s ``pols_lapse(t - W) (1 - rho_m)^W`` where
    that month is on the books, from :func:`t_entry`; where it is before the valuation
    date, the opening pool's vintage ``k = W - t``, ``lapse_pool_init(k) pols_if_init()
    (1 - rho_m)^(t + 1)``, the same lives carried on from the valuation instant; and zero
    where the vintage would predate issue.
    """
    w = reinstate_window_m()
    s = t - w
    rho = reinstate_rate_mth()
    if s >= t_entry():
        return pols_lapse(s) * (1.0 - rho) ** w
    k = w - t
    if 1 <= k <= min(w, max(duration_mth_init(), 0)):
        return lapse_pool_init(k) * pols_if_init() * (1.0 - rho) ** (t + 1)
    return 0.0


def wop_inc_rate_mth():
    """The monthly 別表4 waiver incidence, ``1 - (1 - wop_inc_rate)^(1/12)`` **[std]**.

    :mod:`~.Term_JP_S`'s formula, uncapped: on a waiver point :func:`proj_len` refuses a
    ``wop_inc_rate`` outside 0 to 1, below which this is negative and past which it has no
    real value.
    """
    return 1.0 - (1.0 - wop_inc_rate) ** (1.0 / 12.0)                # noqa: F821


def wop_rec_rate_mth():
    """The monthly recovery rate out of the waiver state **[std]**; zero in every run.

    :mod:`~.Term_JP_S`'s formula, uncapped, and refused outside 0 to 1 as
    :func:`wop_inc_rate_mth`'s rate is.
    """
    return 1.0 - (1.0 - wop_rec_rate) ** (1.0 / 12.0)                # noqa: F821


def wop_waived_frac_init():
    """u at the valuation instant: the share of the policies in force whose premium is
    waived.

    :func:`wop_waived_frac`'s value entering month 0, read from the model point.  The
    180-day test sits in the trigger, so there is no deferral and no pipeline: a life that
    meets the trigger is waived from the next month.  0 on a point not yet in force or
    without the waiver, which ``Data`` requires.
    """
    return float(model_point()["wop_waived_frac_init"])


def wop_waived_frac(t):
    """The fraction of in-force policies with premiums waived at the start of month t.

    A two-state incidence chain **[std]**, ``u(t+1) = u(t)(1 - rec_m) + (1 - u(t))
    inc_m``, stepping once a **month**, from :func:`wop_waived_frac_init` at
    :func:`t_entry`, 0 on a point issued at or after the valuation date.  The trigger is an
    **accident** producing a 別表4 state within 180 days [S1][S8][S12][S14], a lower bar
    than the 別表3 test for 高度障害, so this incidence is **not** the 高度障害 incidence.
    ``wop_inc_rate = 0.0008`` is an **arbitrary placeholder**.  At rates from 0 to 1, which
    :func:`proj_len` holds them to, and from an opening share ``Data`` holds to 0 to 1,
    the share stays from 0 to 1.  Zero unless the module is on, and outside cover.
    """
    if not wop() or not is_active(t):
        return 0.0
    if t == t_entry():
        return wop_waived_frac_init()
    u = wop_waived_frac(t - 1)
    return u * (1.0 - wop_rec_rate_mth()) + (1.0 - u) * wop_inc_rate_mth()


def pols_waived(t):
    """In-force policies whose premiums are waived in month t; zero in the base run and
    outside cover."""
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECR") * wop_waived_frac(t)


def pols_payer(t):
    """In-force policies actually paying premium in month t.

    ``l(t)`` less the waived fraction.  Equal to :func:`pols_if` unless the
    保険料の払込の免除 module is on.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECR") - pols_waived(t)


def ln_cap_binds():
    """Whether the リビング・ニーズ特約 cap would **reduce** a single-contract payment.

    ``sum_assured() > ln_cap``, a **strict** inequality, and False on every shipped model
    point: the ¥30,000,000 cap is per **insured** [S1][S7][S8][S12], exactly reached at the
    composite's ceiling and never reducing anything.  :func:`proj_len` refuses a
    living-needs point where it is True.
    """
    return bool(sum_assured() > ln_cap)                              # noqa: F821


def ln_amount():
    """A: the accelerated amount under リビング・ニーズ特約, ``min(SA, cap)``.

    Zero unless the module is on.  A **partial** acceleration is out of scope and is
    rejected by name, here as in :mod:`~.Term_JP_S`, and by :func:`proj_len` before any
    projection reaches it.
    """
    if not living_needs():
        return 0.0
    if ln_cap_binds():
        raise ValueError(
            "partial acceleration is out of scope: sum_assured exceeds ln_cap, "
            "which leaves a reduced contract in force at a reduced premium")
    return sum_assured()


def ln_available(t):
    """Whether an acceleration can be claimed in month t.

    The rider is barred within **one year** of a non-renewable expiry [S1][S7][S8], the
    last twelve months of cover, ``duration_mth(t) >= end_mth() - 12`` on the policy
    clock, and outside cover.  :func:`proj_len` refuses the module on a 年満了 point under
    ``current_term``, where the frame's end is not a non-renewable expiry.
    """
    return bool(living_needs() and is_active(t)
                and duration_mth(t) < end_mth() - 12)


def ln_share(t):
    """a(t): the share of the month's decrement arriving as an acceleration **[std]**.

    A split of the existing death-and-高度障害 decrement, not an additional incidence.
    ``ln_take_up = 0.10`` is an **arbitrary placeholder**, which :func:`proj_len` holds to
    0 to 1 on a living-needs point: below 0 the death claims would pass the sum assured.
    """
    return ln_take_up if ln_available(t) else 0.0                    # noqa: F821


def ln_payout_pp(t):
    """The リビング・ニーズ特約 payment per accelerated claim in month t.

    ``A - A i_ln / 2 - six months' premiums on A`` [S1][S7][S8][S12], the premium element
    the month's premium, the column's in the term under way at the valuation date, pro-rated
    by ``A / SA`` **[std]**.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    a = ln_amount()
    if a <= 0.0:
        return 0.0
    return (a * (1.0 - ln_interest_rate * 0.5)                       # noqa: F821
            - 6.0 * premium_mth_pp(t) * a / sum_assured())


def premiums(t):
    """Premium income at the start of month t, an inflow.

    :func:`prem_due_pp` — the instalment the mode makes fall in this month — on the
    policies actually paying, :func:`pols_payer`.
    """
    return prem_due_pp(t) * pols_payer(t)


def claims(t, kind=None):
    """Benefit outgo at the end of month t, by kind; the total when kind is omitted.

    ``"DEATH"``
        the sum assured on the month's death and 高度障害 claims,
        ``SA (1 - a(t)) D(t)``.

    ``"LIVING_NEEDS"``
        the discounted リビング・ニーズ特約 acceleration on the share ``a(t)``
        of the same decrement.  Zero in the base run.

    ``"LAPSE"``
        zero, always: there is no 解約返戻金 and no paid-up value at any
        duration [S1][S4][S6][S8][S9][S10][S13][S14].

    :mod:`~.Term_JP_S`'s cell, unchanged.
    """
    if kind is None:
        return sum(claims(t, k) for k in ("DEATH", "LIVING_NEEDS", "LAPSE"))
    if kind == "DEATH":
        return sum_assured() * (1.0 - ln_share(t)) * pols_death(t)
    if kind == "LIVING_NEEDS":
        return ln_payout_pp(t) * ln_share(t) * pols_death(t)
    if kind == "LAPSE":
        return 0.0
    raise ValueError("invalid kind")


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's claims **[std]**.

    ¥30,000 per claim, uninflated, on the whole decrement.
    """
    return expense_claim * pols_death(t)                             # noqa: F821


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date yen, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date, in annual steps as :mod:`~.Term_JP_S`'s does.  :mod:`~.Term_JP_S` inflates from
    issue, ``(1 + pi)^(policy_year(t) - 1)``; on a point issued at ``t = 0`` the two are
    the same.
    """
    return (1.0 + inflation_rate) ** (t // 12)                       # noqa: F821


def expenses(t):
    """E0 and e_m(t): acquisition and inflating maintenance expense in month t **[std]**.

    ¥15,000 per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month,
    never for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.Term_JP_S` charges it on the count at ``t = 0``,
    which on a point issued then is the count issued.  Then ¥4,000 per policy per year,
    ``4,000 / 12`` a month, inflating on the valuation clock, both at the start of the
    month.  No acquisition expense is charged at a 更新.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_acq * pols_new_biz(t)                            # noqa: F821
            + (expense_maint / 12.0 * inflation_factor(t)            # noqa: F821
               * pols_if_at(t, "BEF_DECR")))


def comm_init_pp():
    """c0: initial commission per policy issued **[std]**, 50% of the first year's P_a.

    ``comm_init_rate * 12 P_m(1)``: the first term's premium at today's scale,
    :func:`premium_mth_pp_k` of term 1, which is what a policy issued at or after the
    valuation date pays, where :mod:`~.Term_JP_S` read ``prem_pp(0)``, the premium of
    policy month 0 passed as ``t``.  Charged on new business alone, through
    :func:`pols_new_biz`, and never clawed back, so a point in force needs no record of
    what it paid.
    """
    return comm_init_rate * (12.0 * premium_mth_pp_k(1))             # noqa: F821


def comm_new_term(t):
    """Commission paid at a 更新 **[std]**; zero in the base run.

    Set ``comm_new_term_rate`` to switch it on; it then falls in the first **month** of each
    term after the first, ``duration_mth(t) = (k - 1) 12n`` on the policy clock, charged
    on the annualized premium ``P_a`` of the renewed term.  On a point valued in the first
    month of a renewed term it falls at ``t = 0``, month 0's 更新.  Zero outside cover.
    """
    if comm_new_term_rate <= 0.0 or not is_active(t) or term_index(t) <= 1:  # noqa: F821
        return 0.0
    if duration_mth(t) != (term_index(t) - 1) * term_months():
        return 0.0
    return comm_new_term_rate * prem_pp(t) * pols_if_at(             # noqa: F821
        t, "BEF_DECR")


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission on the policies issued in the month,
    ``comm_init_pp() * pols_new_biz(t)``, then 5% of premium income from the second policy
    year, ``duration_mth(t) >= 12`` on the policy clock, plus any commission at a 更新
    (off in the base run).  No clawback is modelled: the notes record no Japanese clawback
    evidence.
    """
    init = comm_init_pp() * pols_new_biz(t)
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew + comm_new_term(t)


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less claims, claim expense, maintenance and acquisition expense and
    commission; lapse and the renewal decline act only through :func:`pols_if`.
    """
    return (premiums(t) - claims(t) - claim_expenses(t)
            - expenses(t) - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1) - D(t) - lapses - declines + reinstatements``, the notes' identity,
    where ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, "BEF_NB")``, which is no part of month t's movement: a point issued
    in month t + 1 would otherwise appear to gain lives in month t from nowhere.  On a
    point issued at the valuation date it is :mod:`~.Term_JP_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB") - pols_death(t)
            - pols_lapse(t) - pols_decline(t) + pols_reinstate(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    No argument, one bool over all t.  The tolerance is ``roll_fwd_tol`` times
    ``max(policy_count(), 1)``, since the residual accumulates rounding on that many
    policies; at one policy or fewer it is :mod:`~.Term_JP_S`'s.
    """
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_lapse_pool_resid(t):
    """The 復活 pool roll-forward residual in month t; zero everywhere.

    ``lap(t) - lap(t+1) - reinstatements - window expiries + lapses``, closing with the
    module off as well as on, and over the opening vintages as over the frame's.
    """
    return (pols_lapse_pool(t) - pols_lapse_pool(t + 1)
            - pols_reinstate(t) - pols_lapse_expire(t) + pols_lapse(t))


def check_lapse_pool():
    """True when the 復活 pool ledger closes in every month of the frame, to
    ``roll_fwd_tol`` times ``max(policy_count(), 1)``."""
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_lapse_pool_resid(t)) <= tol for t in range(proj_len()))


def check_pols_payer_resid(t):
    """The premium-paying population residual in month t; zero everywhere.

    ``l(t) - payers - waived``.
    """
    return pols_if_at(t, "BEF_DECR") - pols_payer(t) - pols_waived(t)


def check_pols_payer():
    """True when payers and waived lives partition the in-force in every month of the
    frame, to ``roll_fwd_tol`` times ``max(policy_count(), 1)``."""
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_payer_resid(t)) <= tol for t in range(proj_len()))


def check_prem_level_resid(t):
    """The premium-level residual in month t; zero everywhere.

    ``P_a(t) - P_a(t-1)`` inside a 保険期間, and zero by definition in the first month of a
    term and in the first month on the books, :func:`t_entry`, which reads no month before
    it.  On a point in force the term under way pays the column's premium throughout, and
    each later term today's.
    """
    if t <= t_entry() or term_index(t) != term_index(t - 1):
        return 0.0
    return prem_pp(t) - prem_pp(t - 1)


def check_prem_level():
    """True when the premium is level within every 保険期間 of the projection.

    A per-policy amount, so ``roll_fwd_tol`` unscaled, as in :mod:`~.Term_JP_S`.
    """
    return all(abs(check_prem_level_resid(t)) <= roll_fwd_tol      # noqa: F821
               for t in range(proj_len()))


def check_net_cf_resid(t):
    """The published cash flow statement's ledger residual in month t; zero.

    :func:`net_cf` less the sum of the **columns of** ``result_cf()``.  0 at and past
    ``proj_len()``, where ``result_cf()`` has no row, so that the cell answers in the month
    after the frame as every other cell of ``t`` does.
    """
    if t >= proj_len():
        return 0.0
    row = result_cf().loc[t]
    return float(row["net_cf"] - (
        row["premiums"] - row["claims_death"] - row["claims_living_needs"]
        - row["claims_lapse"] - row["claim_expenses"] - row["expenses"]
        - row["commissions"]))


def check_net_cf():
    """True when the published cash flow statement adds up in every month of the frame.

    Tested against ``cash_tol`` times ``max(policy_count(), 1)``: yen amounts on that many
    policies, re-read out of the ``result_cf()`` DataFrame; at one policy or fewer it is
    :mod:`~.Term_JP_S`'s tolerance.
    """
    tol = cash_tol * max(policy_count(), 1.0)                        # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


def result_cf():
    """Result table of cashflows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Term_JP_S`'s: ``pols_if`` is the count that weights
    every cash flow on the same row, ``net_cf`` carries the notes' own income-positive sign,
    and ``claims_lapse`` is a column of zeros by product design.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_living_needs": [claims(t, "LIVING_NEEDS") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts, decrement rates and the premium, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Term_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths, lapses and declines, plus its
    reinstatements and the new business of month ``t + 1``.  The rates, the term index
    and the premiums are 0 outside cover, where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_decline": [pols_decline(t) for t in ts],
            "pols_reinstate": [pols_reinstate(t) for t in ts],
            "pols_lapse_pool": [pols_lapse_pool(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "decline_rate": [decline_rate(t) if is_active(t) else 0.0 for t in ts],
            "term_index": [term_index(t) for t in ts],
            "prem_pp": [prem_pp(t) for t in ts],
            "prem_due_pp": [prem_due_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 20

issue_age_max = 65

term_y_min = 10

term_y_max = 10

renew_ceiling_max = 80

mort_be_factor = 0.8

mort_age_shift = False

sel_lapse_lambda = 0.0

sel_lapse_ref = 1.0

decline_base = 0.15

decline_beta = 0.0

decline_max = 0.5

expense_acq = 15000.0

expense_maint = 4000.0

expense_claim = 30000.0

inflation_rate = 0.01

comm_init_rate = 0.5

comm_renewal_rate = 0.05

comm_new_term_rate = 0.0

ln_cap = 30000000.0

ln_interest_rate = 0.02

ln_take_up = 0.1

wop_inc_rate = 0.0008

wop_rec_rate = 0.0

reinstate_rate = 0.1

reinstate_window = 3

roll_fwd_tol = 1e-12

cash_tol = 1e-8

pd = ("Module", "pandas")
