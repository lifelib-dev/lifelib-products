# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Child_KR_SEC` model; holds all formulas.

The Space is parameterized by ``point_id``, as :mod:`~.Child_KR_S`'s is:
``Projection[11]`` is an ItemSpace projecting model point 11, :mod:`~.Child_KR_S`'s anchor
cell restated in force in its third month, before the child is born::

    >>> Projection[11].result_cf()          # one row per month from the valuation date
    >>> Projection[11].result_pols()        # the two strands behind it
    >>> Projection.point_id = 4             # or switch the default

This is :mod:`~.Child_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.7). A
formula of :mod:`~.Child_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside the frame, where it read a policy month as
``t``, or where it rebuilt history from today's References and tables; every other formula
is :mod:`~.Child_KR_S`'s own. ``products/child/model-sec.md`` lists the rewritten cells
with the reason for each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model point,
however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the frame is
``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the valuation
date to the end of the frame. Row ``t`` is the same month for every point, so the frames of
a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months since the 계약일 (*gyeyagil*, the
contract date) at time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point -- positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = duration_mth(t) // 12 + 1``, the attained 보험나이 ``age(t) =
issue_age() + duration_mth(t) // 12``, the 만나이 counted from the birth month, the birth
itself and the void before it, the 태아 module's two terms and its premium, the P코드
(*P code*, perinatal) carve-out of the child's waiver, the waivers' end at 납입완료
(*napip wallyo*, the end of the premium term), the 면책기간 and the 감액기간, the 누수
(*nusu*, water-leak) gate of the liability block's 36-month cycle, the lapse curve, the
premium schedules and the 2026 저출산 discount, the premiums paid, the 환급률's duration and
run-off, the surrender charge's run-off, renewal commission from the second policy year and
the 계약해당일 (*gyeyak haedangil*, contract anniversary) at ``term_age`` on which the
contract matures. :func:`end_mth` is :mod:`~.Child_KR_S`'s frame from issue on that clock.

One input reads the valuation clock instead: expense inflation, ``inflation_factor(t) = (1
+ inflation_rate) ** (t / 12)``, its text unchanged, now running from the valuation date,
so that the maintenance charge is in valuation-date won for every point alike (D7).
Acquisition and the initial commission are charged per policy issued, in the issue month,
on :func:`pols_new_biz`, and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Child_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Child_KR_S` evaluates in projecting them, but ``pols_if_init``, now the count
already in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
:mod:`~.Child_KR_S`'s pricing diagnostics, the discount factor, the two expected present
values, the equivalence premium and its check, are not here: they are a calculation at
issue that no projection cell reads (KRLIB-SEC-PLAN.md §6.7, *Decided* 1).
``tests/test_model_conventions_kr.py`` asserts the rest cell by cell.

.. rubric:: Two strands, and the 계약자 as a second life

The in-force block is :mod:`~.Child_KR_S`'s two strands, each one cell a month from
:func:`t_entry`: :func:`pols_pay`, the policies still paying premium, and
:func:`pols_waived`, those whose premium a waiver has stopped. ``pols_if(t)`` is their sum,
the count that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``. A point in force at the
valuation date opens with its ``policy_count`` on the paying strand and its
:func:`pols_waived_init` on the waived one, a second count beside it and never a share of it
(KRLIB-SEC-PLAN.md §9 item 13), so a point every one of whose policies is waived, counting
0, is a point; one issued at or after the valuation date opens with none, and takes its
``policy_count`` as new business in its issue month, :func:`pols_new_biz`, entering the
paying strand. ``"BEF_NB"`` is the count carried in, ``pols_if`` less the month's new
business. Nothing is counted before issue: there every count, and so every cash flow, is
zero.

The premium stops on the earlier of two events read from two rows of the mortality table:
the child's trigger, and the **계약자's** (*gyeyakja*, the policyholder's) death or 50% 이상
장해, the second life, which runs from the 계약일, before the insured exists. The pair of
strands is that life's whole state: a policy still paying has a 계약자 alive and under the
threshold, or the module off; a waived one's premiums are deemed paid; and no 계약자
decrement runs on the waived strand or past 납입완료. So no column carries the 계약자's
survival. Within month ``t`` the order is **void, then the waiver, then mortality, then
lapse** **[std order]**, and each strand has its timings, :func:`pols_pay_at` and
:func:`pols_waived_at`, beside :mod:`~.Child_KR_S`'s three on the total,
:func:`pols_if_at`, which gains ``"BEF_NB"``. The waived strand takes no lapse. The frame's
last row is the terminal 계약해당일: :func:`pols_maturity` takes the lives left and the
residual 계약자적립액 is paid, so the count carried into ``t = proj_len()`` is 0.0, as
:mod:`~.Child_KR_S`'s ``pols_if(proj_len())`` is.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.Child_KR_S` carries into the month
a point is valued at, measured at the valuation instant, the start of month 0, before any
month-0 void, waiver, death, lapse or maturity:

* :func:`pols_waived_init`, the waived strand, a count, :mod:`~.Child_KR_S`'s
  ``pols_waived(d)``;
* the four 최초 1회한 (*choecho 1hoehan*, once only) diagnosis ledgers,
  :func:`frac_open_cancer_init`, :func:`frac_open_minor_cancer_init`,
  :func:`frac_open_cerebral_init` and :func:`frac_open_cardiac_init`, each the probability
  that a policy in force has not yet claimed its line, :mod:`~.Child_KR_S`'s
  ``frac_open(d, cause)``: four columns, not a companion, the set of causes being the
  model's and not the point's (KRLIB-SEC-PLAN.md §6.7, *Decided* 5);
* :func:`surr_chg_cap_pp_init`, the 표준해약공제액 (*pyojun haeyak gongjeaek*, the statutory
  surrender-charge cap) fixed at issue, :mod:`~.Child_KR_S`'s ``surr_chg_cap_pp()``, on
  every point in force (*Decided* 2).

Each column is history (UKLIB-SEC-PLAN.md K14): :mod:`~.Child_KR_S` rebuilds the waived
strand from today's 계약자 mortality, ``payer_disab_ratio`` and the child's incidences, the
ledgers from today's incidence table and ``broad_def_factor``, and the cap from the first
policy year's benefit cost on today's tables, which no splice can see. Acquisition and the
initial commission were charged at issue. Nothing else is carried: the 계약자적립액 and every
value are :mod:`~.Child_KR_S`'s closed forms of the policy month on today's published
progression, so an extract's 계약자적립액 is not read (*Decided* 4), and the 2026 discount's
window is :mod:`~.Child_KR_S`'s, the first ``prem_discount_mths`` policy months (*Decided*
3). The pre-birth months are the clock's: a point valued in utero needs nothing beyond its
two counts and its ``birth_month``.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/child/``, read at run time rather than stored inside the model. The model folder
therefore holds nothing but formulas -- no ``_data/``, no IOSpec, no embedded values -- so a
diff of the model shows logic changes only, and an input can be edited or swapped without
rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Child_KR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The six assumption tables are the files :mod:`~.Child_KR_S` reads, read in place; the model
point table is this model's own. Each table has a filename Reference and the Cells it is
read through, each checking it first, both on :mod:`~.Child_KR_SEC.Data`, reached here
through the ``data`` Reference:

=======================  ====================================  ==========================
Reference                Cells                                 File
=======================  ====================================  ==========================
model_point_file         data.model_point_table()              model_point_table_sec.csv
mort_table_file          data.mort_rates()                     mort_table.csv
incidence_file           data.incidence_rates()                incidence_table.csv
basis_file               data.basis_params()                   basis_table.csv
neonatal_file            data.neonatal_limbs()                 neonatal_table.csv
lapse_table_file         data.lapse_params()                   lapse_table.csv
av_table_file            data.av_curves()                      av_table.csv
=======================  ====================================  ==========================

.. rubric:: The age basis, and the two ages a foetal contract carries

The contract's own clock is **보험나이** (*boheom nai*, insurance age), as in
:mod:`~.Child_KR_S`: 계약일 현재 실제 만 나이 with a fraction under six months discarded
and six months or more rounded up, incrementing at each 계약해당일 (표준약관 제21조
[REG-R25]). That is what :func:`age` returns, on the policy clock, and it governs the
premium and the 보험나이 15 threshold at which the 면책기간 switches on. The decrement tables
are read at **만나이** (*man nai*, age last birthday) through :func:`age_man`, because every
public series they are built from is published on 만나이. On a 태아 contract the 계약나이 is
0 at the 계약일 [S8 제60조] and the child's 만나이 runs from birth [S8 제58조], so the two
differ by exactly ``birth_month()`` months for the life of the contract; on an ordinary
contract the offset is the [std] half-year average, taken as zero.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an analogue
-- ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for annual rates
and ``*_mth`` for their monthly counterparts, ``claims(t, kind)`` with an uppercase ``kind``
string. What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``"BEF_NB"`` timing, ``is_active`` and ``result_pols``'s new column.
``duration_mth_init``, the policy months completed at the valuation date, takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each opening-state
cell is the cell it opens with ``_init`` added. The technical notes use compact symbols
instead. The mapping is:

==========================  =================================  ===========================
Notes symbol                Cells                              Meaning
==========================  =================================  ===========================
(model point row)           model_point()                      The selected model point
t                           (the index of result_cf)           Month from valuation
(none)                      duration_mth_init()                Policy months at t = 0
u                           duration_mth(t)                    Policy months at month t
(none)                      t_entry()                          First month on the books
(none)                      is_active(t)                       Whether month t is framed
(none)                      in_cover(t)                        Whether t is in cover
n + 1                       end_mth()                          The frame from issue
(frame)                     proj_len()                         Months to the frame's end
b                           birth_month()                      Policy month of birth
m                           prem_period_mths()                 납입기간 in months
x                           issue_age()                        보험나이 at the 계약일
x + floor(u/12)             age(t)                             Attained 보험나이
y(t)                        age_man(t)                         Attained 만나이
S_j                         sum_assured(cover)                 보험가입금액 of cover j
P                           premium_mth_pp(t)                  Monthly premium, all streams
q(y)                        mort_rate(t)                       Annual mortality, insured
i_j(y)                      inc_rate(t, cause)                 Annual incidence of cause j
i_j(y)                      inc_rate_by_age(x, cause)          The same, keyed by 만나이
w(t)                        lapse_rate(t)                      Annual lapse rate
v(t)                        void_rate_mth(t)                   Pre-birth 무효 rate
omega(t)                    waiver_rate(t)                     Annual 납입면제 rate
omega_C(y)                  waiver_rate_child_by_age(x)        The child's, by 만나이
(none)                      policy_count()                     Paying policies counted
l(0)                        pols_if_init()                     Count in force at t = 0
(none)                      pols_new_biz(t)                    Policies issued in month t
(lives at t = 0)            pols_on_books()                    Both strands at t = 0
l_W(0)                      pols_waived_init()                 Waived strand at t = 0
F_ca(0)                     frac_open_cancer_init()            Cancer ledger at t = 0
F_mc(0)                     frac_open_minor_cancer_init()      유사암 ledger at t = 0
F_ce(0)                     frac_open_cerebral_init()          Cerebral ledger at t = 0
F_cd(0)                     frac_open_cardiac_init()           Cardiac ledger at t = 0
X(0) fixed                  surr_chg_cap_pp_init()             표준해약공제액 carried in
l(t)                        pols_if(t)                         In force, start of month t
(intra-month timing)        pols_if_at(t, timing)              BEF_NB / BEF_DECR / ...
l_P(t)                      pols_pay(t)                        Of which still paying
(intra-month timing)        pols_pay_at(t, timing)             The paying strand's
l_W(t)                      pols_waived(t)                     Of which waived
(intra-month timing)        pols_waived_at(t, timing)          The waived strand's
AV(t)                       av_pp(t)                           계약자적립액 per policy
CV(t)                       cv_pp(t)                           해약환급금 per policy
X(t)                        surr_chg_pp(t)                     Unamortised 해약공제액
CF(t)                       net_cf(t)                          Net cash flow, income +
==========================  =================================  ===========================

Every state variable is a **time-point** value at time ``t``, as in :mod:`~.Child_KR_S`:
``av_pp``, ``cv_pp``, ``cv_std_pp``, ``surr_chg_pp``, ``refund_ratio``, ``cum_prem_pp`` and
``prem_foetal_paid_pp`` are read at the start of month ``t``, before that month's premium,
at policy month ``duration_mth(t)``, 0 at the 계약일; the counts likewise. The four exit
payments of month ``t`` fall at its end and are valued on those start-of-month quantities
**[std]**.

.. rubric:: The pre-birth period, and what is in force in it

As in :mod:`~.Child_KR_S`: cover attaches **at birth and not at the 계약일** --
「제53조의 태아는 출생시에 피보험자가 됩니다」 [S8 제54조] -- so :func:`born` is false, every
cover on the child's own life is identically zero, and there is neither mortality nor
morbidity on the insured, in the policy months before ``birth_month()``. What is in force
instead is the 태아보장기간, whose limbs pay from the date of birth; the premium, on all
three streams; and a **void decrement**, which returns every premium paid [S8 제56조] [S9].
A point valued in utero carries its two counts and nothing else: the void, both premium
streams and the module's terms are the policy clock against ``birth_month()``.

.. rubric:: The contract's bounds

:mod:`~.Child_KR_S` enforces its text codes and nothing else. :func:`proj_len` holds a point
to the contract through lower-case References: an issue age from ``issue_age_min``, 0, to
``issue_age_max``, 30, the pre-2023 generation's envelope, the current one being 태아 to
15 [S2] [S1]; a ``term_age`` at most ``term_age_max``, 110, the longest cover found [S4]; a
birth month at most ``birth_month_max``, 6, on a 태아 point [S8 제61조]; and a 계약자 aged
``payer_age_min``, 20, to ``payer_age_max``, 47, where the 계약자's waiver is attached
[S2]. ``Data`` holds the menus: the 만기 ladder, 10, 20, 30, 80, 90, 100 or 110세 [S2]
[S4]; the 납입기간, 10, 15, 20, 25 or 30 years and no longer than the cover; a 태아 point
issued at 계약나이 0 and born from policy month 1; and a 면책기간 only from 보험나이 15 and
never on a 태아 point [S3] [S11] (KRLIB-SEC-PLAN.md §6.7, *Decided* 8). Each bound is an
int, read only by refusals: set each as a whole number, and ``issue_age_min`` at 0 or more,
the 계약나이 of a 태아 point [S8 제60조], a domain chosen, below which a frame would outrun
the contract's longest cover.

