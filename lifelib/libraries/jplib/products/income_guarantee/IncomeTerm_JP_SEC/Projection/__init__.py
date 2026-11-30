# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.IncomeTerm_JP_SEC` model.

The Space is parameterized by ``point_id``, so ``Projection[1]`` is an ItemSpace
projecting model point 1, the twin of :mod:`~.IncomeTerm_JP_S`'s anchor cell, issued at
the valuation date::

    >>> Projection[1].result_cf()          # one row per month from the valuation date
    >>> Projection[1].result_pols()        # the counts behind it
    >>> Projection.point_id = 12           # or switch the default

This is :mod:`~.IncomeTerm_JP_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S`` (JPLIB-SEC-PLAN.md §6.2). A
formula of :mod:`~.IncomeTerm_JP_S` is rewritten where it depends on where the projection
starts, where it must answer for a month outside cover, or where it read a policy month as
``t``; every other formula is :mod:`~.IncomeTerm_JP_S`'s own, the cap on mortality, with its
bound second, among them. ``products/income_guarantee/model-sec.md`` lists the rewritten
cells with the reason for each.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0 .. proj_len() - 1``, where :func:`proj_len` counts the months from the
valuation date to the end of the frame. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where
:func:`duration_mth_init` is read from the model point — positive for a policy in force at
the valuation date, 0 for one issued at it, ``-k`` for one issued ``k`` months later, at
most ten years later. Everything contractual reads it: the contractual 1-based label
``policy_year(t) = 1 + duration_mth(t) // 12``, the attained age ``age(t) = issue_age() +
duration_mth(t) // 12``, the lapse table, the months the payment mode makes a premium fall
due in, renewal commission from the second policy year, the living-needs bar in the last
year of cover, the claim month a lump sum is valued at, and the two ends: cover,
``term_m()``, the policy month the 保険期間 ends at, and the frame, :func:`end_mth`,
:mod:`~.IncomeTerm_JP_S`'s frame from issue, ``term_m() + guar_m() - 1``, after the last
instalment any claim can make.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each
anniversary of the valuation date, so that the maintenance charge is in valuation-date yen
for every point alike. Acquisition and the initial commission are charged per policy
issued, in the issue month, and not inflated, as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.IncomeTerm_JP_S` computes: every cell the two share agrees at every argument
:mod:`~.IncomeTerm_JP_S` evaluates in its sweep, but ``pols_if_init``, now the count already
in force at the valuation date, ``model_point``, a row of another table, and
:func:`result_pols`, which gains the month's new business beside the count.
``tests/test_model_conventions_jp.py`` asserts it cell by cell.

.. rubric:: Counts

``pols_if(t)`` is the count that weights the premium, maintenance and commission lines of
row ``t``: ``pols_if_at(t, "BEF_DECR")``, the count carried in (``"BEF_NB"``) plus the
month's new business, :func:`pols_new_biz`, before the month's decrements. The count
carried in is the survivors of month ``t - 1`` plus the 復活 reinstatements that return to
force at the start of month ``t``, as :mod:`~.IncomeTerm_JP_S`'s ``pols_if`` adds them. A
point in force at the valuation date opens with :func:`pols_if_init`, its ``policy_count``,
and month 0's reinstatements join it; one issued at or after the valuation date opens with
none, and takes its ``policy_count`` as new business in its issue month. The recursion's
base is :func:`t_entry`, the first month on the books, and nothing is counted before issue.
:mod:`~.IncomeTerm_JP_S`'s three timings are kept, ``"BEF_DECR"``, ``"BEF_LAPSE"`` and
``"AFT_DECR"``, and ``"BEF_NB"`` is the one running in force adds. Cover ends at the expiry
date with nothing payable on survival, so every count is 0 from ``term_m()`` on.

