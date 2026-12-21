# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Medical_KR_SEC` model; holds all formulas.

The Space is parameterized by ``point_id``, as :mod:`~.Medical_KR_S`'s is:
``Projection[17]`` is an ItemSpace projecting model point 17, :mod:`~.Medical_KR_S`'s
anchor cell restated in force 65 months::

    >>> Projection[17].result_cf()          # one row per month from the valuation date
    >>> Projection[17].result_prem()        # the renewal ledger, by policy year
    >>> Projection.point_id = 8             # or switch the default

This is :mod:`~.Medical_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.4). A
formula of :mod:`~.Medical_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it rebuilt history from today's References and tables; every other formula
is :mod:`~.Medical_KR_S`'s own. ``products/indemnity_medical/model-sec.md`` lists the
rewritten cells with the reason for each.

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
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, which every limit, counter and renewal
runs on and resets at, the attained 만나이 ``age(t) = issue_age() + duration_mth(t) //
12``, the lapse curve, the renewal decline in the twelfth month of each policy year, the
utilisation band, the 무사고 할인's two-year lookback, the relativity's deferral to
``reld_start_year`` and the end of cover. :func:`end_mth` is :mod:`~.Medical_KR_S`'s frame
from issue on that clock, the policy month cover ends at.

One input reads the valuation clock instead: the **medical cost trend**,
``trend_ge(y) = (1 + med_trend_ge x trend_mult)^(y - entry_year())`` and ``trend_np(y)``,
its step kept at the policy anniversary, as the contract's annual mechanics need, and its
anniversaries counted from the valuation date, so that the tables are read as the
valuation date's cost level for every point alike (KRLIB-SEC-PLAN.md §6.4, *Decided* 1).
:func:`entry_year` is the policy year of the first month on the books: the year under way
or renewing at ``t = 0`` on a point in force, the first on a point issued at or after the
valuation date, on which the trend is :mod:`~.Medical_KR_S`'s. The re-rate of each
renewal, ``b = clip(g k, ±corridor)``, is a rate, not a level, and reads no clock.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Medical_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Medical_KR_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_kr.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``, the
count carried in from ``t - 1`` (``"BEF_NB"``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The recursion's base is :func:`t_entry`, the first month on the books, and
nothing is counted before issue: there every count, and so every cash flow, is zero.
:mod:`~.Medical_KR_S`'s five timings are kept, ``"BEF_DECR"``, ``"BEF_LAPSE"``,
``"BEF_SUSPEND"``, ``"BEF_RENEWAL"`` and ``"AFT_DECR"``, and ``"BEF_NB"`` is the one
running in force adds. Every survivor of the frame's last month leaves through
:func:`pols_maturity`, so the count carried into ``t = proj_len()``, the month after the
frame, is 0.0, as :mod:`~.Medical_KR_S`'s ``pols_if(proj_len())`` is; every flow and every
other count is zero there too (:func:`is_active`).

.. rubric:: The opening state

All of this contract's memory is in its premium: every limit and counter resets at the
계약해당일 and is applied to the year's expectation, so there is no benefit ledger to carry
(KRLIB-SEC-PLAN.md §6.4), the inverse of a fixed-benefit health contract's. A point in force
carries, beside its count, the renewal ledger of the **policy year in force entering the
valuation month**, the year of policy month ``duration_mth_init() - 1``,
:func:`policy_year_init`, each column :mod:`~.Medical_KR_S`'s value of that year, measured
at the valuation instant, the start of month 0, after month ``-1``'s renewal decline and
before any month-0 event:

* :func:`prem_ge_base_init` and :func:`prem_np_base_init`, the two priced units' 기준보험료
  a month, the premium path the renewal recursion re-rates from;
* :func:`band_share_1_init` to :func:`band_share_5_init`, the 요율 상대도 band mix, the
  shares of the contracts in each band, summing to 1;
* :func:`noclaim_share_init`, the share earning the 10% 무사고 할인;
* and, where read, :func:`claims_np_rated_init`, the rated 비급여 claim of a year that closed
  at the valuation date, and :func:`prem_gross_mth_init`, the office premium a month of the
  year under way, fixed at the renewal that opened it.

Each is history: :mod:`~.Medical_KR_S` rebuilds every one from the issue premium and
today's tables and References, which no splice can see (UKLIB-SEC-PLAN.md K14). Two cases
follow from the instant. **Mid-year**, ``duration_mth_init()`` not a whole number of years,
the year under way began before the valuation month: the columns hold it, its office
premium among them, and the next renewal re-rates from its bases and draws its band mix
from the year's expected rated claim. **On an anniversary**, ``duration_mth_init()`` a
whole number of years above 0, the renewal into the year :func:`entry_year` is the
projection's first event, made at ``t = 0`` at the valuation date's References, as on a
point issued then (USLIB-SEC-PLAN.md D6, precised at its M7): the columns hold the year
just ended, the renewal re-rates its bases, and its band mix is drawn from that year's rated
claim, :func:`claims_np_rated_init`. ``Data`` holds each column present exactly where a
point is in force, the last two exactly where each is read, and each to what
:mod:`~.Medical_KR_S` holds it to.

There is no limit used to date: :mod:`~.Medical_KR_S` spreads each year's limited claim
evenly over its twelve months, and carries no state that a year-to-date ledger would hold
(KRLIB-SEC-PLAN.md §6.4, *Decided* 3).

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/indemnity_medical/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Medical_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The six assumption tables are the files :mod:`~.Medical_KR_S` reads, read in place; the
model point table is this model's own. Each table has a filename Reference and a reader
Cells, both on :mod:`~.Medical_KR_SEC.Data`, reached here through the ``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
mort_table_file         data.mort_table()                   mort_table.csv
lapse_table_file        data.lapse_table()                  lapse_table.csv
utilisation_table_file  data.utilisation_table()            utilisation_table.csv
severity_table_file     data.severity_table()               severity_table.csv
claim_shape_file        data.claim_shape_table()            claim_shape_table.csv
oop_ceiling_file        data.oop_ceiling_table()            oop_ceiling_table.csv
======================  ==================================  ==========================

.. rubric:: Age basis

The projection is on **만나이** (*man nai*, age last birthday), incremented at each policy
anniversary, on the policy clock, wherever the valuation date falls. The **contract** is
not: it prices and renews on **보험나이** (*boheom nai*, insurance age), the 만나이 at the
계약일 with a fraction under six months discarded and six months or more rounded up. As in
:mod:`~.Medical_KR_S`, the model carries 만나이 because every calibration statistic
available for this product — the NHIS coverage ratios by age band, the 국가데이터처 생명표
mortality decrement and the 금융감독원 premium series — is compiled on 만나이; the two differ
for half of all issue dates, and the difference is recorded here rather than silently
absorbed.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
annual rates with ``*_rate_mth`` for their monthly companions, ``*_pp`` for per-policy
amounts, ``claims(t, kind)`` with an uppercase ``kind`` string, ``pols_if_at(t, timing)``
for the within-month in-force reads. Quantities that live on the **policy year** rather
than the month take ``y`` and never ``t``, because the two are different clocks and this
product runs on both. What running in force adds is named as ``basiclife.BasicTerm_SE``
names it: ``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``"BEF_NB"`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each
opening-state cell is the cell it opens with ``_init`` added. The technical notes use
compact symbols instead. The mapping is:

=========================  ==============================  ============================
Notes symbol               Cells                           Meaning
=========================  ==============================  ============================
(model point row)          model_point()                   The selected model point
t                          (the index of result_cf)        Month from valuation, 0-based
(none)                     duration_mth_init()             Policy months at t = 0
(none)                     duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
x                          issue_age()                     가입나이, 만나이 at 계약일
age(t)                     age(t)                          Attained 만나이 in month t
y(t)                       policy_year(t)                  Policy year label, 1-based
(none)                     entry_year()                    Policy year at t_entry()
(none)                     policy_year_init()              Year in force entering t = 0
(none)                     sex()                           M or F
(frame)                    end_mth()                       Policy month cover ends at
proj_len                   proj_len()                      Months to the end of cover
P0                         premium_mth_pp()                First-year office premium
s                          np_share()                      비급여 share of the premium
(switch)                   np_rider()                      비급여 특약 held
(switch)                   three_np()                      3대비급여형 held
L                          annual_limit()                  연간 보험가입금액 per 보장종목
Lv                         visit_cap()                     통원 1회당 한도
(decile)                   oop_decile()                    본인부담상한제 소득분위
(mix)                      clinic_share()                  Clinic-tier share of 급여 통원
(switch)                   nhi_covered()                   Inside 국민건강보험 or not
k_trend                    trend_mult()                    Multiplier on the cost trend
k_util                     util_mult()                     Multiplier on the frequencies
(switch)                   reld_on()                       요율 상대도 in operation
(switch)                   noclaim_on()                    무사고 할인 in operation
(rate)                     suspend_rate()                  개인실손 중지 decrement
(none)                     policy_count()                  Policies the point stands for
l(0)                       pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
(table)                    mort_rate(t)                    Annual 만나이 mortality
q(t)                       mort_rate_mth(t)                Monthly mortality in month t
(table)                    lapse_rate(t)                   Annual lapse rate, policy year
w(t)                       lapse_rate_mth(t)               Monthly lapse in month t
(rate)                     suspend_rate_mth(t)             Monthly 중지 decrement
d_ren(t)                   renewal_decline(t)              Decline of the annual renewal
l(t)                       pols_if(t)                      In force at the start of t
l(t)(1-q), l(t+1)          pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
(none)                     pols_death(t)                   Deaths in month t
(none)                     pols_lapse(t)                   Lapses in month t
(none)                     pols_suspend(t)                 개인실손 중지 in month t
(none)                     pols_renewal_decline(t)         Renewals declined in month t
(none)                     pols_maturity(t)                Cover ending at the horizon
b(y)                       util_band(y)                    Five-year utilisation band
n_adm(y)                   adm_rate(y)                     Admissions a year per policy
n_ge(y)                    visit_rate_ge(y)                급여 통원 visits a year
n_np(y)                    visit_rate_np(y)                비급여 통원 visits a year
a_ph(y)                    act_rate_physio(y)              도수·체외충격파·증식치료 acts a year
a_in(y)                    act_rate_inject(y)              주사료 acts a year
a_mr(y)                    act_rate_mri(y)                 MRI acts a year
D(y)                       los_days(y)                     Mean days per admission
f_ge(y), f_np(y)           trend_ge(y), trend_np(y)        Cost trend from entry_year
r_ge                       retain_rate_ge()                급여 자기부담률, 20% or 60%
r_np                       retain_rate_np()                비급여 자기부담률, 30% or 60%
(table)                    sev_points(stream)              Cost-probability pairs
C_ge(y)                    oop_incurred_ge(y)              급여 본인부담금 incurred
S(decile)                  oop_ceiling()                   본인부담상한액
tau(y)                     oop_trunc(y)                    본인부담상한제 truncation
(loss)                     loss_incurred_pp(y)             보장대상 의료비 incurred
paid_in(y)                 claims_ge_in_pp(y)              급여 입원, before the limit
paid_out(y)                claims_ge_out_pp(y)             급여 통원, before the limit
(limit)                    ge_limit_factor(y)              급여 annual-limit factor
(sum)                      claims_ge_pp(y)                 급여 claim after the limit
paid_np_in(y)              claims_np_in_pp(y)              비급여 입원 incl 상급병실료
paid_np_out(y)             claims_np_out_pp(y)             비급여 통원 incl the carve-out
(limit)                    np_limit_factor(y)              비급여 annual-limit factor
(sum)                      claims_np_main_pp(y)            비급여 main after the limit
a_ph_eff(y)                acts_physio_eff(y)              Physiotherapy acts after gates
a_in_eff(y)                acts_inject_eff(y)              Injection acts after the carve
paid_3(y)                  claims_np_three_pp(y)           3대비급여 after its sub-limits
(sum)                      claims_np_pp(y)                 All rider claims
C(y)                       claims_np_rated_pp(y)           Rated 비급여 claim, exemptions out
(C at t = 0)               claims_np_rated_init()          Rated claim of the year closed
(table)                    shape_mean(), shape_rel(k)      The claim-shape distribution
band(a)                    band_of(a)                      요율 상대도 band of an amount
w_b(y)                     band_share(y, b)                Share of contracts in band b
(w_b at t = 0)             band_share_1_init()             Band 1's share, year in force
(w_b at t = 0)             band_share_2_init()             Band 2's share, year in force
(w_b at t = 0)             band_share_3_init()             Band 3's share, year in force
(w_b at t = 0)             band_share_4_init()             Band 4's share, year in force
(w_b at t = 0)             band_share_5_init()             Band 5's share, year in force
r_b                        band_relativity(b)              100 / 200 / 300 / 400%
Sum w_b r_b (b>=2)         reld_surcharge(y)               The surcharge pool
r_1 solved                 reld_solved(y)                  Revenue-neutral band-1 factor
r_1                        reld_one(y)                     After the discount cap
Sum w_b r_b                reld_avg(y)                     Average relativity applied
(switch)                   reld_active(y)                  Whether the loop is running
nc(y)                      noclaim_share(y)                Share earning the 10% discount
(nc at t = 0)              noclaim_share_init()            The share, year in force
a                          age_load                        4.0% age loading at renewal
b_ge(y)                    basis_incr_ge(y)                급여 basis change, in the corridor
b_np(y)                    basis_incr_np(y)                비급여 basis change, likewise
base_ge(y)                 prem_ge_base(y)                 급여 기준보험료 a month
(base_ge at t = 0)         prem_ge_base_init()             The same, year in force
base_np(y)                 prem_np_base(y)                 비급여 기준보험료 a month
(base_np at t = 0)         prem_np_base_init()             The same, year in force
gross(y)                   prem_gross_mth(y)               Office premium a month
(gross at t = 0)           prem_gross_mth_init()           Office premium, year under way
(none)                     prem_gross_held(y)              Whether year y reads it
P l(t)                     premiums(t)                     Premium income
claims_*(t)                claims(t, kind)                 Benefit outgo by kind
claims(t)                  claims(t)                       All benefit outgo
e(t)                       expenses(t)                     Maintenance expense
ec(t)                      claim_expenses(t)               Claim handling, on its own line
comm(t)                    commissions(t)                  Commission outgo
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
(none)                     result_prem()                   The renewal ledger, by year
=========================  ==============================  ============================

.. rubric:: The reimbursement machinery, in the order it must be applied

As in :mod:`~.Medical_KR_S`, everything in this product is a rule for reducing an incurred
cost to a payable amount, and the order matters. **1** — the 본인부담상한제 first, as an
exclusion from covered loss (:func:`oop_trunc`); **2** — the co-payment and the deductible,
per event, applied to the cost distribution and never to its mean
(:func:`paid_out_per_visit`); **3** — the ₩2,000,000 annual inpatient co-payment cap, on
what remains (:func:`claims_ge_in_pp`); **4** — the 3대비급여 sub-limits, which displace the
main limit for their three classes; **5** — the annual aggregate, per 보장종목 and per
policy year. Every limit and counter runs on the **policy year** and resets at its
계약해당일, on the policy clock. ``E[min(X, L)] != min(E[X], L)``, so a projection that
applies a limit to an expectation understates its bite; on every shipped model point but the
public truncation of point 8 none binds, and :func:`check_annual_limits` is what proves the
machinery is wired.

.. rubric:: 비급여 할인·할증 — the loop, and why it is a distribution and not a rate

The renewal premium of the 비급여 rider is a function of the policyholder's own prior-year
non-covered claim, through five bands [S1 특별약관 제6조]: 1단계 (no claim) at a **solved**
discount, 2단계 at 100%, and 3단계 to 5단계 at 200%, 300% and 400% as the prior-year claim
crosses ₩1,000,000, ₩1,500,000 and ₩3,000,000. **The band is memoryless**: the band mix at
renewal ``y`` is the distribution of the annual rated claim of year ``y - 1`` alone, which
:func:`band_share` reads off :func:`~.Medical_KR_SEC.Data.claim_shape_table` rescaled to
that year's mean; a year before the books is history, so the mix of the year in force at the
valuation date is the point's own, and a year that closed at it gives the renewal at
``t = 0`` its rated claim. **The discount is solved, not set**, from revenue neutrality
within the rider, ``r_1 = (1 - Sum_{b>=2} w_b r_b) / w_1`` (:func:`reld_solved`), under a
**[std]** cap of 5% (:func:`reld_one`). The **무사고 할인** takes 10% off the **whole**
office premium after two consecutive years with no 비급여 claim, a two-year lookback on the
policy clock, and the relativity was **deferred three years** after launch, to
``reld_start_year``, a policy year (KRLIB-SEC-PLAN.md §6.4, *Decided* 5): for a valuation
after 2024-07-01, when the relativity commenced, set it to 1, year 1's mix being all 2단계,
so that 1 and 2 agree.

.. rubric:: 1년 갱신 — the renewal recursion and its corridor

The policy term is one year and renews automatically, re-rating on the attained age, the
basis and, on the rider only, the experience relativity::

    base(y) = base(y-1) x (1 + a) x (1 + b(y)),   a = 0.04,  abs(b(y)) <= 0.25

The corridor applies to the **age-adjusted** prior premium, per 위험구분단위, which is why
the two units are re-rated separately and :func:`check_renewal_corridor` tests each [S1
제30조]. ``b(y)`` is each unit's own claim trend, clipped to the corridor (**[std]**). On a
point in force the recursion runs from the bases of the year in force at the valuation
date, history, and never from the issue premium: the renewals before the valuation date
were made at the References and tables then in force.

.. rubric:: Modules that are off in the base run

As in :mod:`~.Medical_KR_S`: the **개인실손 중지** decrement, ``suspend_rate``, 0 on every
model point but 9; the **40% branch** outside 국민건강보험, ``nhi_covered = 0`` on point 10;
and the **experience relativity** and the **무사고 할인**, both off on points 5 and 9. Each
is a model point column, and a point in force carries the renewal ledger it has whether a
module is on or off.

.. rubric:: The contract's bounds

:mod:`~.Medical_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a point
to them, through lower-case References: an issue age from ``issue_age_min``, 0, to
``issue_age_max``, 65 (``product-spec.md`` [std] (3)), and cover to ``max_cover_age``, held
at or below ``max_cover_age_max``, 100. ``Data`` holds the 표준약관's ceilings, an annual
limit of at most 50,000,000 won and a per-visit cap of at most 200,000 won, and each
share and rate to its domain. The frame from issue is :mod:`~.Medical_KR_S`'s, two
five-year 재가입 cycles or the run to ``max_cover_age`` if that comes first, and
``reentry_cycles`` and ``reentry_period``, which the projection computes with, are floats,
2.0 and 5.0, refused unless each is a whole number, 1 or more, so that every frame ends by
age ``max_cover_age_max`` (KRLIB-SEC-PLAN.md §6.4, *Decided* 4); so are ``max_cover_age``,
100.0, and ``reld_start_year``, 4.0, which a compiled model would otherwise truncate. The
bounds are ints, read only by :func:`proj_len`'s refusals.

.. rubric:: What is *not* modelled, and is a limitation rather than an omission

As in :mod:`~.Medical_KR_S`: the behavioural response to the experience rating; the
frequency half of the claim distribution, the zero-claim mass held at 72.9%; and anything
a measurement basis would add, no 책임준비금, no CSM, no risk adjustment and no K-ICS
requirement. And, in force, no year-to-date limit usage: a limit is applied to the year's
expectation, spread evenly over its twelve months, so a point valued mid-year whose limits
bind continues as :mod:`~.Medical_KR_S` does without one (KRLIB-SEC-PLAN.md §6.4).

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — premiums less claims, less maintenance expense,
less claim handling expense, less commission — the library-wide sign, so there is no
outgo-positive ``liability_cf`` companion. Premiums are monthly in advance, claims and
expenses fall at the end of the month, and the decrements act inside the month they belong
to: mortality, then lapse, then suspension, and the renewal decline at the end of the
twelfth month of each policy year.

.. rubric:: Three absences that are product facts

There is **no death benefit**, **no surrender value** and **no waiting period** on the
general cover, as in :mod:`~.Medical_KR_S`: death and lapse are pure decrements, and nothing
is charged at issue but the level commission on every premium, so there is no acquisition
strain to charge on new business and nothing to claw back.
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
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    The row ``point_id`` of this model's own table, which carries the in-force interface
    beside :mod:`~.Medical_KR_S`'s columns, checked as :mod:`~.Medical_KR_SEC.Data` reads
    it.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def sex():
    """The sex, M or F.  A rating factor at every carrier.

    The 손해보험협회 comparison tool is filtered by 성별 and 보험나이 and by nothing
    else, which is the disclosure's own confirmation that the rate scale is an age x sex
    table [S7].  The scale itself is not public, so the sex effect reaches this model
    through the **[std]** utilisation factors rather than through a premium table.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def issue_age():
    """x: the 가입나이 on a **만나이** basis, 0 to 65 **[std]**.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    Nothing was retrieved for 4세대 or 5세대: the 표준약관 sets no issue age, it is a
    사업방법서 matter and the 사업방법서 is not published [REG-R2].  The composite takes
    0-65, a whole-of-working-life envelope that stays clear of the 노후실손 boundary at 75
    [REG-R17 제7-63조제2항제6호다목], and :func:`proj_len` refuses an issue age outside
    ``issue_age_min`` to ``issue_age_max``.
    """
    return int(model_point()["issue_age"])


def premium_mth_pp():
    """P0: the **first-year** monthly office premium per policy, KRW.

    An **input, not a computed quantity**: the joint FSC/FSS launch release prints ₩11,982
    as the 4세대 premium for a 40세 남자 on a 10-carrier 손해보험 average as at 2021-06 [R1],
    and the other model points' premiums are **[std]**, scaled off the anchor by the 4.0%
    age slope of ``age_load``.  Only the first year is an input: every later year is the
    renewal recursion of :func:`prem_ge_base` and :func:`prem_np_base`, and on a point in
    force that recursion runs from the bases of the year in force at the valuation date,
    and a year under way pays the office premium the point carries, so this column, and
    :func:`np_share`, are read by a point not yet in force alone.
    """
    return float(model_point()["premium"])


def np_share():
    """s: the 비급여 특약 share of the first-year office premium **[std]**.

    The composite takes **60%** [R2], against the 표준약관 illustration's implied 48.75%
    [S1].  The share matters more than its size suggests, because the relativity multiplies
    **only** the rider.  ``Data`` holds it above 0 and below 1 on a point holding the rider,
    and 0 on one without, where :mod:`~.Medical_KR_S` would take it out of the main
    contract's premium without a word.
    """
    return float(model_point()["np_share"])


def np_rider():
    """Whether the 실손의료보험 특별약관 (비급여 실손의료비) is held [S1].

    On in the base run.  Switched off it removes the rider's premium, the 100-visit cap,
    the three sub-limits and **the whole experience-rating loop**.  Model point 5 is that
    election.  ``Data`` holds the column to 0 or 1.
    """
    return bool(int(model_point()["np_rider"]))


def three_np():
    """Whether 3대비급여형 is held [S1 특별약관 제1조]; on in the base run.

    A 보장종목 of the 특약, whose money and count limits **displace** the main ₩50,000,000
    비급여 limit for the three classes; not held, those treatments are not covered at all.
    Read with the rider, as :mod:`~.Medical_KR_S` reads it.  Model point 6 is that
    election.
    """
    return bool(int(model_point()["three_np"])) and np_rider()


def annual_limit():
    """L: the 연간 보험가입금액 per 보장종목, KRW.

    The 표준약관 sets a **ceiling** and leaves the level to the carrier: 「5천만원
    이내에서 회사가 정한 금액 중 계약자가 선택한 금액」 [S1 제5조]; a 5세대 carrier menu is
    ₩50,000,000 / ₩30,000,000 / ₩10,000,000 [S3].  ``Data`` holds it above 0 and at most
    the ceiling, where :mod:`~.Medical_KR_S` would read 0 or a negative limit without a
    word.
    """
    return float(model_point()["annual_limit"])


def visit_cap():
    """Lv: the 통원 1회당 한도, KRW; ₩200,000 in the composite [S1 제5조제5항].

    A ceiling in the wording, like the annual limit, which ``Data`` holds the column to;
    ₩100,000 to ₩200,000 observed on a 5세대 carrier menu [S3].
    """
    return float(model_point()["visit_cap"])


def oop_decile():
    """The insured's NHI-contribution decile, 1 to 10, for the 본인부담상한제 [R10].

    A model point attribute because the ceiling is set by the **insured's own income**.
    ``Data`` holds it to a whole number from 1 to 10, where :mod:`~.Medical_KR_S`'s ``int``
    truncates a fraction and its lookup raises an unnamed ``KeyError`` off the table.
    """
    return int(model_point()["oop_decile"])


def clinic_share():
    """The share of 급여 통원 visits at the ₩10,000 clinic tier **[std]**.

    0.63 is the 2025 claim split by provider class [R7], normalised over the named
    classes [S1 제3조 <표1>].  ``Data`` holds it from 0 to 1.
    """
    return float(model_point()["clinic_share"])


def nhi_covered():
    """Whether the insured is inside 국민건강보험 or 의료급여 [S1 제3조제3항제1호].

    Where the insured falls outside the scheme, reimbursement falls to **40%** of the
    amount actually borne on both parts, and the 본인부담상한제 does not apply.  A **state,
    not an event**, which is why it is a model point attribute.  Model point 10 is that
    branch.
    """
    return bool(int(model_point()["nhi_covered"]))


def trend_mult():
    """A multiplier on the medical cost trend of both units **[std]**; 1.0 in the base.

    It is the switch that exercises the ±25% renewal corridor, which no shipped trend
    reaches on its own: at 4.5 the 비급여 unit's re-rate would be 36.45% and the corridor
    clips it to 25%.  Model point 10 carries it.  ``Data`` holds it to a finite number.
    """
    return float(model_point()["trend_mult"])


def util_mult():
    """A multiplier on every claim frequency **[std]**; 1.0 in the base.

    Model point 8 carries 10.0, a cell inside the top decile of a concentrated claim
    distribution [R4] [R5] [R6] sitting on the lowest 본인부담상한액 decile, the only
    shipped point on which the public truncation binds.  ``Data`` holds it to a number,
    zero or more.
    """
    return float(model_point()["util_mult"])


def reld_on():
    """Whether the 요율 상대도 (비급여 할인·할증) is in operation [S1 특별약관 제6조].

    On in the base run, from ``reld_start_year``, and read with the rider, as
    :mod:`~.Medical_KR_S` reads it.  Off on model points 5 and 9.
    """
    return bool(int(model_point()["reld_on"])) and np_rider()


def noclaim_on():
    """Whether the 무사고 할인 is in operation [R1] [S3]; on in the base run.

    10% off the **whole** office premium after two consecutive years with no 비급여 claim;
    it stacks with the band-1 discount.
    """
    return bool(int(model_point()["noclaim_on"]))


def suspend_rate():
    """The annual 개인실손 중지 decrement **[std]**; 0 in the base run.

    A policyholder covered by a 단체실손 may suspend the individual policy [R16] [S3]
    [REG-R17]; carried as a decrement and not as a state.  Model point 9 carries 3% a
    year.  ``Data`` holds it from 0 to 1, past which :mod:`~.Medical_KR_S`'s monthly rate
    has no real value.
    """
    return float(model_point()["suspend_rate"])


# --- The in-force interface -------------------------------------------------

def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow: every opening-state column is a premium, a share or a claim per policy, which no
    count moves.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 65 for the anchor cell in force in the sixth
    month of its sixth policy year, 0 for a point issued at the valuation date, and -13 for
    one to be issued 13 months after it, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.  It is read as ``basiclife.BasicTerm_SE`` reads
    it, and is the one fact the policy clock takes from the model point.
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
    ``k`` months later.  It is the base of the count's recursion, and no month-keyed cell
    reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month cover ends at: :mod:`~.Medical_KR_S`'s frame from issue.

    ``12 min(reentry_cycles x reentry_period, max_cover_age - x)``: two five-year 재가입
    cycles, 120 months, or the run to ``max_cover_age`` if that comes first, which at the
    shipped 100 it does on no point the contract issues.  The horizon is **stated** rather
    than contractual: at the fifth 계약해당일 a 4세대 contract's benefit terms are replaced
    by whatever generation is then on sale, and the model assumes re-entry on unchanged
    terms, twice over, and says so [REG-R17 제7-63조제2항제6호나목].  The last covered month
    is ``duration_mth(t) = end_mth() - 1``, and :func:`is_active` is false from
    ``end_mth()`` on.  :func:`proj_len` refuses ``reentry_cycles``, ``reentry_period`` and
    ``max_cover_age`` unless each is a whole number, so the ``int`` takes nothing off.
    """
    years = min(reentry_cycles * reentry_period,                     # noqa: F821
                max_cover_age - issue_age())                         # noqa: F821
    return 12 * int(years)


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``end_mth() - duration_mth_init()``: 120 for the anchor cell issued at ``t = 0``, 55
    for it in force 65 months, and the frame from issue plus ``k`` for a point issued ``k``
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
      reviews of M10, M4 and Term's pool*, *of M5* and *of M7*): a contract bound,
      ``issue_age_min``, ``issue_age_max`` or ``max_cover_age_max``, which only refusals
      read, not a finite number, at NaN bounding nothing and at an infinity bounding
      nothing or its refusal's ``int()`` raising ``OverflowError`` in place of the message,
      or not a whole number; ``roll_fwd_tol``, ``cash_tol`` or ``shape_tol`` not finite,
      at which the checks would pass every residual or fail them all; and every other
      Reference the projection reads but the four expense and commission rates, not a
      finite number: the frame's ``reentry_cycles``, ``reentry_period`` and
      ``max_cover_age``, whose ``int()`` would raise unnamed, the renewal decline, the
      co-payments and deductibles, the caps, limits and counters, which a NaN would bound
      nothing and an infinity bound nothing either, the cost trends, which the corridor's
      clamp would read as a re-rate of ``renewal_corridor``, the age loading and the
      corridor, the band thresholds and relativities, the discount cap, the deferral, the
      exempt share and the 무사고 discount.  ``comm_rate``, ``expense_maint_rate``,
      ``expense_claim_rate`` and ``expense_total_rate`` are held instead: every point reads
      them, and not a finite number each fails ``check_net_cf`` or ``check_expense_split``
      on every point it reaches, and no cap, floor or switch reads one as another value;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 0, or
      above ``issue_age_max``, 65.  ``Data`` refuses an annual limit or a per-visit cap
      past the 표준약관's ceiling, as it refuses a code outside its set;
    * the frame's References outside their domains: ``reentry_cycles`` or
      ``reentry_period`` not a whole number, 1 or more, a domain chosen, at which 2.5
      cycles would be truncated to two and a half frames' months without a word;
      ``max_cover_age`` not a whole number, above ``max_cover_age_max``, 100, where a
      frame would outrun the contract's longest cover, or at or below the point's issue
      age, which leaves it no cover.  So no frame runs past age ``max_cover_age_max``:
      at most 1,200 months from issue at ``issue_age_min``, 0;
    * one whose cover ended at or before the valuation date, which an in-force extract
      should not carry;
    * a Reference outside its domain, on the points that read it: ``renewal_decline_rate``
      a share of the survivors, from 0 to 1, past which the decline would take more lives
      than are left and below which it would add lives; ``retain_rate_ge_base`` and
      ``retain_rate_np_base`` on a point inside 국민건강보험 and ``retain_rate_nonhi`` on
      one outside it, each a share of the cost retained, from 0 to 1; the deductibles,
      ``ded_clinic``, ``ded_hospital`` and ``ded_np_out``, the inpatient cap
      ``cap_inpatient_retain``, the counters ``visit_limit_np``, ``act_limit_three`` and
      ``physio_gate_acts`` and the sub-limits ``limit_physio``, ``limit_inject`` and
      ``limit_mri``, each an amount or a count, zero or more; ``room_rate``, a share from
      0 to 1, and ``room_cap_day``, an amount, zero or more, on a point holding the rider;
      ``physio_cont_prob``, ``inject_carve_share``, ``share_injury``,
      ``reld_disc_cap``, ``reld_exempt_share`` and ``noclaim_disc``, each a probability or
      a share, from 0 to 1; ``age_load`` above -1, a domain chosen, at or below which the
      base premium would fall to nothing or below; ``renewal_corridor``, zero or more, a
      corridor's half-width; the band thresholds, ``band_thr_3`` above 0 and each of
      ``band_thr_4`` and ``band_thr_5`` at or above the one before, the bands' order; the
      relativities ``reld_r2`` to ``reld_r5``, zero or more; ``reld_start_year`` not a
      whole number of policy years, 1 or more, a domain chosen, which a compiled model
      would truncate; and on each point, a cost trend that its ``trend_mult`` takes to -1
      or below, ``1 + med_trend_ge x trend_mult`` or ``1 + med_trend_np x trend_mult`` at
      0 or less, a domain chosen, at which the cost of care would fall to nothing or turn
      negative.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a cover of at
    most 100 years from issue, from ``issue_age_min``, 0, to ``max_cover_age_max``, 100,
    and ``Data.future_horizon_mth``, 120 months, so a frame of 1,320 months, and policy
    years to 100.  A refusal prints a Reference as the compiled model will hold it, a rate,
    an amount or a computation parameter as a float and an age bound as an int, so that the
    message is the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not max_cover_age_max - max_cover_age_max == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id}: max_cover_age_max must be a finite "
                         f"number, not {float(max_cover_age_max)}")  # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not max_cover_age_max % 1 == 0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: max_cover_age_max must be a whole "
                         f"number, not {float(max_cover_age_max)}")  # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not cash_tol - cash_tol == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: cash_tol must be a finite number, not "
                         f"{float(cash_tol)}")                       # noqa: F821
    if not shape_tol - shape_tol == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id}: shape_tol must be a finite number, not "
                         f"{float(shape_tol)}")                      # noqa: F821
    if not reentry_cycles - reentry_cycles == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id}: reentry_cycles must be a finite number, "
                         f"not {float(reentry_cycles)}")             # noqa: F821
    if not reentry_period - reentry_period == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id}: reentry_period must be a finite number, "
                         f"not {float(reentry_period)}")             # noqa: F821
    if not max_cover_age - max_cover_age == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: max_cover_age must be a finite number, "
                         f"not {float(max_cover_age)}")              # noqa: F821
    if not renewal_decline_rate - renewal_decline_rate == 0.0:       # noqa: F821
        raise ValueError(f"point_id {point_id}: renewal_decline_rate must be a finite "
                         f"number, not {float(renewal_decline_rate)}")  # noqa: F821
    if not retain_rate_ge_base - retain_rate_ge_base == 0.0:         # noqa: F821
        raise ValueError(f"point_id {point_id}: retain_rate_ge_base must be a finite "
                         f"number, not {float(retain_rate_ge_base)}")  # noqa: F821
    if not retain_rate_np_base - retain_rate_np_base == 0.0:         # noqa: F821
        raise ValueError(f"point_id {point_id}: retain_rate_np_base must be a finite "
                         f"number, not {float(retain_rate_np_base)}")  # noqa: F821
    if not retain_rate_nonhi - retain_rate_nonhi == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id}: retain_rate_nonhi must be a finite "
                         f"number, not {float(retain_rate_nonhi)}")  # noqa: F821
    if not ded_clinic - ded_clinic == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_clinic must be a finite number, not "
                         f"{float(ded_clinic)}")                     # noqa: F821
    if not ded_hospital - ded_hospital == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_hospital must be a finite number, "
                         f"not {float(ded_hospital)}")               # noqa: F821
    if not ded_np_out - ded_np_out == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_np_out must be a finite number, not "
                         f"{float(ded_np_out)}")                     # noqa: F821
    if not cap_inpatient_retain - cap_inpatient_retain == 0.0:       # noqa: F821
        raise ValueError(f"point_id {point_id}: cap_inpatient_retain must be a finite "
                         f"number, not {float(cap_inpatient_retain)}")  # noqa: F821
    if not room_rate - room_rate == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id}: room_rate must be a finite number, not "
                         f"{float(room_rate)}")                      # noqa: F821
    if not room_cap_day - room_cap_day == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: room_cap_day must be a finite number, "
                         f"not {float(room_cap_day)}")               # noqa: F821
    if not visit_limit_np - visit_limit_np == 0.0:                   # noqa: F821
        raise ValueError(f"point_id {point_id}: visit_limit_np must be a finite number, "
                         f"not {float(visit_limit_np)}")             # noqa: F821
    if not act_limit_three - act_limit_three == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id}: act_limit_three must be a finite number, "
                         f"not {float(act_limit_three)}")            # noqa: F821
    if not physio_gate_acts - physio_gate_acts == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id}: physio_gate_acts must be a finite "
                         f"number, not {float(physio_gate_acts)}")   # noqa: F821
    if not physio_cont_prob - physio_cont_prob == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id}: physio_cont_prob must be a finite "
                         f"number, not {float(physio_cont_prob)}")   # noqa: F821
    if not limit_physio - limit_physio == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_physio must be a finite number, "
                         f"not {float(limit_physio)}")               # noqa: F821
    if not limit_inject - limit_inject == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_inject must be a finite number, "
                         f"not {float(limit_inject)}")               # noqa: F821
    if not limit_mri - limit_mri == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_mri must be a finite number, not "
                         f"{float(limit_mri)}")                      # noqa: F821
    if not inject_carve_share - inject_carve_share == 0.0:           # noqa: F821
        raise ValueError(f"point_id {point_id}: inject_carve_share must be a finite "
                         f"number, not {float(inject_carve_share)}")  # noqa: F821
    if not share_injury - share_injury == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: share_injury must be a finite number, "
                         f"not {float(share_injury)}")               # noqa: F821
    if not med_trend_ge - med_trend_ge == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: med_trend_ge must be a finite number, "
                         f"not {float(med_trend_ge)}")               # noqa: F821
    if not med_trend_np - med_trend_np == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: med_trend_np must be a finite number, "
                         f"not {float(med_trend_np)}")               # noqa: F821
    if not age_load - age_load == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: age_load must be a finite number, not "
                         f"{float(age_load)}")                       # noqa: F821
    if not renewal_corridor - renewal_corridor == 0.0:               # noqa: F821
        raise ValueError(f"point_id {point_id}: renewal_corridor must be a finite "
                         f"number, not {float(renewal_corridor)}")   # noqa: F821
    if not band_thr_3 - band_thr_3 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_3 must be a finite number, not "
                         f"{float(band_thr_3)}")                     # noqa: F821
    if not band_thr_4 - band_thr_4 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_4 must be a finite number, not "
                         f"{float(band_thr_4)}")                     # noqa: F821
    if not band_thr_5 - band_thr_5 == 0.0:                           # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_5 must be a finite number, not "
                         f"{float(band_thr_5)}")                     # noqa: F821
    if not reld_r2 - reld_r2 == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r2 must be a finite number, not "
                         f"{float(reld_r2)}")                        # noqa: F821
    if not reld_r3 - reld_r3 == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r3 must be a finite number, not "
                         f"{float(reld_r3)}")                        # noqa: F821
    if not reld_r4 - reld_r4 == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r4 must be a finite number, not "
                         f"{float(reld_r4)}")                        # noqa: F821
    if not reld_r5 - reld_r5 == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r5 must be a finite number, not "
                         f"{float(reld_r5)}")                        # noqa: F821
    if not reld_disc_cap - reld_disc_cap == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_disc_cap must be a finite number, "
                         f"not {float(reld_disc_cap)}")              # noqa: F821
    if not reld_start_year - reld_start_year == 0.0:                 # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_start_year must be a finite number, "
                         f"not {float(reld_start_year)}")            # noqa: F821
    if not reld_exempt_share - reld_exempt_share == 0.0:             # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_exempt_share must be a finite "
                         f"number, not {float(reld_exempt_share)}")  # noqa: F821
    if not noclaim_disc - noclaim_disc == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: noclaim_disc must be a finite number, "
                         f"not {float(noclaim_disc)}")               # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if not (reentry_cycles >= 1.0 and reentry_cycles % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: reentry_cycles must be a whole number, 1 "
                         f"or more, not {float(reentry_cycles)}")    # noqa: F821
    if not (reentry_period >= 1.0 and reentry_period % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: reentry_period must be a whole number of "
                         f"years, 1 or more, not {float(reentry_period)}")  # noqa: F821
    if not max_cover_age % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: max_cover_age must be a whole number of "
                         f"years, not {float(max_cover_age)}")       # noqa: F821
    if max_cover_age > max_cover_age_max:                            # noqa: F821
        raise ValueError(
            f"point_id {point_id}: max_cover_age, {float(max_cover_age)}, is above "
            f"max_cover_age_max, {int(max_cover_age_max)}: a frame would outrun the "
            f"contract's longest cover")                             # noqa: F821
    if max_cover_age <= x:                                           # noqa: F821
        raise ValueError(
            f"point_id {point_id}: max_cover_age, {float(max_cover_age)}, is at or below "
            f"the issue age, {x}, which leaves no cover")            # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id}: duration_mth {duration_mth_init()} is at or past the "
            f"end of cover, policy month {end_mth()}")
    if not (renewal_decline_rate >= 0.0 and renewal_decline_rate <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: renewal_decline_rate must be a number from "
                         f"0 to 1, not {float(renewal_decline_rate)}")  # noqa: F821
    if nhi_covered():
        if not (retain_rate_ge_base >= 0.0 and retain_rate_ge_base <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id}: retain_rate_ge_base must be a number "
                             f"from 0 to 1, not {float(retain_rate_ge_base)}")  # noqa: F821
        if not (retain_rate_np_base >= 0.0 and retain_rate_np_base <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id}: retain_rate_np_base must be a number "
                             f"from 0 to 1, not {float(retain_rate_np_base)}")  # noqa: F821
    else:
        if not (retain_rate_nonhi >= 0.0 and retain_rate_nonhi <= 1.0):  # noqa: F821
            raise ValueError(f"point_id {point_id}: retain_rate_nonhi must be a number "
                             f"from 0 to 1, not {float(retain_rate_nonhi)}")  # noqa: F821
    if not ded_clinic >= 0.0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_clinic must be a number, 0 or more, "
                         f"not {float(ded_clinic)}")                 # noqa: F821
    if not ded_hospital >= 0.0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_hospital must be a number, 0 or more, "
                         f"not {float(ded_hospital)}")               # noqa: F821
    if not ded_np_out >= 0.0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id}: ded_np_out must be a number, 0 or more, "
                         f"not {float(ded_np_out)}")                 # noqa: F821
    if not cap_inpatient_retain >= 0.0:                              # noqa: F821
        raise ValueError(f"point_id {point_id}: cap_inpatient_retain must be a number, 0 "
                         f"or more, not {float(cap_inpatient_retain)}")  # noqa: F821
    if np_rider():
        if not (room_rate >= 0.0 and room_rate <= 1.0):              # noqa: F821
            raise ValueError(f"point_id {point_id}: room_rate must be a number from 0 to "
                             f"1, not {float(room_rate)}")           # noqa: F821
        if not room_cap_day >= 0.0:                                  # noqa: F821
            raise ValueError(f"point_id {point_id}: room_cap_day must be a number, 0 or "
                             f"more, not {float(room_cap_day)}")     # noqa: F821
    if not visit_limit_np >= 0.0:                                    # noqa: F821
        raise ValueError(f"point_id {point_id}: visit_limit_np must be a number, 0 or "
                         f"more, not {float(visit_limit_np)}")       # noqa: F821
    if not act_limit_three >= 0.0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id}: act_limit_three must be a number, 0 or "
                         f"more, not {float(act_limit_three)}")      # noqa: F821
    if not physio_gate_acts >= 0.0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id}: physio_gate_acts must be a number, 0 or "
                         f"more, not {float(physio_gate_acts)}")     # noqa: F821
    if not limit_physio >= 0.0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_physio must be a number, 0 or more, "
                         f"not {float(limit_physio)}")               # noqa: F821
    if not limit_inject >= 0.0:                                      # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_inject must be a number, 0 or more, "
                         f"not {float(limit_inject)}")               # noqa: F821
    if not limit_mri >= 0.0:                                         # noqa: F821
        raise ValueError(f"point_id {point_id}: limit_mri must be a number, 0 or more, "
                         f"not {float(limit_mri)}")                  # noqa: F821
    if not (physio_cont_prob >= 0.0 and physio_cont_prob <= 1.0):    # noqa: F821
        raise ValueError(f"point_id {point_id}: physio_cont_prob must be a number from 0 "
                         f"to 1, not {float(physio_cont_prob)}")     # noqa: F821
    if not (inject_carve_share >= 0.0 and inject_carve_share <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: inject_carve_share must be a number from "
                         f"0 to 1, not {float(inject_carve_share)}")  # noqa: F821
    if not (share_injury >= 0.0 and share_injury <= 1.0):            # noqa: F821
        raise ValueError(f"point_id {point_id}: share_injury must be a number from 0 to "
                         f"1, not {float(share_injury)}")            # noqa: F821
    if not (reld_disc_cap >= 0.0 and reld_disc_cap <= 1.0):          # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_disc_cap must be a number from 0 to "
                         f"1, not {float(reld_disc_cap)}")           # noqa: F821
    if not (reld_exempt_share >= 0.0 and reld_exempt_share <= 1.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_exempt_share must be a number from 0 "
                         f"to 1, not {float(reld_exempt_share)}")    # noqa: F821
    if not (noclaim_disc >= 0.0 and noclaim_disc <= 1.0):            # noqa: F821
        raise ValueError(f"point_id {point_id}: noclaim_disc must be a number from 0 to "
                         f"1, not {float(noclaim_disc)}")            # noqa: F821
    if not age_load > -1.0:                                          # noqa: F821
        raise ValueError(f"point_id {point_id}: age_load must be a number above -1, not "
                         f"{float(age_load)}")                       # noqa: F821
    if not renewal_corridor >= 0.0:                                  # noqa: F821
        raise ValueError(f"point_id {point_id}: renewal_corridor must be a number, 0 or "
                         f"more, not {float(renewal_corridor)}")     # noqa: F821
    if not band_thr_3 > 0.0:                                         # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_3 must be a number above 0, not "
                         f"{float(band_thr_3)}")                     # noqa: F821
    if not band_thr_4 >= band_thr_3:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_4, {float(band_thr_4)}, must be "
                         f"at or above band_thr_3, {float(band_thr_3)}")  # noqa: F821
    if not band_thr_5 >= band_thr_4:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: band_thr_5, {float(band_thr_5)}, must be "
                         f"at or above band_thr_4, {float(band_thr_4)}")  # noqa: F821
    if not reld_r2 >= 0.0:                                           # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r2 must be a number, 0 or more, not "
                         f"{float(reld_r2)}")                        # noqa: F821
    if not reld_r3 >= 0.0:                                           # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r3 must be a number, 0 or more, not "
                         f"{float(reld_r3)}")                        # noqa: F821
    if not reld_r4 >= 0.0:                                           # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r4 must be a number, 0 or more, not "
                         f"{float(reld_r4)}")                        # noqa: F821
    if not reld_r5 >= 0.0:                                           # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_r5 must be a number, 0 or more, not "
                         f"{float(reld_r5)}")                        # noqa: F821
    if not (reld_start_year >= 1.0 and reld_start_year % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: reld_start_year must be a whole number of "
                         f"policy years, 1 or more, not {float(reld_start_year)}")  # noqa: F821
    if not 1.0 + med_trend_ge * trend_mult() > 0.0:                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: med_trend_ge, {float(med_trend_ge)}, times trend_mult, "
            f"{trend_mult()}, is -1 or below, at which the cost of care would fall to "
            f"nothing")                                              # noqa: F821
    if not 1.0 + med_trend_np * trend_mult() > 0.0:                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: med_trend_np, {float(med_trend_np)}, times trend_mult, "
            f"{trend_mult()}, is -1 or below, at which the cost of care would fall to "
            f"nothing")                                              # noqa: F821
    return n


