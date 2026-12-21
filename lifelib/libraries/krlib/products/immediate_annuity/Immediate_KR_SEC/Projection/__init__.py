# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-contract projection of the :mod:`~.Immediate_KR_SEC` model; holds all formulas.

The Space is parameterized by ``point_id``, as :mod:`~.Immediate_KR_S`'s is:
``Projection[11]`` is an ItemSpace projecting model point 11, :mod:`~.Immediate_KR_S`'s
anchor cell restated in payment 14 months::

    >>> Projection[11].result_cf()          # one row per month from the valuation date
    >>> Projection[11].result_pols()        # the counts and the fund behind it
    >>> Projection.point_id = 6             # or switch the default

This is :mod:`~.Immediate_KR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (KRLIB-SEC-PLAN.md §6.10). A
formula of :mod:`~.Immediate_KR_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, where it read a policy month as
``t``, or where it weighted a flow by its count twice; every other formula is
:mod:`~.Immediate_KR_S`'s own. ``products/immediate_annuity/model-sec.md`` lists the
rewritten cells with the reason for each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however long the annuity has been in payment, month ``t`` runs from time ``t`` to
time ``t + 1``, and the frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts
the months from the valuation date to the end of the frame. Row ``t`` is the same month
for every point, so the frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months since inception at time ``t``:
``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init` is read from
the model point — positive for a contract in payment at the valuation date, 0 for one
bought at it, ``-k`` for one to be bought ``k`` months later, at most ten years later.
Everything contractual reads it: the contractual 1-based label ``policy_year(t) =
duration_mth(t) // 12 + 1``, the attained 보험나이 ``age(t) = age_at_entry() +
duration_mth(t) // 12``, the 최저보증이율 band, the certain death of the limiting age's
year spread over its months, the 보증지급기간 (guarantee period), the 보험기간 and the
연금지급기간, the final policy year's suppressed surrender and the maturity at the end of
the 보험기간. :func:`end_mth` is :mod:`~.Immediate_KR_S`'s frame from inception on that
clock, the policy month the frame ends at.

No input reads the valuation clock: the model has no expense inflation, no mortality
improvement and no market path, and its 공시이율 (declared rate) is one level scalar per
crediting basis, the same on either clock (KRLIB-SEC-PLAN.md §6.10, D7). A path, were the
monthly reset modelled, would run on ``t``, its history before the valuation date already
in the fund and the strike the point carries.

On a point bought at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.Immediate_KR_S` computes: every cell the two share agrees at every argument
:mod:`~.Immediate_KR_S` evaluates in its sweep, but ``pols_if_init``, now the contracts
already in payment at the valuation date, ``model_point``, a row of another table,
:func:`result_pols`, which gains the month's new business beside the count, and
:func:`pols_if` at ``t = proj_len()``: :mod:`~.Immediate_KR_S`'s is the obligation it closes
its frame on, which its maturity and its roll-forward read, and this model's is 0.0, the
contracts off the books from the frame's end, which reads that obligation in the last month
as ``pols_if_at(t, "BEF_DECR") * obligation_if(t + 1)``.
``tests/test_model_conventions_kr.py`` asserts it cell by cell over
:mod:`~.Immediate_KR_S`'s frame.

.. rubric:: Counts

The count is ``SPIA_US_SEC``'s, uslib's payout chassis. :func:`policy_count` is the
contracts the point stands for, and it is never decremented: mortality decrements the
annuitant's survival, :func:`lives_if`, and surrender the persistency, :func:`surr_if`, each
a probability per contract, and every flow is the count on the books times
:mod:`~.Immediate_KR_S`'s probabilities, in :mod:`~.Immediate_KR_S`'s order.
``pols_if_at(t, "BEF_NB")`` is the count carried in from ``t - 1``: :func:`pols_if_init`,
the contracts in payment at the valuation date, at :func:`t_entry`, the first month on the
books, and :func:`policy_count` after it, a closed form with no chain behind it, 0 outside
the frame; ``pols_if_at(t, "BEF_DECR")`` adds the month's new business,
:func:`pols_new_biz`. A point bought at or after the valuation date opens with none, and
takes its ``policy_count`` as new business in the month it is bought. Those are the only
two timings: :mod:`~.Immediate_KR_S` decrements no count, so it has no ``pols_if_at``.

:mod:`~.Immediate_KR_S` opened both its survival and its persistency at its count,
``pols_if_init``, so that the count entered squared wherever the two meet, in the deaths,
in the 상속연금형's obligation and in its payments, claims and surrenders; every shipped
point counts one contract, so no number it publishes shows it. Here both open at the
contract's own probabilities, and the count enters once: the model is linear in it
(KRLIB-SEC-PLAN.md §6.10, *Decided* 7).

``pols_if(t)`` is :mod:`~.Immediate_KR_S`'s, the notes' ``IF(t)``: the contracts on the
books times the probability that a **payment obligation remains** at the **start** of
month ``t``, :func:`obligation_if`. It is not ``pols_if_at(t, "BEF_DECR")``, the count
that weights row ``t``, and the registry marks the model ``obligation_pols_if`` for that
reason (KRLIB-SEC-PLAN.md §9, item 15).

.. rubric:: The opening state

A point in payment carries, beside its count, what :mod:`~.Immediate_KR_S` carries into
the month a point is valued at, per contract, measured at the valuation instant, the start
of month 0, before the month's crediting, annuity and decrements:

* :func:`lives_if_init`, the probability the annuitant is alive: 1 at inception, and on a
  real record 1, or 0 where the annuitant has died and the instalments outlive them;
* :func:`surr_if_init`, the probability the contract has not been surrendered: 1 at
  inception and on every record, and 1 on the life shape, which cannot be surrendered;
* :func:`av_pp_init`, the 계약자적립액 (account value): the whole history the 상속연금형 and
  the 확정기간연금형 carry, since each re-strikes its annuity every month from it;
* :func:`annuity_pp_init`, the 연금월액 (monthly annuity) the 종신연금형 struck at
  commencement, on the mortality table and the declared rate then in force: history, read
  where a life contract is in payment, and blank elsewhere.

Each is read from the model point, never recomputed from today's tables, which are an
assumption from the valuation date on. :mod:`~.Immediate_KR_S`'s issue value, V(0), is
:func:`av_pp_issue`, and :func:`av_pp_init` returns it on a point not yet in payment.

.. rubric:: Inception

The 종신연금형's annuity factor, :func:`check_annuity_basis`'s identity, the premium split
and the dispute's shortfall are statements about the contract at inception, and they keep
the policy clock, keyed by the policy month ``k`` from inception: :func:`pricing_factor`,
the pricing survival :func:`lives_if_pm`, :func:`disc_factor` and the crediting rate of
policy year 1. They read no cell of ``t`` and nothing the projection carries, so a point in
payment strikes nothing: its strike is the column, and its identity's residual is 0.0, the
exchange having closed before the valuation date, as ``DIA_US_SEC``'s commutation residual
is after its exercise (KRLIB-SEC-PLAN.md §6.10, *Decided* 2).

.. rubric:: Age basis

Every age in this model is **보험나이** (*boheom nai*, insurance age) — 만나이 at the
계약일 with a remainder under six months discarded and six months or more rounded up to a
year, incrementing on each 계약해당일. It is the age the 가입나이 band is stated in, the age
the shipped 개인연금사망률 table is indexed by, and the age the model point table carries.
Its step falls on the policy clock, at ``duration_mth(t) = 12, 24, ...``, wherever the
valuation date falls.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/immediate_annuity/``, read at run time rather than stored inside the model.
Three of the tables are :mod:`~.Immediate_KR_S`'s, read in place; the model point table is
this model's own. Each table has a filename Reference and a reader Cells, both on
:mod:`~.Immediate_KR_SEC.Data`, reached here through the ``data`` Reference:

======================  ====================================  ==========================
Reference               Cells                                 File
======================  ====================================  ==========================
model_point_file        data.model_point_table()              model_point_table_sec.csv
mort_table_file         data.mort_table()                     mort_table.csv
charge_table_file       data.charge_table()                   charge_table.csv
crediting_table_file    data.crediting_table()                crediting_table.csv
======================  ====================================  ==========================

.. rubric:: Naming

Cells names follow :mod:`~.Immediate_KR_S`, which follows lifelib's
``basiclife.BasicTerm_S``, ``savings.CashValue_SE`` and ``annuallife.TradLife_A`` and the
sister libraries' payout models. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at`` and its ``"BEF_NB"`` timing,
``is_active`` and ``result_pols``'s new column; ``duration_mth_init`` takes
``UL_US_S``'s name; ``t_entry`` and ``end_mth`` are uslib's and uklib's; each
opening-state cell is the cell it opens with ``_init`` added; and a cell keyed by the
policy month from inception rather than by ``t`` takes ``_pm``, and one keyed by the
policy year ``_py``, as uslib's payout models key them. The technical notes use compact
actuarial symbols instead. The mapping is:

==========================  ===============================  ===========================
Notes symbol                Cells                            Meaning
==========================  ===============================  ===========================
(row label)                 model_point()                    The selected model point
t                           (the index of result_cf)         Month from valuation
(none)                      duration_mth_init()              Policy months at t = 0
(none)                      duration_mth(t)                  Policy months at month t
(none)                      t_entry()                        First month on the books
(none)                      is_active(t)                     Whether month t is in cover
(shape)                     shape()                          life / inheritance / certain
x                           age_at_entry()                   가입나이, 보험나이
x + floor(d/12)             age(t)                           Attained 보험나이 in month t
y(t)                        policy_year(t)                   Policy year label, 1-based
(sex)                       sex()                            M or F
P                           prem_pp()                        일시납보험료, single premium
n, g                        annuity_term()                   보험기간, 연금지급기간 or 보증지급기간
12 n                        annuity_term_mths()              The same term in months
(switch)                    retention_basis()                as_designed or as_ordered
(basis id)                  crediting_basis()                Row set of crediting_table
w                           lapse_rate(t)                    Annual surrender **[std]**
w^m                         lapse_rate_mth(t)                Its monthly conversion
i_d                         decl_rate()                      공시이율
i_g(y)                      min_guar_rate_py(y)              최저보증이율, policy year y
i_g(t)                      min_guar_rate(t)                 The same in month t
i(y)                        crediting_rate_py(y)             Max[공시이율, 최저보증이율]
i(t)                        crediting_rate(t)                The same in month t
j(y)                        crediting_rate_mth_py(y)         Its monthly equivalent
j(t)                        crediting_rate_mth(t)            The same in month t
q(x)                        mort_rate_at_age(x)              개인연금사망률 at age x
q(x + t)                    mort_rate(t)                     The rate in month t
q^m(k)                      mort_rate_mth_pm(k)              Monthly rate, policy month k
q^m(t)                      mort_rate_mth(t)                 The same in month t
(load)                      acq_charge_rate()                계약체결비용
(load)                      admin_charge_rate()              계약관리비용
c                           expense_load_rate()              The two, summed
b                           risk_prem_rate()                 위험보험료
(commission)                comm_rate()                      모집수수료율
(expense)                   acq_expense_rate()               Load less commission
(charge)                    annuity_charge_rate()            0.80% of the 연금연액
(benefit)                   db_rate()                        사망보험금 as a share of P
(rates)                     charge_basis()                   The shape's charge row
B                           risk_prem_pp()                   보장계약 보험료
V(0)                        av_pp_issue()                    The fund at inception
V at t = 0                  av_pp_init()                     The fund at the valuation
V(t)                        av_pp(t)                         계약자적립액 at time t
CV(t)                       cv_pp(t)                         해약환급금
(deduction)                 surr_chg_pp(t)                   해약공제액, nil at every t
M                           maturity_benefit()               만기보험금
a(m, i)                     annuity_factor_certain(m, i)     Annuity-certain in arrears
s(m, i)                     accum_factor(m, i)               Accumulation of 1 a period
ae(x, g, j)                 annuity_factor()                 종신연금형 factor at inception
A(t)                        annuity_pp(t)                    연금월액 payable at t + 1
A at t = 0                  annuity_pp_init()                The life strike carried
12 A(t)                     annuity_pp_annual(t)             The 연금연액
R(t)                        retention_pp(t)                  만기보험금 지급재원
v(k)                        disc_factor(k)                   PV at inception of 1 at k
(dispute)                   retention_shortfall_pp()         PV cost of the 주문 liability
(none)                      policy_count()                   Contracts the point stands for
(none)                      pols_if_init()                   Contracts in payment at t = 0
(none)                      pols_new_biz(t)                  Contracts bought in month t
(within-month)              pols_if_at(t, timing)            BEF_NB / BEF_DECR
l(t)                        lives_if(t)                      Annuitant alive at time t
l at t = 0                  lives_if_init()                  The survival at the valuation
l(k), pricing               lives_if_pm(k)                   Survival from inception to k
(persistency)               surr_if(t)                       Not surrendered at time t
(at t = 0)                  surr_if_init()                   The persistency at valuation
IF(t), per contract         obligation_if(t)                 An obligation remains at t
IF(t)                       pols_if(t)                       Contracts with one open
d(t)                        pols_death(t)                    Deaths in month t
(surrenders)                pols_lapse(t)                    Surrenders in month t
(exits)                     pols_exit(t)                     Obligations ending in month t
F(t)                        payment_factor(t)                Weight on the payment at t+1
(pricing)                   pricing_factor(k)                The same on the pricing basis
N_y                         proj_years()                     Frame from inception, years
12 N_y                      end_mth()                        Policy month the frame ends at
N                           proj_len()                       Months from the valuation
E[PREM(t)]                  premiums(t)                      Single premium income
E[ANN(t)]                   annuity_payments(t)              생존연금 outgo
E[CLAIM(t, kind)]           claims(t, kind)                  Benefit outgo by kind
E[DTH(t)]                   claims_death(t)                  사망보험금
E[SUR(t)]                   claims_lapse(t)                  해약환급금 on surrender
E[MAT(t)]                   claims_maturity(t)               만기보험금
E[COM(t)]                   commissions(t)                   모집수수료
E[EXP(t)]                   expenses(t)                      Acquisition and annuity charge
CF(t)                       liability_cf(t)                  Total gross liability outgo
(none)                      net_cf(t)                        -liability_cf(t), insurer sign
(none)                      result_pols()                    The counts and the fund
==========================  ===============================  ===========================

Four names needed care in :mod:`~.Immediate_KR_S`, and keep their reasons here.

``pols_if`` is **not a policy count**. It is the notes' ``IF(t)``, the contracts on the
books with a **payment obligation** still open at time ``t``, which on this product is not
the contracts whose annuitant is alive. Within the 보증지급기간 the instalments are due
whether or not the annuitant lives; on the 확정기간연금형 they are due irrespective of
survival for the whole term; and on the 상속연금형 death itself triggers a payment. The
name is kept because it is what the rest of the library weights maintenance expense by and
what ``result_cf()`` publishes first. :func:`lives_if` is the survival probability proper,
and the two differ on every shape.

``annuity_term`` carries three contractual quantities under one name because the arithmetic
treats them identically: the **보증지급기간** on the life shape, the **보험기간** on the
inheritance shape and the **연금지급기간** on the certain shape.

``lapse_rate`` is the **annual** rate, as everywhere in this library, and
``lapse_rate_mth`` is the monthly conversion the projection applies. It is nil on the life
shape as a matter of contract, not of assumption.

``decl_rate`` is the 공시이율, the declared crediting rate, and not the 예정이율 (pricing
interest rate), which this model does not use at all.

.. rubric:: The contract's bounds

:mod:`~.Immediate_KR_S` enforces none of the product's bounds. :func:`proj_len` holds a
point to them, through lower-case References: an issue age from ``issue_age_min``, 45, to
``issue_age_max``, 80; a single premium from ``prem_pp_min``, 10,000,000 won, to
``prem_pp_max``, 5,000,000,000; and a 보증지급기간 or a term that ends by ``omega_age``,
the limiting age the frame runs to, which itself is at most ``omega_age_max``, 110.
``Data`` holds the menus to their sets, as it holds each code: a 연금지급기간 of 5, 10, 15,
20 or 30 years, a 보험기간 of 10, 15, 20 or 30 years, and a 보증지급기간 of five years or
more (``product-spec.md``). Each bound is an int, but the premiums, which are amounts and
floats: set each as a whole number. No formula but :func:`proj_len`'s refusals reads a
bound.

.. rubric:: Sign convention

The notes define ``CF(t)`` as total gross liability **outgo**, which is
:func:`liability_cf`. :func:`net_cf` is its exact negative, the library-wide
income-positive convention. The single premium is genuine income in the month a contract
is bought and is projected as such; there is no premium income after it, and a contract in
payment at the valuation date brings none.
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

    The row ``point_id`` of this model's own table, which carries the in-force interface
    beside :mod:`~.Immediate_KR_S`'s columns, checked as :mod:`~.Immediate_KR_SEC.Data`
    reads it.  Model point 1 is the twin of the technical notes' worked-example anchor:
    남자, 보험나이 60, 일시납 ₩100,000,000 (1억원), 종신연금형 with a ten-year
    보증지급기간 on the representative crediting basis, bought at the valuation date.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def shape():
    """The payout shape elected at inception: ``life``, ``inheritance`` or ``certain``.

    ``life`` is 종신연금형, the annuity for life with a 보증지급기간; ``inheritance`` is
    상속연금형 만기형, interest only with the capital returned at maturity or on death; and
    ``certain`` is 확정기간연금형, the annuity-certain paid irrespective of survival.  The
    election is irrevocable, so a contract in payment keeps the shape it was bought on.
    ``Data`` holds the column to the three.
    """
    v = str(model_point()["shape"])
    if v not in ("life", "inheritance", "certain"):
        raise ValueError("unknown payout shape: %s" % v)
    return v


def sex():
    """The annuitant's sex, ``M`` or ``F``, the first key of the mortality table.

    Male and female are rated separately on the life shape, which is the only shape whose
    annuity reads a mortality table at all.  The other two shapes still carry the sex,
    because their death benefit is projected on the same table.
    """
    v = str(model_point()["sex"])
    if v not in ("M", "F"):
        raise ValueError("unknown sex: %s" % v)
    return v


def age_at_entry():
    """x: the 가입나이 at inception, in **보험나이**.

    The age at inception, not at the valuation date: ``age(0)`` is the attained age then.
    There is no deferral on an 즉시연금, so the 연금개시나이 equals the 가입나이.
    :func:`proj_len` refuses an issue age outside ``issue_age_min`` to ``issue_age_max``,
    45 to 80, the representative band.
    """
    return int(model_point()["age_at_entry"])


def age(t):
    """x + floor(d / 12): the attained **보험나이** in month t, ``d = duration_mth(t)``.

    보험나이 increments on each 계약해당일, which on a monthly grid is every twelfth policy
    month, so the attained age is the entry age plus the completed policy years, on the
    policy clock, wherever the valuation date falls: ``age(0)`` is the attained age at the
    valuation date.
    """
    return age_at_entry() + duration_mth(t) // 12


def policy_year(t):
    """The contractual policy year containing month t, 1-based: ``duration_mth(t) // 12 +
    1``.

    The 약관 speaks in policy years and the grid runs in months, so this is the label that
    translates between them, on the policy clock.  It is 0 or less before inception, where
    nothing reads a band by it.
    """
    return duration_mth(t) // 12 + 1


def annuity_term_mths():
    """The contractual term of :func:`annuity_term` expressed in months.

    ``12 x annuity_term()``, counted from inception: every comparison against the term
    reads it against :func:`duration_mth`, the policy clock.
    """
    return 12 * annuity_term()


def prem_pp():
    """P: the 일시납보험료, the single premium, per contract.

    Paid once at inception and never again.  It is the base of the expense load, of the
    위험보험료, of the commission and — on the inheritance shape — of the 만기보험금.
    :func:`proj_len` refuses one outside ``prem_pp_min`` to ``prem_pp_max``, 10,000,000 to
    5,000,000,000 won.
    """
    return float(model_point()["prem_pp"])