**The streams in payment are a second count**, :func:`annuities_if`, the instalments
falling due in month ``t``, beside the policies and never summed with them, as
:mod:`~.IncomeTerm_JP_S` keeps them: a policy in claim has left :func:`pols_if`, and its
stream is in :func:`annuities_if` until its last instalment, which may fall up to
``guar_m() - 1`` months past the expiry date. A point in force opens with the streams in
payment at the valuation instant, :func:`annuities_if_init`, counted as the policies are,
never as a share of them: past expiry no policy is left to divide by, and a point in cover
whose policies have all claimed or lapsed has a ``policy_count`` of 0 and still holds its
streams, and, on a reinstatement point, the lapses that come back into cover.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.IncomeTerm_JP_S` carries into the
month a point is valued at, measured at the valuation instant, the start of month 0,
before any month-0 event, month 0's reinstatements among them:

* the streams in payment, history: :func:`annuities_expiry_init`, the streams of claims
  whose instalments end at the expiry date, one column, since every claim up to policy
  month ``term_m() - guar_m()`` ends there; and, in the companion
  ``annuities_guar_sec.csv``, :func:`annuities_guar_init`, the streams the guarantee
  carries ``j`` months past expiry, one row each, keyed by ``j`` and not by a lag, so that
  a stream keeps its key at every valuation date;
* :func:`wop_waived_frac_init`, the share of the policies in force whose premium is waived;
* :func:`cohort_frac_init`, the share of the issued cohort in cover, from which
  :func:`cohort_frac`, a chain that holds no count, carries on the share that loads
  mortality under selective lapsation;
* and, in the companion ``reinst_pipeline_sec.csv``, on a reinstatement point, the
  lapses of each of the last ``reinst_lag_m`` months still to return:
  :func:`reinst_pipeline_init`, counted as the policies are, which the count's
  reinstatements read, and :func:`reinst_pipeline_frac_init`, the same lapses per policy
  issued, which the cohort's share reads.  Neither is a ratio to the count in force, so
  a point counting no policy in cover carries both.  Nothing decrements them, and
  ``reinst_rate`` applies when they return, a future event.

Each is read from the model point or a companion, never recomputed from a Reference, which
is an assumption from the valuation date on: an election changed at the valuation date, a
commutation switched on, leaves the streams already in payment as they are, where
:mod:`~.IncomeTerm_JP_S`, from today's flag, opens no stream at all. An event that falls at
the valuation date itself is month 0's, the projection's first, made at the References of
the valuation date, as on a point issued then: a lapse returning at ``t = 0`` returns at
today's ``reinst_rate``.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/income_guarantee/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``IncomeTerm_JP_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The three assumption tables are the files :mod:`~.IncomeTerm_JP_S` reads, read in place;
the model point table and its two companions are this model's own. Each table has a
filename Reference and a reader Cells, both on :mod:`~.IncomeTerm_JP_SEC.Data`, reached
here through the ``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
annuities_guar_file     data.annuities_guar()           annuities_guar_sec.csv
reinst_pipeline_file    data.reinst_pipeline()          reinst_pipeline_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
rate_class_file         data.rate_class_table()         rate_class_table.csv
======================  ==============================  ==========================

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
rates, ``*_mth`` for the monthly form of an annual rate, ``*_pp`` for per-policy amounts,
``claims(t, kind)`` with an uppercase ``kind`` string, ``pols_if_at(t, timing)`` for the
within-month in-force reads. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``"BEF_NB"`` timing, ``is_active`` and
``result_pols``'s new column. ``duration_mth_init``, the policy months completed at the
valuation date, takes ``UL_US_S``'s name; ``t_entry``, ``end_mth`` and ``cohort_frac`` are
uslib's and uklib's; each opening-state cell is the cell it opens with ``_init`` added. A
cell keyed by a policy month takes ``m``, by a count of instalments ``n``, by the months a
stream runs past expiry ``j``, and by the months a lapse lies before the valuation date
``lag``, each its own name, so that no two parameters of different ranges share one. The
technical notes use compact actuarial symbols instead. The mapping is:

=========================  ==============================  ============================
Notes symbol               Cells                           Meaning
=========================  ==============================  ============================
(row label)                model_point()                   The selected model point row
t                          (the index of result_cf)        Month from valuation, 0-based
(none)                     duration_mth_init()             Policy months at t = 0
(none)                     duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
(none)                     in_frame(t)                     Whether in the frame
x                          issue_age()                     契約年齢, 満年齢 at issue
x + floor(d/12)            age(t)                          Attained age in month t
y = 1 + floor(d/12)        policy_year(t)                  Contractual policy year
(none)                     sex(), rate_class()             Rating factors
(age)                      expiry_age()                    Attained age cover ends at
N                          term_m()                        保険期間 in months
G                          guar_m()                        最低支払保証期間 in months
N + G - 1                  end_mth()                       Policy month the frame ends
(frame)                    proj_len()                      Months to the end of frame
A                          annuity_mth()                   年金月額, JPY per month
P_m                        premium_mth_pp()                Monthly office premium
(mode)                     premium_mode()                  monthly, semiannual, annual
(mode months)              prem_mode_months()              1, 6 or 12
P_due(t)                   prem_due_pp(t)                  Premium falling due at t
n_pay(m)                   pay_count(m)                    Instalments a claim at m makes
ends_at(m)                 pay_end(m)                      Month index of that stream's last
(table)                    mort_rate_base(t)               死亡保険用 table rate at age(t)
(class factor)             class_factor()                  Rate class multiplier
q(t)                       mort_rate(t)                    Annual death-and-高度障害 rate
q_m(t)                     mort_rate_mth(t)                Monthly equivalent
w(t)                       lapse_rate(t)                   Annual ordinary lapse rate
w_m(t)                     lapse_rate_mth(t)               Monthly equivalent
lambda                     sel_lapse_lambda                Selective-lapsation loading
l_ref                      sel_lapse_ref                   Selective-lapsation threshold
l(t) per policy issued     cohort_frac(t)                  Share of cohort in cover
(l at t = 0)               cohort_frac_init()              The share at t = 0
(reinstated, per issued)   cohort_reinst_frac(t)           Its reinstatements at t
(none)                     sel_lapse_factor(t)             Mortality loading on persisters
(none)                     policy_count()                  Policies the point stands for
l(t)                       pols_if(t)                      Count weighting month t
(l at t = 0)               pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
(within-month)             pols_if_at(t, timing)           BEF_NB / BEF_DECR / ...
D(t)                       pols_death(t)                   Expected new claims in month t
(none)                     pols_lapse(t)                   Lapses at the end of month t
(none)                     pols_maturity(t)                Survivors at expiry, paid nil
(none)                     pols_reinst(t)                  復活 reinstatements
(pipeline at t = 0)        reinst_pipeline_init(lag)       Lapses lag months before t = 0
(per issued)               reinst_pipeline_frac_init(lag)  The same per policy issued
(none)                     pols_payer(t)                   Policies actually paying premium
(none)                     pols_commute(t)                 Claims settled by 一括受取
(none)                     pols_living_needs(t)            リビング・ニーズ accelerations
(none)                     annuities_open(t)               Streams opened in month t
(none)                     annuities_ended(t)              Streams making their last pay
R(t)                       annuities_if(t)                 Streams in payment during t
(R at t = 0)               annuities_if_init()             The streams at t = 0
(R to expiry at t = 0)     annuities_expiry_init()         Those ending at expiry
(R past expiry at t = 0)   annuities_guar_init(j)          Those ending j - 1 past it
(j range)                  annuities_guar_first()          The first j held at t = 0
(j range)                  annuities_guar_last()           The last j held at t = 0
(none)                     annuities_cum(t)                Instalments due from t_entry
i_c                        commute_rate                    Commutation rate p.a.
v                          commute_disc()                  (1 + i_c) ** (-1/12)
a(n)                       annuity_certain_factor(n)       Annuity-certain of n months
L(n)                       commute_pp(t)                   Lump sum for one claim at t
(cap)                      ln_cap                          リビング・ニーズ cap, JPY
(none)                     ln_benefit_pp(t)                リビング・ニーズ payout per claim
(none)                     wop_waived_frac(t)              Fraction with premiums waived
(u at t = 0)               wop_waived_frac_init()          The fraction at t = 0
P_m l(t)                   premiums(t)                     Premium income
(arrears)                  prem_arrears_pp()               Arrears one reinstating pays
A R(t)                     claims(t, kind)                 Benefit outgo by kind
ec D(t)                    claim_expenses(t)               Claim expense outgo
ea R(t)                    annuity_expenses(t)             Annuity administration outgo
E0, e_m(t)                 expenses(t)                     Acquisition + maintenance
(none)                     inflation_factor(t)             Expense inflation factor
c0                         comm_init_pp()                  Initial commission per policy
c0, c_r                    commissions(t)                  Commission outgo
CF(t)                      net_cf(t)                       Net cash flow, income positive
(none)                     result_pols()                   The counts, month by month
=========================  ==============================  ============================

The References carrying the notes' scalar assumptions are ``mort_be_factor`` (the
chassis's 0.80 best-estimate factor), ``expense_acq`` (``E0``), ``expense_maint``
(``e_m`` before inflation), ``expense_claim`` (``ec``), ``expense_annuity`` (``ea``),
``inflation_rate``, ``comm_init_rate`` (``c0``) and ``comm_renewal_rate`` (``c_r``).

Four names needed care in :mod:`~.IncomeTerm_JP_S`, and keep their reasons here.

``claims_annuity`` names a **death** benefit here. The instalments are paid on the death of
the insured, or on the contractual 高度障害 state carried inside the same decrement as its
accelerated equivalent; the name records the benefit's *form*, not its trigger, and the
same column carries a *living* benefit in ``LTC_JP_S`` and ``Annuity_JP_S``. **There is no
``claims_death`` column**, and that absence is a product fact: this contract pays no lump
sum on death at any duration — a claim *opens* an annuity stream instead of settling one.

``R(t)`` is spelled :func:`annuities_if` rather than ``pols_annuity`` because it is **not a
population of policies**. It is a count of instalments falling due in month ``t``.
``pols_if`` and ``annuities_if`` are disjoint quantities that must never be summed.

``pols_maturity`` has no symbol in the notes: in the last month of cover the survivors
neither die nor lapse, their cover simply runs out, and :func:`pols_maturity` names them so
that the roll-forward closes. It is *not* a maturity **benefit**.

``claims_lapse`` is a column of zeros by product design. The composite is 無解約返戻金型 —
there is no 解約返戻金 at any duration, so a lapse moves :func:`pols_if` and pays nothing.

.. rubric:: The in-payment ledger, and the rule it obeys

The ledger is the whole model. A claim in policy month ``m`` opens a stream of
``pay_count(m) = max(N - m, G)`` monthly instalments whose last falls in policy month
``pay_end(m) = max(N - 1, m + G - 1)``, and :func:`annuities_if` counts the streams paying
in month ``t``::

    annuities_if(t) = annuities_if(t-1) - annuities_ended(t) + annuities_open(t)

opened at :func:`t_entry` from the streams in payment at the valuation instant,
:func:`annuities_if_init`. New claims enter in the **same** month, because the first
instalment falls at the end of the month of the insured event. **The ledger is never
decremented**: not by the insured's mortality, not by the recipient's, not by lapse. Every
stream of a claim up to policy month ``N - G`` pays its last instalment at policy month
``N - 1`` exactly, whenever it opened, so they all end together at ``N``: those opened
before the valuation date are :func:`annuities_expiry_init`, one count. Each later claim's
stream ends on its own month past expiry, ``j`` months past it, and those opened before
the valuation date are the companion's rows, :func:`annuities_guar_init`: at policy month
``N + j`` the stream of key ``j`` ends.

.. rubric:: The run-off tail

In policy months ``N ... N + G - 2`` there is no premium, no maintenance expense, no
commission and no new claim, because ``pols_if(t) = 0`` there: only the annuity
instalments and the annuity administration expense remain. **最低支払保証期間 is a term
extension, not a benefit floor**: the frame runs to :func:`end_mth`, past the expiry date,
and a point valued past expiry, its policies all out of cover, is projected for the
instalments it still owes.

.. rubric:: Modules that are off in the base run

The five optional constructions of :mod:`~.IncomeTerm_JP_S` are kept, and off in the base
run: 一括受取 (``commutation``), リビング・ニーズ特約 (``living_needs``), 保険料払込免除
(``wop``) and 復活 (``reinstatement``), model point columns, and selective lapsation, a
Reference. Each carries its state in force, so a point valued at any month continues as it
would have from issue, and a Reference switched on at the valuation date reads the state
the model point carries: the waived share, the cohort's share, and on a reinstatement point
the pipeline. :mod:`~.IncomeTerm_JP_S` tracks no pipeline on a point without the 復活
module, and none is carried there.

.. rubric:: The contract's bounds

:mod:`~.IncomeTerm_JP_S` raises outside the composite's envelope as a cell first reads
it. :func:`proj_len` holds a point to the product's bounds before anything is projected,
through lower-case References: an issue age from ``issue_age_min``, 20, to
``issue_age_max``, 70, and a 歳満了 expiry from ``expiry_age_min``, 45, to
``expiry_age_max``, 90; and the 年金現価保険金額 at issue, the 年金月額 valued over the
instalments a claim at issue makes at the commutation basis, at most ``annuity_pv_max``,
¥300,000,000 (``product-spec.md``). ``Data`` holds the guarantee to the contract's menu, 24
or 60 months, and the 年金月額 to its ¥10,000 steps from ¥50,000, as it holds each code to
its set.

Each age bound is an int, which a compiled model holds as a C ``long long``: a float set on
one would be truncated as it is set, 20.5 to 20, which changes which points are refused,
and never a number of a point both engines accept, since no formula but
:func:`proj_len`'s refusals reads a bound; so each is set as a whole number, and so is
``reinst_window_m``, the 復活 window, which only a refusal reads. ``reinst_lag_m`` and
``ln_defer_m``, which the projection computes with, are floats, 6.0, so that a lag or a
deferral that is not a whole number of months is held as set and refused, where an int
Reference would hold 6.5 as 6 without a word (JPLIB-SEC-PLAN.md §4, *Settled by Term's C
step*).

.. rubric:: Sign convention

The notes' ``CF(t)`` is already **income positive** — they write ``+ = inflow`` — which is
the library-wide sign of :func:`net_cf`, so there is no outgo-positive ``liability_cf``
companion to publish. On this product an undiscounted total is close to meaningless — the
benefit is paid over up to 35 years *after* a claim that itself arises over 35 years — and
discounting is out of scope for this library.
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
    :mod:`~.IncomeTerm_JP_S`'s columns, checked as :mod:`~.IncomeTerm_JP_SEC.Data` reads
    it.
    """
    return data.model_point_table().loc[point_id]                    # noqa: F821


def sex():
    """The sex of the insured, ``M`` or ``F``; a rating factor and a table key."""
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def issue_age():
    """x: the 契約年齢 (issue age), 満年齢 with the fraction truncated.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.  Age
    last birthday at the 契約日, worked in one carrier's booklet as 35歳7カ月 giving a 契約年齢
    of 35, so a fraction is discarded, as :mod:`~.IncomeTerm_JP_S` reads it.
    :func:`proj_len` refuses an issue age outside ``issue_age_min`` to ``issue_age_max``,
    20 to 70 on the composite.
    """
    return int(model_point()["issue_age"])


def expiry_age():
    """The attained age at which cover ends, 45 to 90 on the composite.

    The term is **歳満了 only** — stated to an attained age — so :func:`term_m` is derived
    from this rather than read.  ``Data`` holds it to a whole age above the issue age, and
    :func:`proj_len` to ``expiry_age_min`` to ``expiry_age_max``, 45 to 90.
    """
    return int(model_point()["expiry_age"])


def term_m():
    """N: the 保険期間 in months, ``12 x (expiry_age - issue_age)``.

    Derived, not an input.  The 保険料払込期間 equals the 保険期間 always on this composite, so
    there is no 払込満了 step.  Cover is the policy months ``0 .. N - 1``
    (:func:`is_active`).
    """
    return 12 * (expiry_age() - issue_age())


def guar_m():
    """G: the 最低支払保証期間 in months, from the composite menu {24, 60}.

    Elected at issue and not changeable.  ``Data`` holds it to the menu, as it holds a code
    to its set, where :mod:`~.IncomeTerm_JP_S` read 24.5 as 24.
    """
    return int(model_point()["guar_m"])


def annuity_mth():
    """A: the 年金月額, JPY per month; ¥50,000 minimum in ¥10,000 steps.

    ``Data`` holds it to the steps exactly, where :mod:`~.IncomeTerm_JP_S` checked it after
    rounding, so that ¥150,000.4 passed.
    """
    return float(model_point()["annuity_mth"])


def rate_class():
    """The preferred-risk rate class code, a key into ``rate_class_table.csv``.

    Four classes on the composite — ``nonsmoker_preferred`` (非喫煙者優良体),
    ``nonsmoker_standard`` (非喫煙者標準体), ``smoker_preferred`` (喫煙者優良体) and
    ``smoker_standard`` (喫煙者標準体) — fixed at issue and not changeable.  ``Data`` holds the
    column to the four, and the table to one row of each, ``Data.class_factors``.
    """
    v = model_point()["rate_class"]
    if v not in data.class_factors().index:                          # noqa: F821
        raise ValueError("unknown rate_class " + str(v))
    return v


def class_factor():
    """The rate class mortality multiplier **[std]**, read from ``rate_class_table.csv``.

    0.70 / 0.90 / 1.05 / 1.35 across the four classes, at the point's class, read from the
    table where it is looked up, ``Data.class_factors``, which checks the table first.
    """
    return float(data.class_factors()[rate_class()])                 # noqa: F821


def premium_mth_pp():
    """P_m: the level monthly office premium per policy, JPY.

    Level and guaranteed for the whole 保険期間, with no review mechanic and no 更新, so it is
    the point's column at every valuation date, read and not re-derived.  ``Data`` holds it
    to a whole number of yen above 0.
    """
    return float(model_point()["premium_monthly"])


def premium_mode():
    """The premium frequency: ``monthly``, ``semiannual`` or ``annual``.

    The mode changes the *timing* only: :func:`prem_due_pp` collects ``12 / f`` months of
    premium at the start of each payment period, on the issue clock.
    """
    v = model_point()["premium_mode"]
    if v not in ("monthly", "semiannual", "annual"):
        raise ValueError("invalid premium_mode")
    return v


def prem_mode_months():
    """The number of months in one premium payment period: 1, 6 or 12."""
    mode = premium_mode()
    if mode == "monthly":
        return 1
    if mode == "semiannual":
        return 6
    return 12


def commutation():
    """Whether claims are settled by a full 一括受取 lump sum; false in the base run.

    ``bool`` of the column, which :mod:`~.IncomeTerm_JP_SEC.Data` holds to 0 or 1: ``bool``
    of a blank is True, which would commute every claim without a word.
    """
    return bool(model_point()["commutation"])


def living_needs():
    """Whether the リビング・ニーズ特約 acceleration module is on; false in the base run.

    ``bool`` of the column, which :mod:`~.IncomeTerm_JP_SEC.Data` holds to 0 or 1.
    """
    return bool(model_point()["living_needs"])


def wop():
    """Whether the 保険料払込免除 waiver module is on; false in the base run.

    ``bool`` of the column, which :mod:`~.IncomeTerm_JP_SEC.Data` holds to 0 or 1.
    """
    return bool(model_point()["wop"])


def reinstatement():
    """Whether the 復活 module is on; false in the base run.

    ``bool`` of the column, which :mod:`~.IncomeTerm_JP_SEC.Data` holds to 0 or 1.  A point
    in force with the module carries its pipeline, :func:`reinst_pipeline_init`.
    """
    return bool(model_point()["reinstatement"])


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in cover then, before any
    month-0 event, month 0's reinstatements among them; any other point counts the policies
    it issues.  Either way the count enters the projection once: as :func:`pols_if_init`
    for the first, as :func:`pols_new_biz` in the issue month for the second.  It may be 0
    on a point in cover, every policy having claimed or lapsed by the valuation instant:
    such a point still holds its streams in payment and, on a reinstatement point, the
    lapses of its last ``reinst_lag_m`` months, which come back into cover from the
    pipeline, counted as the policies are (:func:`reinst_pipeline_init`).  Past expiry it
    is 0, which :func:`proj_len` holds.
    """
    return float(model_point()["policy_count"])


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 130 for the anchor cell valued at its policy
    month 130, 0 for a point issued at the valuation date, and -13 for one to be issued 13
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
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued
    ``k`` months later.  It is the base of every recursion: the count, the cohort's share,
    the waived share, the ledger and the instalments to date open there, from the opening
    state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def end_mth():
    """The policy month the frame ends at: :mod:`~.IncomeTerm_JP_S`'s frame from issue,
    ``term_m() + guar_m() - 1``.

    The last instalment any claim can make falls at policy month ``end_mth() - 1``: a claim
    in the last month of cover, ``N - 1``, pays its ``G``-th instalment ``G - 1`` months
    past expiry.  :func:`in_frame` is false from it on.
    """
    return term_m() + guar_m() - 1


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < term_m()``.  False before issue and from the expiry date on,
    for the rest of the frame: past expiry only the streams in payment remain.  Outside
    cover every count of policies and every flow they carry is zero, and no cell evaluates
    a decrement rate there: no table is read at an attained age or a policy year the policy
    does not have in cover.
    """
    return 0 <= duration_mth(t) < term_m()


def in_frame(t):
    """Whether month t is inside the frame: issued, and before :func:`end_mth`.

    ``0 <= duration_mth(t) < end_mth()``: cover and the run-off past it.  The ledger, the
    lump sum a claim would take and the waived share are defined over it, as
    :mod:`~.IncomeTerm_JP_S` evaluates them over its frame; outside it, before issue and
    from ``t = proj_len()`` on, each is 0.
    """
    return 0 <= duration_mth(t) < end_mth()


def proj_len():
    """The number of months from the valuation date to the end of the frame.

    ``end_mth() - duration_mth_init()``: 443 for the anchor cell issued at ``t = 0``, 313 for
    it in force 130 months, 23 for it valued at the expiry date, and the frame from issue
    plus ``k`` for a point issued ``k`` months after the valuation date.  The frame is
    ``t = 0, 1, ..., proj_len() - 1``; ``proj_len()`` is its exclusive end and the row count
    of :func:`result_cf`.

    It refuses, raising ``ValueError`` naming the point, each in this order:

    * a point the contract does not issue: an issue age below ``issue_age_min``, 20, or
      above ``issue_age_max``, 70; a 歳満了 expiry below ``expiry_age_min``, 45, or above
      ``expiry_age_max``, 90.  ``Data`` refuses a guarantee off the menu and a 年金月額 off
      its steps, as it refuses a code outside its set;
    * one whose frame ended at or before the valuation date, after the last instalment any
      claim can make, which owes nothing and which an in-force extract should not carry;
    * one valued at or past the expiry date with a policy in cover, a ``policy_count`` or a
      ``cohort_frac_init`` above 0: cover ends there with nothing payable on survival;
    * ``commute_rate`` that is not a finite number above -1, at which the monthly discount
      ``(1 + i_c) ** (-1/12)`` has no real value or is infinite: every point values a lump
      sum at it (:func:`commute_pp`), the module on or off;
    * one whose 年金現価保険金額 at issue, ``annuity_mth() * annuity_certain_factor(
      pay_count(0))``, the 年金月額 over the instalments a claim at issue makes, valued at
      ``commute_rate`` as the model values every 年金現価, exceeds ``annuity_pv_max``,
      ¥300,000,000, the contract's one published cap (``product-spec.md``).  It is compared
      in a form that cannot overflow: below a ``commute_rate`` of 0 the monthly discount
      ``v`` is above 1 and ``a(n) = v + v^2 + ... + v^n`` is at least ``v^n``, so ``v^k`` is
      built by multiplication, ``k`` from 1 to ``n``, and the point is refused, by the same
      words with the bound it passed, as soon as ``annuity_mth() * v^k`` passes the cap;
      only a point whose ``v^n`` the cap admits, and so no power past the largest float,
      reaches the closed form.  Near -1, within about 1.6e-9 of it on the anchor cell's
      420 instalments, ``v ** n`` would raise ``OverflowError`` naming nothing;
    * on a living-needs point, a ``ln_take_up``, a share of the decrement, outside 0 to 1,
      past which the death claims pass the claims; a ``ln_cap`` that is not a finite
      number, zero or more: the payout's clamp keeps :mod:`~.IncomeTerm_JP_S`'s order,
      ``max(0.0, min(ln_cap, gross))``, in which a NaN cap pays 0 and a NaN gross the cap,
      so no input that would make either NaN is accepted; and a ``ln_defer_m`` that is not a
      whole number of months, 0 or more;
    * on a waiver point, ``wop_inc_rate`` or ``wop_rec_rate``, an annual rate, outside 0 to
      1 or not a number: past 1 the monthly rate ``1 - (1 - r)^(1/12)`` has no real value,
      which :mod:`~.IncomeTerm_JP_S` projects as a complex premium;
    * on a reinstatement point, ``reinst_rate``, a share of the lapses, outside 0 to 1;
      ``reinst_lag_m`` that is not a whole number of months, 1 or more, where
      :mod:`~.IncomeTerm_JP_S` raises ``DeepReferenceError`` at 0 or -3 and projects 7.5 on
      float keys; and a ``reinst_lag_m`` past ``reinst_window_m``, the 復活 window, which
      :mod:`~.IncomeTerm_JP_S` refuses only as a reinstatement is first read;
    * with selective lapsation on, ``sel_lapse_lambda`` not 0, a ``sel_lapse_ref`` that is
      not a finite number above 0, which the loading divides by;
    * a reinstatement point in force whose pipeline in ``reinst_pipeline_sec.csv`` does not
      hold exactly one lag for each of its last ``min(reinst_lag_m, duration_mth_init())``
      months, lags 1 to that: the lag is a Reference of this Space, which ``Data`` cannot
      see.

    Every report reads this cell first, so no point outside them is projected.  A point
    without a module reads none of its References, and projects whatever they are.  A
    refusal prints a Reference as a compiled model would hold it, a rate or a month count
    held as a float as a float, and an age as an int, so that the message is the same in
    both.
    """
    pid = point_id                                                   # noqa: F821
    x = issue_age()
    if x < issue_age_min or x > issue_age_max:                       # noqa: F821
        raise ValueError(
            f"point_id {pid}: the issue age, {x}, is outside issue_age_min to "
            f"issue_age_max, {int(issue_age_min)} to {int(issue_age_max)}")  # noqa: F821
    w = expiry_age()
    if w < expiry_age_min or w > expiry_age_max:                     # noqa: F821
        raise ValueError(
            f"point_id {pid}: the expiry age, {w}, is outside expiry_age_min to "
            f"expiry_age_max, {int(expiry_age_min)} to {int(expiry_age_max)}")  # noqa: F821
    d = duration_mth_init()
    n = end_mth() - d
    if n <= 0:
        raise ValueError(
            f"point_id {pid}: duration_mth {d} is at or past the end of the frame, policy "
            f"month {end_mth()}, after the last instalment any claim can make")
    if d >= term_m() and (policy_count() > 0.0 or cohort_frac_init() > 0.0):
        raise ValueError(
            f"point_id {pid}: valued at duration_mth {d}, at or past the expiry date, policy "
            f"month {term_m()}, it holds policies in cover, policy_count "
            f"{policy_count()} and cohort_frac_init {cohort_frac_init()}; cover ends at "
            f"expiry with nothing payable on survival")
    if not (commute_rate > -1.0 and commute_rate <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(f"point_id {pid}: commute_rate must be a finite number above -1, "
                         f"not {float(commute_rate)}")               # noqa: F821
    paid = pay_count(0)
    v = commute_disc()
    if v > 1.0:
        power = 1.0
        k = 0
        while k < paid:
            power = power * v
            k = k + 1
            if annuity_mth() * power > annuity_pv_max:                  # noqa: F821
                raise ValueError(
                    f"point_id {pid}: the present value at issue, more than "
                    f"{annuity_mth() * power:,.0f} JPY, of the annuity_mth over the {paid} "
                    f"instalments a claim at issue makes, at commute_rate, exceeds "
                    f"annuity_pv_max, {float(annuity_pv_max):,.0f}")  # noqa: F821
    value = annuity_mth() * annuity_certain_factor(paid)
    if value > annuity_pv_max:                                       # noqa: F821
        raise ValueError(
            f"point_id {pid}: the present value at issue, {value:,.0f} JPY, of the "
            f"annuity_mth over the {paid} instalments a claim at issue makes, at "
            f"commute_rate, exceeds annuity_pv_max, {float(annuity_pv_max):,.0f}")  # noqa: F821
    if living_needs():
        if not (ln_take_up >= 0.0 and ln_take_up <= 1.0):            # noqa: F821
            raise ValueError(f"point_id {pid}: ln_take_up must be a number from 0 to 1, "
                             f"not {float(ln_take_up)}")             # noqa: F821
        if not (ln_cap >= 0.0 and ln_cap <= 1.7976931348623157e308):  # noqa: F821
            raise ValueError(f"point_id {pid}: ln_cap must be a finite number, 0 or more, "
                             f"not {float(ln_cap)}")                 # noqa: F821
        if not (ln_defer_m >= 0.0 and ln_defer_m % 1.0 == 0.0):      # noqa: F821
            raise ValueError(f"point_id {pid}: ln_defer_m must be a whole number of "
                             f"months, 0 or more, not {float(ln_defer_m)}")  # noqa: F821
    if wop():
        if not (wop_inc_rate >= 0.0 and wop_inc_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {pid}: wop_inc_rate must be a number from 0 to 1, "
                             f"not {float(wop_inc_rate)}")           # noqa: F821
        if not (wop_rec_rate >= 0.0 and wop_rec_rate <= 1.0):        # noqa: F821
            raise ValueError(f"point_id {pid}: wop_rec_rate must be a number from 0 to 1, "
                             f"not {float(wop_rec_rate)}")           # noqa: F821
    if reinstatement():
        if not (reinst_rate >= 0.0 and reinst_rate <= 1.0):          # noqa: F821
            raise ValueError(f"point_id {pid}: reinst_rate must be a number from 0 to 1, "
                             f"not {float(reinst_rate)}")            # noqa: F821
        if not (reinst_lag_m >= 1.0 and reinst_lag_m % 1.0 == 0.0):  # noqa: F821
            raise ValueError(f"point_id {pid}: reinst_lag_m must be a whole number of "
                             f"months, 1 or more, not {float(reinst_lag_m)}")  # noqa: F821
        if reinst_lag_m > reinst_window_m:                           # noqa: F821
            raise ValueError(
                f"point_id {pid}: reinst_lag_m, {float(reinst_lag_m)}, is past "
                f"reinst_window_m, {int(reinst_window_m)}, the reinstatement window")  # noqa: F821
    if sel_lapse_lambda != 0.0:                                      # noqa: F821
        if not (sel_lapse_ref > 0.0 and sel_lapse_ref <= 1.7976931348623157e308):  # noqa: F821
            raise ValueError(f"point_id {pid}: sel_lapse_ref must be a finite number above "
                             f"0, not {float(sel_lapse_ref)}")       # noqa: F821
    if reinstatement():
        lags = min(reinst_lag_m, float(max(d, 0)))                   # noqa: F821
        held = int(data.reinst_pipeline_count()[pid])                # noqa: F821
        last = int(data.reinst_pipeline_last()[pid])                 # noqa: F821
        if held != lags or last != lags:
            raise ValueError(
                f"point_id {pid}: reinst_pipeline_sec.csv holds {held} lags, its last "
                f"{last}, where a reinstatement point in force {max(d, 0)} months holds one "
                f"for each of its last {lags:.0f}, min(reinst_lag_m, duration_mth), lags 1 "
                f"to {lags:.0f}")
    return n


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0`` (``duration_mth_init() >
    0``), and 0 for one issued at or after it, whose policies enter through
    :func:`pols_new_biz` in the issue month instead, as in ``basiclife.BasicTerm_SE``.  So
    on a point issued at ``t = 0`` this is 0, and ``pols_if(0)`` is the issued count.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def policy_year(t):
    """y(t): the contractual policy year containing month t, ``1 + duration_mth(t) // 12``.

    The **1-based** label, and the key into ``lapse_table.csv``, whose ``policy_year``
    column is 1-based for the same reason.  It is 0 or less before issue, where nothing
    reads a table by it.
    """
    return 1 + duration_mth(t) // 12


def age(t):
    """The attained age of the insured at the start of month t,
    ``issue_age() + duration_mth(t) // 12``.

    On the 満年齢 basis of :func:`issue_age`, stepping once a policy anniversary, on the
    policy clock.  Past cover the value is nominal: no rate is read at it.
    """
    return issue_age() + duration_mth(t) // 12


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + pi)^(t // 12)`` **[std]**, pi = 1%.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in valuation-date yen, whatever the policy's age, and
    every point of a block inflates alike, stepping on each anniversary of the valuation
    date, in annual steps as :mod:`~.IncomeTerm_JP_S`'s does.  :mod:`~.IncomeTerm_JP_S`
    inflates from issue, ``(1 + pi)^(policy_year(t) - 1)``; on a point issued at ``t = 0``
    the two are the same.
    """
    return (1.0 + inflation_rate) ** (t // 12)                       # noqa: F821


def mort_rate_base(t):
    """The 死亡保険用 table rate at the attained age of month t, before adjustment.

    Read from ``mort_table.csv`` at the point's sex and ``age(t)``, a **[std]**
    construction anchored on the individual 生保標準生命表2018（死亡保険用）rates the
    technical notes quote; it **includes 高度障害**.  0 outside cover, where ``age(t)`` is
    not an age the policy reaches in cover.  ``Data.mort_age_first`` and
    ``Data.mort_age_last`` check the table first, and an age outside them is refused,
    naming the point and the age, where :mod:`~.IncomeTerm_JP_S`'s lookup raised
    ``KeyError``.
    """
    if not is_active(t):
        return 0.0
    a = age(t)
    if a < data.mort_age_first() or a > data.mort_age_last():        # noqa: F821
        raise ValueError(f"point_id {point_id}: mort_table.csv has no rate at attained "
                         f"age {a}")                                 # noqa: F821
    return float(data.mort_table().loc[(sex(), a), "mort_rate"])     # noqa: F821


def cohort_frac_init():
    """l at the valuation instant: the share of the issued cohort in cover.

    :mod:`~.IncomeTerm_JP_S`'s count entering the month a point is valued at, before that
    month's reinstatements, on its one policy issued, which its selective lapsation compares
    with ``sel_lapse_ref``: what a point in force carries so that the loading reads the
    proportion of the *original* block that has left, not of the block in force at the
    valuation date.  1 on a point not yet in force, which ``Data`` requires, and 0 past the
    expiry date, which :func:`proj_len` holds.  Read from the model point.
    """
    return float(model_point()["cohort_frac_init"])


def cohort_frac(t):
    """The share of the issued cohort in cover at the start of month t: l(t) per policy
    issued.

    :mod:`~.IncomeTerm_JP_S`'s count ``l(t)`` on its one policy issued, which its selective
    lapsation reads, here a chain of its own that holds no count: at :func:`t_entry` it is
    :func:`cohort_frac_init`, the share in cover at the valuation instant, 1 on a point
    issued at or after it, plus month 0's reinstatements; then the notes' roll-forward,
    ``l(t+1) = l(t)(1 - q_m)(1 - w_m)``, plus the reinstatements returning at the start of
    month ``t + 1``, :func:`cohort_reinst_frac`: :mod:`~.IncomeTerm_JP_S`'s own products in
    its own order, so that on a point issued at the valuation date it is
    :mod:`~.IncomeTerm_JP_S`'s ``pols_if`` to the last bit.  Held so, and not as the count
    over ``policy_count()``, the share is the same floats whatever the count, so that a
    count scaled moves no per-policy value, the mortality it loads among them, and a point
    that counts no policy in cover loads its mortality as one that counts one
    (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).  One cell a month, as the count's
    chain is.  0 before :func:`t_entry` and from the expiry date on.
    """
    if t < t_entry() or not is_active(t):
        return 0.0
    if t == t_entry():
        return cohort_frac_init() + cohort_reinst_frac(t)
    return (cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)) + cohort_reinst_frac(t))


def cohort_reinst_frac(t):
    """The 復活 reinstatements per policy issued returning at the start of month t.

    :func:`pols_reinst` on :func:`cohort_frac` rather than on the count: ``reinst_rate``
    times the lapses of the month ``reinst_lag_m`` before, per policy issued.  Where that
    month is on the books, from :func:`t_entry`, they are :mod:`~.IncomeTerm_JP_S`'s
    ``pols_lapse`` on the share, ``l(s)(1 - q_m(s)) w_m(s)``, in its own order; where it is
    before the valuation date, the pipeline's lag per policy issued,
    :func:`reinst_pipeline_frac_init`, read as it is, with no product with the count and
    no division, so that a point counting no policy in cover returns its lapses to the
    share as to the count; where it is before issue, none.  It holds no count.  Zero
    unless the module is on, and outside cover.  The lag is a float (``reinst_lag_m``), so
    the month it reaches back to is counted to it, as :func:`pols_reinst` counts it.
    """
    if not reinstatement() or not is_active(t):
        return 0.0
    s = t
    while t - s < reinst_lag_m:                                      # noqa: F821
        s = s - 1
    if duration_mth_init() + s < 0:
        return 0.0
    if s >= t_entry():
        return reinst_rate * (cohort_frac(s) * (1.0 - mort_rate_mth(s))  # noqa: F821
                              * lapse_rate_mth(s))
    return reinst_rate * reinst_pipeline_frac_init(-s)               # noqa: F821


def sel_lapse_factor(t):
    """The selective-lapsation loading on mortality in month t **[std]**.

    ``1 + lambda max(0, 1 - l(t) / l_ref)``, with ``l(t)`` the share of the issued cohort in
    cover, :func:`cohort_frac`, and ``l_ref = sel_lapse_ref = 1.0`` **[std]** the cohort at
    issue, so the loading is driven by the proportion of the *original* block that has
    left, on a point in force as on one issued now.  Off in the base run
    (``sel_lapse_lambda = 0``), where it returns 1 in every month, as
    :mod:`~.IncomeTerm_JP_S`'s does, and reads no share.  The ``max`` is written value
    first, ``max(1 - l/l_ref, 0.0)``, so that a NaN stays NaN, where
    :mod:`~.IncomeTerm_JP_S`'s ``max(0.0, ...)`` would read it as 0; the value is a float,
    and ``1 - l/l_ref`` is never ``-0.0``, so the order changes no number.
    """
    if sel_lapse_lambda == 0.0:                                      # noqa: F821
        return 1.0
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        1.0 - cohort_frac(t) / sel_lapse_ref, 0.0)                   # noqa: F821


def mort_rate(t):
    """q(t): the **annual** best-estimate death-and-高度障害 rate in month t.

    ``0.80 x class_factor x q_x^tab``, times the selective-lapsation loading, capped at 1
    with the bound second, ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN where
    ``min(1.0, q)`` would read it as certain death: :mod:`~.IncomeTerm_JP_S`'s cap, and no
    departure.  Zero outside cover: before issue and from the expiry date on there is
    nothing to decrement.
    """
    if not is_active(t):
        return 0.0
    return min(mort_be_factor * class_factor()                       # noqa: F821
               * mort_rate_base(t) * sel_lapse_factor(t), 1.0)


def mort_rate_mth(t):
    """q_m(t): the monthly death-and-高度障害 rate, ``1 - (1 - q(t)) ** (1/12)`` **[std]**.

    The effective convention, not a nominal ``q / 12``.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate(t):
    """w(t): the **annual** ordinary lapse rate of the policy year containing month t
    **[std]**.

    From ``lapse_table.csv``, keyed by the **contractual, 1-based** policy year and so read
    at :func:`policy_year` on the policy clock; policy years beyond the table take its last
    row, ``Data.lapse_last_year``, which checks the table first.  0 outside cover, where the
    month has no policy year in cover: before issue :func:`policy_year` is 0 or less, where
    :mod:`~.IncomeTerm_JP_S`'s lookup raised ``KeyError``.  A lapse pays nothing.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table().loc[y, "lapse_rate"])            # noqa: F821


def lapse_rate_mth(t):
    """w_m(t): the monthly lapse rate, ``1 - (1 - w(t)) ** (1/12)`` **[std]**.

    ``Data`` holds the table's rates to 0 to 1, outside which this has no real value.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def pols_if(t):
    """l(t): the number of policies in cover at time t, the count that weights row t.

    ``pols_if_at(t, "BEF_DECR")``: the count carried in, the survivors of month t - 1 and
    the reinstatements returning at the start of month t, plus month t's new business,
    before month t's decrements.  On a point issued at ``t = 0`` that is exactly
    :mod:`~.IncomeTerm_JP_S`'s ``pols_if``.  **Zero outside cover**: before issue, and from
    the expiry date on, where only the streams in payment remain.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The number of policies in cover at a point inside month t.

    ``"BEF_NB"``
        The count carried in, before month t's new business: the survivors of month t -
        1's deaths and lapses, out of month t - 1's ``"BEF_DECR"`` count, plus the 復活
        reinstatements returning at the start of month t, :func:`pols_reinst`, as
        :mod:`~.IncomeTerm_JP_S`'s ``pols_if`` adds them.  At :func:`t_entry`, the first
        month on the books, it is :func:`pols_if_init` (0 for a point issued at or after the
        valuation date) plus that month's reinstatements, and the recursion reads no
        earlier month.  0 before ``t_entry()`` and from the expiry date on.

    ``"BEF_DECR"``
        ``"BEF_NB"`` plus :func:`pols_new_biz`: l(t), the count that weights month t, which
        :func:`pols_if` returns.

    ``"BEF_LAPSE"``
        after deaths, before lapses — the notes' processing order is **death before
        lapse** **[std order]**.

    ``"AFT_DECR"``
        the end-of-month state, and zero in the last month of cover, ``duration_mth(t) =
        term_m() - 1``, and after it, because its survivors leave with nothing rather than
        rolling forward.

    The last two are 0 outside cover, before any rate is read.  ``"BEF_NB"`` forms month
    t - 1's ``"BEF_DECR"`` count itself, as ``"BEF_NB"`` plus :func:`pols_new_biz` at
    t - 1, and takes it through the two decrements in one product, in
    :mod:`~.IncomeTerm_JP_S`'s order, rather than calling for them: the same products in the
    same order, so the same numbers, and the chain of calls from month t back to
    :func:`t_entry` is one cell a month, where :mod:`~.IncomeTerm_JP_S`'s ``pols_if`` chain
    runs three.  Any other timing raises.
    """
    if timing == "BEF_NB":
        if t < t_entry() or not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init() + pols_reinst(t)
        return ((pols_if_at(t - 1, "BEF_NB") + pols_new_biz(t - 1))
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1))
                + pols_reinst(t))
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_LAPSE":
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == "AFT_DECR":
        if not is_active(t) or duration_mth(t) >= term_m() - 1:
            return 0.0
        return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))
    raise ValueError("invalid timing")


def pols_death(t):
    """D(t) = l(t) q_m(t): expected new claims at the end of month t.

    One decrement covering death and 高度障害 together.  **No lump sum is paid**: except
    under the two optional settlement modules, the claim *opens* an annuity stream.  Zero
    outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """Lapses at the end of month t, taken from the survivors of mortality.

    Pays nothing: there is no 解約返戻金 at any duration on the composite.  On a
    reinstatement point a share of them returns ``reinst_lag_m`` months later
    (:func:`pols_reinst`).  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * lapse_rate_mth(t)


def pols_maturity(t):
    """Survivors whose cover expires at the end of the last month of cover; zero
    elsewhere.

    ``duration_mth(t) = term_m() - 1`` on the policy clock.  Not a decrement and not a
    benefit — the contract simply runs out — but needed for the in-force roll-forward to
    close in the last month of cover.
    """
    if not is_active(t) or duration_mth(t) != term_m() - 1:
        return 0.0
    return pols_if_at(t, "BEF_LAPSE") * (1.0 - lapse_rate_mth(t))


def reinst_pipeline_init(lag):
    """The pipeline at the valuation instant: the lapses of the policy month ``lag`` months
    before the valuation date, yet to return, counted as the policies are.

    On a reinstatement point, :mod:`~.IncomeTerm_JP_S` returns ``reinst_rate`` of each
    month's lapses ``reinst_lag_m`` months later, reading the lapses themselves, so a point
    in force carries the lapses of its last ``min(reinst_lag_m, duration_mth)`` months,
    measured at the valuation instant: nothing decrements them before they return, and the
    rate applies at their return, at ``t = reinst_lag_m - lag``, a future event, at today's
    rate.  History, read from the companion ``reinst_pipeline_sec.csv``, keyed
    ``(point_id, lag)``, its column ``reinst_pipeline_init``: lives, counted as
    ``policy_count`` counts the policies, which :func:`pols_reinst` reads with no factor.
    Beside it, :func:`reinst_pipeline_frac_init` carries the same lapses per policy issued,
    for the cohort's share.  Neither is a ratio to the count in force, so a point that
    counts no policy in cover at the valuation instant, every policy having claimed or
    lapsed, still carries the lapses it has yet to return, and they come back into its
    count.

    ``Data.reinst_pipeline`` at this point and lag, after :func:`proj_len`, which refuses a
    point whose pipeline does not hold exactly the lags it reads, naming it.  The parameter
    is ``lag``, the months a lapse lies before the valuation date, a range of its own.
    """
    proj_len()
    return float(data.reinst_pipeline().loc[(point_id, lag),         # noqa: F821
                                            "reinst_pipeline_init"])


def reinst_pipeline_frac_init(lag):
    """The pipeline at the valuation instant per policy issued: the lapses of the policy
    month ``lag`` months before the valuation date, yet to return, as a share of the
    issued cohort.

    :func:`reinst_pipeline_init`'s lapses measured as :func:`cohort_frac_init` measures
    the policies in cover, per policy issued, read from the companion's column
    ``reinst_pipeline_frac_init``; :func:`cohort_reinst_frac` reads it, with no factor, so
    that the cohort's share takes back the lapses its count takes back, whatever the count
    and at a count of 0.  It holds no count: scaling the policies leaves it alone.

    ``Data.reinst_pipeline`` at this point and lag, after :func:`proj_len`, as
    :func:`reinst_pipeline_init` reads it.
    """
    proj_len()
    return float(data.reinst_pipeline().loc[(point_id, lag),         # noqa: F821
                                            "reinst_pipeline_frac_init"])


def pols_reinst(t):
    """復活 reinstatements returning to cover at the start of month t; off in the base run.

    A **[std]** proportion ``reinst_rate`` of the lapses of the month ``reinst_lag_m``
    before, a single-lag approximation of the three-year ``reinst_window_m`` window, on
    the policy clock: none while that month is before issue, ``duration_mth(t) <
    reinst_lag_m``.  Where that month is on the books, from :func:`t_entry`, the lapses are
    :func:`pols_lapse`'s, :mod:`~.IncomeTerm_JP_S`'s own product; where it is before the
    valuation date, the pipeline's lag, :func:`reinst_pipeline_init`, the lapses counted as
    the policies are, read with no factor, so that a point counting no policy in cover at
    the valuation instant takes them back into cover all the same.  The rate class carries
    over unchanged on reinstatement; the arrears with interest they pay are in
    :func:`premiums` through :func:`prem_arrears_pp`.  Zero unless the module is on, and
    outside cover.

    The lag is a float, ``reinst_lag_m``, which :func:`proj_len` holds to a whole number of
    months from 1 to ``reinst_window_m``, so the month it reaches back to is counted to it,
    down from ``t`` while within the lag of it, where ``int`` of a double would be a call
    into Python in a compiled model; the count is the integer :mod:`~.IncomeTerm_JP_S`'s
    ``t - reinst_lag_m`` is.
    """
    if not reinstatement() or not is_active(t):
        return 0.0
    s = t
    while t - s < reinst_lag_m:                                      # noqa: F821
        s = s - 1
    if duration_mth_init() + s < 0:
        return 0.0
    if s >= t_entry():
        return reinst_rate * pols_lapse(s)                           # noqa: F821
    return reinst_rate * reinst_pipeline_init(-s)                    # noqa: F821


def wop_waived_frac_init():
    """u at the valuation instant: the share of the policies in force whose premium is
    waived.

    :func:`wop_waived_frac`'s value entering month 0, read from the model point.  The
    180-day test sits in the trigger, so there is no deferral and no pipeline.  0 on a
    point not yet in force or without the waiver, which ``Data`` requires.
    """
    return float(model_point()["wop_waived_frac_init"])


def wop_waived_frac(t):
    """The fraction of in-force policies with premiums waived at the start of month t.

    A two-state incidence/recovery chain **[std]**,
    ``u(t+1) = u(t)(1 - rec_m) + (1 - u(t)) inc_m``, stepping once a **month**, from
    :func:`wop_waived_frac_init` at :func:`t_entry`, 0 on a point issued at or after the
    valuation date.  Both rates are placeholders, and the incidence is deliberately **not**
    :func:`mort_rate`.  :mod:`~.IncomeTerm_JP_S`'s chain runs on past the expiry date, over
    its whole frame, where it weights no policy, and so does this one, so that the two agree
    there; at rates from 0 to 1, which :func:`proj_len` holds them to, and from an opening
    share ``Data`` holds to 0 to 1, the share stays from 0 to 1.  Zero unless the module is
    on, and outside the frame.
    """
    if not wop() or t < t_entry() or not in_frame(t):
        return 0.0
    if t == t_entry():
        return wop_waived_frac_init()
    inc_m = 1.0 - (1.0 - wop_inc_rate) ** (1.0 / 12.0)               # noqa: F821
    rec_m = 1.0 - (1.0 - wop_rec_rate) ** (1.0 / 12.0)               # noqa: F821
    u = wop_waived_frac(t - 1)
    return u * (1.0 - rec_m) + (1.0 - u) * inc_m


def pols_payer(t):
    """The in-force policies actually paying premium in month t.

    ``l(t)`` less the waived fraction.  Equal to :func:`pols_if` unless the 保険料払込免除
    module is on.  Premiums also cease on the annuity event, which needs no term here: a
    policy in claim has already left :func:`pols_if`.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return pols_if(t) * (1.0 - wop_waived_frac(t))


def pay_count(m):
    """n_pay(m) = max(N - m, G): the instalments a claim in policy month m generates.

    ``m`` is a 0-based policy month, on the policy clock, so the contractual policy month
    of the event is ``m + 1``.  One instalment per monthly payment date from the insured
    event to the 保険期間満了日, floored at the 最低支払保証期間.  The parameter is ``m``, a
    policy month, and not ``t``, so that it keeps its key wherever the valuation date
    falls.
    """
    return max(term_m() - m, guar_m())


def pay_end(m):
    """ends_at(m) = max(N - 1, m + G - 1): the policy month of that stream's last
    instalment.

    For ``m <= N - G`` every stream ends at exactly ``N - 1``, the last month of cover,
    whenever it opened, because the expiry date is fixed at issue; only later claims run
    past it, ``j = m - N + G`` months past it.
    """
    return max(term_m() - 1, m + guar_m() - 1)


def commute_disc():
    """v = (1 + i_c) ** (-1/12): the monthly discount factor of the commutation basis."""
    return (1.0 + commute_rate) ** (-1.0 / 12.0)                     # noqa: F821


def annuity_certain_factor(n):
    """a(n) = v (1 - v^n) / (1 - v): an n-instalment annuity-certain, monthly in arrears.

    The commutation basis is **[std]** at ``commute_rate`` = 0.65% p.a. effective.  At
    ``v = 1``, a ``commute_rate`` of 0 or one whose monthly factor rounds to 1, the
    annuity-certain is ``n``, the limit of the formula, which :mod:`~.IncomeTerm_JP_S`
    divides by zero at, on every point, since every point values a lump sum
    (:func:`commute_pp`).  0 for no instalment.  On a point :func:`proj_len` admits, the
    power ``v ** n`` cannot overflow: the 年金現価 cap refuses, without forming it, every
    ``commute_rate`` at which ``annuity_mth() * v^n`` passes ¥300,000,000, and ``n`` is
    never more than ``pay_count(0)``.
    """
    if n <= 0:
        return 0.0
    v = commute_disc()
    if v == 1.0:
        return float(n)
    return v * (1.0 - v ** n) / (1.0 - v)


def commute_pp(t):
    """L(n): the 全部一括受取 lump sum settling one claim arising in month t.

    ``A a(n_pay(m))`` at the claim's policy month, ``m = duration_mth(t)``.  A full
    commutation **extinguishes the contract**, so with the module on the stream is not
    opened at all for that claim.  :mod:`~.IncomeTerm_JP_S` values it at every month of its
    frame, the module on or off, past cover among them, and so does this; before issue,
    where :mod:`~.IncomeTerm_JP_S`'s instalment count would pass ``N``, and after the
    frame, it is 0.
    """
    if not in_frame(t):
        return 0.0
    return annuity_mth() * annuity_certain_factor(pay_count(duration_mth(t)))


def ln_benefit_pp(t):
    """The リビング・ニーズ特約 payout per accelerated claim in month t.

    The 年金現価 of the designated 年金月額 — taken as the whole of it **[std]** — less six
    months' interest and six months' premium equivalent, ``ln_defer_m`` of each, capped at
    ``ln_cap`` and barred in the final year before expiry, the policy months ``N - 12 ...
    N - 1``.  Because the amount is the present value of an income stream, **the cap binds
    from issue** on the anchor cell and stops binding only once the unpaid stream has run
    down below ¥30,000,000.  The clamp keeps :mod:`~.IncomeTerm_JP_S`'s order,
    ``max(0.0, min(ln_cap, gross))``: no order of it keeps every NaN, so :func:`proj_len`
    refuses the inputs that would make either NaN.  0 outside cover.
    """
    if not is_active(t) or duration_mth(t) >= term_m() - 12:
        return 0.0
    gross = (commute_pp(t) * (1.0 + commute_rate) ** (-ln_defer_m / 12.0)  # noqa: F821
             - ln_defer_m * premium_mth_pp())                        # noqa: F821
    return max(0.0, min(ln_cap, gross))                              # noqa: F821


def pols_living_needs(t):
    """The claims of month t settled instead as a リビング・ニーズ acceleration.

    ``ln_take_up x D(t)`` **[std]**; zero unless the module is on or where the rider is
    barred.  Carved **out** of the death decrement rather than added to it.
    """
    if not living_needs() or ln_benefit_pp(t) <= 0.0:
        return 0.0
    return ln_take_up * pols_death(t)                                # noqa: F821


def pols_commute(t):
    """The claims of month t settled by a full 一括受取 lump sum; zero in the base run."""
    if not commutation():
        return 0.0
    return pols_death(t) - pols_living_needs(t)


def annuities_open(t):
    """The annuity streams opened by the claims of month t.

    ``D(t)`` less any claim settled as a lump sum instead — a full commutation or a
    リビング・ニーズ acceleration.  They enter :func:`annuities_if` in the **same** month,
    because the first instalment falls at the end of the month of the insured event.
    """
    return pols_death(t) - pols_commute(t) - pols_living_needs(t)


def annuities_expiry_init():
    """The streams in payment at the valuation instant that end at the expiry date.

    Every claim up to policy month ``N - G`` opens a stream whose last instalment falls at
    policy month ``N - 1``, so the streams of the claims before the valuation date up to
    that month are one count, read from the model point's ``annuities_expiry_init``.  They
    are history: a claim already made, at the election then in force.  0 on a point not yet
    in force, from the expiry date on and where the guarantee outlasts the term, which
    ``Data`` requires.  Counted as the policies are, so that the count scales them.
    """
    return float(model_point()["annuities_expiry_init"])


def annuities_guar_first():
    """The first ``j`` of the streams past expiry a point carries at the valuation date.

    ``max(1, G - N, d - N + 1)``, ``d`` its months in force: a stream ``j`` comes of a
    claim at policy month ``N - G + j``, on or after issue, and makes its last instalment at
    policy month ``N + j - 1``, at the valuation date or later.  Above
    :func:`annuities_guar_last` on a point that holds none.
    """
    d = duration_mth_init()
    return max(1, guar_m() - term_m(), d - term_m() + 1)


def annuities_guar_last():
    """The last ``j`` of the streams past expiry a point carries at the valuation date.

    ``min(G - 1, d - 1 - N + G)``: the guarantee runs at most ``G - 1`` months past expiry,
    and the claim, at policy month ``N - G + j``, fell before the valuation date.
    """
    d = duration_mth_init()
    return min(guar_m() - 1, d - 1 - term_m() + guar_m())


def annuities_guar_init(j):
    """The streams the guarantee carries ``j`` months past expiry still paying at the
    valuation instant.

    The streams of the claims at policy month ``N - G + j``, before the valuation date,
    whose last instalment falls at policy month ``N + j - 1``: history, read from the
    companion ``annuities_guar_sec.csv``, keyed ``(point_id, j)``, which ``Data`` holds to
    one row for each ``j`` from :func:`annuities_guar_first` to
    :func:`annuities_guar_last`.  A ``j`` outside them is refused, naming the point.  The
    parameter is ``j``, the months a stream runs past expiry, a range of its own.
    """
    if j < annuities_guar_first() or j > annuities_guar_last():
        raise ValueError(f"point_id {point_id}: annuities_guar_sec.csv holds no stream "
                         f"j {j}")                                   # noqa: F821
    return float(data.annuities_guar().loc[(point_id, j),            # noqa: F821
                                           "annuities_guar_init"])


def annuities_if_init():
    """R at the valuation instant: the streams in payment at the start of month 0.

    :func:`annuities_expiry_init` and each of the companion's streams,
    :func:`annuities_guar_init`, ``j`` ascending: every stream of a claim before the
    valuation date still paying at it.  Streams that made their last instalment in month -1
    are not carried, so :func:`annuities_ended` is 0 at :func:`t_entry`.  0 on a point not
    yet in force.
    """
    held = annuities_expiry_init()
    for j in range(annuities_guar_first(), annuities_guar_last() + 1):
        held = held + annuities_guar_init(j)
    return held


def annuities_ended(t):
    """The streams whose last instalment fell in month ``t - 1``.

    Two cases exhaust it, on the policy clock.  At the first month past the end of cover,
    ``duration_mth(t) = N``, every stream of a claim up to policy month ``N - G`` ends at
    once, those opened before the valuation date, :func:`annuities_expiry_init`, and those
    opened on the books, summed from :func:`t_entry` in :mod:`~.IncomeTerm_JP_S`'s order.
    Beyond it the ledger runs down one month's claims at a time: the claims ``G`` months
    before, :func:`annuities_open` where that month is on the books, and otherwise the
    companion's stream of key ``j = duration_mth(t) - N``, :func:`annuities_guar_init`,
    where it is held, or none, its claim before issue.  0 at and before :func:`t_entry`,
    since no stream carried in ended in month -1, and outside the frame.
    """
    if t <= t_entry() or not in_frame(t):
        return 0.0
    n, g, m = term_m(), guar_m(), duration_mth(t)
    if m == n:
        return annuities_expiry_init() + sum(
            annuities_open(s) for s in range(t_entry(), n - g - duration_mth_init() + 1))
    if m > n:
        if t - g >= t_entry():
            return annuities_open(t - g)
        if annuities_guar_first() <= m - n <= annuities_guar_last():
            return annuities_guar_init(m - n)
    return 0.0


def annuities_if(t):
    """R(t): the annuity streams in payment during month t, the count the instalments
    weight.

    ``R(t) = R(t-1) - ended(t) + opened(t)``, opened at :func:`t_entry` from the streams in
    payment at the valuation instant, :func:`annuities_if_init`, 0 on a point issued at or
    after the valuation date.  **Never decremented** — not by the insured's mortality, not
    by the recipient's, not by lapse.  It is a count of instalments falling due, *not* a
    population of policies, and must never be summed with :func:`pols_if`.  0 before
    ``t_entry()`` and outside the frame.
    """
    if t < t_entry() or not in_frame(t):
        return 0.0
    if t == t_entry():
        return annuities_if_init() - annuities_ended(t) + annuities_open(t)
    return annuities_if(t - 1) - annuities_ended(t) + annuities_open(t)


def annuities_cum(t):
    """The instalments due from :func:`t_entry` to month t inclusive.

    The running total of :func:`annuities_if` from the first month on the books: on a
    point issued at the valuation date, :mod:`~.IncomeTerm_JP_S`'s total from ``t = 0``.
    The instalments a point in force paid before the valuation date are history no formula
    reads, so the total restarts at the valuation date, and :func:`check_annuity_total`
    reconciles it to the streams carried in and the claims since.  0 before ``t_entry()``.
    """
    if t < t_entry():
        return 0.0
    if t == t_entry():
        return annuities_if(t)
    return annuities_cum(t - 1) + annuities_if(t)


def prem_due_pp(t):
    """The office premium falling due per paying policy at the start of month t.

    ``P_m`` every month on 月払; on 半年払 and 年払, ``12 / f`` months' premium in the policy
    months that are a whole number of payment periods from issue,
    ``duration_mth(t) % prem_mode_months() == 0``, and nothing in between: the payment clock
    runs from **issue**, as in :mod:`~.IncomeTerm_JP_S`, so a point valued between payments
    pays its next premium where its period next starts.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    p = prem_mode_months()
    return premium_mth_pp() * p if duration_mth(t) % p == 0 else 0.0


def prem_arrears_pp():
    """The arrears with interest one reinstating policy pays **[std]**.

    ``reinst_lag_m`` months of premium accumulated at ``reinst_int_rate`` over half the
    lag.  復活 requires the arrears *with interest*; the interest rate is nowhere
    published, so it is standardized at the commutation basis.
    """
    return (premium_mth_pp() * reinst_lag_m                          # noqa: F821
            * (1.0 + reinst_int_rate) ** (reinst_lag_m / 24.0))      # noqa: F821


def premiums(t):
    """Premium income at the start of month t, an inflow.

    Carried on :func:`pols_payer` and on nothing else, and the 復活 arrears, where that
    module is on, arrive here too.  **Premiums stop on the annuity event; the benefit does
    not.**
    """
    return (prem_due_pp(t) * pols_payer(t)
            + prem_arrears_pp() * pols_reinst(t))


def claims(t, kind=None):
    """Benefit outgo at the end of month t; every kind here is paid on **death**.

    ``"ANNUITY"``
        the 遺族年金 / 高度障害年金 instalments falling due in month t,
        ``A x annuities_if(t)``, paid on the **death** of the insured (or the
        高度障害 equivalent).  It is the only line that continues after the policy term has
        ended.

    ``"COMMUTATION"``
        the 全部一括受取 lump sum where that module is on, ``commute_pp(t)`` per
        commuting claim.  Zero in the base run.

    ``"LIVING_NEEDS"``
        the リビング・ニーズ特約 acceleration where that module is on.  Zero in the base
        run.

    ``"LAPSE"``
        zero, always.  There is no 解約返戻金 at any duration on the composite.

    :mod:`~.IncomeTerm_JP_S`'s cell, unchanged; the total when kind is omitted.
    """
    if kind is None:
        return sum(claims(t, k) for k in
                   ("ANNUITY", "COMMUTATION", "LIVING_NEEDS", "LAPSE"))
    if kind == "ANNUITY":
        return annuity_mth() * annuities_if(t)
    if kind == "COMMUTATION":
        return commute_pp(t) * pols_commute(t)
    if kind == "LIVING_NEEDS":
        return ln_benefit_pp(t) * pols_living_needs(t)
    if kind == "LAPSE":
        return 0.0
    raise ValueError("invalid kind")


def claim_expenses(t):
    """ec D(t): the claim handling expense on the month's new claims **[std]**.

    ¥30,000 per claim, charged once when the claim arises however it is then settled.
    """
    return expense_claim * pols_death(t)                             # noqa: F821


def annuity_expenses(t):
    """ea R(t): the administration expense of the instalments due in month t **[std]**.

    ¥200 per instalment paid, plus one payment for each claim settled instead by a lump
    sum.  It is charged against the **ledger**, not against :func:`pols_if`, and it is the
    one expense that survives the end of the policy term, on the streams carried in as on
    those opened since.
    """
    return expense_annuity * (annuities_if(t)                        # noqa: F821
                              + pols_commute(t) + pols_living_needs(t))


def expenses(t):
    """E0 and e_m(t): acquisition and inflating maintenance expense in month t **[std]**.

    ¥15,000 per policy issued, ``expense_acq * pols_new_biz(t)``: in the issue month, never
    for a point already in force at the valuation date, and not inflated, as in
    ``basiclife.BasicTerm_SE``; :mod:`~.IncomeTerm_JP_S` charges it on the count at
    ``t = 0``, which on a point issued then is the count issued.  Then ¥4,000 per policy per
    year, ``4,000 / 12`` a month, inflating on the valuation clock, both at the start of the
    month and both on the in-force population.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (expense_acq * pols_new_biz(t)                            # noqa: F821
            + (expense_maint / 12.0) * inflation_factor(t) * pols_if(t))  # noqa: F821


def comm_init_pp():
    """c0: the initial commission per policy issued **[std]**.

    50% of the first-year annualized premium, paid upfront at issue, on new business alone
    and never clawed back, so a point in force needs no record of what it paid.
    """
    return comm_init_rate * 12.0 * premium_mth_pp()                  # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**.

    The initial commission on the policies issued in the month,
    ``comm_init_pp() * pols_new_biz(t)``, then 5% of premium income from the second policy
    year, ``duration_mth(t) >= 12`` on the policy clock.
    """
    init = comm_init_pp() * pols_new_biz(t)
    renew = comm_renewal_rate * premiums(t) if duration_mth(t) >= 12 else 0.0  # noqa: F821
    return init + renew


def net_cf(t):
    """CF(t): the net cash flow of month t, **income positive**.

    Premiums less the annuity instalments, the annuity administration expense, the claim
    expense, maintenance and acquisition expense and commission.  **Premiums, maintenance
    and commission carry ``pols_if``; the annuity instalments and the annuity
    administration expense carry ``annuities_if``**, and the two are disjoint.
    """
    return (premiums(t) - claims(t) - claim_expenses(t)
            - annuity_expenses(t) - expenses(t) - commissions(t))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l(t) + reinstatements(t+1) - l'(t+1) - deaths - lapses - expiries``, where
    ``l'(t+1)`` is the count carried into month t + 1 before its new business,
    ``pols_if_at(t + 1, "BEF_NB")``, which holds its reinstatements and is no part of month
    t's new business: a point issued in month t + 1 would otherwise appear to gain lives in
    month t from nowhere.  On a point issued at the valuation date it is
    :mod:`~.IncomeTerm_JP_S`'s residual.
    """
    return (pols_if(t) + pols_reinst(t + 1) - pols_if_at(t + 1, "BEF_NB")
            - pols_death(t) - pols_lapse(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every month of the frame.

    No argument, one bool over all t.  The tolerance is ``roll_fwd_tol`` times
    ``max(policy_count() + annuities_if_init(), 1)``, the count on the books at the
    valuation date, policies and streams, the one scale the count's checks share.  This
    residual holds no stream: it rounds on the policies alone.  The streams are in the
    scale for the ledger (:func:`check_annuity_ledger`), its total
    (:func:`check_annuity_total`) and the cash flow statement (:func:`check_net_cf`),
    whose residuals round on the streams too, and past expiry on them alone; here they
    only loosen the tolerance, by at most ``1 + streams / policies``.  At one policy or
    fewer it is :mod:`~.IncomeTerm_JP_S`'s.
    """
    tol = roll_fwd_tol * max(policy_count() + annuities_if_init(), 1.0)  # noqa: F821
    return all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(proj_len()))


def check_annuity_ledger_resid(t):
    """The in-payment ledger residual in month t; zero everywhere.

    :func:`annuities_if` less an independent rebuild of the same figure, with no reference
    to the recursion: the streams carried in still paying at policy month ``duration_mth(t)``
    — :func:`annuities_expiry_init` in cover, each companion stream ``j`` while its last
    instalment, at policy month ``N + j - 1``, is not past — then the claims since, from
    :func:`t_entry`, ``s`` with ``s <= t`` and ``pay_end(s)`` not past, summed straight off
    the claim vector in :mod:`~.IncomeTerm_JP_S`'s order.  On a point issued at the
    valuation date it is :mod:`~.IncomeTerm_JP_S`'s residual.
    """
    n, g, d, m = term_m(), guar_m(), duration_mth_init(), duration_mth(t)
    lo = 0 if m <= n - 1 else m - g + 1
    hi = min(m, n - 1)
    direct = 0.0
    if m <= n - 1:
        direct = direct + annuities_expiry_init()
    for j in range(max(annuities_guar_first(), m - n + 1), annuities_guar_last() + 1):
        direct = direct + annuities_guar_init(j)
    for s in range(max(t_entry(), lo - d), hi - d + 1):
        direct += annuities_open(s)
    return annuities_if(t) - direct


def check_annuity_ledger():
    """True when the in-payment ledger closes in every projected month, to
    ``roll_fwd_tol`` times ``max(policy_count() + annuities_if_init(), 1)``."""
    tol = roll_fwd_tol * max(policy_count() + annuities_if_init(), 1.0)  # noqa: F821
    return all(abs(check_annuity_ledger_resid(t)) <= tol for t in range(proj_len()))


def check_annuity_total_resid(t):
    """The cumulative-instalment residual at month t; zero everywhere.

    :func:`annuities_cum` less an independent count of the instalments due from
    :func:`t_entry` to month t, built from the streams carried in and the claims since:
    the streams ending at expiry pay from the valuation date to policy month ``N - 1``,
    each companion stream ``j`` to ``N + j - 1``, and each claim since, in policy month
    ``m``, from ``m`` to ``pay_end(m)``, each counted to policy month ``duration_mth(t)``.
    On a point issued at the valuation date it is :mod:`~.IncomeTerm_JP_S`'s residual, its
    last row the notes' identity ``sum over t of R(t) = sum over s of D(s) x n_pay(s)``.
    """
    n, g, d, m = term_m(), guar_m(), duration_mth_init(), duration_mth(t)
    built = 0.0
    if d > 0 and m >= d:
        if d <= n - 1:
            built = built + annuities_expiry_init() * (min(m, n - 1) - d + 1)
        for j in range(annuities_guar_first(), annuities_guar_last() + 1):
            built = built + annuities_guar_init(j) * (min(m, n + j - 1) - d + 1)
    for s in range(t_entry(), min(m, n - 1) - d + 1):
        built += annuities_open(s) * (min(m, max(n - 1, d + s + g - 1)) - (d + s) + 1)
    return annuities_cum(t) - built


def check_annuity_total():
    """True when the instalments due to date reconcile in every projected month, to
    ``roll_fwd_tol`` times ``max(policy_count() + annuities_if_init(), 1)``."""
    tol = roll_fwd_tol * max(policy_count() + annuities_if_init(), 1.0)  # noqa: F821
    return all(abs(check_annuity_total_resid(t)) <= tol for t in range(proj_len()))


def check_pay_count_resid(m):
    """The guarantee-arithmetic residual for a claim in policy month m; zero everywhere.

    ``pay_count(m) - (pay_end(m) - m + 1)``.  The two express the same contractual rule
    from opposite ends.  Keyed by the policy month ``m``, as the two cells it compares are,
    so that it reads the same claim wherever the valuation date falls.
    """
    return float(pay_count(m) - (pay_end(m) - m + 1))


def check_pay_count():
    """True when the instalment count and the stream end date agree in every policy month
    of cover.

    A rule of the contract, per claim, with ``roll_fwd_tol`` unscaled, as in
    :mod:`~.IncomeTerm_JP_S`.
    """
    return all(abs(check_pay_count_resid(m)) <= roll_fwd_tol         # noqa: F821
               for m in range(term_m()))


def check_expired_cover_resid(t):
    """What the model still charges to the in-force population after expiry; zero.

    ``premiums(t) + expenses(t) + commissions(t) + pols_death(t)`` from the expiry date
    on, ``duration_mth(t) >= N`` on the policy clock, and zero by construction before it.
    """
    if duration_mth(t) < term_m():
        return 0.0
    return premiums(t) + expenses(t) + commissions(t) + pols_death(t)


def check_expired_cover():
    """True when nothing is charged to the in-force population past the policy term.

    Over the frame's months from the expiry date on, to ``roll_fwd_tol`` times
    ``max(policy_count() + annuities_if_init(), 1)``.
    """
    tol = roll_fwd_tol * max(policy_count() + annuities_if_init(), 1.0)  # noqa: F821
    return all(abs(check_expired_cover_resid(t)) <= tol
               for t in range(max(0, term_m() - duration_mth_init()), proj_len()))


def check_class_factor_norm_resid(t):
    """The rate-class normalization residual; the same at every t.

    The mix-weighted mean of the four **[std]** class factors, less 1, read after
    ``Data.class_factors`` has checked the table.  ``t`` is carried only for uniformity
    with the other ``check_*_resid`` cells.
    """
    data.class_factors()                                             # noqa: F821
    tbl = data.rate_class_table()                                    # noqa: F821
    return float((tbl["class_factor"] * tbl["mix_weight"]).sum()
                 / tbl["mix_weight"].sum() - 1.0)


def check_class_factor_norm():
    """True when the mix-weighted mean of the rate class factors is 1.000."""
    return abs(check_class_factor_norm_resid(0)) <= roll_fwd_tol     # noqa: F821


def check_net_cf_resid(t):
    """The cash flow statement residual in month t; zero everywhere.

    :func:`net_cf` less the published ``result_cf()`` columns re-added — premiums, less
    the four ``claims_*`` splits, the claim expense, the annuity administration expense,
    maintenance and acquisition expense and commission.
    """
    return (net_cf(t) - premiums(t)
            + claims(t, "ANNUITY") + claims(t, "COMMUTATION")
            + claims(t, "LIVING_NEEDS") + claims(t, "LAPSE")
            + claim_expenses(t) + annuity_expenses(t)
            + expenses(t) + commissions(t))


def check_net_cf():
    """True when the published cash flow statement adds to net_cf in every month.

    Tested against ``cash_tol`` times ``max(policy_count() + annuities_if_init(), 1)``:
    yen amounts on that many policies and streams; at one policy or fewer it is
    :mod:`~.IncomeTerm_JP_S`'s tolerance.
    """
    tol = cash_tol * max(policy_count() + annuities_if_init(), 1.0)  # noqa: F821
    return all(abs(check_net_cf_resid(t)) <= tol for t in range(proj_len()))


def result_cf():
    """Result table of cash flows, one row per month ``t = 0 .. proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up
    and sum row by row.  A point issued after the valuation date has zeros until its issue
    month.  The columns are :mod:`~.IncomeTerm_JP_S`'s: ``pols_if`` is the in-force count
    and the weight on the premium, maintenance and commission lines of the same row;
    ``annuities_if`` is the ledger and the weight on the two annuity lines.  **They are
    disjoint and must never be summed.**  ``claims_annuity`` is a death benefit, and
    ``claims_lapse`` a column of zeros by product design.  The table runs to the end of the
    frame, ``guar_m() - 1`` months past the end of cover: the last rows carry annuity
    instalments and their administration expense alone.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "annuities_if": [annuities_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_annuity": [claims(t, "ANNUITY") for t in ts],
            "claims_commutation": [claims(t, "COMMUTATION") for t in ts],
            "claims_living_needs": [claims(t, "LIVING_NEEDS") for t in ts],
            "claims_lapse": [claims(t, "LAPSE") for t in ts],
            "claim_expenses": [claim_expenses(t) for t in ts],
            "annuity_expenses": [annuity_expenses(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Populations and decrement rates, one row per month ``t = 0 .. proj_len() - 1``.

    The same rows as :func:`result_cf`.  :mod:`~.IncomeTerm_JP_S`'s columns, with
    ``pols_new_biz``, the part of ``pols_if`` issued in month t, second, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets it: row by row, ``pols_if`` at
    ``t + 1`` is ``pols_if`` less the month's deaths, lapses and expiries, plus the
    reinstatements and the new business of month ``t + 1``.  The rates are 0 outside cover,
    where the model evaluates no rate.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "pols_reinst": [pols_reinst(t) for t in ts],
            "pols_payer": [pols_payer(t) for t in ts],
            "annuities_open": [annuities_open(t) for t in ts],
            "annuities_ended": [annuities_ended(t) for t in ts],
            "annuities_if": [annuities_if(t) for t in ts],
            "mort_rate": [mort_rate(t) if is_active(t) else 0.0 for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate": [lapse_rate(t) if is_active(t) else 0.0 for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) if is_active(t) else 0.0 for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 20

issue_age_max = 70

expiry_age_min = 45

expiry_age_max = 90

annuity_pv_max = 300000000.0

mort_be_factor = 0.8

sel_lapse_lambda = 0.0

sel_lapse_ref = 1.0

expense_acq = 15000.0

expense_maint = 4000.0

expense_claim = 30000.0

expense_annuity = 200.0

inflation_rate = 0.01

comm_init_rate = 0.5

comm_renewal_rate = 0.05

commute_rate = 0.0065

ln_take_up = 0.05

ln_cap = 30000000.0

ln_defer_m = 6.0

wop_inc_rate = 0.0006

wop_rec_rate = 0.1

reinst_rate = 0.15

reinst_lag_m = 6.0

reinst_window_m = 36

reinst_int_rate = 0.0065

roll_fwd_tol = 1e-10

cash_tol = 1e-06

pd = ("Module", "pandas")