def policy_year(t):
    """y(t): the policy year containing month t, ``duration_mth(t) // 12 + 1``.

    The **1-based** contractual label on the policy clock.  The **연간** of this contract is
    「계약일로부터 매1년 단위로 도래하는 계약해당일 전일까지의 기간」 [S1 제5조제2항] — a
    policy year measured from the contract date and not a calendar year, nor a year from the
    valuation date.  All four ₩50,000,000 limits, the per-visit cap, the 100-visit count,
    the three 3대비급여 sub-limits and the ₩2,000,000 inpatient co-payment cap run on this
    clock and reset at each 계약해당일.  It is 0 or less before issue, where nothing reads a
    table by it.
    """
    return duration_mth(t) // 12 + 1


def entry_year():
    """The policy year of the first month on the books, ``policy_year(t_entry())``.

    On a point in force, the year under way at the valuation date, or, on a point valued on
    an anniversary, the year renewing at ``t = 0``; on a point issued at or after the
    valuation date, 1.  The medical cost trend counts its anniversaries from it
    (:func:`trend_ge`), and the renewal ledger and the per-year checks run from it, the
    years before it being history the point carries in its opening state.
    """
    return policy_year(t_entry())


def policy_year_init():
    """The policy year in force entering the valuation month, whose ledger the opening
    state holds.

    The year of policy month ``duration_mth_init() - 1``, ``(d - 1) // 12 + 1``, on a point
    in force: the year under way when the point is valued mid-year, and on a point valued
    on an anniversary the year just ended, whose renewal is month 0's first event.  0 on a
    point not yet in force, which holds no opening state, and on which every year-keyed
    recursion opens at issue, as in :mod:`~.Medical_KR_S`.  A closed form of the column, so
    that no cell is called at a month before the valuation date.
    """
    d = duration_mth_init()
    if d <= 0:
        return 0
    return (d - 1) // 12 + 1