def annuity_term():
    """n or g: the contractual term in whole years, in the sense the shape gives it.

    On the life shape it is the **보증지급기간**, the period over which instalments are due
    whether or not the annuitant lives; on the inheritance shape the **보험기간**, at the
    end of which the 만기보험금 falls due; and on the certain shape the **연금지급기간**,
    over which the fund is divided.  ``Data`` holds each to the contract's menu, and
    :func:`proj_len` refuses one that runs past the limiting age.
    """
    v = int(model_point()["annuity_term"])
    if v < 1:
        raise ValueError("annuity_term must be at least one year")
    return v


def retention_basis():
    """The 만기보험금 지급재원 switch: ``as_designed`` or ``as_ordered``.

    ``as_designed`` runs the retention the 산출방법서 specified, so the annuity is interest
    on the fund less the amount needed to rebuild it to the 만기보험금.  ``as_ordered``
    sets the retention to zero, which is the liability 금융분쟁조정위원회 조정결정
    제2017-17호 ordered.  The switch is meaningful on the inheritance shape only and is
    ignored elsewhere; ``Data`` holds it to the two on every point.
    """
    v = str(model_point()["retention_basis"])
    if v not in ("as_designed", "as_ordered"):
        raise ValueError("unknown retention basis: %s" % v)
    return v


def crediting_basis():
    """The ``basis_id`` selecting this contract's rows of ``data.crediting_table()``.

    ``decl_2017`` is the representative basis, a 공시이율 of 2.50% over a 최저보증이율
    stepping 1.25% / 1.00% / 0.75% at five and ten years.  ``min_guar`` sets the declared
    rate to zero so that Max[공시이율, 최저보증이율] resolves to the floor at every
    duration.  :func:`decl_rate` refuses a basis the table lacks, naming the point.
    """
    return str(model_point()["crediting_basis"])


def lapse_rate(t):
    """w: the **annual** voluntary surrender rate in month t.  **[std]**

    Nil on the life shape at every duration, because a 종신연금형 cannot be surrendered once
    the annuity is in payment, which on an immediate annuity is from month one; ``Data``
    holds the column to 0 there.  On the other two shapes the point's own column, no
    retrieved source giving a rate of any kind.  Nil in the final **policy year** on every
    shape, ``duration_mth(t) >= end_mth() - 12`` on the policy clock: a contract in its last
    year runs to the 만기보험금 or to the last instalment.  0 outside cover, where the month
    has no policy year.
    """
    if not is_active(t) or shape() == "life":
        return 0.0
    if duration_mth(t) >= end_mth() - 12:
        return 0.0
    return float(model_point()["lapse_rate"])


def lapse_rate_mth(t):
    """w^m: the monthly surrender rate applied in month t.  **[std]**

    ``1 - (1 - w)^(1/12)`` on the annual rate of :func:`lapse_rate`, the uniform-force
    conversion: twelve monthly exits compound to exactly the year's annual rate.  0 where
    the annual rate is, outside cover among those months.
    """
    w = lapse_rate(t)
    if w <= 0.0:
        return 0.0
    return 1.0 - (1.0 - w) ** (1.0 / 12.0)


def charge_basis():
    """This shape's row of ``data.charge_table()`` as a Series.

    Read from ``Data.charge_rates``, which checks the table first.  The load, the
    위험보험료, the commission and the annuity-period charge are published by shape,
    because the shapes buy different things.
    """
    return data.charge_rates().loc[shape()]                          # noqa: F821


def acq_charge_rate():
    """The 계약체결비용 (*gyeyak chegyeol biyong*) as a share of the single premium.

    Deducted **once**, at inception, on every retrieved carrier.  2.20% on the
    representative basis.
    """
    return float(charge_basis()["acq_charge_rate"])


def admin_charge_rate():
    """The 계약관리비용 (*gyeyak gwalli biyong*) as a share of the single premium.

    1.30% on the representative basis, deducted once at inception.
    """
    return float(charge_basis()["admin_charge_rate"])


def expense_load_rate():
    """c: the whole one-off expense load, 계약체결비용 plus 계약관리비용.

    3.50% on the representative basis, one number across the three shapes.
    """
    return acq_charge_rate() + admin_charge_rate()


def risk_prem_rate():
    """b: the 위험보험료 (*wiheom boheomnyo*) as a share of the single premium.

    Nil on the life shape, which pays no death benefit once the annuity has begun, and
    1.47% on the two shapes that keep one.  Deducted once at inception with the load.
    """
    return float(charge_basis()["risk_prem_rate"])


def comm_rate():
    """The 모집수수료율, the commission as a share of the single premium.

    2.00%, paid once, in the month a contract is bought.  It sits **below** the
    계약체결비용, so the charge taken from the fund at inception covers it.
    """
    return float(charge_basis()["comm_rate"])


def acq_expense_rate():
    """The insurer's own acquisition and administration expense at inception, less
    commission.

    **[std]** and derived: the 3.50% load less the 2.00% commission, so that
    :func:`check_premium_split` closes.
    """
    return float(charge_basis()["acq_expense_rate"])


def annuity_charge_rate():
    """The 연금수령기간 중 비용: 0.80% of the 연금연액 each year in payment.

    Modelled as an **insurer expense measured on the annuity**, not netted off the
    policyholder's payment.  A term of the contract read after inception from the charge
    table as the valuation date has it, not as the contract's own issue had it: recorded,
    not a column (KRLIB-SEC-PLAN.md §6.10, *Decided* 6), so that a block holding contracts
    issued on another charge would need it per point.
    """
    return float(charge_basis()["annuity_charge_rate"])


def db_rate():
    """The 사망보험금 as a share of the single premium: nil, or 10%.

    Nil on the life shape; 10% of the single premium on the other two shapes, payable in
    addition to the 계약자적립액 on the inheritance shape and alone on the certain shape.  A
    term of the contract read after inception from the charge table as the valuation date
    has it, not as the contract's own issue had it: recorded, not a column
    (KRLIB-SEC-PLAN.md §6.10, *Decided* 6), so that a block holding contracts issued on
    another benefit would need it per point.
    """
    return float(charge_basis()["db_rate"])


def decl_rate():
    """i_d: the 공시이율 (*gongsi iyul*), the declared crediting rate of the point's basis.

    2.50% a year on the representative basis.  It is the **annual** rate and a **scalar**,
    the same on either clock: 감독규정 제7-65조제3항 makes it the product of a
    공시기준이율 and a 조정률, which no model derives.  Read from ``Data.crediting_rates``,
    which checks the table first, its rate uniform within a basis, as
    :mod:`~.Immediate_KR_S` checked it on every read; a basis the table lacks is refused,
    naming the point, where :mod:`~.Immediate_KR_S` named the basis alone.
    """
    tbl = data.crediting_rates()                                     # noqa: F821
    rows = tbl[tbl["basis_id"] == crediting_basis()]
    if len(rows) == 0:
        raise ValueError(f"point_id {point_id}: crediting_table.csv has no basis_id "
                         f"{crediting_basis()}")
    return float(rows["decl_rate"].iloc[0])


def min_guar_rate_py(y):
    """i_g(y): the 최저보증이율 (*choejeo bojeung iyul*) of policy year y, 1-based.

    Duration-stepped, 1.25% in policy years 1 to 5, 1.00% to year 10 and 0.75% thereafter
    on the representative schedule.  Each row of the table gives a half-open band
    ``[dur_from, dur_to)`` in completed **policy years**, so policy year ``y`` falls in the
    band holding ``y - 1``: :mod:`~.Immediate_KR_S`'s band test, keyed by the policy year
    rather than by a month passed as ``t``, so that the pricing at inception reads the
    floor of a policy year with no month of the projection.  ``Data.crediting_rates``
    checks the table first, each basis's bands running from 0 without gap or overlap, so
    the scan finds one band or none; a policy year past the basis's last band is refused,
    naming the point.
    """
    tbl = data.crediting_rates()                                     # noqa: F821
    for _, row in tbl.iterrows():
        if (str(row["basis_id"]) == crediting_basis()
                and int(row["dur_from"]) <= y - 1 < int(row["dur_to"])):
            return float(row["min_guar_rate"])
    raise ValueError(f"point_id {point_id}: crediting_table.csv has no choejeo bojeung "
                     f"iyul band for basis {crediting_basis()} in policy year {y}")


def min_guar_rate(t):
    """i_g(t): the 최저보증이율 applying in month t, on the policy clock.

    :func:`min_guar_rate_py` of the policy year containing month t, so the floor steps on
    the 계약해당일 and is level across the twelve months of a policy year, wherever the
    valuation date falls.  It is a rate on the fund, never a floor on the annuity.  0
    outside cover, where the month has no policy year.
    """
    if not is_active(t):
        return 0.0
    return min_guar_rate_py(policy_year(t))


def crediting_rate_py(y):
    """i(y) = Max[공시이율, 최저보증이율]: the rate credited in policy year y.

    The 약관's own rule, :mod:`~.Immediate_KR_S`'s ``max`` with the declared rate first,
    keyed by the policy year.  :func:`check_rate_level` reads it at policy year 1, the
    rate at inception.
    """
    return max(decl_rate(), min_guar_rate_py(y))


def crediting_rate_mth_py(y):
    """j(y) = (1 + i(y))^(1/12) - 1: the monthly rate credited in policy year y.

    The uniform-force conversion of :func:`crediting_rate_py`, which the pricing at
    inception reads: :func:`annuity_factor` at policy year 1 and :func:`disc_factor` in
    each policy year from inception.
    """
    return (1.0 + crediting_rate_py(y)) ** (1.0 / 12.0) - 1.0


def crediting_rate(t):
    """i(t) = Max[공시이율, 최저보증이율]: the annual rate credited to the fund in month t.

    :func:`crediting_rate_py` of the policy year containing month t, on the policy clock.
    On the representative basis the declared rate is above the floor at every duration;
    on the ``min_guar`` basis the floor binds, and it steps down at policy months 60 and
    120.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return crediting_rate_py(policy_year(t))


def crediting_rate_mth(t):
    """j(t) = (1 + i(t))^(1/12) - 1: the monthly rate the fund is credited with in month t.

    :func:`crediting_rate_mth_py` of the policy year containing month t, so twelve months
    compound back to the year's figure.  0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return crediting_rate_mth_py(policy_year(t))