.. rubric:: What S lets leave its range

:mod:`~.Child_KR_S` caps no rate. Past 1, ``1 - (1 - r)^(1/12)`` is complex, and it raises
an unnamed ``TypeError`` at the next comparison; a zero incidence pivot or first-year lapse
rate is a ``math.log`` domain error; a flag read with ``bool(int(...))`` raises unnamed at a
blank and truncates a fraction; and a NaN ``cv_floor_ratio`` or ``surr_chg_cap_months`` is
read as no floor or no cap with every check True; and an expense inflation below -1 makes
``(1 + r) ** (t / 12)`` complex in every month that is not a multiple of twelve, which only
its pricing check, dropped here, met, as an unnamed ``TypeError``. ``Data`` refuses each
table value and column outside its range before a projection reads it, and :func:`proj_len`
the References outside their domains, the inflation below -1 among them, and each product of
a rate with a factor that would pass 1 at an age the point's cover reads: the insured's
mortality times ``mort_be_factor``, the 계약자's times ``1 + payer_disab_ratio``, the broad
definitions' incidence times ``broad_def_factor`` and the child's waiver rate (§6.7, *S's
own defects met*). The floors S writes bound first, ``max(0.0, x)``, keep S's operands where
``x`` is a number and the NaN where it is not, so that a NaN reaches the checks. Two of S's
choices that move numbers are kept, as :mod:`~.Child_KR_S` has them: the void refunds the
*scheduled* premium, which overstates the refund under the 2026 discount and on the waived
strand (§6.7, *Decided* 7).

.. rubric:: Sign convention

:func:`net_cf` is **income positive** -- premiums less every benefit line, less the claim
handling expense, less expenses, less commission -- the library-wide sign, so there is no
outgo-positive ``liability_cf`` companion. Office premium falls at the start of month ``t``;
benefits, the 계약자적립액 on death, the 해약환급금 on lapse, the premium refund on a
pre-birth void and the claim-handling expense at the end.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda point_id: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

# --- the model point ---

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    The row ``point_id`` of this model's own table, which carries the in-force interface
    beside :mod:`~.Child_KR_S`'s columns, checked as :mod:`~.Child_KR_SEC.Data` reads it.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def policy_id():
    """The policy identifier of the selected model point, ``str()`` of its column.

    A label alone: no formula reads it.  ``Data`` holds it to text, so that ``str()``
    returns the column's own value, as :mod:`~.Child_KR_S`'s does.
    """
    return str(model_point()["policy_id"])


def sex():
    """The sex (M / F) of the insured: a rating factor and a key into every basis table.

    On a **태아** contract the sex is not known at issue and the contract is 「일단 남자
    아이를 기준으로」 priced, trued up after delivery [R3] [S8].  The composite adopts the
    male-rate convention and **does not model the true-up** [S11].  ``Data`` holds the column
    to M or F, so the refusal here is never met.
    """
    v = str(model_point()["sex"])
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def issue_age():
    """x: the **보험나이** of the insured at the 계약일, not at the valuation date.

    ``0`` on a 태아 contract, where 「계약일에 있어서의 피보험자의 계약나이는 0세로
    합니다」 [S8 제60조], which ``Data`` requires.  The current issue-age envelope is 태아 ~
    보험나이 15세 [S2] [S4] [S5] [S6]; the pre-2023 generation of the same product lines
    accepted to 30 [S1] [S7], shipped as a documented historic variant.  :func:`proj_len`
    holds it from ``issue_age_min`` to ``issue_age_max``, and ``Data`` to a whole number,
    which :mod:`~.Child_KR_S`'s ``int`` would truncate, 0 or more.
    """
    return int(model_point()["issue_age"])


def foetal():
    """True where the contract is a **태아가입** -- written before the insured exists.

    The 태아가입특칙 makes it possible: a 태아 has no legal personality and cannot be the
    피보험자 of an 인보험 contract, so 「제53조의 태아는 출생시에 피보험자가 됩니다」 [S8
    제54조] [R3].  ``Data`` holds the column to 0 or 1, where :mod:`~.Child_KR_S`'s
    ``bool(int(...))`` raised unnamed at a blank and read 0.5 as off.
    """
    return bool(int(model_point()["foetal"]))


def birth_month():
    """b: the policy month in which the insured is born; 0 on an ordinary contract.

    **5 on the anchor cell [std].**  [S8 제61조] caps the pre-birth period at six months by
    moving the 계약일 back where the birth falls later than that; the neonatal riders close
    at 임신 22주 [S5].  On the policy clock: a point valued in utero is born in month
    ``birth_month() - duration_mth_init()``.  ``Data`` holds it to a whole number, 1 or more
    on a 태아 point and 0 on any other, and :func:`proj_len` to ``birth_month_max`` on a
    태아 point.
    """
    return int(model_point()["birth_month"]) if foetal() else 0


def issue_age_man():
    """The 만나이 of the insured at the 계약일: 0 on a 태아 contract.

    On an ordinary contract the 만나이 is taken equal to the 보험나이, a **[std]**
    simplification; on a **태아** contract the offset is exactly :func:`birth_month`
    months.
    """
    return 0 if foetal() else issue_age()


def term_age():
    """The 보험나이 at which the 보험기간 ends: **100** on the composite.

    Observed maxima: 100세 at four carriers [S1] [S2] [S5] [S6] and **110세** at one [S4].
    ``Data`` holds it to the 만기 ladder, 10, 20, 30, 80, 90, 100 or 110세 [S2] [S4], and
    :func:`proj_len` to ``term_age_max``.
    """
    return int(model_point()["term_age"])


def prem_period_years():
    """The 납입기간 of the core covers in years: **20** on the composite.

    Observed 10 / 15 / 20 / 25 / 30년납 on the 100세만기 forms [S2] [S4], the menu ``Data``
    holds it to, no longer than the cover.
    """
    return int(model_point()["prem_period_years"])


def prem_period_mths():
    """m: the 납입기간 of the core covers in policy months, ``12 x prem_period_years()``."""
    return 12 * prem_period_years()


def prem_end():
    """The last policy month in which a core premium falls due, ``prem_period_mths() - 1``.

    The premium is payable **monthly in advance**, so a 20년납 contract pays in policy months
    0 to 239 and 납입완료 falls at policy month 240, where the 무해지 surrender-value step
    sits [S2].
    """
    return prem_period_mths() - 1


def premium_mth():
    """P_core: the monthly office premium of the core covers, a **model point input**.

    **₩28,000 on the anchor cell [std]**, being ₩27,000 of core 보장보험료 and ₩1,000 for
    the 계약자 waiver module; **₩27,000 on the calibration cell** [S11] [R12].  No Korean
    carrier publishes a rate table by age and duration [REG-R2] [REG-R4], so the office
    premium enters as an input rather than being computed.  ``Data`` holds it above 0:
    :func:`acq_cost_months` divides by it.
    """
    return float(model_point()["premium_mth"])


def premium_foetal_mth():
    """P_foetal: the monthly premium of the 태아 module, 전기납 over its own short term.

    **₩3,000 on the anchor cell [std]**: a 태아 contract carries a second, short term with
    its own premium [S2] [S1].  0 on a point that is not a 태아가입.
    """
    return float(model_point()["premium_foetal_mth"]) if foetal() else 0.0


def foetal_cover_end():
    """The policy month at which the 태아 module's cover ends: ``birth_month() + 12``.

    The 태아보장기간 and the **1년만기 전기납** 신생아 block that follows it [R5] [S2] [S5].
    On the anchor cell that is policy month 17.  0 on a point that is not a 태아가입.
    """
    return birth_month() + 12 if foetal() else 0


def foetal_prem_end():
    """The last policy month in which a 태아 module premium falls due, one before its term.

    The module's premium is 전기납 and payable monthly in advance, so a term ending at
    policy month 17 collects in policy months 0 to 16 [S2] [S1].  -1 on a point that is not
    a 태아가입.
    """
    return foetal_cover_end() - 1 if foetal() else -1


def cv_form():
    """The surrender-value form: ``std``, ``susp`` or ``graded``.

    ``std``
        **표준형** -- 해약환급금 = 순보험료식 계약자적립액 less the 해약공제액, floored at
        zero [S2] [S1] [REG-R19 제7-66조제1항제1호].  The base run.

    ``susp``
        **해약환급금 미지급형** -- nil during the 납입기간 and ``cv_floor_ratio()`` of the
        표준형 value afterwards [S2] [S11] [REG-R19 제7-66조제4항].

    ``graded``
        **해약환급금 미지급형Ⅲ** -- the published ten-step ladder, 5% of the 표준형 value in
        the two years after 납입완료 rising in 5-point steps every two years to 50%
        eighteen years after it [S1].

    ``Data`` holds the column to the three, so the refusal here is never met.
    """
    v = str(model_point()["cv_form"])
    if v not in ("std", "susp", "graded"):
        raise ValueError("invalid cv_form")
    return v


def cv_floor_ratio():
    """k: the suppressed form's fraction of the notional 표준형 value after 납입완료.

    **0.50**, the regulatory floor of 감독규정 제7-66조제4항제2호 [REG-R19] [REG-R28].
    ``Data`` holds it to a number from 0 to 1: a NaN, which :mod:`~.Child_KR_S` read as no
    floor and paid nothing after 납입완료 with every check True, is refused.
    """
    return float(model_point()["cv_floor_ratio"])


def waiver_child():
    """True where the **child's** 보험료 납입면제 is attached.  On in the base run.

    Triggers: 50% 이상 후유장해, the **7대질병** and a **중대한특정상해수술** [S2].  ``Data``
    holds the column to 0 or 1.
    """
    return bool(int(model_point()["waiver_child"]))


def waiver_payer():
    """True where the **계약자's** 보험료 납입면제 module is attached.  On in the base run.

    「보험료 납입기간 중 … 계약자가 사망 또는 … 장해지급률이 50% 이상인 장해상태가 되었을
    때에는 차회 이후의 보험료 납입을 면제하여 드립니다」 [S10 제22조제1항]: a **decrement on
    a life who is not the insured**.  ``Data`` holds the column to 0 or 1.
    """
    return bool(int(model_point()["waiver_payer"]))


def payer_age():
    """The **만나이** of the 계약자 at the 계약일: 33 on the composite **[std]**.

    33 is the mid-point of the 20~47세 band the mother-side riders themselves state [S2].
    Read only where the 계약자's waiver is attached, where :func:`proj_len` holds it from
    ``payer_age_min`` to ``payer_age_max``; ``Data`` holds it to a whole number on every
    point.
    """
    return int(model_point()["payer_age"])


def payer_sex():
    """The sex of the 계약자, a key into the same mortality table as the insured.

    Male on the composite **[std]**; a female 계약자 is a model-point variant.  The 계약자
    **may be changed** during the contract, which no retrieved wording addresses, so the
    composite holds the 계약자 fixed [unverified].  ``Data`` holds the column to M or F.
    """
    v = str(model_point()["payer_sex"])
    if v not in ("M", "F"):
        raise ValueError("invalid payer_sex")
    return v


def sum_assured(cover):
    """S_j: the 보험가입금액 of cover ``j``, read from the model point.

    The [R12] comparison basis's rider set, plus a 유사암 tier and a 태아 module.  At the
    anchor cell: ``disability`` ₩100,000,000 (paid as 보험가입금액 × 장해지급률),
    ``disease_disab`` ₩10,000,000, ``cancer`` ₩10,000,000, ``minor_cancer`` ₩2,000,000,
    ``cerebral`` and ``cardiac`` ₩10,000,000 each, ``surgery`` ₩5,000,000,
    ``fracture`` ₩400,000, ``burn`` ₩200,000, ``liability`` ₩100,000,000 and ``neonatal``
    ₩10,000,000.  ``Data`` holds each to a number, 0 or more.
    """
    return float(model_point()["sa_" + cover])


def hosp_daily():
    """The 입원일당 per day: **₩40,000**, on a 1~180일 per-stay basis [R12] [S2]."""
    return float(model_point()["hosp_daily"])


def broad_def():
    """True where the two adult-disease limbs are written on the **broad** KCD ranges.

    The switch multiplies both incidences by ``broad_def_factor`` **[std]** [S11] [S2]
    [R12].  ``Data`` holds the column to 0 or 1, and :func:`proj_len` the product at or
    below 1 at every age the point's cover reads.
    """
    return bool(int(model_point()["broad_def"]))


def waiting_mths():
    """The 면책기간 in months before the 암보장개시일: **0** on the anchor cell.

    Applied only where the insured is 보험나이 15 or more at the 계약일, and never on a
    태아가입용 cover [S3] [S11] [R5].  The rule is tested **at the 계약일 and not at the
    claim date**, on the policy clock.  ``Data`` holds it to 0 below 보험나이 15 and on a
    태아 point, where :mod:`~.Child_KR_S` read it raw (KRLIB-SEC-PLAN.md §6.7, *Decided* 8).
    """
    return int(model_point()["waiting_mths"])


def reduction_mths():
    """The 감액기간 in months, during which a diagnosis benefit pays half: **0**.

    The market has moved to 감액없음 [S1] [S3] [S11]; where a 감액 survives it is a
    first-year 50% [S6] [S11].  A **태아 contract may not be subject to 감액 at all** [R2],
    and the disapplication is applied here rather than left to the model point.
    """
    return 0 if foetal() else int(model_point()["reduction_mths"])


def prem_discount_rate():
    """The 2026 저출산 premium discount, as a fraction of the office premium.  0 in base.

    From 2026-04-01, a **1%–5% discount for one year** [R6].  ``Data`` holds it to a number
    from 0 to 1, where a rate past 1 made every premium negative without a word.
    """
    return float(model_point()["prem_discount_rate"])


def prem_discount_mths():
    """The number of policy months over which the 2026 저출산 discount runs: 12 where on.

    The window is :mod:`~.Child_KR_S`'s, the first ``prem_discount_mths`` policy months from
    the 계약일.  [R6] admits pre-existing contracts from a qualifying event, so a contract
    that qualifies after issue has a window starting then, which this model, as
    :mod:`~.Child_KR_S`, cannot express (KRLIB-SEC-PLAN.md §6.7, *Decided* 3).
    """
    return int(model_point()["prem_discount_mths"])