def age(t):
    """The attained **만나이** in month t, incremented at the policy anniversary.

    ``issue_age() + duration_mth(t) // 12``, on the policy clock, twelve policy months
    apart, wherever the valuation date falls: ``age(0)`` is the attained age at the
    valuation date.  Not the 보험나이 the contract prices on — see the Space docstring.
    """
    return issue_age() + duration_mth(t) // 12


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from the month cover has
    ended, ``t = proj_len()``.  Outside cover every flow is zero, and no count cell
    evaluates a rate there: no table is read at a policy year or an attained age the policy
    does not have.
    """
    return 0 <= duration_mth(t) < end_mth()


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


# --- The opening state -------------------------------------------------------

def prem_ge_base_init():
    """base_ge at the valuation instant: the 급여 기준보험료 a month of the policy year in
    force entering month 0, :func:`policy_year_init`, KRW.

    History: :mod:`~.Medical_KR_S`'s ``prem_ge_base`` of that year, the issue premium
    re-rated at every renewal since at the References and tables then in force, read from
    the model point and never rebuilt from today's ``age_load``, ``med_trend_ge``,
    ``trend_mult`` and ``renewal_corridor`` as :mod:`~.Medical_KR_S` would.  Mid-year it is
    the year under way's base and the next renewal's prior premium; on an anniversary, the
    year just ended's, which the renewal at ``t = 0`` re-rates.  ``Data`` holds it above 0
    on a point in force and blank on one not yet in force, which reads its year-1 base from
    the issue premium instead.
    """
    return float(model_point()["prem_ge_base_init"])


def prem_np_base_init():
    """base_np at the valuation instant: the 비급여 특약 기준보험료 a month of the policy
    year in force entering month 0, KRW, the base before the 요율 상대도.

    History, as :func:`prem_ge_base_init` is, on the rider's own trend and corridor.
    ``Data`` holds it above 0 on a point in force holding the rider, 0 on one without, as
    :mod:`~.Medical_KR_S` holds it, and blank on a point not yet in force.
    """
    return float(model_point()["prem_np_base_init"])


def band_share_1_init():
    """w_1 at the valuation instant: the share of the contracts in 1단계, no claim, in the
    policy year in force entering month 0.

    History: :mod:`~.Medical_KR_S`'s ``band_share`` of that year, drawn at its renewal
    from the year before's rated claim against the claim-shape table and the thresholds
    then in force.  Mid-year it sets the year under way's relativity; in either case the
    next 무사고 share reads it, ``noclaim_share(y) = band_share(y - 1, 1) x band_share(y,
    1)``.  ``Data`` holds the five shares each from 0 to 1, summing to 1, and 0, 1, 0, 0,
    0 in the first policy year.
    """
    return float(model_point()["band_share_1_init"])


def band_share_2_init():
    """w_2 at the valuation instant: the share in 2단계, a claim below ₩1,000,000, at 100%;
    as :func:`band_share_1_init` is."""
    return float(model_point()["band_share_2_init"])


def band_share_3_init():
    """w_3 at the valuation instant: the share in 3단계, a claim from ₩1,000,000 to
    ₩1,500,000, at 200%; as :func:`band_share_1_init` is."""
    return float(model_point()["band_share_3_init"])


def band_share_4_init():
    """w_4 at the valuation instant: the share in 4단계, a claim from ₩1,500,000 to
    ₩3,000,000, at 300%; as :func:`band_share_1_init` is."""
    return float(model_point()["band_share_4_init"])


def band_share_5_init():
    """w_5 at the valuation instant: the share in 5단계, a claim of ₩3,000,000 or more, at
    400%; as :func:`band_share_1_init` is."""
    return float(model_point()["band_share_5_init"])


def noclaim_share_init():
    """nc at the valuation instant: the share of the contracts on the 10% 무사고 할인 in
    the policy year in force entering month 0.

    History, :mod:`~.Medical_KR_S`'s ``noclaim_share`` of that year: the product of that
    year's and the year before's band-1 shares.  Read mid-year as the year under way's,
    which :func:`result_prem` publishes.  ``Data`` holds it from 0 to
    :func:`band_share_1_init`, and 0 without the 무사고 할인 and before the third policy
    year, where :mod:`~.Medical_KR_S` holds it 0.
    """
    return float(model_point()["noclaim_share_init"])


def claims_np_rated_init():
    """C at the valuation instant: the rated 비급여 claim per policy of the policy year that
    closed at the valuation date, KRW.

    History: :mod:`~.Medical_KR_S`'s ``claims_np_rated_pp`` of the year just ended, from
    which the renewal at ``t = 0`` draws its band mix (:func:`band_share`), as
    :mod:`~.Medical_KR_S` draws it from a year it projected.  Present exactly on a point in
    force valued on an anniversary, where it is read; elsewhere the claim of a year a
    renewal reads is the year under way's or a later one's, expected from the tables.  A
    blank reads as NaN here, which no formula reads.
    """
    return float(model_point()["claims_np_rated_init"])


def prem_gross_mth_init():
    """gross at the valuation instant: the office premium a month of the policy year under
    way, KRW.

    History, fixed at the renewal that opened the year, at the bases, band mix, 무사고 share
    and References then in force: a discount, a relativity or a cap moved at the valuation
    date reprices no month of a year already renewed (KRLIB-SEC-PLAN.md §6.4, *Decided*
    2).  Present exactly on a point in force valued mid-year, where it is read
    (:func:`prem_gross_held`), and blank elsewhere, where the year at ``t = 0``, if any, is
    priced at today's References.  A blank reads as NaN here, which no formula reads.
    """
    return float(model_point()["prem_gross_mth_init"])


def prem_gross_held(y):
    """Whether policy year y's office premium is :func:`prem_gross_mth_init`, the column's.

    True for the policy year under way at the valuation date on a point valued in the
    middle of it, ``duration_mth_init()`` above 0 and not a whole number of years, which
    ``Data`` holds the column present on, ``y == policy_year_init()``.  False on a point
    valued on an anniversary, whose year at ``t = 0`` is renewed then, at today's
    References, on a point not yet in force, and in every later year.
    """
    d = duration_mth_init()
    return bool(d > 0 and d % 12 != 0 and y == policy_year_init())


# --- Decrements -------------------------------------------------------------

def mort_rate(t):
    """The annual mortality rate at the attained 만나이 in month t.

    The **[std]** Makeham construction of ``mort_table.csv``, read at ``age(t)`` and held
    flat at the terminal age, as in :mod:`~.Medical_KR_S`.  ``Data.mort_age_first`` and
    ``Data.mort_age_last`` check the table first, and an age below its first is refused,
    naming the point and the age, where :mod:`~.Medical_KR_S`'s lookup raised ``KeyError``
    naming neither.  0 outside cover, where ``age(t)`` is not an age the policy reaches in
    force.  On this contract **death releases the liability**: the direction of prudence
    is the reverse of every protection product in this library.
    """
    if not is_active(t):
        return 0.0
    x = min(age(t), data.mort_age_last())                            # noqa: F821
    if x < data.mort_age_first():                                    # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.mort_table().loc[(sex(), x), "mort_rate"])     # noqa: F821


def mort_rate_mth(t):
    """The monthly mortality rate in month t, from the annual rate.

    ``1 - (1 - q)^(1/12)``: a uniform force of mortality across the policy year
    **[std]**, the library-wide monthly conversion; 0 outside cover.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate(t):
    """The **annual** lapse rate in month t, from ``lapse_table.csv``.

    Keyed by the policy year, on the policy clock; policy years beyond the last row take
    that row, ``Data.lapse_last_year``, which checks the table first, where
    :mod:`~.Medical_KR_S` read ``tbl.index.max()`` in every call.  **Non-payment lapse
    only** [REG-R25 제26조]: with no surrender value there is no 보험료 자동대출납입 to break
    the fall.  0 outside cover, where :mod:`~.Medical_KR_S`'s lookup raised ``KeyError`` at
    policy year 0.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table().loc[y, "lapse_rate"])            # noqa: F821


def lapse_rate_mth(t):
    """The monthly lapse rate in month t, from the annual rate.

    ``1 - (1 - w)^(1/12)``, the library-wide conversion; 0 outside cover.  The annual rate
    is :func:`lapse_rate`; the two must not be confused.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def suspend_rate_mth(t):
    """The monthly 개인실손 중지 decrement in month t.

    ``1 - (1 - r)^(1/12)`` on the model point's annual rate; identically zero on every
    model point but 9.  A rate of the point, read at no age and no policy year.
    """
    return 1.0 - (1.0 - suspend_rate()) ** (1.0 / 12.0)