def mort_rate_at_age(x):
    """q(x): the 개인연금사망률 at attained 보험나이 x, read from the **[std]** table.

    ``Data.mort_age_first`` and ``Data.mort_age_last`` check the table first, and an age
    outside them is refused, naming the point and the age, where
    :mod:`~.Immediate_KR_S`'s lookup raised ``KeyError`` naming neither.  It is read two
    ways: by the projection, at the attained age of a month of the frame
    (:func:`mort_rate`), and by the pricing at inception, at the attained age of a policy
    month (:func:`mort_rate_mth_pm`).
    """
    if x < data.mort_age_first() or x > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {x}")
    return float(data.mort_table().loc[(sex(), int(x)), "mort_rate"])  # noqa: F821


def mort_rate(t):
    """q(x + t): the 개인연금사망률 at the attained 보험나이 of month t.

    :func:`mort_rate_at_age` at :func:`age`, level across the twelve months of a policy
    year and stepping on each 계약해당일; :func:`mort_rate_mth` is what the monthly grid
    applies.  0 outside cover, where ``age(t)`` is not an age the contract reaches in
    payment.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_at_age(age(t))


def mort_rate_mth_pm(k):
    """q^m(k): the monthly mortality rate of policy month k, from inception.

    ``1 - (1 - q)^(1/12)`` on the annual rate at the attained 보험나이 of policy month k,
    the uniform-force conversion.  At the limiting age the table's ``q`` is 1, which
    cannot be converted that way: the certain death is spread uniformly over the twelve
    months of that policy year, ``1 / (12 - k mod 12)``, ``k mod 12`` the month of the
    policy year, so the last of the lives leaves in the final month of the frame.  Keyed by
    the policy month, so that the projection, :func:`mort_rate_mth`, and the pricing at
    inception, :func:`lives_if_pm`, read one conversion.
    """
    q = mort_rate_at_age(age_at_entry() + k // 12)
    if q >= 1.0:
        return 1.0 / (12 - k % 12)
    return 1.0 - (1.0 - q) ** (1.0 / 12.0)


def mort_rate_mth(t):
    """q^m(t): the monthly mortality rate applied in month t.

    :func:`mort_rate_mth_pm` of the policy month month t falls in, so the limiting age's
    certain death is spread over the months of its policy year on the policy clock.  0
    outside cover.
    """
    if not is_active(t):
        return 0.0
    return mort_rate_mth_pm(duration_mth(t))


def risk_prem_pp():
    """B: the 보장계약 보험료, the part of the single premium buying the death benefit.

    Deducted once at inception; it never becomes a projected cash flow.
    """
    return prem_pp() * risk_prem_rate()


def av_pp_issue():
    """V(0): the 계약자적립액 at inception, the residue D of the premium split.

    ``P x (1 - c - b)``: 96.50% of the single premium on the life shape and 95.03% on the
    two shapes that keep a death benefit.  :mod:`~.Immediate_KR_S`'s ``av_pp_init``, the
    issue value, renamed, as ``PA_UK_SEC`` renamed its twin's first year's income, so that
    :func:`av_pp_init` can carry the fund at the valuation date (KRLIB-SEC-PLAN.md §6.10,
    *Decided* 3).  The statements about inception read it: the life strike on a contract
    bought at or after the valuation date, :func:`check_premium_split`,
    :func:`check_annuity_basis` and :func:`retention_shortfall_pp`.
    """
    return prem_pp() * (1.0 - expense_load_rate() - risk_prem_rate())


def av_pp_init():
    """V at the valuation instant: the 계약자적립액 entering month 0, before its crediting.

    On a point in payment at the valuation date, ``duration_mth_init() > 0``, the
    ``av_pp_init`` column: :mod:`~.Immediate_KR_S`'s ``av_pp(d)`` on a point restated from
    it at its month ``d``.  It is the whole of the history the inheritance and certain
    shapes carry, since each re-strikes its annuity every month from it, and on the life
    shape the fund the recursion carries on, which has no contractual role there and runs
    negative by design, so ``Data`` takes any finite number there and holds it to 0 or
    more, within a cent, on the other two shapes.  On a point not yet in payment the column
    is blank and this is :func:`av_pp_issue`, the fund at inception, so that on a point
    bought at the valuation date it is :mod:`~.Immediate_KR_S`'s ``av_pp_init()``.
    """
    if duration_mth_init() > 0:
        return float(model_point()["av_pp_init"])
    return av_pp_issue()


def maturity_benefit():
    """M: the 만기보험금, payable on survival to the end of the 보험기간.

    **The gross single premium**, on the inheritance shape alone.  Nil on the other two
    shapes.
    """
    return prem_pp() if shape() == "inheritance" else 0.0


def annuity_factor_certain(m, i):
    """a(m, i): the present value of ₩1 a period in arrears for m periods at rate i.

    :mod:`~.Immediate_KR_S`'s engine function, called with a **month** count and a
    **monthly** rate.  Returns 0 for a non-positive term.
    """
    if m <= 0:
        return 0.0
    if i == 0.0:
        return float(m)
    return (1.0 - (1.0 + i) ** (-m)) / i


def accum_factor(m, i):
    """s(m, i): the accumulated value of ₩1 a period in arrears over m periods at rate i.

    :mod:`~.Immediate_KR_S`'s engine function, the denominator of the 만기보험금
    지급재원, called with a **month** count and a **monthly** rate.
    """
    if m <= 0:
        return 0.0
    if i == 0.0:
        return float(m)
    return ((1.0 + i) ** m - 1.0) / i


def lives_if_pm(k):
    """l(k), pricing: the probability the annuitant survives from inception to policy
    month k.

    Indexed by a **time point** on the policy clock, ``k`` months after inception, 1 at
    ``k = 0``, per contract bought: :mod:`~.Immediate_KR_S`'s ``lives_if(k) /
    pols_if_init()``, which :mod:`~.Immediate_KR_S`'s pricing read, the same products in
    the same order, one cell a month from inception on :func:`mort_rate_mth_pm`.  The
    pricing at inception reads it, never the projection's :func:`lives_if`, which opens at
    the valuation date on the point's own survival: the strike and the identity are
    statements about inception, deterministic from the contract's terms and the mortality
    table the model is read with, whatever the valuation date.  :func:`annuity_factor`
    reads it in ascending order, so its chain runs one month deeper each step.
    """
    if k <= 0:
        return 1.0
    return lives_if_pm(k - 1) * (1.0 - mort_rate_mth_pm(k - 1))


def pricing_factor(k):
    """The weight the **pricing** basis puts on the payment at the end of policy month k.

    ``max(l(k + 1), 1{k + 1 <= 12g})`` on the life shape, on the pricing survival
    :func:`lives_if_pm`, and 1 on the other two shapes, whose annuities carry no mortality
    at all.  Keyed by the policy month from inception: :mod:`~.Immediate_KR_S`'s
    ``pricing_factor(t)``, whose ``t`` was the policy month, without the count it divided
    by, so that a point counting none prices as one counting one.
    """
    if shape() == "life":
        guaranteed = 1.0 if k + 1 <= annuity_term_mths() else 0.0
        return max(lives_if_pm(k + 1), guaranteed)
    return 1.0


def annuity_factor():
    """ae(x, g, i): the 종신연금형 annuity factor, struck once at commencement.

    The present value of ₩1 a **month** in arrears payable while the annuitant aged x lives
    **or the 보증지급기간 of g years runs, whichever is longer**, discounted at the monthly
    crediting rate at inception, the rate of policy year 1, and decremented on the
    monthly conversion of the 개인연금사망률, over the months of the frame from inception,
    :func:`end_mth`: :mod:`~.Immediate_KR_S`'s ``sum`` over the same terms in the same
    order, on the policy clock.  A statement about inception, read where a contract is
    bought at or after the valuation date, whose strike is that month's event at the
    tables of the valuation date; a contract in payment carries its strike,
    :func:`annuity_pp_init`.  Defined on the life shape alone, and raises elsewhere, as
    :mod:`~.Immediate_KR_S`'s does: 「확정형과 상속형은 사망률을 사용하지 않는다」.
    """
    if shape() != "life":
        raise ValueError("only 종신연금형 converts the fund through an annuity factor")
    j = crediting_rate_mth_py(1)
    v = 1.0 / (1.0 + j)
    return sum(v ** (k + 1) * pricing_factor(k)
               for k in range(end_mth()))


def annuity_pp_init():
    """A at the valuation instant: the 연금월액 the 종신연금형 struck at commencement.

    History, per contract: ``V(0) / ae(x, g, j(0))`` on the mortality table and the
    declared rate in force at commencement, 「연금개시시의 계약자적립액」, which a contract
    in payment keeps through a table revision.  So it is read from the model point, never
    recomputed from today's ``mort_table.csv`` and ``crediting_table.csv`` as
    :mod:`~.Immediate_KR_S` would.  It takes DIA's frozen-weight shape: ``Data`` holds it
    present, above 0, exactly where a life contract is in payment at the valuation date,
    and blank on every other point, whose strike, if any, is its inception's event at the
    valuation date's tables.  A blank reads as NaN here, which no formula reads.
    """
    return float(model_point()["annuity_pp_init"])


def retention_pp(t):
    """R(t): the 만기보험금 지급재원 retained out of month t's interest.

    ``(M - V(t)) / s(m, j(t))`` on the inheritance shape under ``as_designed``, with
    ``m = 12n - duration_mth(t)`` the months left of the 보험기간 on the policy clock, so
    that the fund still reaches the 만기보험금 exactly at maturity however the rate has
    moved.  Zero under ``as_ordered``, on the other two shapes, and outside cover.
    """
    if not is_active(t) or shape() != "inheritance" or retention_basis() == "as_ordered":
        return 0.0
    return ((maturity_benefit() - av_pp(t))
            / accum_factor(annuity_term_mths() - duration_mth(t), crediting_rate_mth(t)))


def annuity_pp(t):
    """A(t): the 연금월액 payable at the end of month t, per contract and before decrement.

    * **life** — struck once at commencement and level thereafter: on a contract in
      payment at the valuation date, the strike it carries, :func:`annuity_pp_init`;
      on one bought at or after it, ``V(0) / ae(x, g, j)``, :func:`av_pp_issue` over
      :func:`annuity_factor`, the strike at the valuation date's tables.
    * **inheritance** — ``V(t) j(t) - R(t)``, a month's interest on the fund less the
      retention, re-struck every month.
    * **certain** — ``V(t) / a(m, j(t))``, the fund divided over the months left of the
      term, ``m = 12n - duration_mth(t)`` on the policy clock, re-struck every month.

    0 outside cover.  The 연금연액 a Korean illustration quotes is
    :func:`annuity_pp_annual`, twelve times this figure.
    """
    if not is_active(t):
        return 0.0
    if shape() == "life":
        if duration_mth_init() > 0:
            return annuity_pp_init()
        return av_pp_issue() / annuity_factor()
    j = crediting_rate_mth(t)
    if shape() == "certain":
        return av_pp(t) / annuity_factor_certain(annuity_term_mths() - duration_mth(t), j)
    return av_pp(t) * j - retention_pp(t)


def annuity_pp_annual(t):
    """The 연금연액: twelve times the 연금월액 payable in month t.

    Published because every Korean illustration quotes the annual figure, but it is
    **not** a cash flow: the grid pays :func:`annuity_pp` a row.
    """
    return 12.0 * annuity_pp(t)


def av_pp(t):
    """V(t): the 계약자적립액 at time t, before month t's crediting.

    The 약관's own recursion a month at a time, ``V(t + 1) = V(t) (1 + j(t)) - A(t)``,
    opening at :func:`t_entry` on :func:`av_pp_init`: the fund the point carries at the
    valuation date, or the fund at inception on a point bought then or later.  0 before
    the point is on the books.  It reaches ``M`` exactly at maturity on the inheritance
    shape under ``as_designed``, stands still under ``as_ordered``, and exhausts to zero
    at the end of the term on the certain shape.  **On the life shape it is none of those
    things**: the fund is not the reserve, and the recursion runs negative at about the
    point where the annuitant has outlived the factor the fund bought, which is published
    because the recursion is the contract's.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return av_pp_init()
    return av_pp(t - 1) * (1.0 + crediting_rate_mth(t - 1)) - annuity_pp(t - 1)