def lapse_basis():
    """Which of the three shipped lapse vectors this model point uses.

    ``loglinear`` is the 2024 계리가정 guideline's 원칙모형 [REG-R27] [R11] and the base;
    ``disclosed`` the 적용해지율 one carrier actually publishes [S1]; ``flat`` a level
    comparison vector.  ``Data`` holds the column to the three, each a basis the lapse
    table holds, so the refusal here is never met.
    """
    v = str(model_point()["lapse_basis"])
    if v not in set(data.lapse_params().index):                      # noqa: F821
        raise ValueError("invalid lapse_basis")
    return v


def mort_be_factor():
    """The multiplicative adjustment from the shipped table to a best estimate.

    1.0 in the base run; one model point runs at 1.10.  It is not applied to the 계약자.
    ``Data`` holds it to a number, 0 or more, and :func:`proj_len` the insured's mortality
    times it at or below 1 at every age the point's cover reads.
    """
    return float(model_point()["mort_be_factor"])


# --- the in-force interface ---

def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the **paying** policies in force then,
    before any month-0 event: :mod:`~.Child_KR_S`'s ``pols_pay(d)``; the waived strand is
    its own column, :func:`pols_waived_init`, so a point every one of whose policies is
    waived counts 0 here (KRLIB-SEC-PLAN.md §6.7, *Decided* 6).  Any other point counts the
    policies it issues.  Either way the count enters the projection once: through
    :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the issue month for the
    second.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 3 for the anchor cell valued in utero, 0 for a
    point issued at the valuation date, and -13 for one to be issued 13 months after it,
    which ``Data`` admits up to ``future_horizon_mth`` months ahead.  It is read as
    ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes from the
    model point.
    """
    return int(model_point()["duration_mth"])


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from the 계약일, and the two move together.  A closed form,
    where ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers,
    without a call chain as long as the frame.  Negative before issue.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion: the two strands and the four ledgers
    open there, from the opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month the frame ends at: :mod:`~.Child_KR_S`'s frame from issue.

    ``12 (term_age - issue_age) + 1``, the frame's exclusive end on the policy clock: 1,201
    on the anchor cell.  Its last row, policy month ``end_mth() - 1``, is the terminal
    계약해당일 at ``term_age``, where cover has ended, :func:`pols_maturity` takes the
    lives left and the residual 계약자적립액 is paid; the months of cover are policy months
    0 to ``end_mth() - 2``.  On a 태아 contract the terminal date is fixed by the 계약일
    and not by the birth.
    """
    return 12 * (term_age() - issue_age()) + 1


def is_active(t):
    """Whether month t is inside the frame from issue: issued, and not past the terminal
    계약해당일.

    ``0 <= duration_mth(t) < end_mth()``.  False before issue and from ``t = proj_len()``
    on.  Outside it every count is zero and no rate or value is read: no table is read at an
    age or a policy month the policy does not have.  The frame's last row, the terminal
    계약해당일, is inside it, its rates and values read for the reports as
    :mod:`~.Child_KR_S` reads them, and outside cover: :func:`in_cover` is False there.
    """
    return 0 <= duration_mth(t) < end_mth()


def in_cover(t):
    """Whether month t is a month of cover: issued, and before the terminal 계약해당일.

    ``0 <= duration_mth(t) < end_mth() - 1``, on the policy clock: the months in which the
    void, the waivers, deaths and lapses happen and the premiums, the benefits and the
    expenses move.  False at the frame's last row, which carries the maturing count and the
    residual 계약자적립액, and outside the frame.
    """
    return 0 <= duration_mth(t) < end_mth() - 1


def pols_if_init():
    """l at t = 0: the policies in force as month 0 opens, before its decrements.

    On a point in force at ``t = 0`` (``duration_mth_init() > 0``), the paying policies
    carried in, ``policy_count()``, and the waived strand, :func:`pols_waived_init`; 0 on a
    point issued at or after the valuation date, whose policies enter through
    :func:`pols_new_biz` in the issue month instead, as in ``basiclife.BasicTerm_SE``.  So on
    a point issued at ``t = 0`` this is 0, and ``pols_if(0)`` is the issued count; and
    ``pols_if_at(t_entry(), "BEF_NB")`` is this on every point.
    """
    if duration_mth_init() <= 0:
        return 0.0
    return policy_count() + pols_waived_init()


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.  New business enters the paying strand, and
    acquisition and the initial commission are charged on it.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_on_books():
    """The lives on the books at the valuation instant, every count the checks carry.

    ``policy_count()``, the paying policies or the count issued, plus the waived strand,
    :func:`pols_waived_init`.  The count checks' residuals and the cash flow statement's
    round on that many lives, so their tolerances scale by it, at one life or fewer
    :mod:`~.Child_KR_S`'s (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*: a tolerance scaled by a count counts every count its
    residual's terms carry).  On a new-business twin it is the count issued, 1.0, and the
    tolerances are :mod:`~.Child_KR_S`'s.
    """
    return policy_count() + pols_waived_init()


# --- the opening state ---

def pols_waived_init():
    """The waived strand at the valuation instant: the policies whose premium a waiver has
    stopped.

    :mod:`~.Child_KR_S`'s ``pols_waived(d)``, read from the model point, counted as the
    policies are, as ``policy_count`` counts the paying ones: a second count beside it, never
    a share of it (KRLIB-SEC-PLAN.md §9 item 13).  It pays no premium, is paid every benefit,
    takes the void and the insured's mortality and no lapse.  History: :mod:`~.Child_KR_S`
    rebuilds it from today's 계약자 mortality times ``1 + payer_disab_ratio`` and the
    child's incidences, which no splice can see.  ``Data`` holds it a number, 0 or more, and
    0 on a point not yet in force and at a ``duration_mth`` at or before the first policy
    month in which a waiver of the point can fire, none having fired yet.
    """
    return float(model_point()["pols_waived_init"])


def frac_open_cancer_init():
    """F_ca at the valuation instant: the share of the policies in force whose 암진단비
    (cancer diagnosis) line is still open, unclaimed.

    :mod:`~.Child_KR_S`'s ``frac_open(d, "cancer")``, read from the model point.  The
    diagnosis benefits are **최초 1회한** [S1] [S2] [S11], so the exposure is the part of
    the block whose line is open.  History: :mod:`~.Child_KR_S` rebuilds it from today's
    incidence table.  ``Data`` holds it a number from 0 to 1, and 1 on a point not yet in
    force and at a ``duration_mth`` at or before the birth, no diagnosis having drained it.
    """
    return float(model_point()["frac_open_cancer_init"])


def frac_open_minor_cancer_init():
    """F_mc at the valuation instant: the share of the policies in force whose 유사암진단비
    line is still open.

    :mod:`~.Child_KR_S`'s ``frac_open(d, "minor_cancer")``, read from the model point, held
    as :func:`frac_open_cancer_init` is.
    """
    return float(model_point()["frac_open_minor_cancer_init"])


def frac_open_cerebral_init():
    """F_ce at the valuation instant: the share of the policies in force whose 뇌출혈진단비
    (cerebral) line is still open.

    :mod:`~.Child_KR_S`'s ``frac_open(d, "cerebral")``, read from the model point, held as
    :func:`frac_open_cancer_init` is.  History of ``broad_def_factor`` too, on a broad
    point.
    """
    return float(model_point()["frac_open_cerebral_init"])


def frac_open_cardiac_init():
    """F_cd at the valuation instant: the share of the policies in force whose
    급성심근경색증진단비 (cardiac) line is still open.

    :mod:`~.Child_KR_S`'s ``frac_open(d, "cardiac")``, read from the model point, held as
    :func:`frac_open_cancer_init` is.
    """
    return float(model_point()["frac_open_cardiac_init"])


def surr_chg_cap_pp_init():
    """The 표준해약공제액 fixed at issue, per policy, carried by a point in force.

    :mod:`~.Child_KR_S`'s ``surr_chg_cap_pp()``, the lesser of 감독규정 [별표 14]'s formula
    and ``surr_chg_cap_months`` months of premium [REG-R20] [REG-R29], fixed at the 계약일.
    History: the formula's second term is the notional 보험가입금액 of [별표 15] 제9호, the
    first policy year's risk premium over q(40, M), which reads that year's ledgers,
    incidences and 태아 module, so today's tables would rebuild another number; and a point
    in force cannot read its first year back, which lies before the valuation date.
    Required on every point in force, whichever limb binds (KRLIB-SEC-PLAN.md §6.7,
    *Decided* 2), a number, 0 or more; blank on a point not yet in force, whose cap
    :func:`surr_chg_cap_pp` computes by :mod:`~.Child_KR_S`'s rule, and read there as NaN
    by nothing.
    """
    return float(model_point()["surr_chg_cap_pp_init"])


# --- the timeline ---