def renewal_decline(t):
    """The proportion declining the annual renewal at the end of month t.

    Non-zero only in the twelfth month of a policy year, ``(duration_mth(t) + 1) mod 12 =
    0`` on the policy clock, when the contract comes up for renewal; in the last covered
    month too, where :mod:`~.Medical_KR_S` takes it before the maturity count, kept.  The
    asymmetry is contractual: the policyholder may decline renewal and the insurer may not
    [S5] [S3].  Its rate is **[std]**, ``renewal_decline_rate``, which :func:`proj_len`
    holds from 0 to 1.  0 outside cover, where :mod:`~.Medical_KR_S`'s test fired at policy
    month -1.
    """
    if not is_active(t) or (duration_mth(t) + 1) % 12 != 0:
        return 0.0
    return renewal_decline_rate                                      # noqa: F821


def pols_if(t):
    """l(t): the number of policies in force at time t, the count that weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the count carried in from month t - 1, plus month t's
    new business, before month t's decrements.  On a point issued at ``t = 0`` that is
    exactly :mod:`~.Medical_KR_S`'s ``pols_if``.  At ``t = proj_len()`` it is 0.0, every
    survivor having left through :func:`pols_maturity` in the frame's last month, as
    :mod:`~.Medical_KR_S`'s is; 0 before issue and after that.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``"BEF_NB"``
        The count carried in from month t - 1, before month t's new business: the
        survivors of month t - 1's deaths, lapses, suspensions and renewal declines, out of
        month t - 1's ``"BEF_DECR"`` count, less month t - 1's maturities.  At
        :func:`t_entry`, the first month on the books, it is :func:`pols_if_init` (0 for a
        point issued at or after the valuation date), and the recursion reads no earlier
        month.  It runs to ``t = proj_len()``, where it is 0.0, the survivors having
        matured, and is 0 before ``t_entry()`` and after ``proj_len()``.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the count that weights month t,
        which :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after deaths, before lapses.

    ``"BEF_SUSPEND"``
        after lapses, before the 개인실손 중지 decrement.

    ``"BEF_RENEWAL"``
        after suspension, before the renewal decline, which acts only in the twelfth month
        of each policy year.

    ``"AFT_DECR"``
        l(t+1) before the horizon's maturities, the end-of-month state, and zero in the
        last covered month, the frame's last, because the projection horizon ends there.

    The last four are 0 outside cover, before any rate is read.  ``"BEF_NB"`` forms month
    t - 1's ``"BEF_DECR"`` count itself, as ``"BEF_NB"`` plus :func:`pols_new_biz` at t -
    1, and takes it through the four decrements in one product, in :mod:`~.Medical_KR_S`'s
    order, rather than calling for them: the same products in the same order, so the same
    numbers, and the chain of calls from month t back to :func:`t_entry` is one cell a
    month, where :mod:`~.Medical_KR_S`'s ``pols_if`` chain runs five: a compiled model runs
    that chain on the C stack.  The processing order — mortality, then lapse, then
    suspension, then the renewal decline — is **[std]**.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or duration_mth(t) > end_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, "BEF_NB") + pols_new_biz(t - 1))
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                * (1.0 - suspend_rate_mth(t - 1)) * (1.0 - renewal_decline(t - 1))
                - pols_maturity(t - 1))
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == "BEF_SUSPEND":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
    if timing == "BEF_RENEWAL":
        if not is_active(t):
            return 0.0
        return pols_if_at(t, "BEF_SUSPEND") * (1.0 - suspend_rate_mth(t))
    if timing == "AFT_DECR":
        if not is_active(t) or duration_mth(t) >= end_mth() - 1:
            return 0.0
        return pols_if_at(t, "BEF_RENEWAL") * (1.0 - renewal_decline(t))
    raise ValueError("invalid timing")


def pols_death(t):
    """Expected deaths at the end of month t.

    A pure liability release: on death from a cause the policy does not cover the insurer
    pays the 계약자적립액 and the 미경과보험료 [REG-R17 제7-63조제1항제1호] [REG-R25 제22조],
    nil on a one-year pure protection contract, so there is no ``claims_death``.  Zero
    outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Expected lapses at the end of month t, from the survivors of mortality.

    Pays nothing: 「이 상품은 1년만기 순수보장성 상품으로 해약환급금이 발생하지
    않습니다」 [S3].  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * lapse_rate_mth(t)