def surr_chg_pp(t):
    """The 해약공제액 (*haeyak gongjeaek*), the surrender deduction: **nil at every t**.

    Published as a complete run of zeros by the anchor carrier and confirmed by its rate
    disclosure: a single-premium annuity has no unamortised acquisition cost to recover.
    """
    return 0.0


def cv_pp(t):
    """CV(t): the 해약환급금, the 계약자적립액 less the 해약공제액, floored at zero.

    Nil at every duration on the life shape, where surrender is contractually impossible.
    Equal to the fund on the other two shapes, because the deduction is nil, and so 0
    before the point is on the books.
    """
    if shape() == "life":
        return 0.0
    return max(av_pp(t) - surr_chg_pp(t), 0.0)


def lives_if(t):
    """l(t): the probability the annuitant is alive at time t, per contract.

    Indexed by a **time point** on the valuation clock: time ``t`` is the start of month
    ``t``.  At :func:`t_entry` it is the opening state, :func:`lives_if_init`: the
    annuitant's survival at the valuation date on a contract in payment, and 1, its value
    at inception, on one bought at or after it.  Before that it is 0: the contract is not
    yet on the books.  After it, ``l(t) = l(t - 1)(1 - q^m(t - 1))``, mortality alone.  It
    is **not** the payment weight and it is not :func:`pols_if`; it drives the death
    benefit on the two shapes that carry one and the tail of the life annuity.
    :mod:`~.Immediate_KR_S` opened it at its count, so that the count entered squared where
    it met the persistency; here it opens per contract and the count enters once, through
    :func:`pols_if_at`.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return lives_if_init()
    return lives_if(t - 1) * (1.0 - mort_rate_mth(t - 1))


def lives_if_init():
    """l at the valuation instant: the probability the annuitant is alive then.

    The ``lives_if_init`` column, the opening value of :func:`lives_if` at
    :func:`t_entry`: on a real record 1, or 0 where the annuitant has died inside the
    보증지급기간 on the life shape, or at any time on the certain shape, where the
    instalments outlive the annuitant; on a point restated from
    :mod:`~.Immediate_KR_S` at its month ``d``, :mod:`~.Immediate_KR_S`'s ``lives_if(d)``
    per contract.  1 on a point not yet in payment, its value at inception, as ``Data``
    checks.
    """
    return float(model_point()["lives_if_init"])


def surr_if(t):
    """The probability the contract has not been surrendered by time t, per contract.

    At :func:`t_entry` the opening state, :func:`surr_if_init`; after it the running
    product of ``(1 - w^m)``, with the rate nil in the final policy year; 0 before the point
    is on the books.  Identically one on the life shape, where surrender is impossible.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return surr_if_init()
    return surr_if(t - 1) * (1.0 - lapse_rate_mth(t - 1))


def surr_if_init():
    """The persistency at the valuation instant: the probability the contract has not been
    surrendered then.

    The ``surr_if_init`` column, the opening value of :func:`surr_if`: 1 on every real
    record, a surrendered contract having left the books, and below 1 only on a point
    restated from :mod:`~.Immediate_KR_S`, its ``surr_if(d)`` per contract.  ``Data`` holds
    it to 1 on the life shape and on a point not yet in payment (KRLIB-SEC-PLAN.md §6.10,
    *Decided* 4: the persistency is a column, not folded into the count).
    """
    return float(model_point()["surr_if_init"])


def obligation_if(t):
    """IF(t) per contract: the probability that a **payment obligation remains** at time t.

    ``max(l(t), 1{d(t) < 12g})`` on the life shape, ``d(t) = duration_mth(t)``: the
    instalments inside the 보증지급기간 are due whether or not the annuitant lives;
    ``σ(t)``, the persistency, on the certain shape, death not accelerating it; and
    ``l(t) σ(t)`` on the inheritance shape, death itself triggering a payment that ends the
    contract.  :mod:`~.Immediate_KR_S`'s ``pols_if(t)`` on its one contract, which
    :func:`pols_if` weights by the contracts on the books.  Defined from :func:`t_entry`
    to the closing time of the frame, ``t = proj_len()``, which the roll-forward and the
    maturity read; 0 before the point is on the books.
    """
    if t < t_entry():
        return 0.0
    if shape() == "life":
        guaranteed = 1.0 if duration_mth(t) < annuity_term_mths() else 0.0
        return max(lives_if(t), guaranteed)
    if shape() == "certain":
        return surr_if(t)
    return lives_if(t) * surr_if(t)


def pols_if(t):
    """IF(t): the contracts with a **payment obligation** still open at time t.

    ``pols_if_at(t, "BEF_DECR") * obligation_if(t)``: the contracts on the books in month
    ``t`` times the probability that a payment obligation remains at its start.  This is
    *not* a count of contracts in force and it is not a survival probability: on the life
    shape the instalments inside the 보증지급기간 are due whether or not the annuitant
    lives, on the certain shape they are due irrespective of survival for the whole term,
    and on the inheritance shape it is survival and persistency together.  So it is not
    ``pols_if_at(t, "BEF_DECR")``, and the registry marks the model ``obligation_pols_if``
    (KRLIB-SEC-PLAN.md §9, item 15).  On a point bought at ``t = 0`` it is
    :mod:`~.Immediate_KR_S`'s ``pols_if``; 0 outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECR") * obligation_if(t)


def pols_death(t):
    """d(t): deaths during month t, among contracts still in force at time t.

    The contracts on the books times :mod:`~.Immediate_KR_S`'s survival, persistency and
    monthly rate, in :mod:`~.Immediate_KR_S`'s order: deaths at the **end** of the month,
    after its crediting and the annuity due to the survivors.  Zero outside cover, before
    any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_DECR") * lives_if(t) * surr_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Surrenders during month t, taken at the end of it and after the deaths.

    Nil on the life shape.  On the certain shape the decrement bites on the persistency
    alone; on the inheritance shape only a contract that has not become a death claim can
    be surrendered.  Each the contracts on the books times :mod:`~.Immediate_KR_S`'s
    probabilities, in its order; zero outside cover.
    """
    if not is_active(t) or shape() == "life":
        return 0.0
    if shape() == "certain":
        return pols_if_at(t, "BEF_DECR") * surr_if(t) * lapse_rate_mth(t)
    return (pols_if_at(t, "BEF_DECR") * lives_if(t) * (1.0 - mort_rate_mth(t))
            * surr_if(t) * lapse_rate_mth(t))


def pols_exit(t):
    """The obligations ending during month t, however they end.

    Built independently of :func:`pols_if`, so that :func:`check_pols_roll_fwd` compares
    two constructions.  On the certain and inheritance shapes it is the decrements.  On the
    **life** shape nothing exits inside the 보증지급기간; in its last month, policy month
    ``12g - 1`` on the policy clock, everyone who died inside it exits at once, the
    contracts on the books times ``1 - l(t + 1)``; and after it the deaths.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if shape() == "life":
        g = annuity_term_mths()
        if duration_mth(t) < g - 1:
            return 0.0
        if duration_mth(t) == g - 1:
            return pols_if_at(t, "BEF_DECR") * (1.0 - lives_if(t + 1))
        return pols_death(t)
    if shape() == "certain":
        return pols_lapse(t)
    return pols_death(t) + pols_lapse(t)


def payment_factor(t):
    """F(t): the weight on the 생존연금 payable at the end of month t, per contract.

    On the **life** shape ``max(l(t + 1), 1{d(t) + 1 <= 12g})``: the instalment is paid if
    the annuitant is alive at the payment date **or** the guarantee is still running, on
    the policy clock.  On the **certain** shape the persistency alone.  On the
    **inheritance** shape the obligation's survival to the payment date,
    ``obligation_if(t) (1 - q^m(t))``.  :mod:`~.Immediate_KR_S`'s weight on its one
    contract, which the flows weight by the contracts on the books; 0 outside cover.
    """
    if not is_active(t):
        return 0.0
    if shape() == "life":
        guaranteed = 1.0 if duration_mth(t) + 1 <= annuity_term_mths() else 0.0
        return max(lives_if(t + 1), guaranteed)
    if shape() == "certain":
        return surr_if(t)
    return obligation_if(t) * (1.0 - mort_rate_mth(t))