def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 1,201 for the anchor cell issued at ``t = 0``,
    1,198 for it in force in its third month, 1 at its terminal 계약해당일, a frame of one
    row whose count matures, and the frame from issue plus ``k`` for a point issued ``k``
    months after the valuation date.  The frame is ``t = 0, 1, ..., proj_len() - 1``;
    ``proj_len()`` is its exclusive end and the row count of :func:`result_cf`, whose last
    row is the terminal 계약해당일.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point, first, a Reference outside the domain it has on every point, so that a
      value one point refuses every point refuses, whatever the point (KRLIB-SEC-PLAN.md §4,
      after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*, *of
      M5* and *of M7*).  A bound of the contract that is not a whole number,
      ``issue_age_min``, ``issue_age_max``, ``term_age_max``, ``birth_month_max``,
      ``payer_age_min`` or ``payer_age_max``, which only refusals read: no comparison with
      NaN holds, so at NaN each would bound nothing, and at an infinity it bounds nothing,
      or its refusal's ``int()`` raises ``OverflowError`` in place of the message.
      ``issue_age_min`` below 0, a domain chosen: 0 is the 계약나이 of a 태아 point [S8 제60조], the
      youngest the contract issues at, and below it an issue age the frame accepted would
      run a frame past the contract's longest cover, which the compiled model's caches are
      sized from.  ``term_age_max`` past 120, the age :func:`mort_rate_at_age` clamps to, a
      domain chosen.  ``ref_age`` not a whole number of years from 0 to 120, and ``ref_sex``
      not M or F, the 기준연령 요건 the notional 보험가입금액 is read at, where :mod:`~.Child_KR_S`'s
      table lookup raised a bare ``KeyError``; ``surr_chg_max_coef`` and
      ``surr_chg_max_years``, the 해약공제계수's cap and the 해약공제기간's, not whole numbers, 0 or
      more, which a compiled model would truncate as they are set (JPLIB-SEC- PLAN.md §4,
      *Decided at the review of M12*); and ``liability_cycle_mths`` not a whole number of
      months, 1 or more, the liability block's renewal cycle, which :mod:`~.Child_KR_S`
      divided by without a word at 0.  ``roll_fwd_tol`` and ``val_tol`` not finite numbers:
      at infinity every check would pass whatever it compares, and at NaN or minus infinity
      each would fail.  ``surr_chg_prem_rate``, ``surr_chg_sa_rate`` and
      ``surr_chg_cap_months`` not finite numbers, 0 or more: points issued at or after the
      valuation date alone read them, and a NaN cap's months read as no cap
      (KRLIB-SEC-PLAN.md §4, *Settled by Term's E step*).  ``acq_cost_ratio`` not a finite
      number, 0 or more, ``comm_init_share`` not a number from 0 to 1, and
      ``comm_renewal_rate`` not a finite number, 0 or more, which a point past its premium
      term never reads, each a domain chosen.  Last, ``inflation_rate`` below -1, minus
      infinity among it: below -1 :func:`inflation_factor`'s ``(1 + inflation_rate) ** (t /
      12)`` has no real value, Python's power giving a complex number in every month that is
      not a multiple of twelve, which no check would catch, the complex expenses cancelling
      in :func:`check_net_cf`'s residual, and a compiled model's ``pow`` NaN, where
      :mod:`~.Child_KR_S`'s dropped pricing check raised an unnamed ``TypeError``.  The
      three expenses are not refused, nor the inflation at NaN or plus infinity: a value not
      finite reaches :func:`net_cf` and fails :func:`check_net_cf`, or, on a frame it does
      not reach, changes no number; and ``decl_rate``, ``min_guar_rate`` and
      ``avg_decl_rate``, which no cell reads, change none either;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 0, or above
      ``issue_age_max``, 30; a ``term_age`` above ``term_age_max``, 110; a 태아 point born
      past ``birth_month_max``, 6 [S8 제61조]; a 계약자 aged below ``payer_age_min``, 20, or
      above ``payer_age_max``, 47, where the 계약자's waiver is attached; and a mortality
      table that does not hold every age from 0 to 120, which :mod:`~.Child_KR_S`'s clamp
      reads, where it raised a bare ``KeyError``.  So no frame runs past the 110세만기, the
      만기 ladder's top, which ``Data`` holds every ``term_age`` to, from an issue age of 0
      or more, which ``Data`` and ``issue_age_min``'s domain hold: at most 1,321 months
      from issue at 0, the contract's longest cover;
    * one whose frame ended before the valuation date, ``duration_mth`` at or past
      :func:`end_mth`, which an in-force extract should not carry.  A point valued at the
      terminal 계약해당일 itself, ``end_mth() - 1``, is a frame of one row;
    * a rate a factor would carry past 1 at an age the point's cover reads, where
      :mod:`~.Child_KR_S`'s monthly rate ``1 - (1 - r)^(1/12)`` would be complex: the
      insured's annual mortality times ``mort_be_factor`` at every 만나이 from issue to the
      terminal 계약해당일; where the 계약자's waiver is attached, the 계약자's mortality
      times ``1 + payer_disab_ratio`` at every age of the 납입기간; on the broad
      definitions, the cerebral and cardiac incidences times ``broad_def_factor`` at every
      만나이 of the cover; and where the child's waiver is attached, its rate at every
      만나이 of its window, from the birth, or the P코드 carve-out's end on a 태아 point,
      to 납입완료.  Each product is taken as its cell takes it, float for float
      (JPLIB-SEC-PLAN.md §4, *Decided at the review of M11*);
    * on a point issued at or after the valuation date, whose cap :func:`surr_chg_cap_pp`
      computes, a mortality rate of 0 at ``ref_age`` and ``ref_sex``, the notional
      보험가입금액's divisor.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a frame of at most
    1,321 months from issue, whatever the bounds are set to in their domains, issued at most
    ``Data.future_horizon_mth``, 120 months as shipped, on.  A refusal prints a
    Reference as the compiled model will hold it, a rate, a share, a factor or a tolerance
    as a float and an age or month bound as an int, so that the message is the same in both.
    """
    if not (issue_age_min >= 0 and issue_age_min % 1.0 == 0.0):      # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a whole number of "
                         f"years, 0 or more, not {float(issue_age_min)}")  # noqa: F821
    if not issue_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_max must be a whole number of "
                         f"years, not {float(issue_age_max)}")       # noqa: F821
    if not term_age_max % 1.0 == 0.0:                                # noqa: F821
        raise ValueError(f"point_id {point_id}: term_age_max must be a whole number of "
                         f"years, not {float(term_age_max)}")        # noqa: F821
    if not birth_month_max % 1.0 == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id}: birth_month_max must be a whole number of "
                         f"months, not {float(birth_month_max)}")    # noqa: F821
    if not payer_age_min % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: payer_age_min must be a whole number of "
                         f"years, not {float(payer_age_min)}")       # noqa: F821
    if not payer_age_max % 1.0 == 0.0:                               # noqa: F821
        raise ValueError(f"point_id {point_id}: payer_age_max must be a whole number of "
                         f"years, not {float(payer_age_max)}")       # noqa: F821
    if term_age_max > 120:                                           # noqa: F821
        raise ValueError(f"point_id {point_id}: term_age_max must be at most 120, the age "
                         f"mort_rate_at_age clamps to, not {int(term_age_max)}")  # noqa: F821
    if not (ref_age % 1.0 == 0.0 and 0 <= ref_age <= 120):           # noqa: F821
        raise ValueError(f"point_id {point_id}: ref_age must be a whole number of years "
                         f"from 0 to 120, not {float(ref_age)}")     # noqa: F821
    if not (ref_sex == "M" or ref_sex == "F"):                       # noqa: F821
        raise ValueError(f"point_id {point_id}: ref_sex must be M or F, not "
                         f"{ref_sex!r}")                             # noqa: F821
    if not (surr_chg_max_coef >= 0 and surr_chg_max_coef % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: surr_chg_max_coef must be a whole number, "
                         f"0 or more, not {float(surr_chg_max_coef)}")  # noqa: F821
    if not (surr_chg_max_years >= 0 and surr_chg_max_years % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: surr_chg_max_years must be a whole number "
                         f"of years, 0 or more, not {float(surr_chg_max_years)}")  # noqa: F821
    if not (liability_cycle_mths >= 1 and liability_cycle_mths % 1.0 == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: liability_cycle_mths must be a whole number "
                         f"of months, 1 or more, not "
                         f"{float(liability_cycle_mths)}")           # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: roll_fwd_tol must be a finite number, not "
                         f"{float(roll_fwd_tol)}")                   # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    if not (surr_chg_prem_rate >= 0.0                                # noqa: F821
            and surr_chg_prem_rate - surr_chg_prem_rate == 0.0):     # noqa: F821
        raise ValueError(f"point_id {point_id}: surr_chg_prem_rate must be a finite number, "
                         f"0 or more, not {float(surr_chg_prem_rate)}")  # noqa: F821
    if not (surr_chg_sa_rate >= 0.0                                  # noqa: F821
            and surr_chg_sa_rate - surr_chg_sa_rate == 0.0):         # noqa: F821
        raise ValueError(f"point_id {point_id}: surr_chg_sa_rate must be a finite number, "
                         f"0 or more, not {float(surr_chg_sa_rate)}")  # noqa: F821
    if not (surr_chg_cap_months >= 0.0                               # noqa: F821
            and surr_chg_cap_months - surr_chg_cap_months == 0.0):   # noqa: F821
        raise ValueError(f"point_id {point_id}: surr_chg_cap_months must be a finite "
                         f"number, 0 or more, not {float(surr_chg_cap_months)}")  # noqa: F821
    if not (acq_cost_ratio >= 0.0 and acq_cost_ratio - acq_cost_ratio == 0.0):  # noqa: F821
        raise ValueError(f"point_id {point_id}: acq_cost_ratio must be a finite number, 0 "
                         f"or more, not {float(acq_cost_ratio)}")    # noqa: F821
    if not (comm_init_share >= 0.0 and comm_init_share <= 1.0):      # noqa: F821
        raise ValueError(f"point_id {point_id}: comm_init_share must be a number from 0 to "
                         f"1, not {float(comm_init_share)}")         # noqa: F821
    if not (comm_renewal_rate >= 0.0                                 # noqa: F821
            and comm_renewal_rate - comm_renewal_rate == 0.0):       # noqa: F821
        raise ValueError(f"point_id {point_id}: comm_renewal_rate must be a finite number, "
                         f"0 or more, not {float(comm_renewal_rate)}")  # noqa: F821
    if inflation_rate < -1.0:                                        # noqa: F821
        raise ValueError(f"point_id {point_id}: inflation_rate must be -1 or more, below "
                         f"which (1 + inflation_rate) ** (t / 12) has no real value, not "
                         f"{float(inflation_rate)}")                 # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    e = term_age()
    if e > term_age_max:                                             # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the term age, {e}, is above term_age_max, "
            f"{int(term_age_max)}: a frame would outrun the contract's longest "
            f"cover")                                                # noqa: F821
    b = birth_month()
    if b > birth_month_max:                                          # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the birth month, {b}, is past birth_month_max, "
            f"{int(birth_month_max)}, the pre-birth period's cap")   # noqa: F821
    if waiver_payer():
        a = payer_age()
        if a < payer_age_min or a > payer_age_max:                   # noqa: F821
            raise ValueError(
                f"point_id {point_id}: the 계약자's age, {a}, is outside payer_age_min to "
                f"payer_age_max, {int(payer_age_min)} to {int(payer_age_max)}, where the "
                f"계약자's waiver is attached")                       # noqa: F821
    first = data.mort_age_first()                                    # noqa: F821
    last = data.mort_age_last()                                      # noqa: F821
    if first > 0 or last < 120:
        raise ValueError(
            f"point_id {point_id}: mort_table.csv holds ages {first} to {last}, where the "
            f"model reads every age from 0 to 120")
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id}: duration_mth {duration_mth_init()} is past the end of "
            f"the frame, whose last row, the terminal 계약해당일, is policy month "
            f"{end_mth() - 1}")
    y0 = issue_age_man()
    y1 = issue_age_man() + (end_mth() - 1 - birth_month()) // 12
    f = mort_be_factor()
    for y in range(y0, y1 + 1):
        r = mort_rate_at_age(y, sex()) * f
        if r > 1.0:
            raise ValueError(
                f"point_id {point_id}: mort_be_factor, {f!r}, carries the insured's annual "
                f"mortality past 1 at 만나이 {y}, {r!r}")
    if waiver_payer():
        g = 1.0 + basis_param("payer_disab_ratio")
        for k in range(0, prem_period_years()):
            r = mort_rate_at_age(payer_age() + k, payer_sex()) * g
            if r > 1.0:
                raise ValueError(
                    f"point_id {point_id}: 1 + payer_disab_ratio, {g!r}, carries the "
                    f"계약자's annual waiver rate past 1 at age {payer_age() + k}, {r!r}")
    if broad_def():
        for y in range(y0, y1 + 1):
            for cause in ("cerebral", "cardiac"):
                r = inc_rate_by_age(y, cause)
                if r > 1.0:
                    raise ValueError(
                        f"point_id {point_id}: broad_def_factor carries the {cause} "
                        f"incidence past 1 at 만나이 {y}, {r!r}")
    if waiver_child():
        u0 = foetal_cover_end() if foetal() else 0
        c0 = issue_age_man() + (u0 - birth_month()) // 12
        c1 = issue_age_man() + (prem_end() - birth_month()) // 12
        for y in range(c0, c1 + 1):
            r = waiver_rate_child_by_age(y)
            if r > 1.0:
                raise ValueError(
                    f"point_id {point_id}: the child's annual waiver rate passes 1 at "
                    f"만나이 {y}, {r!r}")
    if duration_mth_init() <= 0:
        q = mort_rate_at_age(ref_age, ref_sex)                       # noqa: F821
        if q == 0.0:
            raise ValueError(
                f"point_id {point_id}: mort_table.csv holds a rate of 0 at ref_age, "
                f"{int(ref_age)}, and ref_sex, {ref_sex}, the notional 보험가입금액's "
                f"divisor")                                          # noqa: F821
    return n


def age(t):
    """The attained **보험나이** in month t, ``issue_age() + duration_mth(t) // 12``.

    The contractual clock, on the policy clock: ``age(0)`` is the attained age at the
    valuation date, and it steps at each 계약해당일, wherever the valuation date falls,
    whether or not the insured has been born [S3] [S11] [S7 제27조].
    """
    return issue_age() + duration_mth(t) // 12


def age_man(t):
    """y(t): the attained **만나이** in month t; ``-1`` before birth.

    「보험금 지급기준표에서 적용하는 피보험자 나이는 **피보험자가 출생한 날부터**
    계산합니다」 [S8 제58조], so on a 태아 contract this runs from :func:`birth_month` on the
    policy clock and lags :func:`age` by exactly that many months for the life of the
    contract.  Every decrement table in this model is read at this age.
    """
    if duration_mth(t) < birth_month():
        return -1
    return issue_age_man() + (duration_mth(t) - birth_month()) // 12


def born(t):
    """True once the insured exists, ``duration_mth(t) >= birth_month()``.

    The single most important gate in the model [S8 제54조] [R3] [R2]: every benefit on the
    child's own life, and the child's own mortality, is zero while this is false.  False
    before issue on any point.
    """
    return duration_mth(t) >= birth_month()


def policy_year(t):
    """The policy year containing month t, 1-based: ``duration_mth(t) // 12 + 1``.

    Read by no formula, as in :mod:`~.Child_KR_S`; on the policy clock.
    """
    return duration_mth(t) // 12 + 1


def duration_years(t):
    """The elapsed duration in years at month t, ``duration_mth(t) / 12``, a real number.

    The key into the ``build`` half of the 환급률 progression, which the 상품요약서
    publishes at 1, 3, 5, 10, 15, 20, 30, 40, 50 and 60 years [S2].
    """
    return duration_mth(t) / 12.0


def runoff(t):
    """The fraction of the 보험기간 run off at month t, ``duration_mth(t) / (end_mth() - 1)``.

    The denominator is the terminal 계약해당일's policy month, so this is 0 at the 계약일
    and exactly 1 on the frame's last row.  The key into the ``taper`` half of the 환급률
    progression, which lets one shipped grid serve a 30세만기, a 100세만기 and a 110세만기
    contract.
    """
    return duration_mth(t) / (end_mth() - 1)


# --- the basis: scalar parameters ---

def basis_param(name):
    """One scalar [std] parameter of the benefit basis, from *basis_table.csv*, through
    ``Data.basis_params``, which checks the table before a value of it is read."""
    return float(data.basis_params().loc[name, "value"])             # noqa: F821


# --- mortality, on two lives ---

def mort_series(s):
    """The annual mortality rates of sex ``s`` as a Series indexed by 만나이.

    :mod:`~.Child_KR_S`'s slice, once a sex, read from ``Data.mort_rates``, which checks the
    table first; :func:`proj_len` holds it to every age from 0 to 120.
    """
    return data.mort_rates().loc[s]["mort_rate"]                     # noqa: F821


def mort_rate_at_age(x, s):
    """q(x): the annual mortality of a life aged 만나이 ``x`` of sex ``s``.

    A **[std] construction** shaped on the Korean 완전생명표 age pattern
    [REG-R38] [REG-R39]; the 제10회 경험생명표 is published only as 평균수명 and 기대여명
    summary statistics [REG-R33] [REG-R34].  :mod:`~.Child_KR_S`'s clamp to 0..120.
    """
    return float(mort_series(s).loc[min(max(x, 0), 120)])


def mort_rate(t):
    """q(t): the annual mortality of the **insured** in month t.

    Zero before birth [R3], on the policy clock, and 0 outside the frame, before a table is
    read.  :func:`proj_len` holds it at or below 1 at every age the point's cover reads.
    """
    if not is_active(t) or not born(t):
        return 0.0
    return mort_rate_at_age(age_man(t), sex()) * mort_be_factor()


def mort_rate_mth(t):
    """The monthly mortality of the insured, ``1 - (1 - q)^(1/12)``; 0 outside the frame."""
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def mort_rate_payer(t):
    """The annual mortality of the **계약자** in month t.

    Read from the same table at the 계약자's own attained 만나이, ``payer_age() +
    duration_mth(t) // 12``, ageing at the child's 계약해당일 [std], and sex: the second
    decrement life [S10 제22조].  0 outside the frame, before the table is read.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(payer_age() + duration_mth(t) // 12, payer_sex())


# --- lapse ---

def lapse_param(name):
    """One parameter of the selected lapse basis, from *lapse_table.csv*, through
    ``Data.lapse_params``, which checks the table before a value of it is read."""
    return float(data.lapse_params().loc[lapse_basis(), name])       # noqa: F821


def lapse_rate(t):
    """w(t): the **annual** lapse rate in month t, on the policy clock.

    On the ``loglinear`` basis, the 2024-11-07 계리가정 guideline's 원칙모형: a log-linear
    decay from the first-year rate to **0.1% at 납입완료**, and **0.8%** thereafter
    [REG-R27] [R11].  On the ``disclosed`` basis, the step function one carrier publishes --
    5.0% for the first ten years, 3.0% from ten to fifteen, 1.0% thereafter during the
    payment period and 0.5% after 납입완료 [S1].  On the ``flat`` basis, a level rate [S1]
    [S3].  Lapse is treated as **absorbing**, with no 부활 [REG-R25 제27조] [S8] **[std]**.
    0 outside the frame, where :mod:`~.Child_KR_S`'s curve would extrapolate before issue
    without a word.
    """
    if not is_active(t):
        return 0.0
    first = lapse_param("first_year_rate")
    completion = lapse_param("completion_rate")
    ultimate = lapse_param("ultimate_rate")
    u = duration_mth(t)
    if u >= prem_period_mths():
        return ultimate
    if lapse_basis() == "disclosed":
        if u < 120:
            return first
        if u < 180:
            return 0.03
        return completion
    if lapse_basis() == "flat":
        return first
    frac = u / prem_period_mths()
    import math
    return math.exp(math.log(first) + frac * (math.log(completion) - math.log(first)))


def lapse_rate_mth(t):
    """The monthly lapse rate, ``1 - (1 - w)^(1/12)``; 0 outside the frame."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def void_rate_mth(t):
    """v(t): the monthly rate at which a 태아 contract is voided before birth.

    「태아가 유산 또는 사산에 의해 출생하지 못한 경우에는 **계약을 무효로 합니다** … 이미
    납입한 보험료를 돌려드립니다」 [S8 제56조] [S9].  **No Korean source retrieved gives a
    foetal-loss rate**: the level is a **[std]** annualised rate over the pre-birth policy
    months alone, ``duration_mth(t) < birth_month()``, and zero everywhere else, outside the
    frame among them, where :mod:`~.Child_KR_S` would void a policy before its 계약일.
    """
    if not is_active(t) or not foetal() or duration_mth(t) >= birth_month():
        return 0.0
    return 1.0 - (1.0 - basis_param("void_rate_ann")) ** (1.0 / 12.0)


# --- morbidity incidence ---

def inc_pivots(cause):
    """The (age, rate) pivots of ``cause`` for this model point's sex, sorted by age.

    :mod:`~.Child_KR_S`'s list, read through ``Data.incidence_rates``, which checks the
    table before a value of it is read.
    """
    s = data.incidence_rates().loc[(cause, sex())]["rate"]           # noqa: F821
    return [(int(a), float(r)) for a, r in s.items()]


def inc_rate_at(x, cause):
    """i_j(x): the annual incidence of cause ``j`` at 만나이 ``x``, log-linearly graduated.

    Interpolated in the logarithm between the pivot ages of *incidence_table.csv*, held flat
    outside them and returned **exactly** at a pivot, as in :mod:`~.Child_KR_S`.  **Every
    rate is a [std] construction** save the ``disability`` pivot at age 5, the one
    적용위험률 published anywhere in this file [S1].  ``Data`` holds every rate above 0, the
    logarithm's domain, so the refusal at the end is never met.
    """
    pv = inc_pivots(cause)
    if x <= pv[0][0]:
        return pv[0][1]
    if x >= pv[-1][0]:
        return pv[-1][1]
    for a, r in pv:
        if a == x:
            return r
    import math
    for i in range(len(pv) - 1):
        x0, y0 = pv[i]
        x1, y1 = pv[i + 1]
        if x0 <= x <= x1:
            w = (x - x0) / (x1 - x0)
            return math.exp(math.log(y0) + w * (math.log(y1) - math.log(y0)))
    raise ValueError("age out of range")


def inc_rate_by_age(x, cause):
    """The annual incidence of cause ``j`` at 만나이 ``x``, the broad definitions applied.

    :mod:`~.Child_KR_S`'s ``inc_rate`` keyed by the age rather than the month:
    ``inc_rate_at(min(x, 100), cause)``, times ``broad_def_factor`` on the ``cerebral`` and
    ``cardiac`` causes where :func:`broad_def` is set **[std]** [S11] [S2] [R12], in its
    operations, so the same float.  :func:`inc_rate` reads it at :func:`age_man`, and
    :func:`proj_len` at every age the point's cover reads, to hold the broad definitions'
    product at or below 1 where :mod:`~.Child_KR_S` read it past 1 without a word.
    """
    rate = inc_rate_at(min(x, 100), cause)
    if broad_def() and cause in ("cerebral", "cardiac"):
        rate = rate * basis_param("broad_def_factor")
    return rate


def inc_rate(t, cause):
    """The annual incidence of cause ``j`` in month t; zero before birth.

    :func:`inc_rate_by_age` at the insured's 만나이, on the policy clock.  0 outside the
    frame, before the table is read.
    """
    if not is_active(t) or not born(t):
        return 0.0
    return inc_rate_by_age(age_man(t), cause)


def inc_rate_mth(t, cause):
    """The monthly incidence of cause ``j``, ``1 - (1 - i)^(1/12)``; 0 outside the frame.

    The ``hosp_acc`` and ``hosp_dis`` causes are expected **days** rather than
    probabilities, so they are divided by twelve instead; :func:`benefit_pp` handles them
    separately and does not call this.
    """
    return 1.0 - (1.0 - inc_rate(t, cause)) ** (1.0 / 12.0)


def frac_open(t, cause):
    """The probability that a policy in force at month t has **not** yet claimed cause ``j``.

    The diagnosis benefits are **최초 1회한** each [S1] [S2] [S11], so the exposed
    population is the part of the block whose benefit line is still open.  At
    :func:`t_entry` the ledger the point carries, :func:`frac_open_cancer_init` and its
    three kin, 1 on a point not yet in force; then ``frac_open(t+1) = frac_open(t) (1 -
    i_m(t))``, one cell a month, the incidence taken as independent of the exit decrements
    **[std]**.  1 before ``t_entry()``, the issue value, without a read; and run past the
    frame, where the incidence is 0, it holds the frame's last value.  An unknown cause
    raises in every month.
    """
    if not (cause == "cancer" or cause == "minor_cancer" or cause == "cerebral"
            or cause == "cardiac"):
        raise ValueError("invalid cause")
    if t < t_entry():
        return 1.0
    if t == t_entry():
        if cause == "cancer":
            return frac_open_cancer_init()
        if cause == "minor_cancer":
            return frac_open_minor_cancer_init()
        if cause == "cerebral":
            return frac_open_cerebral_init()
        return frac_open_cardiac_init()
    return frac_open(t - 1, cause) * (1.0 - inc_rate_mth(t - 1, cause))


# --- the two premium waivers ---

def waiver_rate_child_by_age(x):
    """The child's annual 납입면제 rate at 만나이 ``x``, its module and window aside.

    ``cancer + cerebral + cardiac`` plus ``waiver_disab_share`` of the two 후유장해
    incidences, standing for the 7대질병 diagnosis limb, the 50% 이상 후유장해 limb and the
    중대한특정상해수술 limb of [S2] **[std]**: :mod:`~.Child_KR_S`'s sum, in its operations
    and order, on :func:`inc_rate_by_age`.  :func:`waiver_rate_child` reads it at the
    insured's 만나이, and :func:`proj_len` at every age of the waiver's window, to hold it at
    or below 1.
    """
    share = basis_param("waiver_disab_share")
    return (inc_rate_by_age(x, "cancer") + inc_rate_by_age(x, "cerebral")
            + inc_rate_by_age(x, "cardiac")
            + share * (inc_rate_by_age(x, "disability")
                       + inc_rate_by_age(x, "disease_disab")))


def waiver_rate_child(t):
    """The annual rate at which the **child's** 납입면제 fires in month t.

    :func:`waiver_rate_child_by_age` at the insured's 만나이, where the module is attached,
    the child born and ``duration_mth(t)`` at or before :func:`prem_end`.  **The P코드
    carve-out**: 「출생전후기에 기원한 특정 병태(P코드) 진단시 납입면제를 적용하지 않음」
    [S2], so on a 태아 contract this limb does not operate at all over the 1년만기 신생아
    block, before :func:`foetal_cover_end` on the policy clock **[std]**.  0 outside the
    frame, before a table is read.
    """
    if not is_active(t) or not waiver_child() or not born(t):
        return 0.0
    if duration_mth(t) > prem_end():
        return 0.0
    if foetal() and duration_mth(t) < foetal_cover_end():
        return 0.0
    return waiver_rate_child_by_age(age_man(t))


def waiver_rate_payer(t):
    """The annual rate at which the **계약자's** 납입면제 fires in month t.

    The 계약자's own death or a cumulative 장해지급률 of 50% or more [S10 제22조제1항], taken
    as mortality grossed up by ``payer_disab_ratio`` **[std]**.  It runs from policy month 0,
    before the insured exists [S10 제3조], to :func:`prem_end`, on the policy clock.  0
    outside the frame, where :mod:`~.Child_KR_S` read the 계약자's table before the
    계약일.
    """
    if not is_active(t) or not waiver_payer() or duration_mth(t) > prem_end():
        return 0.0
    return mort_rate_payer(t) * (1.0 + basis_param("payer_disab_ratio"))


def waiver_rate(t):
    """omega(t): the annual rate at which the premium stops, on either life.

    ``1 - (1 - child)(1 - payer)``, the two treated as independent **[std]**; a single event
    stops the whole premium stream, the 태아 module included [S8].  0 outside the frame.
    """
    return 1.0 - (1.0 - waiver_rate_child(t)) * (1.0 - waiver_rate_payer(t))


def waiver_rate_mth(t):
    """The monthly waiver rate, ``1 - (1 - omega)^(1/12)``; 0 outside the frame."""
    return 1.0 - (1.0 - waiver_rate(t)) ** (1.0 / 12.0)


# --- the in-force block, in two strands ---

def pols_pay(t):
    """l_P(t): in force and **still paying premium** at the start of month t, new business
    in.

    At :func:`t_entry`, the paying policies carried in, ``policy_count()`` on a point in
    force, plus the month's new business, one of which is 0; after it

        l_P(t+1) = ( l_P(t) (1 - v(t)) - e(t) ) (1 - q(t)) (1 - w(t))

    where ``e(t)`` is :func:`pols_waiver_entry`, in :mod:`~.Child_KR_S`'s operations and
    order, so the same floats, one cell a month.  Premium-paying and lapse-exposed.  0
    before ``t_entry()`` and from the policy month :func:`end_mth` on, where every survivor
    of the terminal 계약해당일 has matured.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        carried = policy_count() if duration_mth_init() > 0 else 0.0
        return carried + pols_new_biz(t)
    s = t - 1
    base = pols_pay(s) * (1.0 - void_rate_mth(s)) - pols_waiver_entry(s)
    return base * (1.0 - mort_rate_mth(s)) * (1.0 - lapse_rate_mth(s))


def pols_waived(t):
    """l_W(t): in force with the premium **waived** at the start of month t.

    At :func:`t_entry`, the waived strand carried in, :func:`pols_waived_init`, 0 on a point
    not yet in force; then ``l_W(t+1) = ( l_W(t) (1 - v(t)) + e(t) ) (1 - q(t))``, one cell a
    month.  Cover continues in full; payment of the 적립보험료 stops as well [S2].  These
    policies are **not exposed to lapse** **[std]**.  0 before ``t_entry()`` and from
    :func:`end_mth` on.
    """
    if t < t_entry() or duration_mth(t) >= end_mth():
        return 0.0
    if t == t_entry():
        return pols_waived_init()
    s = t - 1
    base = pols_waived(s) * (1.0 - void_rate_mth(s)) + pols_waiver_entry(s)
    return base * (1.0 - mort_rate_mth(s))


def pols_waiver_entry(t):
    """e(t): policies whose premium waiver fires in month t.

    Drawn from the paying strand after the month's void decrement: a **correlated
    decrement** that fires on the same events that pay the diagnosis and disability
    benefits.  0 outside cover, before any rate is read.
    """
    if not in_cover(t):
        return 0.0
    return pols_pay(t) * (1.0 - void_rate_mth(t)) * waiver_rate_mth(t)


def pols_if(t):
    """l(t): the number of policies in force at the **start** of month t, the count that
    weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the paying strand and the waived strand carried in from
    month t - 1, plus month t's new business, before month t's decrements.  Per policy
    issued, before birth it is the probability that the contract is still valid; from birth
    that the insured is alive and the contract in force.  On a point issued at ``t = 0``
    that is exactly :mod:`~.Child_KR_S`'s ``pols_if``.  0 before issue and from ``t =
    proj_len()`` on.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t, both strands.

    ``"BEF_NB"``
        The count carried in from month t - 1, before month t's new business:
        ``pols_pay_at(t, "BEF_NB") + pols_waived_at(t, "BEF_NB")``.  At :func:`t_entry` it is
        :func:`pols_if_init` (0 for a point issued at or after the valuation date); 0 before
        ``t_entry()`` and from ``t = proj_len()`` on.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the start of the month, before any
        decrement; the count that weights month t, which :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after the void decrement, the waiver and mortality, before lapse -- the processing
        order is **void, waiver, mortality, lapse** **[std order]** -- :mod:`~.Child_KR_S`'s
        ``(l - void)(1 - q_m)``.

    ``"AFT_DECR"``
        l(t+1) before its new business, the end-of-month state: ``"BEF_NB"`` at ``t + 1``,
        where :mod:`~.Child_KR_S`'s ``pols_if(t + 1)`` holds month ``t + 1``'s new business
        on a point issued then.  0 from the frame's last row on, every survivor having
        matured.

    ``"BEF_LAPSE"`` is 0 outside the frame, before any rate is read.  Any other timing
    raises, in every month.
    """
    if timing == "BEF_NB":
        return pols_pay_at(t, "BEF_NB") + pols_waived_at(t, "BEF_NB")
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return (pols_if(t) - pols_void(t)) * (1.0 - mort_rate_mth(t))
    if timing == "AFT_DECR":
        return pols_if_at(t + 1, "BEF_NB")
    raise ValueError("invalid timing")


def pols_pay_at(t, timing):
    """The paying strand at a point inside month t.

    ``"BEF_NB"``
        the paying policies carried in from month t - 1, before month t's new business:
        :func:`pols_pay`, or at :func:`t_entry` the paying policies the point carries,
        ``policy_count()`` on a point in force and 0 on new business.  0 before
        ``t_entry()`` and from :func:`end_mth` on.

    ``"BEF_DECR"``
        l_P(t), the start of the month, new business in; the weight on that month's premium.

    ``"BEF_LAPSE"``
        ``(l_P(t) (1 - v(t)) - e(t)) (1 - q_m(t))``: after the void, the waiver's exit and
        mortality, the population lapses are taken from.

    ``"AFT_DECR"``
        l_P(t + 1) before its new business, the end-of-month state, ``"BEF_NB"`` at
        ``t + 1``: 0 from the frame's last row on.

    ``"BEF_LAPSE"`` is 0 outside the frame, before any rate is read.  Any other timing
    raises, ``invalid timing``, in every month.
    """
    if timing == "BEF_NB":
        if t < t_entry() or duration_mth(t) >= end_mth():
            return 0.0
        if t == t_entry():
            return policy_count() if duration_mth_init() > 0 else 0.0
        return pols_pay(t)
    if timing == "BEF_DECR":
        return pols_pay(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        base = pols_pay(t) * (1.0 - void_rate_mth(t)) - pols_waiver_entry(t)
        return base * (1.0 - mort_rate_mth(t))
    if timing == "AFT_DECR":
        return pols_pay_at(t + 1, "BEF_NB")
    raise ValueError("invalid timing")


def pols_waived_at(t, timing):
    """The waived strand at a point inside month t.

    ``"BEF_NB"`` and ``"BEF_DECR"``
        l_W(t), the start of the month: new business never enters the waived strand.

    ``"BEF_LAPSE"``
        ``(l_W(t) (1 - v(t)) + e(t)) (1 - q_m(t))``: the survivors of the void and of
        mortality, this month's waivers in; the waived strand takes no lapse.

    ``"AFT_DECR"``
        l_W(t + 1), the end-of-month state, ``"BEF_NB"`` at ``t + 1``: 0 from the frame's
        last row on.

    ``"BEF_LAPSE"`` is 0 outside the frame, before any rate is read.  Any other timing
    raises, ``invalid timing``, as :func:`pols_pay_at` does.
    """
    if timing == "BEF_NB" or timing == "BEF_DECR":
        return pols_waived(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        base = pols_waived(t) * (1.0 - void_rate_mth(t)) + pols_waiver_entry(t)
        return base * (1.0 - mort_rate_mth(t))
    if timing == "AFT_DECR":
        return pols_waived_at(t + 1, "BEF_NB")
    raise ValueError("invalid timing")


def pols_void(t):
    """Policies de-recognised in month t because the pregnancy did not go to term.

    Zero from birth, on every contract that is not a 태아가입, and outside cover.  A void is
    not a termination: 「계약을 무효로 합니다 … 이미 납입한 보험료를 돌려드립니다」
    [S8 제56조] [S9].
    """
    if not in_cover(t):
        return 0.0
    return pols_if(t) * void_rate_mth(t)


def pols_death(t):
    """Deaths of the **insured** in month t, on the survivors of the void decrement.

    Zero before birth and outside cover.  No 사망보험금 is payable below 만 15세 and the
    prohibition is statutory [R7] [REG-R50] [REG-R25], so what this decrement produces is the
    계약자적립액 and the 미경과보험료; see :func:`claims`.
    """
    if not in_cover(t):
        return 0.0
    return (pols_if(t) - pols_void(t)) * mort_rate_mth(t)


def pols_lapse(t):
    """Lapses in month t, from the **paying** strand alone, after the void decrement, the
    waiver and mortality.

    A missed premium opens a 납입최고 of at least 14 days [REG-R25 제26조] [S8].  Zero outside
    cover.
    """
    if not in_cover(t):
        return 0.0
    base = pols_pay(t) * (1.0 - void_rate_mth(t)) - pols_waiver_entry(t)
    return base * (1.0 - mort_rate_mth(t)) * lapse_rate_mth(t)


def pols_maturity(t):
    """Policies reaching the terminal 계약해당일: the whole surviving block, at the last row.

    Non-zero only in the month whose policy month is ``end_mth() - 1``.  They are paid
    whatever 계약자적립액 remains and nothing else: there is **no 만기환급금** on the
    protection part [S1] [S2].
    """
    return pols_if(t) if duration_mth(t) == end_mth() - 1 else 0.0


# --- benefit amounts, per policy in force ---

def cover_open(t, cover):
    """1 where cover ``j`` is on risk in month t, otherwise 0.

    Three gates, in this order, on the policy clock.  **Birth**: every cover on the child's
    own life is closed while :func:`born` is false [S8 제54조] [R2].  **Expiry**: nothing is
    on risk outside cover, at the terminal 계약해당일 among it.  **The 면책기간**: the two
    cancer limbs are closed for :func:`waiting_mths` policy months from the 계약일, which on
    the anchor cell and on every contract issued below 보험나이 15 is no months at all
    [S3] [S11] [R5].
    """
    if not born(t) or not in_cover(t):
        return 0.0
    if cover in ("cancer", "minor_cancer") and duration_mth(t) < waiting_mths():
        return 0.0
    return 1.0


def reduction_factor(t):
    """The 감액 factor on a diagnosis benefit in month t: 1.0 throughout the base.

    0.5 while ``duration_mth(t) < reduction_mths()``, on the policy clock, where the switch
    is on [S6] [S11]; :func:`reduction_mths` returns zero on a 태아 contract [R2].
    """
    return 0.5 if duration_mth(t) < reduction_mths() else 1.0


def neonatal_cost_pp(timing):
    """The 태아 module's expected cost per birth, for one of its two timings.

    ``"birth"`` is the 태아보장기간 limbs -- 출생위험 on its three tiers and 조산 진단 --
    which pay once, at birth [S1] [S2].  ``"block"`` is the 1년만기 신생아 block, spread
    evenly over its twelve months [S1] [S8].  Two limbs are **day-capped rather than
    amount-capped** [S1] [S8] [R3].  :mod:`~.Child_KR_S`'s sum over the module's limbs in
    the file's order, read through ``Data.neonatal_limbs``, which checks the table first.
    """
    if not foetal():
        return 0.0
    tab = data.neonatal_limbs()                                      # noqa: F821
    total = 0.0
    for item in tab.index:
        row = tab.loc[item]
        if str(row["timing"]) != timing:
            continue
        amount = (float(row["amount"])
                  + float(row["amount_ratio"]) * sum_assured("neonatal"))
        total += float(row["freq"]) * float(row["units"]) * amount
    return total


def benefit_pp(t, kind):
    """The expected benefit outgo of kind ``k`` in month t, **per policy in force**.

    ``"DISABILITY"``
        the 기본계약 and its 질병 twin: ``S x severity x i(t)`` on each, a **percentage
        scale, not a lump sum** [R12] [S1] [S2] [S11].

    ``"DIAGNOSIS"``
        암(유사암 제외), 유사암, 뇌출혈 and 급성심근경색증, each **최초 1회한** and each weighted
        by its own :func:`frac_open` ledger, times :func:`reduction_factor`.

    ``"SURGERY"``
        the 수술비 on the three named diseases, at ``surgery_rate_j`` given the diagnosis
        **[std]**.

    ``"HOSPITAL"``
        ``hosp_daily() x (days_acc + days_dis) / 12 x hosp_cap_factor`` [R12] [S2].

    ``"EVENT"``
        골절진단비 and 화상진단비, payable repeatedly.

    ``"LIABILITY"``
        가족일상생활배상책임, scaled by the model point's limit over ₩100,000,000.  The
        **누수사고 limb's 90-day 보장개시일 resets at every renewal** of the 3년만기 갱신형
        block [S5] [S3], so ``leak_share`` of the cost is off for the first three policy
        months of each ``liability_cycle_mths`` cycle, on the policy clock.

    ``"NEONATAL"``
        the 태아 module, on its two terms: its birth limbs and its block's first month at
        policy month ``birth_month()``, its block in the policy months before
        :func:`foetal_cover_end`.

    An unknown kind raises in every month, before any guard.  Every kind is 0 before birth
    and outside cover but the module's, which is 0 outside its terms.
    """
    if not (kind == "DISABILITY" or kind == "DIAGNOSIS" or kind == "SURGERY"
            or kind == "HOSPITAL" or kind == "EVENT" or kind == "LIABILITY"
            or kind == "NEONATAL"):
        raise ValueError("invalid kind")
    u = duration_mth(t)
    if kind == "NEONATAL":
        if not foetal():
            return 0.0
        if u == birth_month():
            return neonatal_cost_pp("birth") + neonatal_cost_pp("block") / 12.0
        if birth_month() < u < foetal_cover_end():
            return neonatal_cost_pp("block") / 12.0
        return 0.0
    if not born(t) or not in_cover(t):
        return 0.0
    if kind == "DISABILITY":
        return (sum_assured("disability") * basis_param("disab_severity")
                * inc_rate_mth(t, "disability")
                + sum_assured("disease_disab")
                * basis_param("disease_disab_severity")
                * inc_rate_mth(t, "disease_disab"))
    if kind == "DIAGNOSIS":
        total = 0.0
        for cause in ("cancer", "minor_cancer", "cerebral", "cardiac"):
            total += (sum_assured(cause) * inc_rate_mth(t, cause)
                      * frac_open(t, cause) * cover_open(t, cause))
        return total * reduction_factor(t)
    if kind == "SURGERY":
        total = 0.0
        for cause in ("cancer", "cerebral", "cardiac"):
            total += (basis_param("surgery_rate_" + cause)
                      * inc_rate_mth(t, cause) * frac_open(t, cause)
                      * cover_open(t, cause))
        return sum_assured("surgery") * total
    if kind == "HOSPITAL":
        days = (inc_rate(t, "hosp_acc") + inc_rate(t, "hosp_dis")) / 12.0
        return hosp_daily() * days * basis_param("hosp_cap_factor")
    if kind == "EVENT":
        return (sum_assured("fracture") * inc_rate_mth(t, "fracture")
                + sum_assured("burn") * inc_rate_mth(t, "burn"))
    scale = sum_assured("liability") / 100000000.0
    gate = (1.0 - basis_param("leak_share")
            if u % liability_cycle_mths < 3 else 1.0)                # noqa: F821
    return (inc_rate_mth(t, "liability") * basis_param("liability_severity")
            * scale * gate)


def benefit_cost_pp(t):
    """The whole morbidity benefit cost of month t, per policy in force.

    The sum of the seven :func:`benefit_pp` kinds, :mod:`~.Child_KR_S`'s ``sum`` in its
    order.  :func:`risk_prem_ann_pp` accumulates it over the first policy year of a point not
    yet in force.
    """
    return sum(benefit_pp(t, k) for k in
               ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT",
                "LIABILITY", "NEONATAL"))


def claim_count_pp(t):
    """The expected number of benefit **events** in month t, per policy in force.

    Every discrete claim event but hospital days, which are metered rather than counted: the
    exposure the claim handling expense is charged on.  0 before birth and outside cover.
    """
    if not born(t) or not in_cover(t):
        return 0.0
    n = inc_rate_mth(t, "disability") + inc_rate_mth(t, "disease_disab")
    for cause in ("cancer", "minor_cancer", "cerebral", "cardiac"):
        n += inc_rate_mth(t, cause) * frac_open(t, cause) * cover_open(t, cause)
    n += (inc_rate_mth(t, "fracture") + inc_rate_mth(t, "burn")
          + inc_rate_mth(t, "liability"))
    return n


# --- the account, the surrender charge and the surrender value ---

def cum_prem_pp(t):
    """The cumulative **scheduled** core office premium at time t, per policy.

    A **time-point** value, at policy month ``duration_mth(t)``, read as the opening value
    of month ``t``, before that month's premium: ``premium_mth() x min(duration_mth(t),
    prem_period_mths())``.  It is the *scheduled* stream and not the collected one, a
    waived premium being **deemed paid** for every benefit purpose [S2]; the 태아 module's
    premium is excluded.  A closed form of the policy month, so a point in force carries no
    column for it.  0 outside the frame, where :mod:`~.Child_KR_S`'s formula went negative
    before the 계약일.
    """
    if not is_active(t):
        return 0.0
    return premium_mth() * min(duration_mth(t), prem_period_mths())


def refund_build(d):
    """The published 표준형 환급률 at duration ``d`` years, linearly interpolated.

    The grid of a current 상품요약서 -- 0.0% at 1 year, 45.6% at 3, 62.5% at 5, 73.7% at 10,
    78.3% at 15, 82.6% at 20, 101.2% at 30, 122.5% at 40, 144.1% at 50 and 158.9% at 60, at
    공시이율 1.7% (2026-07), 평균공시이율 2.5% and 최저보증이율 0.3% [S2] -- held flat beyond
    60 years.  Read through ``Data.av_curves``, which checks the table first.  ``d`` is a
    duration on the policy clock, :func:`duration_years`.
    """
    tab = data.av_curves().loc["build"]["value"]                     # noqa: F821
    pv = [(float(k), float(v)) for k, v in tab.items()]
    if d <= pv[0][0]:
        return pv[0][1]
    if d >= pv[-1][0]:
        return pv[-1][1]
    for i in range(len(pv) - 1):
        x0, y0 = pv[i]
        x1, y1 = pv[i + 1]
        if x0 <= d <= x1:
            return y0 + (d - x0) / (x1 - x0) * (y1 - y0)
    raise ValueError("duration out of range")


def refund_taper(r):
    """The terminal collapse factor at runoff fraction ``r``, linearly interpolated.

    1.0 until 85% of the term has run, then down to zero at 만기 [S2] [S1], calibrated so
    that a 100세만기 contract reproduces the published 16.0% at 95 years.  Read through
    ``Data.av_curves``; ``r`` is :func:`runoff`, on the policy clock.
    """
    tab = data.av_curves().loc["taper"]["value"]                     # noqa: F821
    pv = [(float(k), float(v)) for k, v in tab.items()]
    if r <= pv[0][0]:
        return pv[0][1]
    if r >= pv[-1][0]:
        return pv[-1][1]
    for i in range(len(pv) - 1):
        x0, y0 = pv[i]
        x1, y1 = pv[i + 1]
        if x0 <= r <= x1:
            return y0 + (r - x0) / (x1 - x0) * (y1 - y0)
    raise ValueError("runoff out of range")


def refund_ratio(t):
    """The 환급률 of the notional 표준형 at time t: build times taper.

    A **time-point** value at policy month ``duration_mth(t)`` **[std]**: the ratio the
    product is sold on and the one the supervisor regulates [REG-R19 제7-66조제4항제2호].  0
    outside the frame, before the table is read.
    """
    if not is_active(t):
        return 0.0
    return refund_build(duration_years(t)) * refund_taper(runoff(t))


def cv_std_pp(t):
    """The 해약환급금 of the notional 표준형 at time t, per policy.

    ``refund_ratio(t) x cum_prem_pp(t)``: already net of the 해약공제액 [S2], and
    **synthetic** [S3] [S1].  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    return refund_ratio(t) * cum_prem_pp(t)


def cv_grade_ratio(t):
    """The 미지급형Ⅲ ladder: the fraction of the 표준형 value payable in month t.

    **5%** from 납입완료 to the day before the M+2 계약해당일, then 10, 15, … and finally
    **50%** from M+18 to the end of the term [S1], on the policy clock: ``min(0.05 (step +
    1), cv_floor_ratio())`` with ``step = (duration_mth(t) - m) // 24``.  Zero during the
    납입기간.  :mod:`~.Child_KR_S`'s ``min``, value first, whose bound ``Data`` holds to a
    number, so that no NaN bound is read as none.
    """
    if duration_mth(t) < prem_period_mths():
        return 0.0
    step = (duration_mth(t) - prem_period_mths()) // 24
    return min(0.05 * (step + 1), cv_floor_ratio())


def cv_pp(t):
    """CV(t): the 해약환급금 actually payable on surrender at time t, per policy.

    On the **표준형** :func:`cv_std_pp`; on the **미지급형** nil through the 납입기간, on the
    policy clock, and ``cv_floor_ratio()`` of the notional value afterwards; on the
    **미지급형Ⅲ** the ladder.  Floored at zero [REG-R19 제7-66조제1항제1호]: S's floor
    ``max(0.0, x)`` where ``x`` is a number, and the NaN where it is not, so that a NaN
    reaches the checks.  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    if cv_form() == "std":
        x = cv_std_pp(t)
    elif cv_form() == "susp":
        if duration_mth(t) < prem_period_mths():
            return 0.0
        x = cv_floor_ratio() * cv_std_pp(t)
    else:
        x = cv_grade_ratio(t) * cv_std_pp(t)
    return max(0.0, x) if x == x else x


def risk_prem_ann_pp():
    """The expected benefit cost of the **first policy year**, per policy issued.

    The 위험보험료 term of 감독규정 [별표 15] 제9호 [REG-R21]: :mod:`~.Child_KR_S`'s ``sum``
    of :func:`benefit_cost_pp` over the first twelve policy months of a point issued at or
    after the valuation date, months ``t_entry()`` to ``t_entry() + min(12, end_mth() - 1) -
    1``, a far read in one cell (R2).  On a point in force that year lies before the
    valuation date, history its :func:`surr_chg_cap_pp_init` carries, which no formula reads
    this cell for: NaN there, without a read.
    """
    if duration_mth_init() > 0:
        return float("nan")
    e = t_entry()
    return sum(benefit_cost_pp(t) for t in range(e, e + min(12, end_mth() - 1)))


def sa_notional_pp():
    """The **notional** 보험가입금액 of 감독규정 [별표 15] 제9호, per policy [REG-R21].

    ``risk_prem_ann_pp() / q(ref_age, ref_sex)``, the 기준연령 요건 남자 만 40세 [REG-R9
    제1-2조제2호]; :func:`proj_len` refuses a rate of 0 there on a point that reads it.  NaN
    on a point in force, as :func:`risk_prem_ann_pp` is.
    """
    return risk_prem_ann_pp() / mort_rate_at_age(ref_age, ref_sex)   # noqa: F821


def prem_net_ann_pp():
    """The 연납순보험료 of the 표준해약공제액 formula, per policy [REG-R20].

    ``12 x premium_mth() x net_prem_ratio`` **[std]** [REG-R2].
    """
    return 12.0 * premium_mth() * basis_param("net_prem_ratio")


def surr_chg_coef():
    """The 해약공제계수 of 감독규정 [별표 14]: the policy term in years, capped at 20.

    「보험기간(최대 20년)」 for a 보장성보험 [REG-R20], ``surr_chg_max_coef``.
    """
    return min(term_age() - issue_age(), surr_chg_max_coef)          # noqa: F821


def surr_chg_cap_pp():
    """The **표준해약공제액** of 감독규정 [별표 14], per policy [REG-R20].

    On a point in force, the cap fixed at its 계약일, :func:`surr_chg_cap_pp_init`: history
    its first policy year gave, which today's tables would not rebuild (KRLIB-SEC-PLAN.md
    §6.7, *Decided* 2).  On a point issued at or after the valuation date,
    :mod:`~.Child_KR_S`'s rule: ``5% x 연납순보험료 x 해약공제계수 + 10/1000 x the notional
    보험가입금액``, the lesser of that and ``surr_chg_cap_months`` months of premium, the
    FSC's 2019 statement of the same ceiling as **보장성보험 13배** [REG-R29], which binds on
    every shipped model point.  :mod:`~.Child_KR_S`'s ``min``, value first, whose bound
    :func:`proj_len` holds to a finite number.
    """
    if duration_mth_init() > 0:
        return surr_chg_cap_pp_init()
    formula = (surr_chg_prem_rate * prem_net_ann_pp() * surr_chg_coef()  # noqa: F821
               + surr_chg_sa_rate * sa_notional_pp())                 # noqa: F821
    return min(formula, surr_chg_cap_months * premium_mth())         # noqa: F821


def surr_chg_period():
    """The 해약공제기간 in months: the 납입기간, capped at **7 years** [REG-R19]."""
    return 12 * min(prem_period_years(), surr_chg_max_years)         # noqa: F821


def surr_chg_pp(t):
    """X(t): the unamortised 해약공제액 at time t, per policy.

    A **time-point** value at policy month ``duration_mth(t)`` **[std]**: full at the
    계약일 and nil from policy month 84 on a 20년납 contract, released linearly over the
    해약공제기간 from the 표준해약공제액, :func:`surr_chg_cap_pp`.  S's run-off ``max(0.0, 1
    - u / n)`` where it is a number and the NaN where it is not.  0 outside the frame, where
    :mod:`~.Child_KR_S`'s charge stood above its cap before the 계약일.
    """
    if not is_active(t):
        return 0.0
    n = surr_chg_period()
    if n <= 0:
        return 0.0
    x = 1.0 - duration_mth(t) / n
    return surr_chg_cap_pp() * (max(0.0, x) if x == x else x)


def av_pp(t):
    """AV(t): the 계약자적립액 at time t, per policy.

    A **time-point** value at policy month ``duration_mth(t)`` **[std]**: the quantity paid
    on a death the contract does not cover [REG-R17] [REG-R25] [REG-R50].  The model reads
    the published progression rather than running the recursion: ``min(cv_std + X,
    max(cv_std, net_prem_ratio x cum_prem))``, :mod:`~.Child_KR_S`'s closed form on today's
    published grid.  So an extract's 계약자적립액, credited at past 공시이율, has nowhere to
    go and is not read (KRLIB-SEC-PLAN.md §6.7, *Decided* 4).  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    gross = cv_std_pp(t) + surr_chg_pp(t)
    cap = max(cv_std_pp(t), basis_param("net_prem_ratio") * cum_prem_pp(t))
    return min(gross, cap)


def unearned_prem_pp(t):
    """The 미경과보험료 refundable on a termination in month t, per policy.

    Half a month's premium **[std]** [REG-R19 제7-66조제5항]; 0 outside the frame.
    """
    return 0.5 * premium_mth_pp(t)


def acq_cost_pp():
    """계약체결비용 at issue, per policy **[std]**: ``acq_cost_ratio`` of the
    표준해약공제액 [REG-R20] [REG-R29] [REG-R2].  Charged on the policies issued alone."""
    return acq_cost_ratio * surr_chg_cap_pp()                        # noqa: F821


def acq_cost_months():
    """The acquisition cost expressed in months of core office premium, a diagnostic.

    The ratio the cap actually reaches, published rather than asserted [REG-R29] [REG-R21]:
    ``0.9 x 13 = 11.7`` on every shipped model point.  ``Data`` holds the premium above 0.
    """
    return acq_cost_pp() / premium_mth()


def comm_init_pp():
    """First-year commission, per policy **[std]**: ``comm_init_share`` of
    :func:`acq_cost_pp` [REG-R22 제4-32조제5항·제8항] [REG-R29].  Charged on the policies
    issued alone."""
    return comm_init_share * acq_cost_pp()                           # noqa: F821


# --- cash flows ---

def premium_mth_pp(t):
    """P: the monthly office premium due in month t, per policy, on all streams.

    The core premium to :func:`prem_end` and the 태아 module's to :func:`foetal_prem_end`,
    each on the policy clock: on the anchor cell **₩31,000 a month to policy month 16 and
    ₩28,000 from 17 to 239** [S2] [S1].  0 outside the frame.
    """
    if not is_active(t):
        return 0.0
    core = premium_mth() if duration_mth(t) <= prem_end() else 0.0
    foet = premium_foetal_mth() if duration_mth(t) <= foetal_prem_end() else 0.0
    return core + foet


def prem_discount_factor(t):
    """The factor applied to the office premium by the 2026 저출산 discount [R6].

    ``1 - prem_discount_rate()`` in the first ``prem_discount_mths()`` policy months, on the
    policy clock, and 1.0 elsewhere, in the base run among it.
    """
    if duration_mth(t) < prem_discount_mths():
        return 1.0 - prem_discount_rate()
    return 1.0


def premiums(t):
    """Premium income at the start of month t, an inflow.

    Carried on :func:`pols_pay` alone: a waived policy pays nothing while its premiums are
    **deemed paid** for every benefit purpose.  It runs through the pre-birth months on all
    three streams and stops at the earliest of 납입완료, death, lapse, the void, the
    operation of either waiver and, for the 태아 module, the end of its own term.  0 outside
    cover.
    """
    if not in_cover(t):
        return 0.0
    return premium_mth_pp(t) * prem_discount_factor(t) * pols_pay(t)


def claims(t, kind=None):
    """Benefit outgo in month t, by kind; the total when kind is omitted.

    The seven morbidity kinds of :func:`benefit_pp`, weighted by :func:`pols_if`, and four
    kinds that arise from the decrements:

    ``"DEATH"``
        **not a death benefit**: the **계약자적립액 at the date of death plus the
        미경과보험료** [REG-R17] [REG-R50] [R7] [REG-R25].

    ``"LAPSE"``
        the 해약환급금 on voluntary 해지, plus the 미경과보험료.

    ``"MATURITY"``
        whatever 계약자적립액 remains at the terminal 계약해당일 [S1] [S2].

    ``"VOID"``
        the **return of every premium paid** where the pregnancy does not go to term [S8
        제56조] [S9]: the *scheduled* core premium and the module's, which overstates the
        refund under the 2026 discount and on the waived strand, kept as
        :mod:`~.Child_KR_S` has it (KRLIB-SEC-PLAN.md §6.7, *Decided* 7).

    With no ``kind``, :mod:`~.Child_KR_S`'s ``sum`` of all eleven, in its order.  An unknown
    kind raises in every month, before any guard; every kind is 0 outside the frame.
    """
    if kind is None:
        return sum(claims(t, k) for k in
                   ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT",
                    "LIABILITY", "NEONATAL", "DEATH", "LAPSE", "MATURITY",
                    "VOID"))
    if not (kind == "DISABILITY" or kind == "DIAGNOSIS" or kind == "SURGERY"
            or kind == "HOSPITAL" or kind == "EVENT" or kind == "LIABILITY"
            or kind == "NEONATAL" or kind == "DEATH" or kind == "LAPSE"
            or kind == "MATURITY" or kind == "VOID"):
        raise ValueError("invalid kind")
    if not is_active(t):
        return 0.0
    if kind == "DEATH":
        return (av_pp(t) + unearned_prem_pp(t)) * pols_death(t)
    if kind == "LAPSE":
        return (cv_pp(t) + unearned_prem_pp(t)) * pols_lapse(t)
    if kind == "MATURITY":
        return av_pp(t) * pols_maturity(t)
    if kind == "VOID":
        return (cum_prem_pp(t) + prem_foetal_paid_pp(t)) * pols_void(t)
    return benefit_pp(t, kind) * pols_if(t)


def prem_foetal_paid_pp(t):
    """The cumulative 태아 module premium paid by time t, per policy.

    A **time-point** value at policy month ``duration_mth(t)`` **[std]**:
    ``premium_foetal_mth() x min(duration_mth(t), foetal_prem_end() + 1)``.  Needed only by
    the ``"VOID"`` claim kind [S8 제56조].  0 on a point that is not a 태아가입 and outside
    the frame, where :mod:`~.Child_KR_S`'s formula went negative before the 계약일.
    """
    if not is_active(t) or not foetal():
        return 0.0
    return premium_foetal_mth() * min(duration_mth(t), foetal_prem_end() + 1)


def claim_expenses(t):
    """The claim handling expense on the month's benefit events **[std]**.

    ₩30,000 per event, uninflated, charged on :func:`claim_count_pp` and on the deaths and
    voids of the month [REG-R2].  Published as its own column and **not** inside
    :func:`expenses`.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    events = claim_count_pp(t) * pols_if(t) + pols_death(t) + pols_void(t)
    return expense_claim_pp * events                                 # noqa: F821


def inflation_factor(t):
    """The expense inflation factor at month t: ``(1 + pi)^(t/12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date won, whatever the policy's age, and
    every point of a block inflates alike (D7).  :mod:`~.Child_KR_S`'s text, which inflated
    from issue on its own clock; on a point issued at ``t = 0`` the two are the same.  2.0%
    a year, the Bank of Korea's own inflation target.  Below -1 the power has no real value,
    and :func:`proj_len` refuses such a rate on every point.
    """
    return (1.0 + inflation_rate) ** (t / 12.0)                      # noqa: F821


def expenses(t):
    """계약체결비용 and 계약관리비용 in month t **[std]** -- acquisition and upkeep.

    At issue, the part of :func:`acq_cost_pp` not paid away as :func:`comm_init_pp`, per
    policy issued, on :func:`pols_new_biz`, in the issue month alone, never for a point
    already in force at the valuation date, as in ``basiclife.BasicTerm_SE``;
    :mod:`~.Child_KR_S` charges it on its count at ``t = 0``, which on a point issued then is
    the count issued.  Its floor, ``max(0.0, x)``, keeps S's operands where ``x`` is a number
    and the NaN where it is not.  Thereafter the 계약관리비용, a per-policy monthly amount
    inflating on the valuation clock, plus a percentage of premium income, for the whole
    term.  The claim handling expense is :func:`claim_expenses`.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    x = acq_cost_pp() - comm_init_pp()
    acq = (max(0.0, x) if x == x else x) * pols_new_biz(t)
    maint = expense_maint_pp * inflation_factor(t) * pols_if(t)      # noqa: F821
    return acq + maint + expense_maint_prem_rate * premiums(t)       # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    :func:`comm_init_pp` per policy issued, on :func:`pols_new_biz`, in the issue month,
    with no clawback, never for a point already in force at the valuation date; then a
    renewal percentage of premium income from policy month 12 to 납입완료, on the policy
    clock.  0 outside cover.
    """
    if not in_cover(t):
        return 0.0
    init = comm_init_pp() * pols_new_biz(t)
    renew = (comm_renewal_rate * premiums(t)                         # noqa: F821
             if 12 <= duration_mth(t) <= prem_end() else 0.0)
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less benefits, claim handling expense, acquisition and maintenance expense and
    commission.  0 outside the frame.
    """
    return (premiums(t) - claims(t) - claim_expenses(t) - expenses(t)
            - commissions(t))


# --- checks ---

def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t + 1, "BEF_NB")`` less the voids, deaths, lapses and
    maturities of the month: the count carried into month ``t + 1``, before its new
    business, closes against the month's four exits.
    """
    return (pols_if(t) - pols_if_at(t + 1, "BEF_NB") - pols_void(t) - pols_death(t)
            - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    Within ``roll_fwd_tol`` times ``max(pols_on_books(), 1)``, since the residual rounds on
    the lives it carries, both strands.

    It reads :func:`proj_len` first, as every check does.
    """
    n = proj_len()
    tol = roll_fwd_tol * max(pols_on_books(), 1.0)                   # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(0, n))


def check_waiver_split_resid(t):
    """The residual of the paying / waived split in month t; zero everywhere.

    ``pols_pay(t) + pols_waived(t) - pols_if(t)``.  :func:`pols_if` is the sum it checks, so
    the residual is exactly 0 at every count, as in :mod:`~.Child_KR_S`, but where a strand
    is not a number.
    """
    return pols_pay(t) + pols_waived(t) - pols_if(t)


def check_waiver_split():
    """True when the paying and waived strands sum to the in-force block, every month,
    within ``roll_fwd_tol``: the residual is exactly 0 at any count.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_waiver_split_resid(t)) <= roll_fwd_tol      # noqa: F821
               for t in range(0, proj_len()))


def check_exit_total_resid():
    """The residual of the exit identity over the whole frame; zero.

    Every policy on the books leaves exactly once -- by a void, a death, a lapse or the
    maturity -- so the four decrements sum over the frame to the count the frame opens on:
    both strands carried in plus the new business, ``pols_if_at(t_entry(), "BEF_DECR")``.
    :mod:`~.Child_KR_S`'s ``sum`` over the frame, in its order.
    """
    total = sum(pols_void(t) + pols_death(t) + pols_lapse(t) + pols_maturity(t)
                for t in range(0, proj_len()))
    return total - pols_if_at(t_entry(), "BEF_DECR")


def check_exit_total():
    """True when the four decrements account for every policy on the books.

    Within ``roll_fwd_tol x proj_len()`` times ``max(pols_on_books(), 1)``: the residual
    rounds on the lives it carries.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * proj_len() * max(pols_on_books(), 1.0)      # noqa: F821
    return abs(check_exit_total_resid()) <= tol


def check_cover_at_birth_resid(t):
    """The residual of the 태아가입 gate in month t; zero everywhere.

    The sum of every benefit written on the **child's own life** in months before birth
    [S8 제54조] [R2] [R3].  The 태아 module is deliberately **not** in the sum [S8 제59조].
    """
    if born(t):
        return 0.0
    return sum(claims(t, k) for k in
               ("DISABILITY", "DIAGNOSIS", "SURGERY", "HOSPITAL", "EVENT",
                "LIABILITY", "DEATH"))


def check_cover_at_birth():
    """True when no cover on the child's own life pays before the child is born.

    Over the months of the frame whose policy months run from the 계약일 to the birth,
    ``t_entry()`` to ``birth_month() - duration_mth_init()``, :mod:`~.Child_KR_S`'s policy
    months 0 to ``birth_month()`` on the valuation clock: vacuous on a point valued after
    the birth, whose pre-birth months are history, and on a point that is not a 태아가입,
    where the range is its issue month alone.  Within ``val_tol``: the residual is exactly 0.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_cover_at_birth_resid(t)) <= val_tol         # noqa: F821
               for t in range(t_entry(), birth_month() - duration_mth_init() + 1))