def pols_suspend(t):
    """Expected 개인실손 중지 suspensions at the end of month t.

    Zero on every model point but 9, and outside cover.  See :func:`suspend_rate`.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_SUSPEND") * suspend_rate_mth(t)


def pols_renewal_decline(t):
    """Expected renewals declined at the end of month t.

    Non-zero only in the twelfth month of each policy year, on the policy clock.  A
    separate decrement from :func:`pols_lapse` because it is a separate act: a lapse is a
    missed premium and a decline the exercise of a contractual option at a contractual
    date.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_RENEWAL") * renewal_decline(t)


def pols_maturity(t):
    """Policies whose cover ends at the scheduled end of the projection, in the last
    covered month alone.

    The count whose cover ends because the contract reaches the stated horizon of
    :func:`end_mth`, policy month ``end_mth() - 1`` on the policy clock: **nothing is
    paid**, there being no maturity benefit on a 순수보장성 contract, but the count is
    needed for the in-force roll-forward to close.  0 in every other month and outside
    cover.
    """
    if not is_active(t) or duration_mth(t) != end_mth() - 1:
        return 0.0
    return pols_if_at(t, "BEF_RENEWAL") * (1.0 - renewal_decline(t))


# --- Utilisation and severity, by policy year -------------------------------

def util_band(y):
    """The five-year utilisation band containing the attained age in policy year y.

    The lower edge of the band, ``5 ((x + y - 1) // 5)``, capped at the last band of the
    table, ``Data.util_band_last``, which checks the table first, where
    :mod:`~.Medical_KR_S` read the index's largest ``age_start`` in every call.  ``y`` is
    the contractual policy year, so the band steps at the anniversary on which the attained
    age crosses a multiple of five, wherever the valuation date falls.
    """
    x = issue_age() + y - 1
    top = data.util_band_last()                                      # noqa: F821
    return min(5 * (x // 5), top)


def util_value(y, column):
    """A column of the utilisation table at the model point's sex and the band for y.

    The frequency columns carry the model point's :func:`util_mult`; ``los_days`` does
    not, because a longer stay is not a more frequent one.  :mod:`~.Medical_KR_S`'s formula.
    """
    v = float(data.utilisation_table().loc[                          # noqa: F821
        (sex(), util_band(y)), column])
    if column == "los_days":
        return v
    return v * util_mult()


def adm_rate(y):
    """n_adm(y): admissions a year per policy giving rise to a paid claim **[std]**.

    An admission drives **both** halves of the claim, which is why it is one frequency and
    not two [R9].
    """
    return util_value(y, "adm_rate")


def los_days(y):
    """D(y): the mean length of stay per admission, days **[std]**.

    Carried because the 상급병실료 차액 cap is **₩100,000 per day averaged over the whole
    admission** [S1].
    """
    return util_value(y, "los_days")


def visit_rate_ge(y):
    """n_ge(y): 급여 통원 visits a year per policy giving rise to a paid claim **[std]**.

    4세대 merged 외래 and 처방조제 into **one visit with one deductible** [S5] [S1].
    """
    return util_value(y, "visit_rate_ge")


def visit_rate_np(y):
    """n_np(y): 비급여 통원 visits a year per policy **[std]**, before the count cap."""
    return util_value(y, "visit_rate_np")


def act_rate_physio(y):
    """a_ph(y): acts a year of 도수치료, 체외충격파치료 and 증식치료 **[std]**.

    The three **share one 50-act counter** and one ₩3,500,000 money limit [S1 특별약관
    제3조(3)제4항제1호].
    """
    return util_value(y, "act_rate_physio")


def act_rate_inject(y):
    """a_in(y): acts a year of non-covered injection **[std]** [S1 제3조(3)제4항제2호]."""
    return util_value(y, "act_rate_inject")


def act_rate_mri(y):
    """a_mr(y): acts a year of non-covered MRI or MRA **[std]**; no count limit [S1
    제3조(3)제4항제3호]."""
    return util_value(y, "act_rate_mri")


def trend_ge(y):
    """f_ge(y): the cumulative 급여 cost trend of policy year y, on the valuation clock.

    ``(1 + med_trend_ge x trend_mult)^(y - entry_year())``: the step stays at the policy
    anniversary, which every annual quantity of the contract needs, and the anniversaries
    are counted from the valuation date, so the tables are read as the valuation date's
    cost level for every point of a block, whatever its vintage (KRLIB-SEC-PLAN.md §6.4,
    *Decided* 1; D7).  :mod:`~.Medical_KR_S` counts them from issue, ``y - 1``, reading the
    tables as each contract's first-year level; on a point issued at or after the valuation
    date, whose :func:`entry_year` is 1, the two are the same, and on a point in force the
    year under way, or renewing at ``t = 0``, is at the tables' level.  The 2024 growth of
    the statutory co-payment, **1.0%**, is the anchor **[std]** [R9] [REG-R41].
    """
    return (1.0 + med_trend_ge * trend_mult()) ** (y - entry_year())  # noqa: F821


def trend_np(y):
    """f_np(y): the cumulative 비급여 cost trend of policy year y, on the valuation clock.

    ``(1 + med_trend_np x trend_mult)^(y - entry_year())``, as :func:`trend_ge`, anchored
    on the survey's **8.1%** growth in non-covered spend in 2024 [R9] [REG-R41].
    """
    return (1.0 + med_trend_np * trend_mult()) ** (y - entry_year())  # noqa: F821


def retain_rate_ge():
    """r_ge: the 급여 자기부담률, 20% [S1] or 60% outside 국민건강보험 [S1 제3조제3항제1호].

    :func:`proj_len` holds the rate the point reads from 0 to 1.
    """
    return retain_rate_ge_base if nhi_covered() else retain_rate_nonhi  # noqa: F821


def retain_rate_np():
    """r_np: the 비급여 자기부담률, 30% [S1 특별약관 제3조] or 60% outside 국민건강보험.

    :func:`proj_len` holds the rate the point reads from 0 to 1.
    """
    return retain_rate_np_base if nhi_covered() else retain_rate_nonhi  # noqa: F821


def sev_points(stream):
    """The discrete cost distribution of a severity stream, as (cost, probability) pairs.

    Eight streams, read in the file's order from ``Data.sev_table``, which checks the
    table first: each cost zero or more, each probability from 0 to 1, each stream's summing
    to 1.  The distribution and not its mean is what the model needs, because the payment is
    a kinked function of cost.  :mod:`~.Medical_KR_S`'s list.
    """
    sub = data.sev_table().loc[stream]                               # noqa: F821
    return list(zip(sub["cost"].tolist(), sub["prob"].tolist()))


def sev_mean(stream):
    """The expected cost of one event in a severity stream, KRW, before any trend;
    :mod:`~.Medical_KR_S`'s ``sum``."""
    return sum(c * p for c, p in sev_points(stream))


# --- 급여 reimbursement — the main contract ---------------------------------

def oop_incurred_ge(y):
    """C_ge(y): the 급여 본인부담금 incurred in policy year y, before any truncation.

    The quantity the 본인부담상한제 caps [S1 기본형 제3조] [REG-R53], at the cost level of
    the valuation clock (:func:`trend_ge`).
    """
    return (adm_rate(y) * sev_mean("ge_in") + visit_rate_ge(y) * sev_mean("ge_out")) \
        * trend_ge(y)


def oop_ceiling():
    """S: the 본인부담상한액 for the model point's income decile, KRW [R10].

    Read from ``Data.oop_ceilings``, which checks the table first: deciles 1 to 10, each
    ceiling above 0.  Infinite where the insured is outside the scheme, since nothing is
    refunded to a life the scheme does not cover.
    """
    if not nhi_covered():
        return float("inf")
    return float(data.oop_ceilings().loc[oop_decile(),               # noqa: F821
                                         "ceiling"])


def oop_trunc(y):
    """tau(y): the 본인부담상한제 truncation factor on the 급여 covered loss in year y.

    ``min(1, ceiling / incurred)``, a **[std]** deterministic representation, applied
    **first**, as an exclusion from covered loss [S1 제4조제3항제1호].  The ceiling runs on
    the calendar year and every contractual limit on the policy year, which this model
    does not reconcile, on either clock.
    """
    c = oop_incurred_ge(y)
    if c <= 0.0 or c <= oop_ceiling():
        return 1.0
    return oop_ceiling() / c


def claims_ge_in_pp(y):
    """paid_in(y): 급여 입원 reimbursement per policy in year y, before the annual limit.

    ``0.80 x 본인부담금`` [S1 기본형 제3조], plus the top-up of the retention past
    ₩2,000,000 a policy year [S1 제5조제4항].  The top-up's floor, ``max(0.0, retained -
    cap)``, keeps :mod:`~.Medical_KR_S`'s order, and :func:`proj_len` refuses its
    non-finite inputs.
    """
    cost = adm_rate(y) * sev_mean("ge_in") * trend_ge(y) * oop_trunc(y)
    retained = cost * retain_rate_ge()
    top_up = max(0.0, retained - cap_inpatient_retain)               # noqa: F821
    return cost * (1.0 - retain_rate_ge()) + top_up


def paid_out_per_visit(stream, floor, retain, trend):
    """The expected reimbursement of one outpatient visit of a severity stream.

    ``E[ min( max(0, c - max(floor, retain x c)), visit_cap ) ]`` over the stream's own cost
    distribution: a flat floor that becomes a percentage, then the per-visit cap.
    :mod:`~.Medical_KR_S`'s formula, its two floors in its order and its cap value first;
    :func:`proj_len` and ``Data`` refuse their non-finite inputs.
    """
    tot = 0.0
    for c, p in sev_points(stream):
        cost = c * trend
        ded = max(floor, retain * cost)
        tot += p * min(max(0.0, cost - ded), visit_cap())
    return tot


def claims_ge_out_pp(y):
    """paid_out(y): 급여 통원 reimbursement per policy in year y, before the annual limit.

    Per visit, the covered cost less ``max(d_tier, 20% x cost)``, capped per visit [S1
    기본형 제3조 <표1>], blended over the two provider tiers by :func:`clinic_share`.
    """
    tr = trend_ge(y) * oop_trunc(y)
    r = retain_rate_ge()
    clinic = paid_out_per_visit("ge_out", ded_clinic, r, tr)         # noqa: F821
    hosp = paid_out_per_visit("ge_out", ded_hospital, r, tr)         # noqa: F821
    return visit_rate_ge(y) * (clinic_share() * clinic
                               + (1.0 - clinic_share()) * hosp)


def ge_limit_factor(y):
    """The proportion of the raw 급여 claim that survives the annual limit in year y.

    상해급여형 and 질병급여형 carry **separate** limits [S1 제5조], so the raw claim is split
    by ``share_injury`` and each part capped at :func:`annual_limit`, value first.  On a
    raw claim where nothing binds the factor rounds to 1 - 2⁻⁵³ in places, which is
    :mod:`~.Medical_KR_S`'s arithmetic, kept (KRLIB-SEC-PLAN.md §6.4).
    """
    raw = claims_ge_in_pp(y) + claims_ge_out_pp(y)
    if raw <= 0.0:
        return 1.0
    lim = annual_limit()
    capped = min(share_injury * raw, lim) \
        + min((1.0 - share_injury) * raw, lim)                       # noqa: F821
    return capped / raw


def claims_ge_pp(y):
    """The whole 급여 claim per policy in policy year y, after the annual limit."""
    return (claims_ge_in_pp(y) + claims_ge_out_pp(y)) * ge_limit_factor(y)


# --- 비급여 reimbursement — the rider ---------------------------------------

def claims_np_in_pp(y):
    """paid_np_in(y): 비급여 입원 reimbursement per policy in year y, before the limit.

    ``0.70 x 비급여 의료비`` excluding the room charge, and the 상급병실료 차액 at 50%,
    capped at **₩100,000 per day averaged over the whole admission** [S1 특별약관 제3조].
    """
    tr = trend_np(y)
    base = sev_mean("np_in") * tr * (1.0 - retain_rate_np())
    room = 0.0
    for c, p in sev_points("np_room"):
        room += p * min(room_rate * c * tr,                          # noqa: F821
                        room_cap_day * los_days(y))                  # noqa: F821
    return adm_rate(y) * (base + room)


def visits_np_eff(y):
    """The 비급여 통원 visits actually covered in policy year y, capped at **100 visits a
    policy year** [S1 특별약관]; value first."""
    return min(visit_rate_np(y), visit_limit_np)                     # noqa: F821


def claims_np_out_pp(y):
    """paid_np_out(y): 비급여 통원 reimbursement per policy in year y, before the limit.

    Per visit, the covered cost less ``max(₩30,000, 30% x cost)``, then capped [S1
    특별약관 <표1>]; and the **injection carve-out** of 항암제, 항생제 and 희귀의약품, which
    leaves the ₩2,500,000 injection sub-limit for the main limit [S1 특별약관
    제3조(3)제2항].
    """
    tr = trend_np(y)
    r = retain_rate_np()
    out = visits_np_eff(y) * paid_out_per_visit("np_out", ded_np_out, r, tr)  # noqa: F821
    carve = 0.0
    if three_np():
        acts = min(act_rate_inject(y), act_limit_three)              # noqa: F821
        carve = acts * inject_carve_share * paid_per_act("inject", tr)  # noqa: F821
    return out + carve


def np_limit_factor(y):
    """The proportion of the raw main 비급여 claim that survives the annual limit.

    상해비급여형 and 질병비급여형 carry separate limits [S1 특별약관 제5조], split by
    ``share_injury`` exactly as on the 급여 side.
    """
    raw = claims_np_in_pp(y) + claims_np_out_pp(y)
    if raw <= 0.0:
        return 1.0
    lim = annual_limit()
    capped = min(share_injury * raw, lim) \
        + min((1.0 - share_injury) * raw, lim)                       # noqa: F821
    return capped / raw


def claims_np_main_pp(y):
    """The main 비급여 claim per policy in policy year y, after the annual limit; zero when
    the 특별약관 is not held."""
    if not np_rider():
        return 0.0
    return (claims_np_in_pp(y) + claims_np_out_pp(y)) * np_limit_factor(y)


# --- 3대비급여 — sub-limits, shared counters and hard annual gates -----------

def paid_per_act(stream, trend):
    """The expected reimbursement of one act of a 3대비급여 class.

    ``E[ max(0, c - max(₩30,000, 30% x c)) ]`` [S1 특별약관 제3조(3) <표1>], its floors in
    :mod:`~.Medical_KR_S`'s order.
    """
    tot = 0.0
    for c, p in sev_points(stream):
        cost = c * trend
        tot += p * max(0.0, cost - max(ded_np_out,                   # noqa: F821
                                       retain_rate_np() * cost))
    return tot


def acts_physio_eff(y):
    """a_ph_eff(y): physical-therapy acts actually covered in policy year y.

    Two gates: the **50-act counter** shared by the three treatments, and cover beyond the
    first ten acts conditional on a clinical re-assessment, ``physio_cont_prob`` **[std]**
    [S1] [R2].  The counter's and the gate's ``min`` value first; the gate's floor in
    :mod:`~.Medical_KR_S`'s order.
    """
    a = min(act_rate_physio(y), act_limit_three)                     # noqa: F821
    return min(a, physio_gate_acts) \
        + max(0.0, a - physio_gate_acts) * physio_cont_prob          # noqa: F821


def acts_inject_eff(y):
    """a_in_eff(y): injection acts actually covered in policy year y, net of the carve-out.

    Capped at the same **50 acts** a policy year on its own counter [S1 특별약관 제3조(3)
    <표1>]; the carved-out share is added in :func:`claims_np_out_pp`.
    """
    return min(act_rate_inject(y), act_limit_three) \
        * (1.0 - inject_carve_share)                                 # noqa: F821


def claims_physio_pp(y):
    """The 도수·체외충격파·증식치료 claim per policy in year y, after its sub-limit.

    Capped at **₩3,500,000** a policy year [S1 특별약관 제3조(3) <표1>]: a censored counting
    process with an annual reset, on the policy clock.
    """
    if not three_np():
        return 0.0
    return min(acts_physio_eff(y) * paid_per_act("physio", trend_np(y)),
               limit_physio)                                         # noqa: F821


def claims_inject_pp(y):
    """The 주사료 claim per policy in year y, after its ₩2,500,000 sub-limit."""
    if not three_np():
        return 0.0
    return min(acts_inject_eff(y) * paid_per_act("inject", trend_np(y)),
               limit_inject)                                         # noqa: F821


def claims_mri_pp(y):
    """The 자기공명영상진단 claim per policy in year y, after its ₩3,000,000 sub-limit and
    at **no** act count."""
    if not three_np():
        return 0.0
    return min(act_rate_mri(y) * paid_per_act("mri", trend_np(y)),
               limit_mri)                                            # noqa: F821


def claims_np_three_pp(y):
    """paid_3(y): the whole 3대비급여 claim per policy in policy year y, outside the main
    limit."""
    return claims_physio_pp(y) + claims_inject_pp(y) + claims_mri_pp(y)


def claims_np_pp(y):
    """All rider claims per policy in policy year y: the main limb and the 3대비급여."""
    return claims_np_main_pp(y) + claims_np_three_pp(y)


def claims_ann_pp(y, kind=None):
    """The claim per policy in policy year y, by kind, after every limit.

    ``"GE_IN"``, ``"GE_OUT"``, ``"NP_IN"``, ``"NP_OUT"``, ``"NP_THREE"``.  With no
    ``kind`` the sum over all five, :mod:`~.Medical_KR_S`'s ``sum`` in its order.
    """
    if kind is None:
        return sum(claims_ann_pp(y, k) for k in
                   ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE"))
    if kind == "GE_IN":
        return claims_ge_in_pp(y) * ge_limit_factor(y)
    if kind == "GE_OUT":
        return claims_ge_out_pp(y) * ge_limit_factor(y)
    if kind == "NP_IN":
        return claims_np_in_pp(y) * np_limit_factor(y) if np_rider() else 0.0
    if kind == "NP_OUT":
        return claims_np_out_pp(y) * np_limit_factor(y) if np_rider() else 0.0
    if kind == "NP_THREE":
        return claims_np_three_pp(y)
    raise ValueError("invalid kind")


def loss_incurred_pp(y):
    """The 보장대상 의료비 incurred per policy in policy year y, before any reduction.

    ``covered_loss = 급여 본인부담금 + 비급여 의료비`` [R7], the 급여 limb net of the
    본인부담상한제: the quantity the indemnity principle bounds the claim by [S1
    제37조·제38조].
    """
    ge = oop_incurred_ge(y) * oop_trunc(y)
    if not np_rider():
        return ge
    tr = trend_np(y)
    np_cost = adm_rate(y) * (sev_mean("np_in") + sev_mean("np_room")) * tr \
        + visit_rate_np(y) * sev_mean("np_out") * tr
    if three_np():
        np_cost += (act_rate_physio(y) * sev_mean("physio")
                    + act_rate_inject(y) * sev_mean("inject")
                    + act_rate_mri(y) * sev_mean("mri")) * tr
    return ge + np_cost


# --- 비급여 할인·할증 — the experience-rated renewal -------------------------

def claims_np_rated_pp(y):
    """C(y): the 비급여 claim of policy year y that counts for the 요율 상대도.

    ``(1 - reld_exempt_share) x claims_np_pp(y)``: the claims of a 산정특례 condition and of
    an insured graded 장기요양 1등급 or 2등급 struck out [S1 특별약관 제6조제3항] [REG-R54].
    A year that closed at or before the valuation date, ``12 y <= duration_mth_init()``,
    is history, which the point carries for the year just ended, :func:`claims_np_rated_init`,
    and which the renewal at ``t = 0`` of a point valued on an anniversary reads; no formula
    reads an earlier one.  Every other year's is expected from the tables, the year under
    way's at the valuation date among them.
    """
    if duration_mth_init() > 0 and 12 * y <= duration_mth_init():
        return claims_np_rated_init()
    return (1.0 - reld_exempt_share) * claims_np_pp(y)               # noqa: F821


def shape_buckets():
    """The bucket ids of the annual rated 비급여 claim distribution, in the file's order,
    from ``Data.shape_table``, which checks the table first."""
    return list(data.shape_table().index)                            # noqa: F821


def shape_share(bucket):
    """The share of contracts in a bucket of the claim-shape distribution.

    Bucket 0 is the no-claim mass, 72.9% of contracts assessed at commencement [R12], and
    it is what becomes 1단계.
    """
    return float(data.shape_table().loc[bucket, "share"])            # noqa: F821


def shape_mean():
    """The mean annual rated 비급여 claim of the shape table as tabulated, KRW;
    :mod:`~.Medical_KR_S`'s pandas sum."""
    tbl = data.shape_table()                                         # noqa: F821
    return float((tbl["share"] * tbl["claim_amount"]).sum())


def shape_rel(bucket):
    """The bucket's annual rated 비급여 claim as a multiple of the distribution's mean.

    Dimensionless by construction, so the same shape serves every model point and every
    projection year.
    """
    m = shape_mean()
    if m <= 0.0:
        return 0.0
    return float(data.shape_table().loc[bucket,                      # noqa: F821
                                        "claim_amount"]) / m


def band_of(amount):
    """The 요율 상대도 band of an annual rated 비급여 claim [S1 특별약관 제6조제3항].

    1단계 at ₩0 with no claim; 2단계 above zero and below ``band_thr_3``; 3단계 to
    ``band_thr_4``; 4단계 to ``band_thr_5``; 5단계 at or above it.  :func:`proj_len` holds
    the thresholds above 0 and in order.
    """
    if amount <= 0.0:
        return 1
    if amount < band_thr_3:                                          # noqa: F821
        return 2
    if amount < band_thr_4:                                          # noqa: F821
        return 3
    if amount < band_thr_5:                                          # noqa: F821
        return 4
    return 5


def band_relativity(b):
    """r_b: the 요율 상대도 of band b, for b in 2..5 [S1 특별약관 제6조제3항].

    100% / 200% / 300% / 400%.  Band 1's factor is solved, at :func:`reld_one`.
    """
    if b == 2:
        return reld_r2                                               # noqa: F821
    if b == 3:
        return reld_r3                                               # noqa: F821
    if b == 4:
        return reld_r4                                               # noqa: F821
    if b == 5:
        return reld_r5                                               # noqa: F821
    raise ValueError("band 1 is solved, not tabulated")


def band_share(y, b):
    """w_b(y): the share of contracts in band b at the renewal opening policy year y.

    **The band is memoryless**: the band at renewal ``y`` depends on the claim experience of
    year ``y - 1`` alone [R2], read against the fixed money thresholds off the claim-shape
    distribution rescaled to that year's mean rated claim.  In the first policy year there
    is no prior year, so every contract sits at 2단계.

    The years to the policy year in force at the valuation date, :func:`policy_year_init`,
    are history: its mix is the point's own, :func:`band_share_1_init` to
    :func:`band_share_5_init`, drawn at its renewal from claims and thresholds then in force,
    and no formula reads an earlier year's.  Every later year's is drawn as
    :mod:`~.Medical_KR_S` draws it, from the year before's rated claim
    (:func:`claims_np_rated_pp`).
    """
    if y <= policy_year_init():
        if b == 1:
            return band_share_1_init()
        if b == 2:
            return band_share_2_init()
        if b == 3:
            return band_share_3_init()
        if b == 4:
            return band_share_4_init()
        if b == 5:
            return band_share_5_init()
        return 0.0
    if y <= 1:
        return 1.0 if b == 2 else 0.0
    m = claims_np_rated_pp(y - 1)
    tot = 0.0
    for k in shape_buckets():
        if band_of(shape_rel(k) * m) == b:
            tot += shape_share(k)
    return tot


def reld_surcharge(y):
    """The surcharge pool at renewal y: the sum of ``w_b r_b`` over bands 2 to 5, which the
    wording requires be distributed to the 1단계 contracts; :mod:`~.Medical_KR_S`'s
    ``sum``."""
    return sum(band_share(y, b) * band_relativity(b) for b in (2, 3, 4, 5))


def reld_solved(y):
    """r_1 solved from revenue neutrality at renewal y, before the discount cap.

    ``r_1 = (1 - Sum_{b>=2} w_b r_b) / w_1``, within the rider [S1]: on the commencement
    distribution 72.9 / 25.3 / 0.8 / 0.7 / 0.3 [R12], 0.9575, a 4.25% discount.  On heavy
    users it falls below 0, the pool exceeding 1, which the cap absorbs: that is
    :mod:`~.Medical_KR_S`'s arithmetic, kept.
    """
    w1 = band_share(y, 1)
    if w1 <= 0.0:
        return 1.0
    return (1.0 - reld_surcharge(y)) / w1


def reld_one(y):
    """r_1: the band-1 relativity actually applied at renewal y, after the discount cap.

    ``max(reld_solved(y), 1 - reld_disc_cap)``, value first, the cap a **[std]** 5% [R1]
    [R3]; :func:`proj_len` holds ``reld_disc_cap`` to a finite number from 0 to 1, a NaN
    there being read as no cap.
    """
    return max(reld_solved(y), 1.0 - reld_disc_cap)                  # noqa: F821


def reld_active(y):
    """Whether the 요율 상대도 is applied at the renewal opening policy year y.

    Off unless the rider is held and the point elects it, and off for the policy years
    before ``reld_start_year``: the clause's application was deferred three years and
    commenced 2024-07-01 [R3] [R1].  ``reld_start_year`` is a policy year, on the policy
    clock, and a calendar date the contract writes as one (KRLIB-SEC-PLAN.md §6.4, *Decided*
    5): for a valuation after the commencement, set it to 1.
    """
    return reld_on() and y >= reld_start_year                        # noqa: F821


def reld_avg(y):
    """The average 요율 상대도 applied to the rider's premium in policy year y.

    ``w_1 r_1 + Sum_{b>=2} w_b r_b``: exactly 1 while the discount cap is slack, above 1
    once it binds.  Of the policy year in force at the valuation date, it reads the point's
    band mix; :func:`result_prem` publishes it there, the premium of a year under way being
    the point's own (:func:`prem_gross_mth`).
    """
    if not reld_active(y):
        return 1.0
    return band_share(y, 1) * reld_one(y) + reld_surcharge(y)


def noclaim_share(y):
    """nc(y): the share of contracts earning the 무사고 할인 in policy year y.

    「직전 2년간 비급여 보험금 미수령시 차기 1년간 보험료의 10%를 할인」 [R1]: a **two-year**
    lookback on the policy clock, the product of the two years' no-claim shares, treated as
    independent **[std]**.  The policy year in force at the valuation date carries its own,
    :func:`noclaim_share_init`, history; the year after it reads that year's band-1 share,
    the point's.
    """
    if not noclaim_on() or y < 3:
        return 0.0
    if y <= policy_year_init():
        return noclaim_share_init()
    return band_share(y - 1, 1) * band_share(y, 1)


# --- Premium ----------------------------------------------------------------

def basis_incr_ge(y):
    """b_ge(y): the 급여 unit's basis change at the renewal opening policy year y.

    **Not an input.**  Each priced unit is re-rated at its own claim trend, clipped to the
    ±25% corridor [S1 제30조제2항] [REG-R17 제7-63조제2항제3호], **[std]**: a rate, not a
    level, read on no clock.  The clamp keeps :mod:`~.Medical_KR_S`'s order, and
    :func:`proj_len` refuses its non-finite inputs, where a NaN trend would read as a
    re-rate of ``renewal_corridor``.
    """
    return max(-renewal_corridor,                                    # noqa: F821
               min(renewal_corridor,                                 # noqa: F821
                   med_trend_ge * trend_mult()))                     # noqa: F821


def basis_incr_np(y):
    """b_np(y): the 비급여 unit's basis change at the renewal opening policy year y.

    The same rule on the 비급여 trend.  At :func:`trend_mult` of 4.5 the unclipped re-rate
    would be 36.45% and the corridor holds it to 25%, which is model point 10.
    """
    return max(-renewal_corridor,                                    # noqa: F821
               min(renewal_corridor,                                 # noqa: F821
                   med_trend_np * trend_mult()))                     # noqa: F821


def prem_ge_base(y):
    """base_ge(y): the 급여 주계약 기준보험료 a month in policy year y, KRW.

    ``base(y) = base(y-1) x (1 + a) x (1 + b_ge(y))``, the corridor on the **age-adjusted**
    prior premium [S1 제30조].  On a point in force the recursion opens at the policy year
    in force at the valuation date, :func:`policy_year_init`, on the point's own base,
    :func:`prem_ge_base_init`, history, and each renewal from the valuation date on re-rates
    at today's References; no formula reads an earlier year.  On a point not yet in force it
    opens at issue, on the issue premium's split, as :mod:`~.Medical_KR_S`'s does.  One cell
    a year.
    """
    if y <= policy_year_init():
        return prem_ge_base_init()
    if y <= 1:
        return premium_mth_pp() * (1.0 - np_share())
    return prem_ge_base(y - 1) * (1.0 + age_load) \
        * (1.0 + basis_incr_ge(y))                                   # noqa: F821


def prem_np_base(y):
    """base_np(y): the 비급여 특약 기준보험료 a month in policy year y, KRW.

    The same recursion on the rider's own trend and its own corridor, opening as
    :func:`prem_ge_base` does, on :func:`prem_np_base_init` for a point in force.  Zero where
    the 특별약관 is not held.  The **base** premium, before the 요율 상대도 [S1 특별약관
    제6조제2항] [REG-R17 제7-63조제2항제3의2호].
    """
    if not np_rider():
        return 0.0
    if y <= policy_year_init():
        return prem_np_base_init()
    if y <= 1:
        return premium_mth_pp() * np_share()
    return prem_np_base(y - 1) * (1.0 + age_load) \
        * (1.0 + basis_incr_np(y))                                   # noqa: F821


def prem_gross_mth(y):
    """gross(y): the office premium a month in policy year y, KRW.

    ``[ base_ge(y) + base_np(y) x reld_avg(y) ] x (1 - 0.10 x nc(y))``: the annual re-rate
    inside the corridor, the one-year-lookback relativity on the rider and the
    two-year-lookback 무사고 할인 on the whole premium.  The policy year under way at the
    valuation date, on a point valued mid-year, was renewed before it, at the References
    then in force, and pays the point's own office premium, :func:`prem_gross_mth_init`
    (:func:`prem_gross_held`): a discount, a relativity or a cap moved at the valuation date
    reprices no month of it.  Every other year is renewed from the valuation date on, at
    today's References, as :mod:`~.Medical_KR_S` prices it.
    """
    if prem_gross_held(y):
        return prem_gross_mth_init()
    gross = prem_ge_base(y) + prem_np_base(y) * reld_avg(y)
    return gross * (1.0 - noclaim_disc * noclaim_share(y))           # noqa: F821


# --- Cash flows -------------------------------------------------------------

def premiums(t):
    """Premium income at the **start** of month t, an inflow.

    ``gross(y(t)) x l(t)``, the policy year on the policy clock: 월납, level within the
    policy year [R7] [R8] [S3] [S4].  There is **no 납입면제**.  0 outside cover, where no
    policy year is read.
    """
    if not is_active(t):
        return 0.0
    return prem_gross_mth(policy_year(t)) * pols_if(t)


def claims(t, kind=None):
    """Benefit outgo at the end of month t, by kind.

    ``"GE_IN"`` 급여 입원, ``"GE_OUT"`` 급여 통원, ``"NP_IN"`` 비급여 입원 including the
    상급병실료 차액, ``"NP_OUT"`` 비급여 통원 including the injection carve-out, and
    ``"NP_THREE"`` the three sub-limited 3대비급여 classes.  With no ``kind``, the sum,
    :mod:`~.Medical_KR_S`'s ``sum`` in its order.  The annual claim of the policy year is
    spread **evenly across its twelve months** **[std]**, the policy year on the policy
    clock.  Every kind is 0 outside cover, before any policy year is read.
    """
    if kind is None:
        return sum(claims(t, k) for k in
                   ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE"))
    if not is_active(t):
        return 0.0
    return pols_if(t) * claims_ann_pp(policy_year(t), kind) / 12.0


def expenses(t):
    """Maintenance expense at the end of month t: ``expense_maint_rate x premiums(t)``.

    A **[std]** split of the published 16.1% aggregate [R7].  There is **no month-0
    acquisition strain**, a product fact: what a sister library would call acquisition
    expense is in :func:`commissions` as a level rate on every premium, so nothing is
    charged on new business alone.
    """
    return expense_maint_rate * premiums(t)                          # noqa: F821


def claim_expenses(t):
    """Claim handling expense at the end of month t, on its own line:
    ``expense_claim_rate x claims(t)`` **[std]** [R7]."""
    return expense_claim_rate * claims(t)                            # noqa: F821


def commissions(t):
    """Commission outgo at the end of month t: ``comm_rate x premiums(t)``, level.

    This limb carries the acquisition element of the 16% aggregate [REG-R22]; nothing is
    charged at issue alone and nothing is clawed back, so a point in force needs no record
    of what it paid.
    """
    return comm_rate * premiums(t)                                   # noqa: F821


def net_cf(t):
    """net_cf(t): the net cash flow of month t, **income positive**.

    Premiums less every benefit limb, less maintenance expense, less claim handling
    expense, less commission.
    """
    return (premiums(t) - claims(t) - expenses(t)
            - claim_expenses(t) - commissions(t))


# --- Checks -----------------------------------------------------------------

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) - l'(t+1) - deaths - lapses - suspensions - renewal declines - maturities``,
    where ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, "BEF_NB")``, which is no part of month t's movement: a point issued
    in month t + 1 would otherwise appear to gain lives in month t from nowhere.  On a point
    issued at the valuation date it is :mod:`~.Medical_KR_S`'s residual.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB")
            - pols_death(t) - pols_lapse(t) - pols_suspend(t)
            - pols_renewal_decline(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    The tolerance is ``roll_fwd_tol`` times ``max(policy_count(), 1)``: the residual
    accumulates rounding on that many policies, and at a million :mod:`~.Medical_KR_S`'s
    absolute 1e-10 fails (KRLIB-SEC-PLAN.md §6.4, *Counts*); at one policy or fewer it is
    :mod:`~.Medical_KR_S`'s.  It reads :func:`proj_len` first, as every check does, which
    refuses the tolerances not finite.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                    # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_net_cf_resid(t):
    """The cash flow statement residual in month t; zero everywhere.

    :func:`net_cf` against ``premiums - claims - expenses - claim_expenses -
    commissions``, :mod:`~.Medical_KR_S`'s identity, which recomputes ``net_cf``'s own
    expression and so is exactly 0 at every count: it proves the statement is wired, as
    its S docstring says.
    """
    return net_cf(t) - (premiums(t) - claims(t) - expenses(t)
                        - claim_expenses(t) - commissions(t))


def check_net_cf():
    """True when the printed cash flow statement adds to ``net_cf`` in every month.

    To ``cash_tol`` unscaled, :mod:`~.Medical_KR_S`'s: the residual recomputes ``net_cf``'s
    own expression, so it is exactly 0 at any count and rounds on none.  It reads
    :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_net_cf_resid(t)) <= cash_tol                # noqa: F821
               for t in range(proj_len()))


def check_claim_shape_resid():
    """The claim-shape distribution's two normalisation residuals; zero.

    The shares must sum to 1 and the relative amounts must average to 1 under those shares;
    a negative share, which ``Data`` refuses, is caught separately, its ``max`` written
    value first so that a NaN share reaches the check.
    """
    ks = shape_buckets()
    s = sum(shape_share(k) for k in ks)
    m = sum(shape_share(k) * shape_rel(k) for k in ks)
    neg = sum(max(-shape_share(k), 0.0) for k in ks)
    return abs(s - 1.0) + abs(m - 1.0) + neg


def check_claim_shape():
    """True when the claim-shape distribution is a proper distribution with mean 1.

    It reads :func:`proj_len` first, as every check does, which refuses ``shape_tol`` not
    finite.
    """
    proj_len()
    return check_claim_shape_resid() <= shape_tol                    # noqa: F821


def check_band_shares_resid(y):
    """The 요율 상대도 band-share residual at renewal y; zero everywhere.

    The five band shares partition the in-force contracts, so they sum to 1 and none is
    negative; the ``max`` written value first, so that a NaN share reaches the check.
    """
    s = sum(band_share(y, b) for b in (1, 2, 3, 4, 5))
    neg = sum(max(-band_share(y, b), 0.0) for b in (1, 2, 3, 4, 5))
    return (s - 1.0) + neg


def check_band_shares():
    """True when the band shares partition the contracts in every policy year from
    :func:`entry_year`, the years before it being history.  It reads :func:`proj_len`
    first, as every check does."""
    proj_len()
    return all(abs(check_band_shares_resid(y)) <= roll_fwd_tol       # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_relativity_neutral_resid(y):
    """The revenue-neutrality residual of the 요율 상대도 at renewal y; zero everywhere.

    While the discount cap is slack ``Sum_b w_b r_b`` must be exactly 1; once it binds the
    residual is the shortfall below 1, written value first so that a NaN reaches the
    check; where the relativity is not in operation the average must be exactly 1 [S1].
    """
    if not reld_active(y):
        return reld_avg(y) - 1.0
    if reld_one(y) > reld_solved(y):
        return max(1.0 - reld_avg(y), 0.0)
    return reld_avg(y) - 1.0


def check_relativity_neutral():
    """True when the experience relativity is self-financing in every policy year from
    :func:`entry_year`.  It reads :func:`proj_len` first, as every check does."""
    proj_len()
    return all(abs(check_relativity_neutral_resid(y)) <= roll_fwd_tol  # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_renewal_corridor_resid(y):
    """The ±25% renewal corridor residual at renewal y; zero everywhere.

    Measured **per 위험구분단위** against the **age-adjusted** prior premium [REG-R17]
    [S1 제30조], each term's ``max`` written value first, so that a NaN reaches the check.
    0 at a renewal made before the valuation date, a year to :func:`policy_year_init`,
    whose prior premium the point does not carry; the renewal at ``t = 0`` of a point valued
    on an anniversary is measured against the point's own bases.
    """
    if y <= 1 or y <= policy_year_init():
        return 0.0
    resid = 0.0
    prev_ge = prem_ge_base(y - 1) * (1.0 + age_load)                 # noqa: F821
    if prev_ge > 0.0:
        resid += max(abs(prem_ge_base(y) / prev_ge - 1.0)
                     - renewal_corridor - 1e-12, 0.0)                # noqa: F821
    prev_np = prem_np_base(y - 1) * (1.0 + age_load)                 # noqa: F821
    if prev_np > 0.0:
        resid += max(abs(prem_np_base(y) / prev_np - 1.0)
                     - renewal_corridor - 1e-12, 0.0)                # noqa: F821
    return resid


def check_renewal_corridor():
    """True when neither priced unit moves more than 25% in a year, age effect excluded,
    in every policy year from :func:`entry_year`.  It reads :func:`proj_len` first, as
    every check does."""
    proj_len()
    return all(check_renewal_corridor_resid(y) <= roll_fwd_tol       # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_annual_limits_resid(y):
    """The contractual-limit residual in policy year y; zero everywhere.

    Every money and count limit the contract carries, tested at once; each term's ``max``
    written value first, so that a NaN reaches the check.  On every shipped model point the
    residual is zero because none of these binds on a deterministic expectation, so what
    this check proves is that the machinery is wired.
    """
    resid = 0.0
    lim2 = 2.0 * annual_limit()
    resid += max(claims_ge_pp(y) - lim2 - 1e-6, 0.0)
    resid += max(claims_np_main_pp(y) - lim2 - 1e-6, 0.0)
    resid += max(claims_physio_pp(y) - limit_physio - 1e-6, 0.0)     # noqa: F821
    resid += max(claims_inject_pp(y) - limit_inject - 1e-6, 0.0)     # noqa: F821
    resid += max(claims_mri_pp(y) - limit_mri - 1e-6, 0.0)           # noqa: F821
    resid += max(visits_np_eff(y) - visit_limit_np, 0.0)             # noqa: F821
    resid += max(acts_physio_eff(y) - act_limit_three, 0.0)          # noqa: F821
    resid += max(acts_inject_eff(y) - act_limit_three, 0.0)          # noqa: F821
    tr_ge = trend_ge(y) * oop_trunc(y)
    resid += max(paid_out_per_visit(
        "ge_out", ded_clinic, retain_rate_ge(), tr_ge)               # noqa: F821
        - visit_cap() - 1e-6, 0.0)
    resid += max(paid_out_per_visit(
        "ge_out", ded_hospital, retain_rate_ge(), tr_ge)             # noqa: F821
        - visit_cap() - 1e-6, 0.0)
    resid += max(paid_out_per_visit(
        "np_out", ded_np_out, retain_rate_np(), trend_np(y))         # noqa: F821
        - visit_cap() - 1e-6, 0.0)
    return resid


def check_annual_limits():
    """True when no contractual money or count limit is exceeded in any policy year from
    :func:`entry_year`.  It reads :func:`proj_len` first, as every check does."""
    proj_len()
    return all(check_annual_limits_resid(y) <= roll_fwd_tol          # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_indemnity_resid(y):
    """The indemnity residual in policy year y; zero everywhere.

    **The defining constraint of this product**: the claim can never exceed the 보장대상
    의료비 that produced it [S1 제37조·제38조] [S3]; the ``max`` written value first, so
    that a NaN reaches the check.
    """
    return max(claims_ann_pp(y) - loss_incurred_pp(y) - 1e-6, 0.0)


def check_indemnity():
    """True when the claim never exceeds the incurred covered loss in any policy year from
    :func:`entry_year`.  It reads :func:`proj_len` first, as every check does."""
    proj_len()
    return all(check_indemnity_resid(y) <= roll_fwd_tol              # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_oop_ceiling_resid(y):
    """The 본인부담상한제 residual in policy year y; zero everywhere.

    The 급여 covered loss after truncation may not exceed the insured's own 본인부담상한액
    [S1 제4조제3항제1호] [R10] [REG-R53]; the ``max`` written value first, so that a NaN
    reaches the check.
    """
    if not nhi_covered():
        return 0.0
    return max(oop_incurred_ge(y) * oop_trunc(y) - oop_ceiling() - 1e-6, 0.0)


def check_oop_ceiling():
    """True when the truncated 급여 covered loss stays inside the public annual ceiling in
    every policy year from :func:`entry_year`.  It reads :func:`proj_len` first, as every
    check does."""
    proj_len()
    return all(check_oop_ceiling_resid(y) <= roll_fwd_tol            # noqa: F821
               for y in range(entry_year(), policy_year(proj_len() - 1) + 1))


def check_expense_split_resid():
    """The expense-split residual; zero.

    The 6% commission, 7% maintenance and 3% claim handling are a **[std]** split of one
    published aggregate, about 16.1% of premium in 2025 [R7], and must reconcile to it.
    """
    return (comm_rate + expense_maint_rate                           # noqa: F821
            + expense_claim_rate - expense_total_rate)               # noqa: F821


def check_expense_split():
    """True when the three expense components reconcile to the published aggregate.  It
    reads :func:`proj_len` first, as every check does."""
    proj_len()
    return abs(check_expense_split_resid()) <= roll_fwd_tol          # noqa: F821


# --- Result tables ----------------------------------------------------------

def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.Medical_KR_S`'s: ``pols_if`` is the count that weights
    every cash flow on the same row, ``net_cf`` is income positive, and the five
    ``claims_*`` columns are the split the contract itself makes, summing to the whole
    benefit outgo.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_ge_in": [claims(t, "GE_IN") for t in ts],
            "claims_ge_out": [claims(t, "GE_OUT") for t in ts],
            "claims_np_in": [claims(t, "NP_IN") for t in ts],
            "claims_np_out": [claims(t, "NP_OUT") for t in ts],
            "claims_np_three": [claims(t, "NP_THREE") for t in ts],
            "expenses": [expenses(t) for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of in-force movements and decrement rates, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Medical_KR_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths, lapses, suspensions, declines and
    maturities, plus the new business of month ``t + 1``.  The rates are 0 outside cover,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_suspend": [pols_suspend(t) for t in ts],
            "pols_renewal_decline": [pols_renewal_decline(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_prem():
    """Result table of the renewal and experience-rating ledger, indexed by policy year.

    One row a policy year, from :func:`entry_year`, the year under way or renewing at the
    valuation date, to the frame's last: the years before it are history the point carries,
    and the first row holds the point's own ledger where the year began before the
    valuation month.  The five band shares, the surcharge pool, the solved and the applied
    band-1 relativity, the average relativity, the 무사고 share and the two base premiums are
    all here, so that the loop can be read off a single frame.  On a point issued at or
    after the valuation date the rows are :mod:`~.Medical_KR_S`'s, policy years 1 to the
    last.
    """
    ys = list(range(entry_year(), policy_year(proj_len() - 1) + 1))
    return pd.DataFrame(                                             # noqa: F821
        {
            "claims_np_rated_pp": [claims_np_rated_pp(y) for y in ys],
            "band_1": [band_share(y, 1) for y in ys],
            "band_2": [band_share(y, 2) for y in ys],
            "band_3": [band_share(y, 3) for y in ys],
            "band_4": [band_share(y, 4) for y in ys],
            "band_5": [band_share(y, 5) for y in ys],
            "reld_surcharge": [reld_surcharge(y) for y in ys],
            "reld_solved": [reld_solved(y) for y in ys],
            "reld_one": [reld_one(y) for y in ys],
            "reld_avg": [reld_avg(y) for y in ys],
            "noclaim_share": [noclaim_share(y) for y in ys],
            "prem_ge_base": [prem_ge_base(y) for y in ys],
            "prem_np_base": [prem_np_base(y) for y in ys],
            "prem_gross_mth": [prem_gross_mth(y) for y in ys],
        },
        index=pd.Index(ys, name="policy_year"),                      # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 0

issue_age_max = 65

max_cover_age_max = 100

reentry_period = 5.0

reentry_cycles = 2.0

max_cover_age = 100.0

renewal_decline_rate = 0.01

retain_rate_ge_base = 0.20

retain_rate_np_base = 0.30

retain_rate_nonhi = 0.60

ded_clinic = 10000.0

ded_hospital = 20000.0

ded_np_out = 30000.0

cap_inpatient_retain = 2000000.0

room_rate = 0.50

room_cap_day = 100000.0

visit_limit_np = 100.0

act_limit_three = 50.0

physio_gate_acts = 10.0

physio_cont_prob = 0.60

limit_physio = 3500000.0

limit_inject = 2500000.0

limit_mri = 3000000.0

inject_carve_share = 0.25

share_injury = 0.15

med_trend_ge = 0.010

med_trend_np = 0.081

age_load = 0.04

renewal_corridor = 0.25

band_thr_3 = 1000000.0

band_thr_4 = 1500000.0

band_thr_5 = 3000000.0

reld_r2 = 1.0

reld_r3 = 2.0

reld_r4 = 3.0

reld_r5 = 4.0

reld_disc_cap = 0.05

reld_start_year = 4.0

reld_exempt_share = 0.15

noclaim_disc = 0.10

comm_rate = 0.06

expense_maint_rate = 0.07

expense_claim_rate = 0.03

expense_total_rate = 0.16

roll_fwd_tol = 1e-10

cash_tol = 1e-06

shape_tol = 1e-09

pd = ("Module", "pandas")