def disc_factor(k):
    """v(k): the present value at inception of ₩1 at policy month k, on the crediting
    path.

    Discounting at Max[공시이율, 최저보증이율] month by month from inception, the rate of
    each policy month's policy year, :func:`crediting_rate_mth_py`, so that a stepping
    floor is handled without assuming a level rate.  Keyed by the policy month from
    inception: :mod:`~.Immediate_KR_S`'s ``disc_factor(t)``, whose ``t`` was the policy
    month, one cell a month from inception.  It exists for the statements about inception,
    :func:`check_annuity_basis` and :func:`retention_shortfall_pp`, and reads no cell of
    the projection.
    """
    if k <= 0:
        return 1.0
    return disc_factor(k - 1) / (1.0 + crediting_rate_mth_py((k - 1) // 12 + 1))


def retention_shortfall_pp():
    """What the 조정결정's liability costs the insurer, at inception, per contract.

    ``(M - V(0)) x v(12n)`` on the inheritance shape under ``as_ordered``, and zero
    everywhere else: a statement about the contract at inception, on the policy clock,
    whatever the valuation date.
    """
    if shape() == "inheritance" and retention_basis() == "as_ordered":
        return ((maturity_benefit() - av_pp_issue())
                * disc_factor(annuity_term_mths()))
    return 0.0


def proj_years():
    """N_y: the frame from inception in **whole policy years**.

    On the inheritance and certain shapes the contract ends at a stated term, so the frame
    is that term.  On the life shape it runs to ``omega_age``, the limiting age of the
    table, at which ``qx`` is 1, so the obligation is exhausted rather than truncated:
    ``ω - x + 1`` years, or the guarantee where it is longer, which :func:`proj_len`
    refuses.  ``omega_age`` is read as an int, so that a whole float projects as the int
    does.
    """
    if shape() == "life":
        return max(annuity_term(), int(omega_age) - age_at_entry() + 1)  # noqa: F821
    return annuity_term()


def end_mth():
    """The policy month the frame ends at: :mod:`~.Immediate_KR_S`'s frame from inception,
    ``12 N_y``.

    The last projected month is ``duration_mth(t) = end_mth() - 1``, and
    :func:`is_active` is false from ``end_mth()`` on.
    """
    return 12 * proj_years()


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 612 for the anchor cell bought at ``t = 0``, 598
    for it in payment 14 months, 1 in its last month, and the frame from inception plus
    ``k`` for a point bought ``k`` months after the valuation date.  The frame is ``t = 0,
    1, ..., proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count of
    :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * on every point alike, first, a Reference set to a value some point would read as
      another, by which a check would pass whatever its residual, or whose refusal could
      not be formed (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound,
      ``issue_age_min``, ``issue_age_max`` or ``omega_age_max``, which only refusals read,
      not a finite number, at NaN bounding nothing and at an infinity bounding nothing or
      its refusal's ``int()`` raising ``OverflowError`` in place of the message, or not a
      whole number; ``prem_pp_min`` or ``prem_pp_max`` not a finite number; ``omega_age``
      not a finite whole number, a parameter the frame counts its years with, at which
      :mod:`~.Immediate_KR_S`'s ``range`` raised ``TypeError``, or above
      ``omega_age_max``, 110, the oldest limiting age the contract is projected to; and
      ``roll_fwd_tol`` or ``val_tol`` not finite, at which the checks would pass every
      residual or fail them all;
    * a point the contract does not issue: an issue age below ``issue_age_min``, 45, or
      above ``issue_age_max``, 80; a single premium below ``prem_pp_min``, 10,000,000, or
      above ``prem_pp_max``, 5,000,000,000; and a 보증지급기간 or a term that runs past the
      limiting age, ``annuity_term() > omega_age - age_at_entry() + 1``, whose frame would
      read the table past its last age (:mod:`~.Immediate_KR_S` raised ``KeyError`` there).
      ``Data`` refuses a term the contract's menu does not write, as it refuses a code
      outside its set;
    * one whose frame ended at or before the valuation date, which an in-force extract
      should not carry.

    Every report and check reads this cell first, so no point outside them is projected.
    They are the contract the compiled model's caches will be sized from: a frame of at
    most 66 years from inception, the life shape from ``issue_age_min``, 45, to the
    limiting age, 110, and ``Data.future_horizon_mth``, 120 months; policy years to 66;
    attained ages to 110.  A refusal prints a bound as the compiled model will hold it, a
    premium as a float and an age as an int, so that the message is the same in both.
    """
    # The References are held alike on every point, before any point's own rule: a value
    # one point would refuse, every point refuses (KRLIB-SEC-PLAN.md §4).
    if not issue_age_min - issue_age_min == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a finite number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max - issue_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_max must be a finite number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not omega_age_max - omega_age_max == 0.0:                     # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age_max must be a finite number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not issue_age_min % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_min must be a whole number, "
                         f"not {float(issue_age_min)}")              # noqa: F821
    if not issue_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: issue_age_max must be a whole number, "
                         f"not {float(issue_age_max)}")              # noqa: F821
    if not omega_age_max % 1 == 0:                                   # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age_max must be a whole number, "
                         f"not {float(omega_age_max)}")              # noqa: F821
    if not prem_pp_min - prem_pp_min == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id}: prem_pp_min must be a finite number, "
                         f"not {float(prem_pp_min)}")                # noqa: F821
    if not prem_pp_max - prem_pp_max == 0.0:                         # noqa: F821
        raise ValueError(f"point_id {point_id}: prem_pp_max must be a finite number, "
                         f"not {float(prem_pp_max)}")                # noqa: F821
    if not omega_age - omega_age == 0.0:                             # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age must be a finite number, not "
                         f"{float(omega_age)}")                      # noqa: F821
    if not omega_age % 1 == 0:                                       # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age must be a whole number, not "
                         f"{float(omega_age)}")                      # noqa: F821
    if not roll_fwd_tol - roll_fwd_tol == 0.0:                       # noqa: F821
        raise ValueError(f"point_id {point_id}: roll_fwd_tol must be a finite number, "
                         f"not {float(roll_fwd_tol)}")               # noqa: F821
    if not val_tol - val_tol == 0.0:                                 # noqa: F821
        raise ValueError(f"point_id {point_id}: val_tol must be a finite number, not "
                         f"{float(val_tol)}")                        # noqa: F821
    if omega_age > omega_age_max:                                    # noqa: F821
        raise ValueError(f"point_id {point_id}: omega_age, {int(omega_age)}, is above "
                         f"omega_age_max, {int(omega_age_max)}")     # noqa: F821
    x = age_at_entry()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    if prem_pp() < prem_pp_min or prem_pp() > prem_pp_max:           # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the single premium, {prem_pp()}, is outside "
            f"prem_pp_min to prem_pp_max, {float(prem_pp_min)} to "
            f"{float(prem_pp_max)}")                                 # noqa: F821
    if annuity_term() > int(omega_age) - x + 1:                      # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the term, {annuity_term()} years from issue age {x}, "
            f"runs past omega_age, {int(omega_age)}, the limiting age")  # noqa: F821
    n = end_mth() - duration_mth_init()
    if n <= 0:
        raise ValueError(
            f"point_id {point_id}: duration_mth {duration_mth_init()} is at or past the "
            f"end of the frame, policy month {end_mth()}")
    return n


def policy_count():
    """The number of contracts the model point stands for, its ``policy_count`` column.

    :mod:`~.Immediate_KR_S`'s ``pols_if_init``, renamed, and like it a constant on the
    books: mortality decrements the annuitant's survival, :func:`lives_if`, and surrender
    the persistency, :func:`surr_if`, never the count.  A point in payment at the valuation
    date counts the contracts in payment then; any other point counts the contracts it
    sells.  Either way the count enters the projection once: as :func:`pols_if_init` for
    the first, as :func:`pols_new_biz` in the month of sale for the second.
    """
    return float(model_point()["policy_count"])


def pols_if_init():
    """Contracts in payment at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in payment at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one bought at or after it, whose contracts
    enter through :func:`pols_new_biz` in the month of sale instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point bought at ``t = 0`` this is 0, where
    :mod:`~.Immediate_KR_S`'s is the count itself; on either model the count that weights
    row 0 is the same, here ``pols_if_at(0, "BEF_DECR")``.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The contracts bought in month t: ``policy_count()`` in the month of inception.

    The month with ``duration_mth(t) == 0``: ``t = 0`` for a point bought at the valuation
    date, ``t = k`` for one bought ``k`` months later.  A point already in payment at the
    valuation date has none.  Its single premium, its commission and its acquisition
    expense fall in that month, on these contracts.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_if_at(t, timing):
    """The contracts on the books at time t, at the instant ``timing`` names.

    ``"BEF_NB"``
        The contracts carried in from month t - 1, before month t's new business: at
        :func:`t_entry`, the first month on the books, :func:`pols_if_init`, the count in
        payment at the valuation date (0 for a point bought at or after it), and the whole
        ``policy_count()`` after it.  Zero outside the frame, so the contracts leave the
        books at its end, the end of the last projected month.
    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: the count that weights every cash flow of
        month t.

    The count is not decremented: mortality decrements the annuitant's survival and
    surrender the persistency, each per contract, and every flow is this count times
    :mod:`~.Immediate_KR_S`'s probabilities.  So ``"BEF_NB"`` is a closed form, the same
    float the recursion ``BEF_NB(t-1) + pols_new_biz(t-1)`` gives, with no chain of calls
    back to :func:`t_entry`, as in ``SPIA_US_SEC``.  :func:`pols_if` is not
    ``"BEF_DECR"``: it is the notes' obligation measure on this count.  Any other timing
    raises.
    """
    if timing == "BEF_NB":
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return policy_count()
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    raise ValueError("invalid timing")


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The contract's age in months at ``t = 0``: 14 for the anchor cell in payment since 14
    months before the valuation date, 0 for a point bought at it, and -13 for one to be
    bought 13 months after it, which ``Data`` admits up to ``future_horizon_mth`` months
    ahead.  It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact the
    policy clock takes from the model point.
    """
    return int(model_point()["duration_mth"])


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from inception, and the two move together.  A closed form,
    where ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers,
    without a call chain as long as the frame.  Negative before inception.
    """
    return duration_mth_init() + t


def t_entry():
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in payment at the valuation date or bought at it, ``k`` for one bought
    ``k`` months later.  It is the base of every recursion on the valuation clock: the
    survival, the persistency and the fund open there, from the opening state, and none
    reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside the frame: bought, and not yet at the frame's end.

    ``0 <= duration_mth(t) < end_mth()``.  False before inception and from the month the
    frame has ended, ``t = proj_len()``.  Outside it every flow is zero, and no cell reads a
    rate, a band or an attained age there that the contract does not have.  A contract's
    own end inside the frame, its annuitant's death past the guarantee or its surrender, is
    a probability reaching zero, not the end of the frame, which runs on with zeros as
    :mod:`~.Immediate_KR_S`'s does.
    """
    return 0 <= duration_mth(t) < end_mth()


def premiums(t):
    """E[PREM(t)]: the 일시납보험료 on the contracts bought in month t, and nothing else.

    ``prem_pp() * pols_new_biz(t)``: income in the month of sale, ``t = 0`` on a point
    bought at the valuation date and ``t = k`` on one bought ``k`` months later, and none on
    a contract already in payment, whose premium was paid before the valuation date.
    :mod:`~.Immediate_KR_S` charged it on its count at ``t = 0``, which on a point bought
    then is the count bought.
    """
    return prem_pp() * pols_new_biz(t)


def annuity_payments(t):
    """E[ANN(t)]: the expected 생존연금 outgo at the end of month t.

    The contracts on the books times the 연금월액 times :func:`payment_factor`.  On the
    life shape the weight is one for every payment inside the 보증지급기간 whether or not
    the annuitant lives.
    """
    return pols_if_at(t, "BEF_DECR") * annuity_pp(t) * payment_factor(t)


def claims(t, kind):
    """E[CLAIM(t, kind)]: the expected benefit outgo of month t of one kind.

    ``"DEATH"``
        The 사망보험금.  Nil on the life shape.  On the inheritance shape it is 10% of the
        single premium **plus the 계약자적립액 at death**, the fund carried forward at the
        end of the month.  On the certain shape the 10% alone.
    ``"LAPSE"``
        The 해약환급금 paid on surrender, at the fund carried forward.
    ``"MATURITY"``
        The 만기보험금, on the inheritance shape in the last month of the 보험기간, policy
        month ``12n - 1`` on the policy clock, on the contracts on the books weighted by the
        probability of reaching it alive and in force, :func:`obligation_if` at the end of
        the month.

    Each is zero outside cover, before anything past the frame is read.  The cells stays
    and the ``claims`` **column** does not: ``result_cf()`` carries the three kinds split
    out.
    """
    if kind == "DEATH":
        if shape() == "life" or not is_active(t):
            return 0.0
        if shape() == "inheritance":
            return pols_death(t) * (db_rate() * prem_pp() + av_pp(t + 1))
        return pols_death(t) * db_rate() * prem_pp()
    if kind == "LAPSE":
        if not is_active(t):
            return 0.0
        return pols_lapse(t) * cv_pp(t + 1)
    if kind == "MATURITY":
        if (shape() == "inheritance" and is_active(t)
                and duration_mth(t) == end_mth() - 1):
            return (pols_if_at(t, "BEF_DECR") * obligation_if(t + 1)
                    * maturity_benefit())
        return 0.0
    raise ValueError("unknown claim kind: %s" % kind)


def claims_death(t):
    """E[DTH(t)]: :func:`claims` on the ``DEATH`` kind, as a statement column."""
    return claims(t, "DEATH")


def claims_lapse(t):
    """E[SUR(t)]: :func:`claims` on the ``LAPSE`` kind, as a statement column."""
    return claims(t, "LAPSE")


def claims_maturity(t):
    """E[MAT(t)]: :func:`claims` on the ``MATURITY`` kind, as a statement column."""
    return claims(t, "MATURITY")


def commissions(t):
    """E[COM(t)]: the 모집수수료 on the contracts bought in month t, nil in every other.

    ``prem_pp() * comm_rate() * pols_new_biz(t)``: in the month of sale, never on a
    contract already in payment.  No clawback is modelled.
    """
    return prem_pp() * comm_rate() * pols_new_biz(t)


def expenses(t):
    """E[EXP(t)]: the insurer's own expense outgo in month t.

    In every month of payment the 연금수령기간 중 비용 of 0.80% of the 연금월액, carried at
    the payment's own weight, on the contracts on the books.  And in the month of sale the
    acquisition and administration expense, the load less the commission, on the contracts
    bought, ``pols_new_biz(t)``, never on a contract already in payment.  There is no
    maintenance expense per policy and no expense inflation in this model.
    """
    charge = (pols_if_at(t, "BEF_DECR") * annuity_charge_rate() * annuity_pp(t)
              * payment_factor(t))
    return charge + prem_pp() * acq_expense_rate() * pols_new_biz(t)


def net_cf(t):
    """Net cash flow of month t, **income positive**: premium less every outgo.

    :mod:`~.Immediate_KR_S`'s expression, the library-wide orientation.
    """
    return (premiums(t)
            - annuity_payments(t)
            - claims(t, "DEATH")
            - claims(t, "LAPSE")
            - claims(t, "MATURITY")
            - commissions(t)
            - expenses(t))


def liability_cf(t):
    """CF(t): total gross liability **outgo** in month t, the technical notes' orientation.

    The exact negative of :func:`net_cf`.
    """
    return -net_cf(t)


def check_net_cf_resid(t):
    """The ledger residual of row t: the statement's own parts, less ``net_cf``.

    Rebuilt from ``result_cf()``'s published columns rather than from the formulas, as
    :mod:`~.Immediate_KR_S`'s.  0 at and past ``proj_len()``, where ``result_cf()`` has no
    row, so that the cell answers in the month after the frame as every other cell of
    ``t`` does.
    """
    if t >= proj_len():
        return 0.0
    row = result_cf().loc[t]
    built = row["premiums"] - (row["annuity_payments"]
                               + row["claims_death"]
                               + row["claims_lapse"]
                               + row["claims_maturity"]
                               + row["commissions"]
                               + row["expenses"])
    return float(built - row["net_cf"])


def check_net_cf():
    """Whether the cash flow statement reconciles to ``net_cf`` at every month of the frame.

    To ``val_tol`` times the single premium times ``max(policy_count(), 1)``: won amounts
    on that many contracts, re-read out of the ``result_cf()`` DataFrame; at one contract
    or fewer it is :mod:`~.Immediate_KR_S`'s tolerance.  It reads :func:`proj_len` first,
    as every check does.
    """
    proj_len()
    tol = val_tol * prem_pp() * max(policy_count(), 1.0)             # noqa: F821
    return bool(all(abs(check_net_cf_resid(t)) < tol
                    for t in range(proj_len())))


def check_pols_roll_fwd_resid(t):
    """``IF(t) - exits(t) - IF'(t + 1)``: the obligation roll-forward residual of month t.

    ``IF'(t + 1)`` is the contracts on the books in month ``t`` times the probability that
    an obligation remains at its end, ``pols_if_at(t, "BEF_DECR") * obligation_if(t + 1)``:
    the obligations month ``t`` carries forward, which on the valuation clock are not
    ``pols_if(t + 1)``.  That count holds month ``t + 1``'s new business, on a point bought
    then, and none at the frame's closing time, where the 상속연금형's survivors still hold
    their 만기보험금.  :func:`pols_exit` is built from the decrements and the guarantee
    rather than from :func:`pols_if`, so the two are independent constructions.  On a point
    bought at the valuation date it is :mod:`~.Immediate_KR_S`'s residual.
    """
    return (pols_if(t) - pols_exit(t)
            - pols_if_at(t, "BEF_DECR") * obligation_if(t + 1))


def check_pols_roll_fwd():
    """Whether the payment obligation rolls forward on its own decrements at every t.

    To ``roll_fwd_tol`` times ``max(policy_count(), 1)``, since the residual accumulates
    rounding on that many contracts; at one contract or fewer it is
    :mod:`~.Immediate_KR_S`'s.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                     # noqa: F821
    return bool(all(abs(check_pols_roll_fwd_resid(t)) < tol
                    for t in range(proj_len())))


def check_lives_roll_fwd_resid(t):
    """``prod(1 - q) - l(t)``: the survival curve against a direct product.

    :func:`lives_if` is a one-step recursion; this rebuilds the same probability as
    :func:`lives_if_init` times an explicit product of ``(1 - q^m)`` over the months that
    have closed since the contract came on the books, ``t_entry() .. t - 1``, with no
    reference to the recursion: rebuilt from the opening state, as ``SPIA_US_SEC``'s is,
    where :mod:`~.Immediate_KR_S`'s ran from its count at ``t = 0``.  0 before the point is
    on the books, where both are 0.
    """
    if t < t_entry():
        return 0.0
    built = lives_if_init()
    for s in range(t_entry(), t):
        built *= (1.0 - mort_rate_mth(s))
    return built - lives_if(t)


def check_lives_roll_fwd():
    """Whether the annuitant's survival curve closes against a direct product at every t.

    Over the time points ``t = 0 .. proj_len()``, to ``roll_fwd_tol``: a probability per
    contract, unscaled.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    return bool(all(abs(check_lives_roll_fwd_resid(t)) < roll_fwd_tol  # noqa: F821
                    for t in range(proj_len() + 1)))


def check_av_roll_fwd_resid(t):
    """The 계약자적립액 against its per-shape closed form, one step back.

    Each branch is a different derivation of the same fund, rebuilt from the point's
    opening fund at :func:`t_entry` rather than from inception:

    * **inheritance, as designed** — ``V(t) = V(t-1) + (M - V(t-1)) / s(m, j)``, with
      ``m`` the months left of the 보험기간 at ``t - 1`` on the policy clock;
    * **inheritance, as ordered** — ``V(t) = V(t-1)``;
    * **certain** — ``V(t) = V(t-1) a(m-1, j) / a(m, j)``;
    * **life** — ``V_e (1 + j0)^(t - e) - A s(t - e, j0)``, the retrospective closed form
      from ``e = t_entry()`` on the opening fund, at the level rate
      :func:`check_rate_level` guarantees, ``j0`` the rate of month ``e``, and ``A`` the
      level annuity.

    At ``t_entry()`` the opening fund against :func:`av_pp`'s base; 0 before it.
    """
    e = t_entry()
    if t < e:
        return 0.0
    if t == e:
        return av_pp_init() - av_pp(t)
    j = crediting_rate_mth(t - 1)
    if shape() == "life":
        j0 = crediting_rate_mth(e)
        built = (av_pp_init() * (1.0 + j0) ** (t - e)
                 - annuity_pp(e) * accum_factor(t - e, j0))
    elif shape() == "certain":
        m = annuity_term_mths() - (duration_mth(t) - 1)
        built = (av_pp(t - 1) * annuity_factor_certain(m - 1, j)
                 / annuity_factor_certain(m, j))
    elif retention_basis() == "as_ordered":
        built = av_pp(t - 1)
    else:
        m = annuity_term_mths() - (duration_mth(t) - 1)
        built = av_pp(t - 1) + ((maturity_benefit() - av_pp(t - 1))
                                / accum_factor(m, j))
    return built - av_pp(t)


def check_av_roll_fwd():
    """Whether the 계약자적립액 recursion closes against its closed form at every t.

    Over ``t = 0 .. proj_len()``, to ``val_tol`` times the single premium: a fund per
    contract, unscaled.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * prem_pp()                                        # noqa: F821
    return bool(all(abs(check_av_roll_fwd_resid(t)) < tol
                    for t in range(proj_len() + 1)))


def check_av_terminal():
    """Whether the fund ends where the contract says it must.

    Zero at the end of the 연금지급기간 on the certain shape; the 만기보험금 on the
    inheritance shape under ``as_designed``; and under ``as_ordered`` the fund unchanged,
    :func:`av_pp_init`, the fund the point opens with, which on a point bought at or after
    the valuation date is ``V(0)``.  True on the life shape without a test, a life
    annuity's fund having no contractual terminal value.  It reads :func:`proj_len` first,
    as every check does.
    """
    proj_len()
    tol = val_tol * prem_pp()                                        # noqa: F821
    v = av_pp(proj_len())
    if shape() == "certain":
        return bool(abs(v) < tol)
    if shape() == "inheritance":
        target = (maturity_benefit() if retention_basis() == "as_designed"
                  else av_pp_init())
        return bool(abs(v - target) < tol)
    return True


def check_annuity_basis_resid():
    """The fund at inception against the present value of everything it was struck to buy.

    ``sum A(k) x pricing_factor(k) x v(k + 1)`` over the policy months of the frame from
    inception, the annuity of policy month ``k`` being month ``t_entry() + k``'s, plus the
    discounted 만기보험금 on the inheritance shape, less ``V(0)`` and less
    :func:`retention_shortfall_pp`: a statement about inception, on the policy clock.  On a
    point bought at or after the valuation date it is :mod:`~.Immediate_KR_S`'s identity,
    the strike its own month's event.  On a point in payment at the valuation date it is
    0.0: the exchange closed before the valuation date, where look-back stops, and the
    annuity in payment is history the point carries, struck on tables today's need not
    be, as ``DIA_US_SEC``'s commutation residual is 0.0 after its exercise
    (KRLIB-SEC-PLAN.md §6.10, *Decided* 2).
    """
    if duration_mth_init() > 0:
        return 0.0
    e = t_entry()
    built = sum(annuity_pp(e + k) * pricing_factor(k) * disc_factor(k + 1)
                for k in range(end_mth()))
    if shape() == "inheritance":
        built += maturity_benefit() * disc_factor(annuity_term_mths())
    return built - av_pp_issue() - retention_shortfall_pp()


def check_annuity_basis():
    """Whether the annuity the model projects is the annuity the fund actually bought.

    To ``val_tol`` times the single premium, a per-contract amount.  True on a point in
    payment at the valuation date, whose residual is 0.0.  It reads :func:`proj_len`
    first, as every check does.
    """
    proj_len()
    return bool(abs(check_annuity_basis_resid()) < val_tol * prem_pp())  # noqa: F821


def check_premium_split():
    """Whether the single premium divides exactly as the 약관 says it does.

    ``A = B + C + D``: the 보장계약 보험료, the 사업비, split into the commission paid and
    the expense incurred, and the 연금계약 순보험료 that becomes the fund at inception,
    :func:`av_pp_issue`.  A statement about inception, the same on every valuation date.
    It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    built = (prem_pp() * comm_rate()
             + prem_pp() * acq_expense_rate()
             + risk_prem_pp()
             + av_pp_issue())
    return bool(abs(prem_pp() - built) < val_tol * prem_pp())        # noqa: F821


def check_rate_level():
    """Whether the crediting rate is level wherever the model relies on it being so.

    Required on the **life** shape and asserted there: the 종신연금형's factor is struck
    once at commencement and not recomputed, so the rate in every month of cover from the
    valuation date on must be the rate at inception, policy year 1's,
    :func:`crediting_rate_py`.  True on the other two shapes, whose annuities are re-struck
    every month.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    if shape() != "life":
        return True
    i0 = crediting_rate_py(1)
    return bool(all(abs(crediting_rate(t) - i0) < 1e-15
                    for t in range(t_entry(), proj_len())))


def check_guarantee_certain():
    """Whether every payment inside the 보증지급기간 is weighted at exactly one.

    On the life shape, in every month of the frame inside the guarantee, policy months up
    to ``12g - 1`` on the policy clock, :func:`payment_factor`, a weight per contract, is
    1 to ``roll_fwd_tol``.  True on the other two shapes.  It reads :func:`proj_len` first,
    as every check does.
    """
    proj_len()
    if shape() != "life":
        return True
    last = min(proj_len(), annuity_term_mths() - duration_mth_init())
    return bool(all(abs(payment_factor(t) - 1.0) < roll_fwd_tol      # noqa: F821
                    for t in range(t_entry(), last)))


def check_payment_factor_resid(t):
    """The contracts' payment weight against a second construction of it, per shape.

    The contracts on the books times :func:`payment_factor`, against: on the life shape
    the same contracts times the ``max`` of the survival and the guarantee indicator; on
    the certain shape the obligation itself, :func:`pols_if`; and on the inheritance shape
    the obligation less the month's deaths, routed through :func:`pols_death` rather than
    through the mortality rate directly.  On a point bought at the valuation date it is
    :mod:`~.Immediate_KR_S`'s residual; 0 outside cover.
    """
    if not is_active(t):
        return 0.0
    count = pols_if_at(t, "BEF_DECR")
    if shape() == "life":
        guaranteed = 1.0 if duration_mth(t) + 1 <= annuity_term_mths() else 0.0
        built = count * max(lives_if(t + 1), guaranteed)
    elif shape() == "certain":
        built = pols_if(t)
    else:
        built = pols_if(t) - pols_death(t)
    return built - count * payment_factor(t)


def check_payment_factor():
    """Whether the payment weight matches its second construction at every month.

    To ``roll_fwd_tol`` times ``max(policy_count(), 1)``, the residual weighing that many
    contracts.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = roll_fwd_tol * max(policy_count(), 1.0)                     # noqa: F821
    return bool(all(abs(check_payment_factor_resid(t)) < tol
                    for t in range(proj_len())))


def check_surr_value():
    """Whether the surrender machinery matches the contract on each shape.

    On the **life** shape the rate and the 해약환급금 are nil at every month of the frame
    the contract is on the books in, from :func:`t_entry`; ``Data`` refuses a surrender
    rate on a life point, which :mod:`~.Immediate_KR_S`'s ``lapse_rate`` never read.  On
    the other two shapes the 해약환급금 is the 계약자적립액 exactly, the 해약공제액 being
    nil, from :func:`t_entry` to the frame's closing time.  No month before the books open
    is read.  It reads :func:`proj_len` first, as every check does.
    """
    proj_len()
    tol = val_tol * prem_pp()                                        # noqa: F821
    if shape() == "life":
        return bool(all(lapse_rate(t) == 0.0 and cv_pp(t) == 0.0
                        for t in range(t_entry(), proj_len())))
    return bool(all(abs(cv_pp(t) - max(av_pp(t), 0.0)) < tol
                    for t in range(t_entry(), proj_len() + 1)))


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row; a point bought after the valuation date has zeros until its month
    of sale.  The columns are :mod:`~.Immediate_KR_S`'s: ``pols_if`` is the contracts with
    a **payment obligation** still open, the three ``claims_*`` columns split
    :func:`claims` with no total beside them, ``net_cf`` is income positive and
    ``liability_cf`` the notes' outgo-positive ``CF(t)``.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "annuity_payments": [annuity_payments(t) for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claims_maturity": [claims(t, "MATURITY") for t in ts],
            "commissions": [commissions(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of the counts, the probabilities and the fund, one row per month.

    The same rows as :func:`result_cf`.  :mod:`~.Immediate_KR_S`'s columns, with
    ``pols_new_biz``, the contracts bought in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it.  ``pols_if``, ``pols_new_biz``,
    ``pols_death`` and ``pols_lapse`` are counts; ``lives_if``, ``surr_if`` and
    ``payment_factor`` are probabilities per contract, and the rest per contract too, each
    shown at the **start** of the month as ``pols_if`` is.  Every column is 0 before a
    point is bought.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "lives_if": [lives_if(t) for t in ts],
            "surr_if": [surr_if(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "payment_factor": [payment_factor(t) for t in ts],
            "crediting_rate": [crediting_rate(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "cv_pp": [cv_pp(t) for t in ts],
            "annuity_pp": [annuity_pp(t) for t in ts],
            "retention_pp": [retention_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

omega_age = 110

roll_fwd_tol = 1e-10

val_tol = 1e-12

issue_age_min = 45

issue_age_max = 80

omega_age_max = 110

prem_pp_min = 10000000.0

prem_pp_max = 5000000000.0

pd = ("Module", "pandas")