def check_once_only_resid(t):
    """The worst violation of the 최초 1회한 ledgers at month t; zero everywhere.

    Each ledger must stay inside ``[0, 1]`` and must never rise: the largest breach across
    the four causes, the rise read from month ``t - 1`` only after :func:`t_entry`.  Each of
    :mod:`~.Child_KR_S`'s ``max`` and ``min`` keeps S's operands where they are numbers and
    a NaN where one is not, so that a NaN reaches :func:`check_once_only`.
    """
    worst = 0.0
    for cause in ("cancer", "minor_cancer", "cerebral", "cardiac"):
        f = frac_open(t, cause)
        worst = max(worst, -min(f, 0.0), max(f - 1.0, 0.0)) if f == f else f
        if t > t_entry():
            d = f - frac_open(t - 1, cause)
            worst = max(worst, d) if d == d else d
    return worst


def check_once_only():
    """True when every 최초 1회한 ledger is a valid, non-increasing probability, within
    ``roll_fwd_tol``, a share per policy.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(check_once_only_resid(t) <= roll_fwd_tol              # noqa: F821
               for t in range(0, proj_len()))


def check_neonatal_term_resid(t):
    """The 태아 module's outgo outside its own two terms at month t; zero everywhere.

    The module pays in policy months ``birth_month() <= duration_mth(t) <
    foetal_cover_end()`` and nowhere else [S2] [S5] [R5].
    """
    if foetal() and birth_month() <= duration_mth(t) < foetal_cover_end():
        return 0.0
    return claims(t, "NEONATAL")


def check_neonatal_term():
    """True when the 태아 module pays inside its own terms and nowhere else, within
    ``val_tol``: the residual is exactly 0.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_neonatal_term_resid(t)) <= val_tol          # noqa: F821
               for t in range(0, proj_len()))


def check_cv_floor_resid(t):
    """The surrender-value form's residual at month t; zero everywhere.

    The payable value is never negative [REG-R19 제7-66조제1항제1호]; on a suppressed form it is
    **exactly nil** through the whole 납입기간 [S2]; and after 납입완료 it is at least the
    form's floor of the notional 표준형 value [REG-R19 제7-66조제4항제2호] [S1].  A value
    that is not a number is its own residual, and the floor's ``max`` keeps S's operands
    where they are numbers and the NaN where one is not.
    """
    v = cv_pp(t)
    if not v >= 0.0:
        return -v
    if cv_form() == "std":
        return 0.0
    if duration_mth(t) < prem_period_mths():
        return v
    floor = (cv_floor_ratio() if cv_form() == "susp"
             else cv_grade_ratio(t)) * cv_std_pp(t)
    x = floor - v
    return max(0.0, x) if x == x else x


def check_cv_floor():
    """True when the surrender value obeys its form's floor in every projected month,
    within ``val_tol``, money per policy.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(check_cv_floor_resid(t) <= val_tol                    # noqa: F821
               for t in range(0, proj_len()))


def check_av_bounds_resid(t):
    """The residual of the account's own bounds at month t; zero everywhere.

    The account is never below the amount payable on surrender, never above it grossed up by
    the whole unamortised 해약공제액, and never negative [S2].  Each of the three floors keeps
    S's operands where they are numbers and the NaN where one is not.
    """
    gross = cv_std_pp(t) + surr_chg_pp(t)
    a = cv_pp(t) - av_pp(t)
    b = av_pp(t) - gross
    c = -av_pp(t)
    return ((max(0.0, a) if a == a else a) + (max(0.0, b) if b == b else b)
            + (max(0.0, c) if c == c else c))


def check_av_bounds():
    """True when the 계약자적립액 stays inside the bounds its own derivation allows, within
    ``val_tol``, money per policy.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(check_av_bounds_resid(t) <= val_tol                   # noqa: F821
               for t in range(0, proj_len()))


def check_surr_chg_cap_resid(t):
    """The excess of the deducted 해약공제액 over the statutory cap at t; zero everywhere.

    감독규정 [별표 14] caps the surrender charge at the **표준해약공제액** [REG-R20] and
    제7-66조제1항제2호 the 해약공제기간 at seven years [REG-R19].  The floor keeps S's
    operands where they are numbers and the NaN where one is not.  0 outside the frame,
    where :mod:`~.Child_KR_S`'s charge stood above its cap before the 계약일.
    """
    x = surr_chg_pp(t) - surr_chg_cap_pp()
    return max(0.0, x) if x == x else x


def check_surr_chg_cap():
    """True when the surrender charge stays inside the 표준해약공제액 at every duration,
    within ``val_tol``, money per policy.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(check_surr_chg_cap_resid(t) <= val_tol                # noqa: F821
               for t in range(0, proj_len()))


def check_acq_cost_cap_resid():
    """The excess of the acquisition cost over the 표준해약공제액; zero.

    감독규정 [별표 14] caps the deductible 계약체결비용 at the 표준해약공제액 [REG-R20]
    [REG-R29].  The floor keeps S's operands where they are numbers and the NaN where one is
    not.
    """
    x = acq_cost_pp() - surr_chg_cap_pp()
    return max(0.0, x) if x == x else x


def check_acq_cost_cap():
    """True when the acquisition cost is inside the statutory acquisition-cost cap, within
    ``val_tol``, money per policy.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return check_acq_cost_cap_resid() <= val_tol                     # noqa: F821


def check_refund_grid_resid(t):
    """The residual against the published 환급률 grid at month t; zero at the nodes.

    At each duration the 상품요약서 publishes -- policy months 12, 36, 60, 120, 180, 240,
    360, 480, 600 and 720 [S2] -- and while the terminal taper is still 1, the model's
    :func:`refund_ratio` returns its interpolation's node, which this compares with the same
    interpolation, as :mod:`~.Child_KR_S` does: the published figures themselves are held
    by :mod:`~.Child_KR_S`'s tests.  0 at every other month and outside the frame.
    """
    nodes = (12, 36, 60, 120, 180, 240, 360, 480, 600, 720)
    if duration_mth(t) not in nodes or not is_active(t):
        return 0.0
    if refund_taper(runoff(t)) < 1.0:
        return 0.0
    return refund_ratio(t) - refund_build(duration_years(t))


def check_refund_grid():
    """True when the 환급률 progression reproduces every node it reaches, within
    ``val_tol``.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return all(abs(check_refund_grid_resid(t)) <= val_tol            # noqa: F821
               for t in range(0, proj_len()))


def check_net_cf_resid(t):
    """The published cash-flow statement's residual in month t; zero everywhere.

    :func:`net_cf` less the published ``result_cf()`` columns of the same row.
    """
    return (net_cf(t) - premiums(t)
            + claims(t, "DISABILITY") + claims(t, "DIAGNOSIS")
            + claims(t, "SURGERY") + claims(t, "HOSPITAL")
            + claims(t, "EVENT") + claims(t, "LIABILITY")
            + claims(t, "NEONATAL") + claims(t, "DEATH")
            + claims(t, "LAPSE") + claims(t, "MATURITY") + claims(t, "VOID")
            + claim_expenses(t) + expenses(t) + commissions(t))


def check_net_cf():
    """True when the net cash flow equals the sum of its published columns, every month.

    Within ``val_tol`` times ``max(sum_assured("disability"), 1)``, :mod:`~.Child_KR_S`'s,
    times ``max(pols_on_books(), 1)``: the statement carries every flow of both strands.

    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = (val_tol * max(sum_assured("disability"), 1.0)             # noqa: F821
           * max(pols_on_books(), 1.0))
    return all(abs(check_net_cf_resid(t)) <= tol
               for t in range(0, proj_len()))


# --- results ---

def result_cf():
    """Result table of cash flows, indexed by the month from the valuation date, ``t``.

    One row per projected month over ``range(proj_len())``: row ``t`` is what happens
    **during** month ``t`` from the valuation date, the same month for every point.  The
    columns are :mod:`~.Child_KR_S`'s: ``pols_if``, the row's weight, the premiums, the
    eleven claim kinds, the claim handling expense, the expenses, the commission and
    ``net_cf``, income positive.  ``claims_void`` is the pre-birth refund, ``claims_death``
    the 계약자적립액 on a death the contract does not cover, and ``claims_maturity`` the
    residual at the terminal 계약해당일, the last row.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_disability": [claims(t, "DISABILITY") for t in ts],
            "claims_diagnosis": [claims(t, "DIAGNOSIS") for t in ts],
            "claims_surgery": [claims(t, "SURGERY") for t in ts],
            "claims_hospital": [claims(t, "HOSPITAL") for t in ts],
            "claims_event": [claims(t, "EVENT") for t in ts],
            "claims_liability": [claims(t, "LIABILITY") for t in ts],
            "claims_neonatal": [claims(t, "NEONATAL") for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claims_maturity": [claims(t, "MATURITY") for t in ts],
            "claims_void": [claims(t, "VOID") for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts and decrement rates, on the frame of :func:`result_cf`.

    :mod:`~.Child_KR_S`'s columns with ``pols_new_biz``, the month's new business within
    ``pols_if``, second, D5's place for it.  ``pols_pay`` and ``pols_waived`` are the two
    strands of ``pols_if``; ``age`` is 보험나이 and ``age_man`` 만나이.  The two ages and the
    three rates are read in the frame alone, 0 on a row before issue without a read, where
    :mod:`~.Child_KR_S`'s report read each on every row.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_pay": [pols_pay(t) for t in ts],
            "pols_waived": [pols_waived(t) for t in ts],
            "pols_void": [pols_void(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "age": [age(t) if is_active(t) else 0 for t in ts],
            "age_man": [age_man(t) if is_active(t) else 0 for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "waiver_rate": [waiver_rate(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_val():
    """Result table of the account, the surrender charge and the surrender value, by t.

    :mod:`~.Child_KR_S`'s columns on the frame of :func:`result_cf`, each at the policy
    month of its row, 0 on a row before issue: ``cv_std_pp`` is the notional 표준형 value and
    ``cv_pp`` the amount this model point actually pays, so the 무해지 cliff at 납입완료 can
    be read off the table; ``refund_ratio`` is the 환급률 the product is sold on.
    """
    ts = list(range(0, proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "cum_prem_pp": [cum_prem_pp(t) for t in ts],
            "refund_ratio": [refund_ratio(t) for t in ts],
            "cv_std_pp": [cv_std_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "surr_chg_pp": [surr_chg_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 0

issue_age_max = 30

term_age_max = 110

birth_month_max = 6

payer_age_min = 20

payer_age_max = 47

decl_rate = 0.017

min_guar_rate = 0.003

avg_decl_rate = 0.025

ref_age = 40

ref_sex = "M"

surr_chg_prem_rate = 0.05

surr_chg_sa_rate = 0.01

surr_chg_cap_months = 13.0

surr_chg_max_coef = 20

surr_chg_max_years = 7

acq_cost_ratio = 0.9

comm_init_share = 0.65

comm_renewal_rate = 0.03

expense_maint_pp = 400.0

expense_maint_prem_rate = 0.05

expense_claim_pp = 30000.0

inflation_rate = 0.02

liability_cycle_mths = 36

roll_fwd_tol = 1e-10

val_tol = 1e-07

pd = ("Module", "pandas")
