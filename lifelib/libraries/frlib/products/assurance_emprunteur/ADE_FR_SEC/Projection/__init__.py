# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.ADE_FR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.ADE_FR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]``
is an ItemSpace projecting the table's first row, model point 1, the twin of
:mod:`~.ADE_FR_S`'s anchor cell, issued at the valuation date, and :func:`point_id` is its
label::

    >>> Projection[0].result_cf()          # one row per month from the valuation date
    >>> Projection[0].result_pols()        # the counts behind it, state by state
    >>> Projection[8].point_id()           # 9, the ninth row's point_id
    >>> Projection.idx = 8                 # or switch the default, before it computes

Compiled, no cache is ever cleared: set ``idx``, like every Reference, on a model just
imported, before anything is computed, or project through ``Projection[i]``. modelx
recomputes what a Reference reaches when it is set; a compiled ItemSpace takes the
References when it is made and keeps every value it has computed until it is deleted, and
the base ``Projection`` and ``Data`` keep theirs for good.

Any ``idx`` makes an ItemSpace, and none is refused here. ``Projection[-1]`` reads every
vector at its last element, as numpy and a compiled memoryview both do, so it is the table's
last point, under that point's own :func:`point_id`; an ``idx`` past the last row raises
``IndexError`` at its first read of a vector, which modelx reports inside its
``FormulaError``.

This is :mod:`~.ADE_FR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.ADE_FR_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, where it read a policy month or the loan's time
point as ``t``, where a month of a population ran through more than one cells, and where a
loan at a rate near 0 lost its digits; every other formula is :mod:`~.ADE_FR_S`'s own.
``products/assurance_emprunteur/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cells reads its inputs, spells its codes and holds
the claims, and no number: every model point attribute a projection cells uses is read as a
number from a ``Data`` vector, every table as an array indexed by integers, every timing and
kind is an int code (*Codes*, below), every text column is decoded into the number a formula
branches on or reads a table by, the claims in ITT payment are a cells of a month and of a
claim duration where :mod:`~.ADE_FR_S` keeps a list a month, and every sum Python's ``sum``
took over the claims, the kinds or the months is written out as the loop ``sum`` runs.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/assurance_emprunteur/``, read at run time rather than stored inside the model.
The model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no
embedded values — so a diff of the model shows logic changes only, and an input can be
edited or swapped without rewriting the model. This follows ``annuallife.TradLife_A``;
contrast ``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through
modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``ADE_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

The six assumption tables are the files :mod:`~.ADE_FR_S` reads, read in place; the model
point table and the claim cohorts are this model's own. Each table has a filename Reference
and a reader Cells, both on :mod:`~.ADE_FR_SEC.Data`, reached here through the ``data``
Reference:

========================  ==================================  ==========================
Reference                 Cells                               File
========================  ==================================  ==========================
model_point_file          data.model_point_table()            model_point_table_sec.csv
inforce_cohorts_file      data.inforce_cohorts()              inforce_cohorts_sec.csv
mort_table_file           data.mort_table()                   mort_table.csv
itt_inception_file        data.itt_inception_table()          itt_inception_table.csv
itt_termination_file      data.itt_termination_table()        itt_termination_table.csv
franchise_file            data.franchise_table()              franchise_table.csv
lapse_table_file          data.lapse_table()                  lapse_table.csv
crd_rate_file             data.crd_rate_table()               crd_rate_table.csv
========================  ==================================  ==========================

There is no loan schedule file: the *échéancier* is computed here and checked.

No cells here but the labels and :func:`model_point`, which they read through, reads the
readers' DataFrames. Every other reads :mod:`~.ADE_FR_SEC.Data`'s vectors and arrays, one
element at a time: a model point's attribute at its position, ``data.entry_age()[idx]``,
decoded already into the number the formula needs; mortality and ITT inception at the
point's sex and the attained age less the arrays' first, and the CRD scale at that age,
``data.crd_rate_table_array()[x - first]``, each interpolated between the file's pivot ages
already; the ITT exits at the claim year and the lapse table at the policy year, each less
1; and the claims a point in force brings at its position and the claim duration. ``Data``'s
docstring lists them.

.. rubric:: Three clocks, and the loan's time points

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the contract, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0, 1, ..., proj_len() - 1``, where :func:`proj_len` counts the months from
the valuation date to the loan's last instalment. Row ``t`` is the same month for every
point, so the frames of a block line up and sum row by row. The premium falls at the
beginning of the month, and the instalment, the transitions and all benefit at its end.

``duration_mth(t)`` counts **policy months**, the months the contract has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init`
is read from the model point — positive for a contract in force at the valuation date, 0
for one issued at it, ``-k`` for one issued ``k`` months later, at most ten years later. It
is the technical notes' ``t``. Everything contractual reads it: the completed policy years
``duration(t) = duration_mth(t) // 12``, the 1-based ``policy_year(t)`` that keys the lapse
table, the attained age ``age(t) = age_at_entry() + duration(t)`` that mortality, ITT
inception, the CRD tariff and the three cover ends are read at, and the anniversaries the
CRD premium is struck on.

``z``, the **claim duration**, is a third clock, 1-based, and the ITT exits read it and
nothing else. Cohort ``z`` at the start of month ``t`` holds the claims that incepted at the
end of month ``t - z``, and month ``t`` is their ``z``-th payment.

The loan is on none of the three. :func:`crd` takes a **time point**, ``k`` instalments
after adhesion, the technical notes' own index, with ``crd(0) = capital_initial`` and
``crd(T) = 0``. The loan and the contract start together, so month ``t`` opens on
``crd(duration_mth(t))`` and closes on ``crd(duration_mth(t) + 1)``, and no formula passes
it ``t``. The notes carry the state probabilities at the same time points, ``l_h(k)``,
``l_itt(k, z)`` and ``l_ipt(k)`` with ``l_h(0) = 1``, so :func:`pols_healthy` ``(t)`` is
their ``l_h`` at ``k = duration_mth(t)`` and :func:`pols_itt_dur` ``(t, z)`` their
``l_itt``. That is deliberate: every cash flow on a :func:`result_cf` row is then weighted
by a state count on the same row. The notes' end-of-month quantities are published too, the
values at ``k + 1``, as :func:`pols_healthy_close`, :func:`pols_itt_close` and
:func:`pols_ipt_close`, so the worked-example table can be read off directly.

Two inputs read the valuation clock instead, for every point alike: expense inflation,
``inflation_factor(t) = (1 + inflation_rate) ** (t // 12)``, stepping on each anniversary of
the valuation date, so that the expense loads are in the euros of that date; and the
discount factor, :func:`disc_factor`, to the end of month ``t`` from the valuation date.

On a point issued at ``t = 0`` the clocks coincide and this model computes what
:mod:`~.ADE_FR_S` computes: every cells the two share agrees at every argument
:mod:`~.ADE_FR_S` evaluates in its sweep, but for the two whose meaning changed —
``pols_if_init``, now the count already in force at the valuation date, and
``model_point``, a row of another table. ``tests/test_model_conventions_fr.py`` asserts it
cells by cells.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``, the lives in health, in ITT and in IPT
payment together: ``pols_if_at(t, BEF_DECR)``, the count carried in from ``t - 1``
(``BEF_NB``) plus the month's new business, :func:`pols_new_biz`, before the month's
transitions. New business enters healthy, in its issue month, and only on an empty book, so
``BEF_NB`` is ``pols_if(t)`` less :func:`pols_new_biz` exactly. A point in force at the
valuation date opens with :func:`pols_if_init`, its ``policy_count``, shared between the
three states by its opening state; one issued at or after the valuation date opens with
none, and takes its ``policy_count`` as new business in its issue month.
:mod:`~.ADE_FR_S`'s two timings are kept, ``BEF_DECR`` and ``AFT_DECR``, and ``BEF_NB`` is
the one running in force adds.

Each recursion opens at :func:`t_entry`, the first month on the books. Cover is
:func:`is_active`: outside it, before issue and from ``t = proj_len()`` on, every rate,
amount, count and flow is 0, and no table is read at a policy year or an age the contract
does not have. The claim cohorts and the IPT population alone run on, one month: before any
transfer, at ``t = proj_len()``, they are what the loan's last month closes on.

The three populations are three chains, :func:`pols_healthy`, :func:`pols_itt_dur_raw` and
:func:`pols_ipt_raw`, and each is one cells a month: a month is formed in the cells itself,
from its own value the month before, asked for first, where :mod:`~.ADE_FR_S` passes through
as many as four. The claims' chain runs down a diagonal, a claim one duration younger the
month before, back to the inception it began with. The chain of calls a cold cells sets off
is therefore no longer than the loan, 420 months at most, and a few cells more; a compiled
model runs it on the C stack.

.. rubric:: The opening state

A point in force carries, beside its count, the state :mod:`~.ADE_FR_S` carries into the
month it is valued at, measured at the valuation instant, the start of month 0, before any
month-0 event, the recoveries of month -1 already returned to health:

* :func:`pols_healthy_init`, the healthy share of the count, a life sick but still inside
  its *franchise* among them, as the inception basis counts it;
* the claim cohorts, :func:`pols_itt_dur_init`, the share in ITT payment at each claim
  duration ``z``, read from a sparse companion, ``inforce_cohorts_sec.csv``, keyed
  ``(point_id, z)``. A point's vector is as long as its months in force, up to the 1 095-day
  cap;
* :func:`pols_ipt_init`, the share in IPT payment, one number: IPT has no recovery and its
  mortality reads the attained age, so nothing asks how long it has run.

Each is history, read from the inputs, never recomputed from a Reference or a table, which
is an assumption from the valuation date on: a termination basis changed at the valuation
date reaches back over no recovery already made. The shares are count-free, so
``policy_count`` is the one weight on every flow; they are of one count, so they come to 1,
which ``Data`` checks.

Nothing else is history. The level premium is a rate on the capital borrowed, both fixed at
adhesion; the CRD premium is a scale on the loan's balance, which the model never revises
**[std]** and reads at today's attained age, never at an earlier one; and the loan is a
closed form of its capital, rate and term.

On a point valued on the very anniversary its ITT/IPT cover ends, the claims are still in
payment at the valuation instant, and their move into health is month 0's first event.

.. rubric:: Codes

What :mod:`~.ADE_FR_S` spells as text, a timing or a kind, is here an int Reference named as
the text it replaces, so that every cells takes and returns C numbers. A call site reads as
it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, DEATH)``.

=============  =====  ==============================================================
Reference      Value  Meaning
=============  =====  ==============================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
AFT_DECR       2      :func:`pols_if_at`: the end of the month, after its transitions
DEATH          0      :func:`claims`: the capital on death, out of the three states
PTIA           1      :func:`claims`: the capital on PTIA
ITT            2      :func:`claims`: the monthly ITT benefit
IPT            3      :func:`claims`: the monthly IPT benefit, or the IPT capital
LAPSE          4      :func:`claims`: the surrender value, nil
MATURITY       5      :func:`claims`: the maturity benefit, nil
ALL            6      :func:`claims` and :func:`pv_claims`: the six kinds' total
=============  =====  ==============================================================

A code a cells takes indexes that cells' cache, a C array of seven codes a month for
:func:`claims` and, of the same width, for :func:`pols_if_at`, so codes are numbered densely
from 0. Timings are numbered in the order of their instants within the month, as in every
SEC model; kinds in :func:`result_cf`'s order, the order :mod:`~.ADE_FR_S` adds them in its
total, and then ``ALL``, which is :mod:`~.ADE_FR_S`'s ``kind=None``. A code a cells does not
take raises, ``invalid timing`` or ``invalid kind``. They are References, not cells, so the
symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`,
:func:`premium_basis`, :func:`indemnity_basis` and :func:`ipt_benefit_basis`, and the
reports :func:`result_cf`, :func:`result_states` and :func:`result_pols` return Python
values, a table row, a column's own text and DataFrames, for a reader and for the comparison
with :mod:`~.ADE_FR_S`. No cells but these calls a label or a report: every other reads the
number ``Data`` decoded from the same column instead, the row of the sex, the flag of a
basis or the indemnity's ratio. So they stay Python when the model compiles, and every other
cells returns a C ``bint``, ``long long`` or ``double``. The five checks, :func:`check_crd`,
:func:`check_states`, :func:`check_pols_roll_fwd`, :func:`check_benefit_split` and
:func:`check_cover_end`, are reporting cells too, which no cells calls, and each compiles to
a ``bint``, a verdict over residual cells that compile.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for population counts, plural nouns
for cash flows, ``*_rate`` for annual rates and ``*_rate_mth`` for monthly ones,
``*_pp`` for per-policy amounts, ``claims(t, kind)`` with a ``kind`` in capitals.
What running in force adds is named as ``basiclife.BasicTerm_SE`` names it: ``duration_mth``
read from the model point, ``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB``
timing and ``is_active``. Each opening-state cells is the cells it opens with ``_init``
added. The technical notes use compact actuarial symbols and French terms of art instead,
on the policy month, their ``t``, which is ``duration_mth(t)`` here. The mapping is:

=========================  ==================================  ==========================
Notes symbol               Cells                               Meaning
=========================  ==================================  ==========================
(the model point row)      model_point()                       The selected model point
(none)                     point_id()                          Its label in the table
(none)                     sex_code()                          The sex's row of the tables
(none)                     is_prem_on_crd()                    Premium a rate on the CRD
(none)                     is_ipt_capital()                    IPT paid as one capital
(none)                     policy_count()                      Policies the point stands for
(none)                     duration_mth_init()                 Policy months at t = 0
entry_age                  age_at_entry()                      Age at adhesion
t                          duration_mth(t)                     Policy months at start of t
a                          age(t)                              Attained age in month t
y                          policy_year(t)                      Policy year containing t
(none)                     duration(t)                         Completed policy years
T = loan_term_months       loan_term_months()                  The loan's term from adhesion
(none)                     proj_len()                          Months from t = 0 to the term
(none)                     t_entry()                           The first month on the books
(none)                     is_active(t)                        Month t inside cover
i                          loan_rate_mth()                     Monthly loan rate, nominal/12
ech                        echeance()                          Level monthly instalment
(1 - (1+i)^(-n)) / i       loan_annuity(n)                     The same, for a rate near 0
crd(k)                     crd(k)                              Capital restant du at time k
(none)                     loan_interest_total()               T x ech - capital initial
Q                          quotite()                           Insured share of the loan
IR                         indemnity_ratio()                   1, or the income loss ratio
z                          (the duration argument)             Months since payment start
(none)                     itt_max_months()                    The 1 095-day cap, in months
(none)                     claim_dur_year(z)                   Duration year containing z
D(t)                       cover_deces(t)                      Deces guarantee in force
P(t)                       cover_ptia(t)                       PTIA guarantee in force
I(t)                       cover_itt(t)                        ITT/IPT guarantee in force
mort_rate(a)               mort_rate(t)                        Healthy-life annual mortality
q_h                        mort_rate_mth(t)                    The same, monthly
ptia_rate(a)               ptia_rate(t)                        PTIA annual incidence
q_ptia                     ptia_rate_mth(t)                    The same, monthly
itt_inception_rate(a)      itt_inception_rate(t)               Annual ITT payment inception
iota                       itt_inception_rate_mth(t)           The same, monthly
lapse_rate(y)              lapse_rate(t)                       Annual resiliation rate
(the table)                lapse_rate_base(t)                  Before the uplift
w                          lapse_rate_mth(t)                   The same, monthly
gap(y)                     prem_gap(t)                         Premium gap to the market
market_prem_pp(y)          market_prem_pp(t)                   The substitute's price
rho(z)                     itt_recovery_rate_mth(z)            Monthly ITT recovery
tau(z)                     itt_to_ipt_rate_mth(z)              Monthly ITT to IPT transition
q_s(z)                     itt_mort_rate_mth(z)                Monthly death in ITT
s_itt(z)                   itt_surv_step(z)                    Monthly ITT persistency
S(z)                       itt_surv(z)                         In ITT at duration z
(the supplementary sum)    itt_annuity_months()                Expected months paid
ipt_mort_factor x mort     mort_rate_ipt(t)                    Annual mortality in IPT
q_ipt                      mort_rate_ipt_mth(t)                The same, monthly
crd_rate(a)                crd_rate(t)                         CRD-basis annual premium rate
prem_pp(y)                 prem_pp(t)                          Monthly premium per policy
prem(t)                    premiums(t)                         Premium income
l_h at t = 0               pols_healthy_init()                 Healthy share of the count
l_itt(., z) at t = 0       pols_itt_dur_init(z)                Share in ITT at duration z
(none)                     itt_dur_init_max()                  Longest duration carried in
(none)                     itt_dur_live(t)                     Longest duration month t has
l_ipt at t = 0             pols_ipt_init()                     Share in IPT
(none)                     pols_states_init()                  The count the shares come to
l_h(t)                     pols_healthy(t)                     In healthy at start of t
l_h(t+1)                   pols_healthy_close(t)               In healthy at end of t
l_itt(t, z)                pols_itt_dur(t, z)                  In ITT at duration z
l_itt(t)                   pols_itt(t)                         Total in ITT at start of t
l_itt(t+1)                 pols_itt_close(t)                   Total in ITT at end of t
(before the transfer)      pols_itt_dur_raw(t, z)              l_itt(t, z), un-transferred
(before the transfer)      pols_itt_raw(t)                     l_itt(t), un-transferred
l_ipt(t)                   pols_ipt(t)                         In IPT at start of t
l_ipt(t+1)                 pols_ipt_close(t)                   In IPT at end of t
(before the transfer)      pols_ipt_raw(t)                     The same, un-transferred
(none)                     pols_if(t)                          healthy + ITT + IPT
(none)                     pols_if_at(t, timing)               BEF_NB / BEF_DECR / AFT_DECR
(none)                     pols_new_biz(t)                     Policies issued in month t
(none)                     pols_if_init()                      Policies in force at t = 0
dth_h(t)                   pols_death_healthy(t)               Deaths out of healthy
ptia_h(t)                  pols_ptia(t)                        PTIA claims out of healthy
lapses(t)                  pols_lapse(t)                       Resiliations out of healthy
n_itt(t)                   pols_itt_inception(t)               New ITT payment inceptions
h_stay(t)                  pols_healthy_stay(t)                Staying in healthy
rec_itt(t)                 pols_itt_recovery(t)                Recoveries back to healthy
trn_ipt(t)                 pols_itt_to_ipt(t)                  ITT to IPT transitions
dth_itt(t)                 pols_itt_death(t)                   Deaths in ITT
stay(t, .) summed          pols_itt_stay(t)                    ITT mass paid for month t
cap_itt(t)                 pols_itt_cap(t)                     Reaching the 1 095-day cap
ipt_share x cap_itt        pols_cap_to_ipt(t)                  Assessed into IPT at the cap
(1 - share) x cap_itt      pols_cap_return(t)                  Back to healthy at the cap
(none)                     pols_ipt_entry(t)                   All entrants to IPT
dth_ipt(t)                 pols_ipt_death(t)                   Deaths in IPT
ipt_stay(t)                pols_ipt_stay(t)                    Surviving in IPT
(the BOM transfer)         pols_itt_transfer(t)                ITT mass moved at cover end
(the BOM transfer)         pols_ipt_transfer(t)                IPT mass moved at cover end
(none)                     pols_ipt_capital(t)                 Leaving on the crd IPT basis
(none)                     pols_exit(t)                        All exits from the model
(none)                     pols_exit_cum(t)                    Cumulative exits before t
(none)                     pols_maturity(t)                    In force at loan expiry
crd(t+1) x Q               benefit_deces_pp(t)                 Deces / PTIA capital
ech x Q x IR               benefit_itt_pp()                    Monthly ITT / IPT amount
ben_deces(t)               claims(t, DEATH)                    Death benefit outgo
ben_ptia(t)                claims(t, PTIA)                     PTIA benefit outgo
ben_itt(t)                 claims(t, ITT)                      ITT benefit outgo
ben_ipt(t)                 claims(t, IPT)                      IPT benefit outgo
0                          claims(t, LAPSE)                    Surrender outgo; always zero
0                          claims(t, MATURITY)                 Maturity outgo; always zero
e_m(y), ec_m(y)            expense_maint, expense_claim        Expense levels p.a.
(none)                     inflation_factor(t)                 Expense inflation factor
expenses(t)                expenses(t)                         Maintenance + claim expense
liability_cf(t)            liability_cf(t)                     The notes' outgo-positive CF
net_cf(t)                  net_cf(t)                           The same, income positive
v(t)                       disc_factor(t)                      The notes' discount factor
(the month's benefits)     claims(t, ALL)                      The six kinds' total
(none)                     pv_premiums(), pv_claims(kind)      Present values in Checks
(none)                     result_pols()                       Counts by state and movement
=========================  ==================================  ==========================

Four names needed care.

The notes' ``ben_deces`` and ``ben_ptia`` are reached as ``claims(t, DEATH)`` and
``claims(t, PTIA)``, in English, because ``claims`` is the library's one benefit-outgo
cells and the ``kind`` argument names the column it produces. The French terms stay in
the prose, where they are the name of the thing.

``mort_rate`` is the **healthy-life** rate, because that is what ``mort_rate`` means in
every other model in this library. Mortality in claim is :func:`itt_mort_rate`, keyed by
claim duration, and mortality in IPT is :func:`mort_rate_ipt`, keyed by month. Three
mortality rates on two clocks, and the model never mixes them.

``t`` is the month from the valuation date, 0-based, and ``z`` the claim duration, running
``1 ... itt_max_months()``. Rates out of ``healthy`` take ``t`` and read the attained age or
the policy year of that month; rates out of ITT take ``z``. They are different clocks and
the model never mixes them.

:func:`crd` is on neither. It is a time-point cells: ``crd(k)`` is the balance at time
``k``, the *capital restant dû* after the ``k``-th instalment from adhesion. The balances a
month opens and closes on differ by that month's capital repayment — EUR 609.20 over the
first month on the anchor cell. The Décès and PTIA capital of month ``t`` is the **closing**
balance, ``crd(duration_mth(t) + 1)``, the instalment falling on the day of death being
deemed due, and whichever convention is chosen must be used everywhere.

.. rubric:: Four states, and why the model needs all of them

Healthy, ITT (*incapacité temporaire totale*), IPT (*invalidité permanente et totale*)
and dead, with *résiliation* and PTIA as further exits from healthy and **recovery
flowing back from ITT to healthy**::

        inception iota            recovery rho
   healthy ───────────────▶ ITT ───────────────▶ healthy
      │                      │  ╲ tau
      │ mortality q_h        │   ╲
      │ PTIA q_ptia          │    ▼
      │ resiliation w        │   IPT ──── q_ipt ───▶ dead
      ▼                      │            (no recovery)
   dead / claimed / lapsed   └──── q_s ───▶ dead

This is the ``income_protection`` / ``IP_UK_SEC`` three-state chassis with a fourth state
and one extra mechanism: **IPT has no recovery**. Once a life is assessed above the 66 %
*barème croisé* threshold the only exits are death and the guarantee's age limit, so the
IPT annuity can run to the end of the loan while the ITT one is capped at three years.
That asymmetry is what makes ``ipt_share_at_cap`` a first-order assumption.

.. rubric:: The in-claim population is two-dimensional, and the cap assesses it

ITT termination rates depend on how long the claim has already run — recovery falls
0.55 to 0.15 across the three duration years while the IPT transition rises 0.02 to 0.12
— so the model tracks ``l_itt(t, z)`` cohort by cohort. :mod:`~.ADE_FR_S` holds a month's
cohorts in a list, ``itt_cohorts_raw(t)`` before the transfer the cover's end makes and
``itt_cohorts(t)`` after it, which no compiled cells can return. Here each cohort is a cells
of its own: :func:`pols_itt_dur_raw` ``(t, z)`` is the first list's element at claim
duration ``z``, cached in an array of the months by the claim durations, and
:func:`pols_itt_dur` ``(t, z)`` the second's, the notes' two-dimensional object. The sums
over a month's cohorts run in ``z`` order to :func:`itt_dur_live`, the oldest claim the
month can hold, and each is :mod:`~.ADE_FR_S`'s to the last bit (:func:`pols_itt_raw`).

At ``z = itt_max_months()`` — 36 months, the sourced 1 095-day cap — the surviving cohort
is **assessed, not advanced**: ``ipt_share_at_cap`` of it passes to IPT and the rest
returns to healthy. If cohort 36 simply advanced to cohort 37 the ITT claim would run for
ever and IPT would never be fed from the cap. On the anchor cell that is 0.198077 of every
inception still in ITT at three years, of which 0.069327 consolidates.

.. rubric:: The guarantees end at different ages, and the premium does not

:func:`cover_deces`, :func:`cover_ptia` and :func:`cover_itt` are three separate
indicators because the three cover-end ages differ — 85, 70 and 70 on the anchor cell,
against a loan of 240 months. Collapsing Décès and PTIA into one decrement is
tempting, since they pay the identical capital, :func:`benefit_deces_pp`, and it is wrong: a
collapsed decrement either pays PTIA after 70 or stops paying death before 85.

At the first month where the ITT/IPT cover has ceased, any claim in payment is **moved**
into healthy at the beginning of the month, before any transition: :func:`pols_itt_transfer`
and :func:`pols_ipt_transfer` are that movement. Those lives are alive, still death
covered and still paying — deleting them instead would break the state identity and
destroy the death cover they still hold. The premium is *nivelé* and does **not** fall
when the cover shrinks: on the anchor cell that is 24 months x EUR 140.00 of premium
against death cover alone.

.. rubric:: Premiums come from healthy alone

:func:`premiums` is carried on :func:`pols_healthy` and never on :func:`pols_if`.
Premiums are waived in claim, so projecting income from lives in ITT or IPT overstates it
by the whole in-claim population. Symmetrically, the *résiliation* decrement applies to
healthy only: lapsing a life in claim silently cancels a claim in payment.
:func:`result_cf` publishes :func:`pols_healthy` beside :func:`pols_if` for exactly this
reason — the difference between the two columns is the population whose premiums are
waived.

.. rubric:: Benefit in arrears, and the month a claim starts

A claim incepting at the end of month ``t`` seeds cohort ``z = 1`` and receives its first
payment at the end of month ``t + 1``. So :func:`pols_itt_stay` — the cohorts already in
payment at the start of the month that survived it — is what the benefit is paid on, and
new inceptions are excluded. A life in ITT throughout month ``t`` is paid for that month
whether it then stays, passes to IPT at the cap, or returns to healthy, and
:func:`claims` ``(t, IPT)`` covers the lives that transitioned at end of month ``t``,
so the ITT to IPT move creates neither an unpaid month nor a doubled one.
:func:`check_benefit_split` asserts it.

.. rubric:: Two premium bases, two indemnity bases, two IPT benefit bases

All three are model point columns, not variants of the model.

``premium_basis``
    ``capital_initial`` is a level rate on the original capital; ``capital_restant_du``
    is a rate on the outstanding balance, re-read at each policy anniversary with the
    attained age, whichever ``t`` it falls on. **The "decreasing" premium does not
    decrease**: on the anchor cell's life it rises from EUR 125.33 in year 1 to EUR 164.03
    in year 10 before falling to EUR 31.65 in year 20, because the attained-age rate climbs
    faster than the CRD falls.

``indemnity_basis``
    ``forfaitaire`` pays the *échéance* outright; ``indemnitaire`` caps it at the actual
    income loss through ``income_loss_ratio``. It is the **same formula** with
    :func:`indemnity_ratio` below 1, never a second benefit expression that could drift
    from the *forfaitaire* leg.

``ipt_benefit_basis``
    ``echeance`` keeps IPT as a state paying monthly; ``crd`` makes it a single payment
    of the Décès capital, :func:`benefit_deces_pp`, after which the life leaves the model,
    exactly as a death does — so on that basis :func:`pols_ipt_close` is zero throughout,
    and a contract in force on it brings no IPT share.

:func:`quotite` scales the benefit **and** the premium, once each. Applying it to the CRD
and again to the benefit is invisible at ``quotite = 1.00``, which is why model point 3
carries 0.60.

.. rubric:: Discounting, which the rest of the library does not do

Every other model in this library projects **undiscounted** gross liability cash flows
and leaves discounting to the layer that consumes them. This one also carries
:func:`disc_factor`, :func:`pv_premiums`, :func:`pv_claims` and :func:`pv_expenses`,
because the notes' Checks quote present values over the full 240 months. They are a
**companion**, not part of the cash flow projection: no line of :func:`result_cf` is
discounted, and ``disc_rate`` is the notes' flat 2.5 % **[std]**, not a valuation basis. On
this clock they are values at the valuation date, of the months from it on.
A Solvabilité II best estimate discounts these same cash flows on the EIOPA risk-free
term structure.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda idx: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series.

    Row ``idx`` of this model's own table, which carries the in-force interface beside
    :mod:`~.ADE_FR_S`'s columns, for a reader who wants every column at once: a reporting
    cells (the Space docstring), which no projection cells reads.  Each attribute a formula
    reads has an accessor below, which reads its own ``Data`` vector instead.
    """
    return data.model_point_table().iloc[idx]                        # noqa: F821


def point_id():
    """The label of the selected model point, its ``point_id``, from ``Data.point_id``.

    ``Projection`` is indexed by position, ``idx``, as ``basiclife.BasicTerm_SC`` is; the
    label is what a reader finds in the table, so every refusal names it.
    """
    return int(data.point_id()[idx])                                 # noqa: F821


def policy_id():
    """The policy identifier of the selected model point, for reporting: a label no formula
    reads."""
    return model_point()["policy_id"]


def age_at_entry():
    """The age at adhesion of the insured head.

    One insurer computes age by difference of calendar years and two set the rate by age
    at adhesion, so the annual step in :func:`age` is a pure convention **[std]**.

    The age at adhesion, not at the valuation date: ``age(0)`` is the attained age then.
    :func:`proj_len` holds it from ``issue_age_min``, 18, to ``issue_age_max``, 64, the
    entry ages of the full guarantee set, "before the 65th birthday" [S1] [S13] [S6].
    """
    return int(data.entry_age()[idx])                                # noqa: F821


def sex():
    """M or F.  Tariffs are sex-rated except where an insurer is deliberately unisex.

    Occupation class and smoker status are **not** model point attributes.  They are real
    tariff drivers, but no public French table is graded by them and no rate card was
    retrieved, so a column the shipped tables cannot serve would produce model points
    that do not project.

    A reporting cells (the Space docstring), :mod:`~.ADE_FR_S`'s: the rates read the two
    tables by the sex's row, :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality and the inception arrays the point's ``sex`` selects, 0 for
    M and 1 for F, from ``Data.sex_code``."""
    return int(data.sex_code()[idx])                                 # noqa: F821


def capital_initial():
    """The original capital of the loan, in EUR: the amount borrowed, at adhesion.

    Not the balance at the valuation date, on a contract in force: that is
    ``crd(duration_mth_init())``, which the loan's own terms give.
    """
    return float(data.capital_initial()[idx])                        # noqa: F821


def loan_rate_annual():
    """The loan's *taux nominal annuel*.

    A French loan quotes a nominal annual rate whose monthly rate is nominal / 12, **not**
    ``(1 + nominal)^(1/12) - 1``.  Using the effective conversion changes the *echeance*,
    and therefore every benefit - see :func:`loan_rate_mth`.
    """
    return float(data.loan_rate_annual()[idx])                       # noqa: F821


def loan_rate_mth():
    """i: the monthly loan rate, ``loan_rate_annual / 12``.

    Nominal division, not an effective conversion.  This is the one place in the model
    where an annual rate is **not** converted with ``1 - (1 - r)^(1/12)``: that rule is
    for decrements, and a loan is not a decrement.
    """
    return loan_rate_annual() / 12.0


def loan_term_months():
    """T: the contractual term of the loan in months, over the sourced 1-35 year band.

    Counted from adhesion, so the last instalment falls at policy month ``T`` whenever the
    contract is valued, and all cover ends with it (:func:`proj_len`).  :func:`proj_len`
    holds it from ``loan_term_min``, 12, to ``loan_term_max``, 420 [S1] [S3] [S9].
    """
    return int(data.loan_term_months()[idx])                         # noqa: F821


def quotite():
    """Q: the share of the loan this head insures, ``0 < quotite <= 1``.

    It scales the benefit **and** the premium, once each.  Applying it to the CRD and
    again to the benefit is invisible at 1.00, so model point 3 carries 0.60.  ``Data``
    refuses a share outside the range, naming the point, where :mod:`~.ADE_FR_S` refuses it
    here.
    """
    return float(data.quotite()[idx])                                # noqa: F821


def premium_basis():
    """``capital_initial`` (a level rate) or ``capital_restant_du`` (a rate on the CRD).

    A reporting cells (the Space docstring), :mod:`~.ADE_FR_S`'s: :func:`prem_pp` branches
    on ``Data``'s decode of the same column instead, :func:`is_prem_on_crd`.
    """
    v = model_point()["premium_basis"]
    if v not in ("capital_initial", "capital_restant_du"):
        raise ValueError("invalid premium_basis")
    return v


def is_prem_on_crd():
    """Whether the premium is a rate on the balance owed, ``premium_basis`` being
    ``capital_restant_du``, from ``Data.is_prem_on_crd``, which refuses any basis but the
    two."""
    return bool(data.is_prem_on_crd()[idx])                          # noqa: F821


def premium_rate_annual():
    """The annual rate on the original capital, used on the ``capital_initial`` basis.

    0.84 % on the anchor cell **[std]**, calibrated so its present value matches the CRD
    scale over that cell.  On every other cell it is set so the margin on premium matches
    the anchor's 9.8 % **[std]**.  It is ignored on the CRD basis, where
    :func:`crd_rate` supplies the rate instead, and where the column may be blank: this is
    NaN there, and no formula asks for it.
    """
    return float(data.premium_rate_annual()[idx])                    # noqa: F821


def indemnity_basis():
    """``forfaitaire`` (the *echeance* outright) or ``indemnitaire`` (capped at the income
    loss).

    A reporting cells (the Space docstring), :mod:`~.ADE_FR_S`'s: :func:`indemnity_ratio`
    is ``Data``'s decode of the column and of ``income_loss_ratio`` together.
    """
    v = model_point()["indemnity_basis"]
    if v not in ("forfaitaire", "indemnitaire"):
        raise ValueError("invalid indemnity_basis")
    return v


def income_loss_ratio():
    """The *indemnitaire* cap as a fraction of the *echeance*; used on that basis only.

    Modeling it properly needs a distribution of employer sick pay and *prevoyance* cover
    across the book, which nothing retrieved supplies, so it is a **[std]** lever the
    model exposes rather than a value it invents.  At 1.00 the *indemnitaire* cell equals
    the *forfaitaire* cell, which is the honest base.  The column as it stands, NaN where a
    *forfaitaire* point leaves it blank, and read by no formula: :func:`indemnity_ratio` has
    it on the points it decides.
    """
    return float(data.income_loss_ratio()[idx])                      # noqa: F821


def indemnity_ratio():
    """IR: 1.0 on the *forfaitaire* basis, :func:`income_loss_ratio` otherwise.

    One ratio in one place, so *indemnitaire* is the same benefit formula with IR below 1
    and never a second expression that can drift from the *forfaitaire* leg.  From
    ``Data.indemnity_ratio``, which reads the point's basis and its ratio once.
    """
    return float(data.indemnity_ratio()[idx])                        # noqa: F821


def franchise_days():
    """The *franchise* (deferred period) in days, over the sourced 30/60/90/120/180 menu.

    Not a state: the inception basis is a **claim payment** inception rate specific to
    the *franchise*, so a spell that recovers inside the *franchise* never leaves
    ``healthy`` and a life sick but not yet in payment keeps paying premiums.  The
    *franchise* enters through :func:`franchise_factor` and nowhere else.  ``Data`` refuses
    one its table does not hold, naming the point, where :mod:`~.ADE_FR_S` refuses it here.
    """
    return int(data.franchise_days()[idx])                           # noqa: F821


def franchise_factor():
    """The multiplier on the inception rate for this *franchise*, from the table.

    1.60 / 1.25 / 1.00 / 0.85 / 0.65 for 30 / 60 / 90 / 120 / 180 days **[std]**; the
    inception table itself is written on the 90-day column, where the factor is 1.00.  From
    ``Data.franchise_factor``, the table's row of each point's :func:`franchise_days`.
    """
    return float(data.franchise_factor()[idx])                       # noqa: F821


def itt_max_days():
    """The contractual ITT duration cap in days; 1 095 across the sampled market.

    :func:`proj_len` refuses more than ``itt_max_days_max``, 1 095 [S1] [S11] [S12], and
    ``Data`` fewer than 16, which round to no month.
    """
    return int(data.itt_max_days()[idx])                             # noqa: F821


def itt_max_months():
    """The same cap in whole months, ``round(itt_max_days x 12 / 365.25)`` = 36.

    The number of ITT duration cohorts the model carries.  At this duration the surviving
    cohort is **assessed** against the 66 % *bareme croise* threshold rather than
    advanced - see :func:`pols_itt_cap`.  Rounded once, in ``Data.itt_max_months``, as
    :mod:`~.ADE_FR_S` rounds it, a half to the even month.
    """
    return int(data.itt_max_months()[idx])                           # noqa: F821


def ipt_benefit_basis():
    """``echeance`` (IPT is a state paying monthly) or ``crd`` (a single capital).

    On the ``crd`` basis IPT is not a state at all: the mass that would enter it instead
    triggers one payment of the Décès capital, :func:`benefit_deces_pp`, and leaves the
    model, exactly as a death does, so :func:`pols_ipt_close` is zero throughout.

    A reporting cells (the Space docstring), :mod:`~.ADE_FR_S`'s: the formulas branch on
    ``Data``'s decode of the same column instead, :func:`is_ipt_capital`.
    """
    v = model_point()["ipt_benefit_basis"]
    if v not in ("echeance", "crd"):
        raise ValueError("invalid ipt_benefit_basis")
    return v


def is_ipt_capital():
    """Whether IPT is paid as one capital, ``ipt_benefit_basis`` being ``crd``, and so is no
    state, from ``Data.is_ipt_capital``, which refuses any basis but the two."""
    return bool(data.is_ipt_capital()[idx])                          # noqa: F821


def deces_end_age():
    """The age at which the Décès guarantee ceases; 85 on the anchor cell."""
    return int(data.deces_end_age()[idx])                            # noqa: F821


def ptia_end_age():
    """The age at which the PTIA guarantee ceases; 70 on the anchor cell."""
    return int(data.ptia_end_age()[idx])                             # noqa: F821


def itt_ipt_end_age():
    """The age at which the ITT and IPT guarantees cease; 70 on the anchor cell.

    Lower than :func:`deces_end_age`, so a cover ends while the loan and the premium run
    on.  The published French claim-decline causes list "maximum cover age exceeded"
    among the commonest, which is this interaction seen from the claims register.
    """
    return int(data.itt_ipt_end_age()[idx])                          # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, in health and
    in claim together, before any month-0 event; any other point counts the policies it
    issues.  Either way the count enters the projection once: as :func:`pols_if_init` for
    the first, as :func:`pols_new_biz` in the issue month for the second.  It is the one
    weight on every flow, the opening state being shares of it, and the scale of the checks'
    tolerances.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), in health and in claim together, and 0 for one issued at
    or after it, whose policies enter through :func:`pols_new_biz` in the issue month
    instead, as in ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0,
    and ``pols_if(0)`` is the issued count, which is what :mod:`~.ADE_FR_S`'s
    ``pols_if_init`` is.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The contract's age in months at ``t = 0``, and the instalments the loan has paid by
    then: 18 for model point 13, 0 for a contract issued at the valuation date, and -13 for
    one to be issued 13 months after it, which ``Data`` admits up to ``future_horizon_mth``
    months ahead.  It is read as ``basiclife.BasicTerm_SE`` reads it, and is the one fact
    the policy clock takes from the model point: a contract may be valued in any month of
    its policy year.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def pols_healthy_init():
    """l_h at the valuation date, as a share of the count: the ``pols_healthy_init`` column.

    The lives in ``healthy`` at the start of month 0, before any month-0 event, the
    recoveries and the returns of month -1 already made, over the policies in force:
    :mod:`~.ADE_FR_S`'s ``pols_healthy_close`` of the month before over its ``pols_if``.  A
    life sick but still inside its *franchise* is one of them, since the inception basis is
    a claim payment one (:func:`franchise_days`).  With :func:`pols_itt_dur_init` and
    :func:`pols_ipt_init` it comes to 1, which ``Data`` checks.  History, read from the
    model point: :mod:`~.ADE_FR_S` would rebuild it from adhesion at today's rates.  1 on a
    point not yet in force, which is issued healthy, as ``Data`` requires.
    """
    return float(data.pols_healthy_init()[idx])                      # noqa: F821


def pols_itt_dur_init(z):
    """l_itt(., z) at the valuation date, as a share of the count.

    The lives in ITT payment at the start of month 0 whose claim is in its ``z``-th month of
    payment, over the policies in force: cohort 1 holds the claims that incepted at the end
    of month -1, first paid at the end of month 0, and cohort ``z`` those that incepted at
    the end of month ``-z``, after the exits of the ``z - 1`` months since.  Measured before
    any month-0 event: :mod:`~.ADE_FR_S`'s ``itt_cohorts_raw`` over its ``pols_if``.  An
    extract enters the claims it pays, each admitted already, and leaves
    ``claim_admission``, which scales what each is paid, at 1.00 (:func:`benefit_itt_pp`).

    History, read from the companion ``inforce_cohorts_sec.csv``, keyed ``(point_id, z)``,
    never recomputed from today's inception or termination rates.  The companion is sparse:
    a claim duration it holds no row for holds no lives, and this is 0.0 there, on a point
    not yet in force, and outside ``z = 1 ... itt_max_months()``.

    One element of ``Data.pols_itt_dur_init_array``, read after :func:`proj_len`, which
    refuses a point outside the contract, and one whose cap runs past the array, before any
    of its state is read; and on a point in force alone, so that a block of new business
    asks for no claims.
    """
    proj_len()
    if duration_mth_init() <= 0 or z < 1 or z > itt_max_months():
        return 0.0
    return float(data.pols_itt_dur_init_array()[idx, z])             # noqa: F821


def itt_dur_init_max():
    """The longest claim duration at which the point brings a claim in ITT payment, 0 where
    it brings none.

    From ``Data.itt_dur_init_max``, the companion's largest ``z`` for the point; 0 on a
    point not yet in force, for which the companion is not asked.  :func:`itt_dur_live`
    reads it.
    """
    if duration_mth_init() <= 0:
        return 0
    return int(data.itt_dur_init_max()[idx])                         # noqa: F821


def pols_ipt_init():
    """l_ipt at the valuation date, as a share of the count: the ``pols_ipt_init`` column.

    The lives in IPT payment at the start of month 0, before any month-0 event, over the
    policies in force: :mod:`~.ADE_FR_S`'s ``pols_ipt_raw`` over its ``pols_if``.  One
    share, not a vector by duration: IPT has no recovery and its mortality reads the
    attained age, so nothing asks how long it has run.  History, as the other two shares
    are.  0 on the ``crd`` IPT basis, where IPT is no state, and on a point not yet in
    force, as ``Data`` requires.
    """
    return float(data.pols_ipt_init()[idx])                          # noqa: F821


def pols_states_init():
    """The policies the opening state holds, over its three states.

    :func:`pols_if_init` times the sum of the shares, :func:`pols_healthy_init`,
    :func:`pols_itt_dur_init` over every claim duration and :func:`pols_ipt_init`.  The
    shares are of one count, so this is :func:`pols_if_init` but for the rounding of an
    extract that writes them to six decimals, which ``Data`` allows them, at half a
    millionth a share: it is what the projection opens on, and so what :func:`check_states`
    holds every later month to.  0 on a point not yet in force.
    """
    share = pols_healthy_init()
    for z in range(1, itt_max_months() + 1):
        share = share + pols_itt_dur_init(z)
    return pols_if_init() * (share + pols_ipt_init())


def proj_len():
    """The number of months from the valuation date to the loan's contractual expiry.

    ``loan_term_months() - duration_mth_init()``: 240 for the anchor cell issued at
    ``t = 0``, 222 for model point 13, the same cell in force 18 months, and the loan's term
    plus ``k`` for a contract issued ``k`` months after the valuation date.  The
    **exclusive end** of the frame: the projection runs ``t = 0 ... proj_len() - 1``, which
    is lifelib's ``for t in range(proj_len())``, and at time ``proj_len()`` the last
    instalment has been paid and ``crd`` is zero.  All cover and any claim in payment
    terminate at the loan's expiry with no value, so there is nothing after it.  This is
    what truncates the IPT annuity, which otherwise would have no natural end.

    These raise here, naming the point, rather than project nothing, a frame the contract
    does not have or numbers no contract can have, each checked in this order:

    * any point while a bound of the contract, ``issue_age_min``, ``issue_age_max``,
      ``loan_term_min``, ``loan_term_max`` or ``itt_max_days_max``, is not a whole number
      below ``2**53``, 0 or more: a NaN bound fails every comparison, and so refuses
      nothing;
    * a point whose age at adhesion is below ``issue_age_min``, 18, or above
      ``issue_age_max``, 64;
    * one whose loan runs for fewer months than ``loan_term_min``, 12, or more than
      ``loan_term_max``, 420;
    * one whose ITT cap is above ``itt_max_days_max``, 1 095 days, which sizes the claims,
      or is of more months than ``Data`` tables them for, ``Data.itt_dur_max``, 36, those of
      its own ``itt_max_days_max``, which moves with this one;
    * one whose loan outlives its death cover, which :mod:`~.ADE_FR_S` projects paying
      premiums for no cover at all;
    * one at or past the loan's expiry at the valuation date, ``duration_mth`` at or past
      :func:`loan_term_months`, which an in-force extract should not carry;
    * any point while a Reference is off its domain, which the message names.  NaN and the
      infinities are outside every one:

      - ``ptia_ratio`` and ``ipt_mort_factor``, 0 or more, factors on a probability;
      - ``ipt_share_at_cap``, from 0 to 1, the share of the capped claims assessed into IPT;
      - ``selection_load``, -1 or more, a loading on a rate, which below it is negative;
      - ``claim_admission``, from 0 to 1, the part of its benefit each claim the model holds
        is paid, 1.00 on an extract of admitted claims (:func:`benefit_itt_pp`);
      - ``market_prem_ratio``, above 0: :func:`prem_gap` reads a market premium of 0 or less
        as no gap, and its ``max`` a NaN as none;
      - ``lapse_beta``, 0 or more, below which a dearer contract would hold its borrowers;
        ``subst_acceptance``, from 0 to 1, a share of requests; and ``lapse_rate_max``, from
        0 to 1, the cap on a probability, which :func:`lapse_rate`'s ``min`` keeps where a
        NaN meets it;
      - ``expense_maint`` and ``expense_claim``, 0 or more, below which an expense is an
        income;
      - ``inflation_rate``, -1 or more, below which the charge changes sign every year;
      - ``disc_rate``, above -1, the least a power of ``1 + disc_rate`` has a value for.

    The rules read this Space's References, which ``Data`` cannot see, so they are checked
    here.  The bounds are the product's (``product-spec.md``), the contract the compiled
    model's caches are sized from (``spec_sec.py``).  Every report and every check reads
    this cells first, and so, through :func:`is_active`, do the three populations and every
    rate and amount of a month on the books, so no point outside them is projected.  Each
    check is a comparison no NaN passes, a finite bound written as the largest float,
    1.7976931348623157e308, and met by the Reference as a double, ``float()`` of it: beside
    a number in single precision numpy casts the bound itself to an infinity, which an
    infinite one is not past.  Each Reference is printed as the compiled model types it: one
    its own domain refuses through ``float()``, and a bound a point is past through
    ``int()``.
    """
    x = age_at_entry()
    n = loan_term_months()
    d = duration_mth_init()
    if not (issue_age_min >= 0 and issue_age_min < 9007199254740992.0  # noqa: F821
            and issue_age_min == issue_age_min // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: issue_age_min must be a whole number "
            f"below 2**53, 0 or more, not {float(issue_age_min)}")   # noqa: F821
    if not (issue_age_max >= 0 and issue_age_max < 9007199254740992.0  # noqa: F821
            and issue_age_max == issue_age_max // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: issue_age_max must be a whole number "
            f"below 2**53, 0 or more, not {float(issue_age_max)}")   # noqa: F821
    if not (loan_term_min >= 0 and loan_term_min < 9007199254740992.0  # noqa: F821
            and loan_term_min == loan_term_min // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: loan_term_min must be a whole number "
            f"below 2**53, 0 or more, not {float(loan_term_min)}")   # noqa: F821
    if not (loan_term_max >= 0 and loan_term_max < 9007199254740992.0  # noqa: F821
            and loan_term_max == loan_term_max // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: loan_term_max must be a whole number "
            f"below 2**53, 0 or more, not {float(loan_term_max)}")   # noqa: F821
    if not (itt_max_days_max >= 0                                    # noqa: F821
            and itt_max_days_max < 9007199254740992.0                # noqa: F821
            and itt_max_days_max == itt_max_days_max // 1):          # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: itt_max_days_max must be a whole number "
            f"below 2**53, 0 or more, not {float(itt_max_days_max)}")  # noqa: F821
    if x < issue_age_min:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the age at adhesion, {x}, is below "
            f"issue_age_min, {int(issue_age_min)}")                  # noqa: F821
    if x > issue_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the age at adhesion, {x}, is above "
            f"issue_age_max, {int(issue_age_max)}")                  # noqa: F821
    if n < loan_term_min:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the loan's term, {n} months, is below "
            f"loan_term_min, {int(loan_term_min)}")                  # noqa: F821
    if n > loan_term_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the loan's term, {n} months, is above "
            f"loan_term_max, {int(loan_term_max)}")                  # noqa: F821
    if itt_max_days() > itt_max_days_max:                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: itt_max_days, {itt_max_days()}, is above "
            f"itt_max_days_max, {int(itt_max_days_max)}")            # noqa: F821
    if itt_max_months() > data.itt_dur_max():                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: itt_max_days, {itt_max_days()}, is "
            f"{itt_max_months()} months, and Data tables the claims for "
            f"{data.itt_dur_max()}, those of its itt_max_days_max")  # noqa: F821
    if 12 * x + n > 12 * deces_end_age():
        raise ValueError(
            f"point_id {point_id()}: the loan runs to policy month {n}, past "
            f"the end of its death cover, policy month "
            f"{12 * (deces_end_age() - x)}")
    if d >= n:
        raise ValueError(
            f"point_id {point_id()}: duration_mth {d} is at or past the "
            f"loan's expiry, policy month {n}")
    if not (ptia_ratio >= 0.0                                        # noqa: F821
            and float(ptia_ratio) <= 1.7976931348623157e308):        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: ptia_ratio must be a finite number, 0 or "
            f"more, not {float(ptia_ratio)}")                        # noqa: F821
    if not (ipt_mort_factor >= 0.0                                   # noqa: F821
            and float(ipt_mort_factor) <= 1.7976931348623157e308):   # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: ipt_mort_factor must be a finite number, "
            f"0 or more, not {float(ipt_mort_factor)}")              # noqa: F821
    if not (ipt_share_at_cap >= 0.0 and ipt_share_at_cap <= 1.0):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: ipt_share_at_cap must be a number from 0 "
            f"to 1, not {float(ipt_share_at_cap)}")                  # noqa: F821
    if not (selection_load >= -1.0                                   # noqa: F821
            and float(selection_load) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: selection_load must be a finite number, "
            f"-1 or more, not {float(selection_load)}")              # noqa: F821
    if not (claim_admission >= 0.0 and claim_admission <= 1.0):      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: claim_admission must be a number from 0 "
            f"to 1, not {float(claim_admission)}")                   # noqa: F821
    if not (market_prem_ratio > 0.0                                  # noqa: F821
            and float(market_prem_ratio) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: market_prem_ratio must be a finite "
            f"number above 0, not {float(market_prem_ratio)}")       # noqa: F821
    if not (lapse_beta >= 0.0                                        # noqa: F821
            and float(lapse_beta) <= 1.7976931348623157e308):        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lapse_beta must be a finite number, 0 or "
            f"more, not {float(lapse_beta)}")                        # noqa: F821
    if not (subst_acceptance >= 0.0 and subst_acceptance <= 1.0):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: subst_acceptance must be a number from 0 "
            f"to 1, not {float(subst_acceptance)}")                  # noqa: F821
    if not (lapse_rate_max >= 0.0 and lapse_rate_max <= 1.0):        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lapse_rate_max must be a number from 0 "
            f"to 1, not {float(lapse_rate_max)}")                    # noqa: F821
    if not (expense_maint >= 0.0                                     # noqa: F821
            and float(expense_maint) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_maint must be a finite number, 0 "
            f"or more, not {float(expense_maint)}")                  # noqa: F821
    if not (expense_claim >= 0.0                                     # noqa: F821
            and float(expense_claim) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_claim must be a finite number, 0 "
            f"or more, not {float(expense_claim)}")                  # noqa: F821
    if not (inflation_rate >= -1.0                                   # noqa: F821
            and float(inflation_rate) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: inflation_rate must be a finite number, "
            f"-1 or more, not {float(inflation_rate)}")              # noqa: F821
    if not (disc_rate > -1.0                                         # noqa: F821
            and float(disc_rate) <= 1.7976931348623157e308):         # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: disc_rate must be a finite number above "
            f"-1, not {float(disc_rate)}")                           # noqa: F821
    return n - d


def t_entry():
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion over months: the healthy lives, the
    claim cohorts, the IPT population and the cumulative exits open there, from the opening
    state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: the contract issued, and its loan still running.

    ``t_entry() <= t < proj_len()``, on the policy clock
    ``0 <= duration_mth(t) < loan_term_months()``.  False before issue and from the loan's
    expiry on.  Outside cover every rate, amount, count and flow is 0 and every guarantee
    indicator 0, and no table is read at a policy year or an attained age the contract does
    not have.
    """
    return t_entry() <= t < proj_len()


def duration(t):
    """Completed policy years at the start of month t: ``duration_mth(t) // 12``.

    0-based, as ``duration`` is throughout lifelib: 0 through the first policy year.  It
    steps on the policy anniversary, whichever ``t`` that falls on.  Negative before issue,
    where nothing reads it.
    """
    return duration_mth(t) // 12


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from adhesion, and the two move together.  A closed form,
    where ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers,
    without a chain of calls as long as the frame.  Negative before issue.  It is the ``t``
    of the technical notes and of :mod:`~.ADE_FR_S`, and the loan's time point at the start
    of the month: ``duration_mth(t)`` instalments have been paid by then (:func:`crd`).
    """
    return duration_mth_init() + t


def policy_year(t):
    """y: the contractual policy year containing month t; 1 for the first twelve months.

    The 1-based label ``duration(t) + 1``, derived from the 0-based policy clock and never
    indexed by.  It is what the *résiliation* table is read on, and what the CRD premium's
    anniversaries are counted in.  Expense inflation, which :mod:`~.ADE_FR_S` keys on it,
    runs on the valuation clock here (:func:`inflation_factor`).
    """
    return duration(t) + 1


def age(t):
    """a: the attained age in the policy year containing month t.

    ``entry_age + duration(t)``, stepping on the policy anniversary, whichever ``t`` it
    falls on.  The annual step is a **[std]** convention: one sampled insurer computes age
    by difference of calendar years instead.
    """
    return age_at_entry() + duration(t)


# -- The loan spine ----------------------------------------------------------

def echeance():
    """The level monthly instalment, capital and interest.

    ``capital_initial x i / (1 - (1 + i)^(-T))``.  Computed, never read from a table: the
    whole product hangs off the *capital restant du*, and a pasted schedule cannot be
    checked.  EUR 1 109.1952 on the anchor cell.

    Below a monthly rate of 0.0001 it is the same instalment as
    ``capital_initial / loan_annuity(T)``.  There ``1 - (1 + i)^(-T)`` is the difference of
    two numbers near 1, and the smaller the rate the fewer digits it keeps: none at 0, where
    :mod:`~.ADE_FR_S` divides by 0.  An interest-free loan's instalment is its capital over
    its months.
    """
    i = loan_rate_mth()
    if i < 0.0001:
        return capital_initial() / loan_annuity(loan_term_months())
    return capital_initial() * i / (1.0 - (1.0 + i) ** (-loan_term_months()))


def loan_annuity(n):
    """The value of n instalments of 1, the first a month away, at the loan's own rate.

    ``v + v^2 + ... + v^n``, ``v = 1 / (1 + i)``, which :func:`echeance` and :func:`crd`
    otherwise write in closed form, ``(1 - (1 + i)^(-n)) / i``.  Below a monthly rate of
    0.0001, 0.12 % a year, they read this instead: every term is added, none subtracted, so
    it keeps its digits as the rate goes to 0, where it is ``n``.  Formed inline from the
    last instalment back, ``a = (a + 1) v`` each month, rather than by a recursion over
    ``n``, whose chain of calls would be as long as the loan.
    """
    v = 1.0 / (1.0 + loan_rate_mth())
    a = 0.0
    for _ in range(n):
        a = (a + 1.0) * v
    return a


def crd(k):
    """The *capital restant du* at **time k**: the balance after the k-th instalment.

    A time-point cells, not a month-index one, and already 0-based: ``k = 0`` is
    adhesion, so ``crd(0) = capital_initial``, and ``crd(T) = 0`` exactly at the last
    instalment.  ``ech x (1 - (1 + i)^(-(T - k))) / i``.  This is the sum insured for
    Décès and PTIA and the only thing linking the loan to the insurance.  ``k`` counts from
    adhesion whenever the contract is valued, so month ``t`` **opens** on
    ``crd(duration_mth(t))`` and **closes** on ``crd(duration_mth(t) + 1)``, never on
    ``crd(t)``.  The two differ by that month's capital repayment - EUR 609.20 over the
    first month on the anchor cell - and the benefit is written on the closing balance;
    whichever convention is chosen must be used everywhere.  :func:`check_crd` asserts the
    schedule against its own roll-forward.

    Below a monthly rate of 0.0001 it is ``ech x loan_annuity(T - k)``, the same balance
    without the difference that loses its digits, as :func:`echeance` is.
    """
    if k <= 0:
        return capital_initial()
    if k >= loan_term_months():
        return 0.0
    i = loan_rate_mth()
    if i < 0.0001:
        return echeance() * loan_annuity(loan_term_months() - k)
    return echeance() * (1.0 - (1.0 + i) ** (-(loan_term_months() - k))) / i


def loan_interest_total():
    """Total interest over the loan: ``T x ech - capital_initial``.

    EUR 66 206.85 on the anchor cell, against EUR 266 206.85 of instalments.  Nothing in
    the projection consumes it; it is the reader's check that the spine is the loan they
    think it is.
    """
    return loan_term_months() * echeance() - capital_initial()


def cover_deces(t):
    """D(t): 1 while the Décès guarantee is in force in month t, 0 after.

    ``age(t) < deces_end_age()``.  Separate from :func:`cover_ptia` because the two ages
    differ, even though the two guarantees pay the identical capital.  0 outside cover, and
    1 in every month inside it, since :func:`proj_len` refuses a loan that outlives its
    death cover.
    """
    return 1 if is_active(t) and age(t) < deces_end_age() else 0


def cover_ptia(t):
    """P(t): 1 while the PTIA guarantee is in force in month t, 0 after.

    Above :func:`ptia_end_age` the PTIA decrement switches off while Décès continues -
    which is the whole reason the two are modelled as separate decrements.  0 outside cover.
    """
    return 1 if is_active(t) and age(t) < ptia_end_age() else 0


def cover_itt(t):
    """I(t): 1 while the ITT and IPT guarantees are in force in month t, 0 after.

    At the first month where this is 0, all ITT and IPT mass moves into ``healthy`` at the
    beginning of the month and before any transition, inception stops, and the benefit
    stops - but the lives remain alive, death covered and premium paying.  See
    :func:`pols_itt_transfer`.  It is month 0 on a contract valued on that very anniversary.
    0 outside cover.
    """
    return 1 if is_active(t) and age(t) < itt_ipt_end_age() else 0


# -- Decrement rates ---------------------------------------------------------

def mort_rate(t):
    """The **healthy-life** annual mortality rate at the attained age.

    Read from ``mort_table.csv`` at the policy's sex, **linearly** interpolated between
    pivot ages and held flat outside them.  A **[std]** proxy: the homologated French
    tables for a non-annuity contract are TH 00-02 / TF 00-02 with the annexed *decalage
    d'age*, which are not redistributable, so the shipped values are shaped from INSEE
    population data.  Mortality in claim is :func:`itt_mort_rate` and mortality in IPT is
    :func:`mort_rate_ipt`; reading either out of this cells is the mistake the naming is
    there to prevent.  Zero outside cover, before the table is read.

    ``Data.mort_table_array`` holds the table interpolated already, at every attained age
    the contract admits, and this alone reads it, at the row of the sex and the age less the
    array's first.  An age outside the array, ``Data.rate_age_first`` to
    ``Data.rate_age_last``, 18 to 98, raises ``ValueError``, naming the point: one the
    contract admits only where a bound of :func:`proj_len` has been moved past them.
    """
    if not is_active(t):
        return 0.0
    s = sex_code()
    x = age(t)
    first = data.rate_age_first()                                    # noqa: F821
    if x < first or x > data.rate_age_last():                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: {data.mort_table_file} is "     # noqa: F821
            f"interpolated at attained ages {first} to "
            f"{data.rate_age_last()}, Data's rate_age_min to rate_age_max, "  # noqa: F821
            f"not at {x}")
    return float(data.mort_table_array()[s, x - first])              # noqa: F821


def mort_rate_mth(t):
    """q_h = 1 - (1 - mort_rate)^(1/12): the monthly healthy-life mortality **[std]**.

    The uniform-force conversion used for every decrement in this model.  It makes each
    monthly rate strictly below its annual rate and keeps the twelve monthly survival
    factors multiplying back to the annual one.  No retrieved source states a conversion
    convention for any French decrement.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def ptia_rate(t):
    """The annual PTIA incidence rate: ``ptia_ratio x mort_rate``, capped at 1.

    **No public French PTIA incidence rate exists.**  PTIA pays the same capital as Décès
    and is a subset of severe morbidity, so it is carried as a fixed fraction of the death
    rate **[std]**.  The ratio matters mainly through the different cover-end ages.

    The cap puts its bound second, ``min(q, 1.0)``, so that a missing input, a NaN, stays
    NaN, where ``min(1.0, q)`` would read it as 1; past 1 the monthly rate would be
    complex.
    """
    return min(ptia_ratio * mort_rate(t), 1.0)                       # noqa: F821


def ptia_rate_mth(t):
    """q_ptia = 1 - (1 - ptia_rate)^(1/12): the monthly PTIA incidence **[std]**."""
    return 1.0 - (1.0 - ptia_rate(t)) ** (1.0 / 12.0)


def itt_inception_rate(t):
    """The annual ITT **claim payment** inception rate out of ``healthy``.

    Read from ``itt_inception_table.csv`` at the policy's sex, linearly interpolated
    between pivot ages and held flat outside them, then scaled by
    :func:`franchise_factor` and by the anti-selection lever ``selection_load``.

    It is a claim *payment* inception rate specific to the *franchise* - which is what a
    real disability basis publishes per deferred period - so the *franchise* needs no
    state of its own.  Every value is **[std]**: nothing in the retrieved corpus gives a
    French ITT inception rate.

    The table rate is floored at 0 and the product capped at 1,
    ``min(max(r, 0.0) x franchise_factor x (1 + selection_load), 1.0)``, each bound
    second, so that a missing input, a NaN, stays NaN, where ``max(0.0, r)`` would read a
    blank table rate as no claim and ``min(1.0, q)`` a NaN factor as a certain one; past 1
    the monthly rate would be complex.  Zero outside cover, before the table is read.

    ``Data.itt_inception_table_array`` holds the table interpolated already, and this alone
    reads it, as :func:`mort_rate` reads its own, refusing an age the array does not hold.
    """
    if not is_active(t):
        return 0.0
    s = sex_code()
    x = age(t)
    first = data.rate_age_first()                                    # noqa: F821
    if x < first or x > data.rate_age_last():                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: {data.itt_inception_file} is "  # noqa: F821
            f"interpolated at attained ages {first} to "
            f"{data.rate_age_last()}, Data's rate_age_min to rate_age_max, "  # noqa: F821
            f"not at {x}")
    r = float(data.itt_inception_table_array()[s, x - first])        # noqa: F821
    return min(max(r, 0.0) * franchise_factor()
               * (1.0 + selection_load), 1.0)                       # noqa: F821


def itt_inception_rate_mth(t):
    """iota = 1 - (1 - itt_inception_rate)^(1/12): the monthly inception rate **[std]**.

    The rate itself, before the guarantee indicator.  The notes' ``i_rate = iota x I(t)``
    is applied in :func:`pols_itt_inception`, so this cells stays a pure basis rate.
    """
    return 1.0 - (1.0 - itt_inception_rate(t)) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The table annual *résiliation* rate in month t, before any substitution uplift.

    4 % in year 1, 12 % in years 2 and 3, 10 %, then a 7 % ultimate; policy years beyond
    the table take its last row.  Materially higher than a classic protection lapse
    because the cover does not stop, it moves.  The whole table is **[std]**: the
    published French series are counts of substitution *requests*, not lapse rates.

    The year is the contract's own, :func:`policy_year`, so a contract in force reads the
    year it has reached and not the first.  Zero outside cover, before the table is read.
    ``Data.lapse_table_array`` holds the table, year 1 first, and this alone reads it, at 1
    or more, the policy year of a month on the books, and at ``Data.lapse_last_year`` from
    there on.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y - 1])                    # noqa: F821


def market_prem_pp(t):
    """The price of an equivalent contract in the substitution market **[std]**.

    ``market_prem_ratio x prem_pp(t)``, so the base run has the book priced at the market
    and :func:`prem_gap` is zero.  It is a scenario input rather than a projection: the
    published French tariff series show bank group prices falling 14 %-30 % across the age
    range over four years while medically-selected alternatives moved between -40 % and
    +16 %, so a book written at an older tariff faces a two-digit gap without doing
    anything, and this is the lever that expresses it.
    """
    return market_prem_ratio * prem_pp(t)                            # noqa: F821


def prem_gap(t):
    """gap(y) = max(0, prem_pp / market_prem_pp - 1): the premium gap driving substitution.

    Zero in the base run.  Only a *positive* gap matters - a borrower paying less than the
    market has no reason to move.  The floor is written with the gap first, where
    :mod:`~.ADE_FR_S` writes the 0, so that a gap that is not a number stays one.
    """
    m = market_prem_pp(t)
    if m <= 0.0:
        return 0.0
    return max(prem_pp(t) / m - 1.0, 0.0)


def lapse_rate(t):
    """w_a(y): the **annual** *résiliation* rate out of ``healthy`` in month t.

    ``min(lapse_rate_base x (1 + lapse_beta x subst_acceptance x gap), lapse_rate_max)``.
    The dynamic uplift is a **[std]** construction, not a calibration, and it is off in
    the base run because :func:`prem_gap` is zero there.  ``subst_acceptance`` multiplies
    the **uplift** rather than the whole rate: lenders accept 88 %-90 % of substitution
    requests through banking networks, and refused requests remain in force, so only the
    substitution-driven increment is exposed to acceptance.

    Applied to ``healthy`` only.  Lives in ITT or IPT never lapse **[std]**: their
    premiums are waived and the benefit is in payment.

    The bound is written second, where :mod:`~.ADE_FR_S` writes it first: an uplift past the
    largest float on a year the table rates at 0 is not a number, which a bound written
    first would read as ``lapse_rate_max``.  It is handed back as a float, whatever it is
    set to, as the compiled model holds it.
    """
    uplift = 1.0 + lapse_beta * subst_acceptance * prem_gap(t)       # noqa: F821
    return min(lapse_rate_base(t) * uplift, float(lapse_rate_max))   # noqa: F821


def lapse_rate_mth(t):
    """w = 1 - (1 - lapse_rate)^(1/12): the monthly *résiliation* rate **[std]**."""
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def claim_dur_year(z):
    """The claim duration year containing claim month z: ``(z - 1) // 12 + 1``.

    Duration years beyond the termination table take its last row, which is the shipped
    table's third year - the year the 1 095-day cap falls in.  A claim's months count from
    1, and one below raises ``ValueError``, naming the point, where :mod:`~.ADE_FR_S`'s
    lookup of the rates raises ``KeyError``.
    """
    if z < 1:
        raise ValueError(f"point_id {point_id()}: the months of a claim count from 1, "
                         f"and {z} is none")
    return min((z - 1) // 12 + 1, data.itt_termination_last_year())  # noqa: F821


def itt_recovery_rate(z):
    """rho_a(z): the annual recovery rate out of ITT at claim duration z months.

    0.55 / 0.30 / 0.15 by duration year **[std]**.  Short claims mostly recover and long
    claims mostly consolidate; the declining gradient is why the in-claim population needs
    a duration dimension at all.
    """
    y = claim_dur_year(z)
    return float(data.itt_recovery_rate_array()[y - 1])              # noqa: F821


def itt_recovery_rate_mth(z):
    """rho(z) = 1 - (1 - rho_a)^(1/12): the monthly recovery rate **[std]**."""
    return 1.0 - (1.0 - itt_recovery_rate(z)) ** (1.0 / 12.0)


def itt_to_ipt_rate(z):
    """tau_a(z): the annual ITT to IPT transition rate at claim duration z months.

    0.02 / 0.06 / 0.12 by duration year **[std]**, rising as recovery falls: the longer a
    claim runs the likelier the medical assessment clears the 66 % *bareme croise*
    threshold.
    """
    y = claim_dur_year(z)
    return float(data.itt_to_ipt_rate_array()[y - 1])                # noqa: F821


def itt_to_ipt_rate_mth(z):
    """tau(z) = 1 - (1 - tau_a)^(1/12): the monthly IPT transition rate **[std]**."""
    return 1.0 - (1.0 - itt_to_ipt_rate(z)) ** (1.0 / 12.0)


def itt_mort_rate(z):
    """q_s_a(z): the annual mortality of a life in ITT at claim duration z months.

    0.02 / 0.03 / 0.04 by duration year **[std]**.  Claimant mortality above healthy-life
    mortality is universal in disability experience; these values have no French anchor.
    """
    y = claim_dur_year(z)
    return float(data.itt_mort_rate_array()[y - 1])                  # noqa: F821


def itt_mort_rate_mth(z):
    """q_s(z) = 1 - (1 - q_s_a)^(1/12): the monthly death-in-ITT rate **[std]**."""
    return 1.0 - (1.0 - itt_mort_rate(z)) ** (1.0 / 12.0)


def itt_surv_step(z):
    """s_itt(z) = (1 - rho)(1 - tau)(1 - q_s): monthly ITT persistency at duration z.

    Recovery first, then transition to IPT among the non-recovered, then death among the
    rest - the notes' processing order out of ITT **[std]**.  What :func:`pols_itt_dur_raw`
    ages a claim by and :func:`pols_itt_stay` pays it on, the element of
    :mod:`~.ADE_FR_S`'s ``itt_rate_vectors()[3]`` at claim duration ``z``, the same product
    in the same order.
    """
    return ((1.0 - itt_recovery_rate_mth(z))
            * (1.0 - itt_to_ipt_rate_mth(z))
            * (1.0 - itt_mort_rate_mth(z)))


def itt_surv(z):
    """S(z): the probability a claim incepting at duration 0 is still in ITT at month z.

    The survival column of the disabled-life annuity, and the notes' supplementary table:
    0.932478 at ``z = 1``, 0.432180 at 12, 0.275843 at 24 and 0.198077 at the 36-month
    cap, where 35 % of it consolidates into IPT.
    """
    if z <= 0:
        return 1.0
    return itt_surv(z - 1) * itt_surv_step(z)


def itt_annuity_months():
    """The expected number of months of ITT benefit per inception, ``sum of S(z)``.

    14.721231 on the anchor cell's basis.  A companion to the projection rather than part
    of it: it is the object a claims-in-payment reserve for a fresh ITT claim is quoted
    as, before the cap assessment feeds IPT.  :mod:`~.ADE_FR_S`'s ``sum`` over the claim
    durations to the cap, in their order, written out as :func:`pols_itt_raw` writes its
    own, to the last bit.
    """
    f = 0.0
    c = 0.0
    for z in range(1, itt_max_months() + 1):
        x = itt_surv(z)
        s = f + x
        if abs(f) >= abs(x):
            c = c + ((f - s) + x)
        else:
            c = c + ((x - s) + f)
        f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def itt_benefit_per_inception():
    """The expected ITT benefit per inception: ``benefit_itt_pp x itt_annuity_months``.

    EUR 16 328.72 on the anchor cell.  It excludes everything that follows the cap - the
    IPT annuity the 35 % share buys is a separate and much larger liability.
    """
    return benefit_itt_pp() * itt_annuity_months()


def mort_rate_ipt(t):
    """The annual mortality of a life in IPT: ``ipt_mort_factor x mort_rate``, capped at 1.

    A third mortality rate, on the policy-month clock rather than the claim-duration one.
    The x3.0 factor is **[std]** and has no French anchor.  The cap puts its bound second,
    ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN, where ``min(1.0, q)``
    would read it as 1.
    """
    return min(ipt_mort_factor * mort_rate(t), 1.0)                  # noqa: F821


def mort_rate_ipt_mth(t):
    """q_ipt = 1 - (1 - mort_rate_ipt)^(1/12): the monthly IPT mortality **[std]**."""
    return 1.0 - (1.0 - mort_rate_ipt(t)) ** (1.0 / 12.0)


# -- Premium -----------------------------------------------------------------

def crd_rate(t):
    """The annual premium rate on the CRD at the attained age, from ``crd_rate_table.csv``.

    Linearly interpolated between pivot ages and **held flat** outside them - so a life
    past the last pivot keeps the last rate rather than extrapolating into an
    unsupported one.  Used only when ``premium_basis = capital_restant_du``.  A tariff,
    not a decrement, and **[std]**: calibrated so its present value over the anchor cell
    matches the level 0.84 % scale to about 0.11 %.

    The model revises no premium, which one contract on this basis guarantees for the whole
    term [S2] and is **[std]** for the others, so a contract in force reads the scale it
    pays on now, at the attained age of each anniversary, the last before the valuation date
    among them, and carries no premium struck there (:func:`prem_pp`).  Zero outside cover,
    before the table is read.

    ``Data.crd_rate_table_array`` holds the scale interpolated already, and this alone reads
    it, as :func:`mort_rate` reads its own, refusing an age the array does not hold.
    """
    if not is_active(t):
        return 0.0
    x = age(t)
    first = data.rate_age_first()                                    # noqa: F821
    if x < first or x > data.rate_age_last():                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: {data.crd_rate_file} is "       # noqa: F821
            f"interpolated at attained ages {first} to "
            f"{data.rate_age_last()}, Data's rate_age_min to rate_age_max, "  # noqa: F821
            f"not at {x}")
    return float(data.crd_rate_table_array()[x - first])             # noqa: F821


def prem_pp(t):
    """The monthly premium per policy in force in the policy year containing month t.

    ``capital_initial``
        ``capital_initial x Q x premium_rate_annual / 12``, level for the whole term.

    ``capital_restant_du``
        ``crd(12 (y - 1)) x Q x crd_rate(a) / 12``, re-read at each policy anniversary
        on the CRD **at the anniversary**, not at the month.

    The premium is *nivelé* and does **not** fall when the PTIA or ITT/IPT guarantees
    cease.  And the "decreasing" premium does not decrease: on the anchor cell's life the
    CRD basis rises from EUR 125.33 in year 1 to EUR 164.03 in year 10 before falling to
    EUR 31.65 in year 20, because the attained-age rate climbs faster than the CRD falls.

    Neither basis carries anything from before the valuation date.  The first is a rate on
    the capital borrowed; the second is struck on the loan's balance at the last policy
    anniversary, ``12 (y - 1)`` instalments after adhesion, which the loan's terms give, and
    on the scale, which the model never revises **[std]**, at the age reached then, which is
    today's.  Zero outside cover.  The basis is :func:`is_prem_on_crd`, decoded from
    ``premium_basis``.
    """
    if not is_active(t):
        return 0.0
    if not is_prem_on_crd():
        return capital_initial() * quotite() * premium_rate_annual() / 12.0
    return crd(12 * (policy_year(t) - 1)) * quotite() * crd_rate(t) / 12.0


def premiums(t):
    """Premium income at the beginning of month t, an inflow.

    Carried on :func:`pols_healthy` and **never** on :func:`pols_if`.  Premiums are waived
    in claim, so projecting income from lives in ITT or IPT overstates it by the whole
    in-claim population - and it is easy to write by accident in a model that also tracks
    total lives in force.
    """
    return prem_pp(t) * pols_healthy(t)


# -- The four-state population -----------------------------------------------

def itt_dur_live(t):
    """The oldest claim, in months of payment, that can hold lives at the start of month t,
    before any cover-cessation transfer; 0 where none can.

    ``min(itt_max_months(), itt_dur_init_max() + t - t_entry())`` from :func:`t_entry` to
    ``t = proj_len()``, whose claims are what the loan's last month closes on.  A claim
    holds lives at month ``t`` only if it incepted since :func:`t_entry`,
    ``z <= t - t_entry()``, or was brought in and has aged ``t - t_entry()`` months since,
    ``z - (t - t_entry()) <= itt_dur_init_max()``.  And 0 before issue, past
    ``t = proj_len()``, and from the second month after the cover's end on, the claims
    having moved into ``healthy`` in the first and none having incepted since.

    Every claim past it is 0.0 exactly, so the sums of a month's claims stop at it and form
    no older one, and :func:`pols_itt_dur_raw` reads its bounds from it alone.  From that
    second month on it is 0.0 beside a count of lives that is not a number too, though an
    inception, that count times a cover of 0, is not a number there.  An uplift past the
    largest float on a year the table rates at 0 makes such a count (:func:`lapse_rate`),
    and :func:`net_cf` refuses every month on the books that has one.
    """
    if t < t_entry() or t > proj_len():
        return 0
    if t > t_entry() and not cover_itt(t - 1):
        return 0
    return min(itt_max_months(), itt_dur_init_max() + t - t_entry())


def pols_itt_dur_raw(t, z):
    """l_itt(t, z) **before** any cover-cessation transfer.

    The population in ITT payment at the start of month t with claim duration ``z`` months,
    for ``z = 1 ... itt_max_months()``: the element ``z - 1`` of :mod:`~.ADE_FR_S`'s list
    ``itt_cohorts_raw(t)``, one element a cells, which a compiled model can hold.  At
    :func:`t_entry` it is the opening state, :func:`pols_if_init` times the share of the
    claim duration, :func:`pols_itt_dur_init`: the claims a point in force carries, and 0 on
    one issued at or after the valuation date, which enters healthy.  Thereafter cohort 1 is
    the previous month's inceptions and every other cohort is the previous cohort survived
    one month - the cohort at ``itt_max_months()`` is **not** carried forward, because it is
    assessed at the cap instead.

    One cells a month, down a diagonal: a claim is aged from this cells' own value one month
    before at one duration less, back to the inception it began with, whose month the
    healthy count's chain forms.  :mod:`~.ADE_FR_S` passes through its second list there.

    Defined one step past the last projected month, at ``t = proj_len()``, so
    :func:`pols_itt_close` can read the closing state of the last month out of the same
    recursion that produces every other month.  0 at any claim duration that can hold no
    lives, one below 1 or past the cap among them, and in every month before issue and after
    that (:func:`itt_dur_live`).
    """
    if z < 1 or z > itt_dur_live(t):
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_itt_dur_init(z)
    if z == 1:
        return pols_itt_inception(t - 1)
    return pols_itt_dur_raw(t - 1, z - 1) * itt_surv_step(z - 1)


def pols_itt_raw(t):
    """l_itt(t) **before** any cover-cessation transfer: the claims of month t in all.

    :func:`pols_itt_dur_raw` summed over the claim durations.  :func:`pols_itt`,
    :func:`pols_itt_transfer` and :func:`pols_itt_close` are it, each in its own months, as
    their IPT counterparts are :func:`pols_ipt_raw`.

    :mod:`~.ADE_FR_S`'s ``sum`` of its month's list, in ``z`` order.  Python's ``sum`` of
    floats is compensated since Python 3.12: it carries the rounding error of each addition,
    Neumaier's way, and adds it back once at the end, where it is finite and not 0.  So the
    sum is written out as a loop, each addition as ``sum`` makes it: each claim is added
    with its rounding error carried, the larger of the two in size first, and the final
    test, ``abs(float(c)) <= 1.7976931348623157e308``, the largest double, is ``sum``'s test
    that the carried error is finite, false for an infinity or a NaN; ``float`` because
    numpy would cast that bound to an infinity beside a number in single precision, which a
    Reference given so makes of every sum it reaches in modelx.  The loop starts from
    ``0.0``, where ``sum`` starts from the int 0 and adds the first element plainly: the
    first compensated addition to ``0.0`` is that plain one, its error 0.  It stops at
    :func:`itt_dur_live`, past which every claim is 0.0, whose addition changes neither the
    sum nor its carried error.  So the total is :mod:`~.ADE_FR_S`'s float in every month,
    and each step is one IEEE operation in both engines, since nothing in the build lets the
    compiler reassociate or fuse a multiply and an add (``-ffp-contract=off``).
    """
    f = 0.0
    c = 0.0
    for z in range(1, itt_dur_live(t) + 1):
        x = pols_itt_dur_raw(t, z)
        s = f + x
        if abs(f) >= abs(x):
            c = c + ((f - s) + x)
        else:
            c = c + ((x - s) + f)
        f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pols_itt_dur(t, z):
    """l_itt(t, z): the population in ITT at the start of month t at claim duration z.

    :func:`pols_itt_dur_raw` while the ITT/IPT cover is in force; 0 once it has ceased - the
    mass has moved into ``healthy``, and :func:`pols_itt_transfer` is that movement - and
    outside cover, where :func:`cover_itt` is 0.  The element ``z - 1`` of
    :mod:`~.ADE_FR_S`'s list ``itt_cohorts(t)``, so the notes' two-dimensional object is
    addressable by name.  Out of range returns 0.0 rather than raising.

    The exits and the benefit are computed on this mass, and so are exactly zero from the
    cover-end month without any further gating.  Each of their sums asks :func:`cover_itt`
    once, for the month, and then reads the claims before the transfer, which are these.
    """
    if not cover_itt(t):
        return 0.0
    return pols_itt_dur_raw(t, z)


def pols_itt(t):
    """l_itt(t): the total population in ITT payment at the start of month t.

    :func:`pols_itt_raw` while the ITT/IPT cover is in force, and 0 once it has ceased and
    outside cover, where :func:`cover_itt` is 0.
    """
    if not cover_itt(t):
        return 0.0
    return pols_itt_raw(t)


def pols_itt_transfer(t):
    """The ITT mass moved into ``healthy`` at the beginning of month t, at cover end.

    Non-zero only in the first month where :func:`cover_itt` is 0 and a claim is still in
    payment: EUR-free, 0.009266 of a policy on the anchor cell at ``t = 216``.  The mass
    is **moved**, not deleted - those lives are alive, still death covered and still
    premium paying, and deleting them would break :func:`check_states` and destroy cover
    they still hold.  On a contract valued on that anniversary the month is month 0 and the
    mass its opening claims.  Zero outside cover.
    """
    if not is_active(t) or cover_itt(t):
        return 0.0
    return pols_itt_raw(t)


def pols_ipt_raw(t):
    """l_ipt(t) **before** any cover-cessation transfer.

    At :func:`t_entry` it is the opening state, :func:`pols_if_init` times
    :func:`pols_ipt_init`.  Thereafter it is the notes' ``l_ipt(t + 1)`` of the month
    before, :func:`pols_ipt_close`: the survivors plus the month's entrants.

    One cells a month: a month is formed here from this cells' own value the month before,
    asked for first, or from 0 where the cover had ceased by then and the lives had moved
    into ``healthy``.  :mod:`~.ADE_FR_S` passes through :func:`pols_ipt_close`,
    :func:`pols_ipt_stay` and :func:`pols_ipt` there, the same operations in the same order.

    Defined one step past the last projected month for the same reason as
    :func:`pols_itt_dur_raw`.  Zero before issue and after that, and zero throughout on the
    ``crd`` IPT basis.
    """
    if t < t_entry() or t > proj_len() or is_ipt_capital():
        return 0.0
    if t == t_entry():
        return pols_if_init() * pols_ipt_init()
    prev = pols_ipt_raw(t - 1) if cover_itt(t - 1) else 0.0
    return prev - prev * mort_rate_ipt_mth(t - 1) + pols_ipt_entry(t - 1)


def pols_ipt(t):
    """l_ipt(t): the population in IPT payment at the start of month t.

    Zero once the ITT/IPT cover has ceased, and zero throughout on the ``crd`` IPT
    benefit basis, where IPT is not a state at all.  Zero outside cover, where
    :func:`cover_itt` is 0.
    """
    if not cover_itt(t):
        return 0.0
    return pols_ipt_raw(t)


def pols_ipt_transfer(t):
    """The IPT mass moved into ``healthy`` at the beginning of month t, at cover end.

    0.013982 of a policy on the anchor cell at ``t = 216``.  An IPT annuitant whose
    guarantee has expired is not dead and has not lapsed: the annuity stops and the life
    resumes paying for the death cover it still holds.  On a contract valued on that
    anniversary the month is month 0 and the mass its opening IPT share.  Zero outside
    cover.
    """
    if not is_active(t) or cover_itt(t):
        return 0.0
    return pols_ipt_raw(t)


def pols_healthy(t):
    """l_h(t): the population in ``healthy`` at the start of month t.

    At :func:`t_entry` it is the opening state, :func:`pols_if_init` times
    :func:`pols_healthy_init`, plus the month's new business, :func:`pols_new_biz`, which
    enters healthy, one of the two being 0; then the previous month's closing healthy
    population, :func:`pols_healthy_close`.  To either is added anything the cover-cessation
    transfer moves in at the start of the month, month 0 included, where a contract is
    valued on the anniversary its ITT/IPT cover ends.

    One cells a month: a month is formed here from this cells' own value the month before,
    asked for first, less the four exits, plus the recoveries and the returns.
    :mod:`~.ADE_FR_S` passes through :func:`pols_healthy_close` and
    :func:`pols_healthy_stay` there, the same operations in the same order.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        h = pols_if_init() * pols_healthy_init() + pols_new_biz(t)
    else:
        h = pols_healthy(t - 1)
        h = (h - pols_death_healthy(t - 1) - pols_ptia(t - 1)
             - pols_lapse(t - 1) - pols_itt_inception(t - 1)
             + pols_itt_recovery(t - 1) + pols_cap_return(t - 1))
    return h + pols_itt_transfer(t) + pols_ipt_transfer(t)


def pols_death_healthy(t):
    """dth_h(t): deaths out of ``healthy`` at the end of month t.

    The notes' processing order out of ``healthy`` is **death, then PTIA, then
    *résiliation*, then ITT inception** among the survivors of each **[std]**.  The
    ordering is visible in the arithmetic: on the anchor cell
    ``claims(0, PTIA) / claims(0, DEATH)`` is 0.0998 rather than the ``ptia_ratio`` of
    0.10, the difference being the month of death exposure that precedes PTIA.
    """
    return pols_healthy(t) * mort_rate_mth(t)


def pols_ptia(t):
    """ptia_h(t): PTIA claims out of ``healthy`` at the end of month t.

    Taken from the survivors of mortality, and **zero once :func:`cover_ptia` is 0** while
    the death decrement continues.  PTIA is an acceleration of the same capital, never
    an addition to it: a life claiming PTIA leaves the model and cannot also die.
    """
    return pols_healthy(t) * (1.0 - mort_rate_mth(t)) * ptia_rate_mth(t) * cover_ptia(t)


def pols_lapse(t):
    """lapses(t): *résiliations* out of ``healthy`` at the end of month t.

    Taken from the survivors of mortality and PTIA.  Pays nothing: this contract has no
    surrender value at any time.  Applied to ``healthy`` only - applying it to ITT or IPT
    would silently cancel claims in payment.
    """
    return (pols_healthy(t) * (1.0 - mort_rate_mth(t))
            * (1.0 - ptia_rate_mth(t) * cover_ptia(t)) * lapse_rate_mth(t))


def pols_itt_inception(t):
    """n_itt(t): new ITT claim-payment inceptions at the end of month t, seeding z = 1.

    Taken from the survivors of mortality, PTIA and *résiliation*, and gated by
    :func:`cover_itt` - the notes' ``i_rate = iota x I(t)``.  Each inception starts a new
    duration cohort and is **not** paid until the end of the following month.
    """
    return (pols_healthy(t) * (1.0 - mort_rate_mth(t))
            * (1.0 - ptia_rate_mth(t) * cover_ptia(t))
            * (1.0 - lapse_rate_mth(t))
            * itt_inception_rate_mth(t) * cover_itt(t))


def pols_healthy_stay(t):
    """h_stay(t): the population staying in ``healthy`` through month t.

    The opening population less the four exits, so the five add back to it exactly.
    """
    return (pols_healthy(t) - pols_death_healthy(t) - pols_ptia(t)
            - pols_lapse(t) - pols_itt_inception(t))


def pols_itt_recovery(t):
    """rec_itt(t): recoveries out of ITT at the end of month t, back to ``healthy``.

    ``sum over z of l_itt(t, z) rho(z)``.  Recovered lives re-enter ``healthy`` and are
    again exposed to inception **[std]**.  A same-cause recurrence would contractually
    restart payment with no new *franchise*; returning them to the standard inception
    basis ignores that and understates re-inception at short horizons.

    :mod:`~.ADE_FR_S`'s ``sum`` over the claims that hold lives, in ``z`` order, those that
    hold none left out, as its generator leaves them out, so that a rate no life meets
    reaches no total: compensated, written out as :func:`pols_itt_raw` writes its own, to
    the last bit, and 0.0 where no claim holds a life, where ``sum`` of nothing is the int
    0.  The rate is one through each claim year (:func:`claim_dur_year`), so it is read in
    the year's first month, ``z % 12 == 1``, and held to its last: a performance shape, as
    :mod:`~.ADE_FR_S`'s ``itt_rate_vectors``, which builds the rates once in lists, is.
    """
    if not cover_itt(t):
        return 0.0
    f = 0.0
    c = 0.0
    r = 0.0
    for z in range(1, itt_dur_live(t) + 1):
        if z % 12 == 1:
            r = itt_recovery_rate_mth(z)
        a = pols_itt_dur_raw(t, z)
        if a != 0.0:
            x = a * r
            s = f + x
            if abs(f) >= abs(x):
                c = c + ((f - s) + x)
            else:
                c = c + ((x - s) + f)
            f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pols_itt_to_ipt(t):
    """trn_ipt(t): ITT claims consolidating into IPT at the end of month t.

    ``sum over z of l_itt(t, z) (1 - rho(z)) tau(z)`` - recovery first, then transition
    among the non-recovered.  These lives are paid for month t as ITT and enter IPT at the
    end of it, so the move creates neither an unpaid month nor a doubled one.  Each term is
    :mod:`~.ADE_FR_S`'s product in its order, summed as :func:`pols_itt_recovery` sums.
    """
    if not cover_itt(t):
        return 0.0
    f = 0.0
    c = 0.0
    r = 0.0
    q = 0.0
    for z in range(1, itt_dur_live(t) + 1):
        if z % 12 == 1:
            r = itt_recovery_rate_mth(z)
            q = itt_to_ipt_rate_mth(z)
        a = pols_itt_dur_raw(t, z)
        if a != 0.0:
            x = a * (1.0 - r) * q
            s = f + x
            if abs(f) >= abs(x):
                c = c + ((f - s) + x)
            else:
                c = c + ((x - s) + f)
            f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pols_itt_death(t):
    """dth_itt(t): deaths in ITT at the end of month t.

    ``sum over z of l_itt(t, z) (1 - rho)(1 - tau) q_s``, the last of the three
    competing exits.  They carry the Décès benefit like any other death.  Each term is
    :mod:`~.ADE_FR_S`'s product in its order, summed as :func:`pols_itt_recovery` sums.
    """
    if not cover_itt(t):
        return 0.0
    f = 0.0
    c = 0.0
    r = 0.0
    q = 0.0
    d = 0.0
    for z in range(1, itt_dur_live(t) + 1):
        if z % 12 == 1:
            r = itt_recovery_rate_mth(z)
            q = itt_to_ipt_rate_mth(z)
            d = itt_mort_rate_mth(z)
        a = pols_itt_dur_raw(t, z)
        if a != 0.0:
            x = a * (1.0 - r) * (1.0 - q) * d
            s = f + x
            if abs(f) >= abs(x):
                c = c + ((f - s) + x)
            else:
                c = c + ((x - s) + f)
            f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pols_itt_stay(t):
    """The ITT mass that was in payment throughout month t: ``sum over z of l_itt s_itt``.

    What the ITT benefit is paid on.  It includes the cohort reaching the cap - a life in
    ITT throughout the month is paid for it whether it then stays, consolidates or returns
    to ``healthy`` - and excludes the month's own inceptions, which are not paid until the
    following month.  Summed as :func:`pols_itt_recovery` sums.
    """
    if not cover_itt(t):
        return 0.0
    f = 0.0
    c = 0.0
    b = 0.0
    for z in range(1, itt_dur_live(t) + 1):
        if z % 12 == 1:
            b = itt_surv_step(z)
        a = pols_itt_dur_raw(t, z)
        if a != 0.0:
            x = a * b
            s = f + x
            if abs(f) >= abs(x):
                c = c + ((f - s) + x)
            else:
                c = c + ((x - s) + f)
            f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pols_itt_cap(t):
    """cap_itt(t): the ITT mass reaching the 1 095-day assessment at the end of month t.

    The cohort at ``itt_max_months()`` that survived the month.  It is **assessed**, not
    advanced: :func:`pols_cap_to_ipt` of it clears the 66 % *bareme croise* threshold and
    :func:`pols_cap_return` goes back to ``healthy``.  Letting it advance to a
    thirty-seventh cohort would run ITT claims for ever and starve IPT of the feed that
    dominates its liability.
    """
    n = itt_max_months()
    return pols_itt_dur(t, n) * itt_surv_step(n)


def pols_cap_to_ipt(t):
    """The share of the capped cohort assessed into IPT: ``ipt_share_at_cap x cap_itt``.

    0.35 **[std]**.  It stands in for the medical assessment against the 66 % threshold,
    and nothing public quantifies what fraction of three-year ITT claims clears it.  The
    liability is roughly linear in this number, because it converts a bounded three-year
    claim into an annuity that can run to the end of the loan.
    """
    return ipt_share_at_cap * pols_itt_cap(t)                        # noqa: F821


def pols_cap_return(t):
    """The share of the capped cohort returning to ``healthy``: ``(1 - share) x cap_itt``.

    0.65 **[std]**.  These lives are paid their ITT benefit for the month of the
    assessment and then resume paying premiums, which is why
    :func:`check_benefit_split` carries this term.
    """
    return (1.0 - ipt_share_at_cap) * pols_itt_cap(t)                # noqa: F821


def pols_ipt_entry(t):
    """All entrants to IPT at the end of month t: the transitions plus the cap share.

    On the ``crd`` IPT basis these lives do not enter a state at all - they take a single
    payment of the Décès capital and leave, which is :func:`pols_ipt_capital`.
    """
    return pols_itt_to_ipt(t) + pols_cap_to_ipt(t)


def pols_ipt_death(t):
    """dth_ipt(t): deaths in IPT at the end of month t.

    The only exit from IPT other than the guarantee's age limit - **there is no recovery
    from IPT**, which is what lets the IPT annuity run to the end of the loan while the
    ITT one is capped at three years.
    """
    return pols_ipt(t) * mort_rate_ipt_mth(t)


def pols_ipt_stay(t):
    """ipt_stay(t): the IPT population surviving month t."""
    return pols_ipt(t) - pols_ipt_death(t)


def pols_ipt_capital(t):
    """The mass leaving the model with an IPT capital, on the ``crd`` basis; else zero.

    On that basis IPT is not a state: the entrants take the Décès capital,
    :func:`benefit_deces_pp`, once and are gone, exactly as a death is.  The cells exists so
    that :func:`check_states` closes on both bases without a special case.
    """
    return pols_ipt_entry(t) if is_ipt_capital() else 0.0


def pols_healthy_close(t):
    """l_h(t + 1): the population in ``healthy`` at the **end** of month t.

    Those staying, plus the month's recoveries, plus the share of the capped cohort sent
    back.  This is the notes' own ``l_h(t + 1)``, the state at the time point the month
    closes on - 0.995344 at ``t = 0`` on the anchor cell - and it is :func:`pols_healthy`
    ``(t + 1)`` less anything the cover-cessation transfer moves in at the start of the next
    month.  :func:`pols_healthy` forms the same sum in its own cells, so that its chain is
    one cells a month.
    """
    return pols_healthy_stay(t) + pols_itt_recovery(t) + pols_cap_return(t)


def pols_itt_close(t):
    """l_itt(t + 1): the total population in ITT at the **end** of month t.

    :func:`pols_itt_raw` ``(t + 1)`` - the *next* month's un-transferred opening claims - so
    it travels through the cohort recursion rather than repeating its arithmetic.  That is
    what makes :func:`check_benefit_split` a real check rather than an identity: a
    mis-indexed duration shift moves this number and not the benefit.  Zero outside cover:
    the claims a contract in force opens with are the state month 0 opens on, and no month's
    close.
    """
    if not is_active(t):
        return 0.0
    return pols_itt_raw(t + 1)


def pols_ipt_close(t):
    """l_ipt(t + 1): the population in IPT at the **end** of month t.

    The survivors plus the month's entrants, what :func:`pols_ipt_raw` ``(t + 1)`` forms in
    its own cells.  Zero throughout on the ``crd`` IPT basis, and outside cover.
    """
    if not is_active(t):
        return 0.0
    if is_ipt_capital():
        return 0.0
    return pols_ipt_stay(t) + pols_ipt_entry(t)


def pols_if(t):
    """The number of policies in force at the start of month t: healthy + ITT + IPT.

    ``pols_if_at(t, BEF_DECR)``: the month's new business is in it and the month's
    transitions are not.  The weight on the maintenance expense, and the count a reader of
    :func:`result_cf` reconciles the rest of the row against.  It is **not** the weight on
    premium income, which comes from :func:`pols_healthy` alone because premiums are waived
    in claim.  Zero outside cover.
    """
    return pols_healthy(t) + pols_itt(t) + pols_ipt(t)


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        the count carried in from month t - 1, before month t's new business:
        :func:`pols_if` less :func:`pols_new_biz`, exactly, since new business
        enters only in the issue month, on an empty book.  At :func:`t_entry`
        on a point in force it is the opening population.

    ``BEF_DECR``
        the start of the month, before any transition; the same number as
        :func:`pols_if`.

    ``AFT_DECR``
        the end of the month, once deaths, PTIA claims, *résiliations* and
        any IPT capital have been taken.  Equal to ``BEF_NB`` at t + 1,
        which counts no new business of that month, everywhere but the last
        month, where it is zero, the loan having expired; and zero outside
        cover.

    These are int References, 0 to 2, named as the text :mod:`~.ADE_FR_S` spells (the Space
    docstring's *Codes*).  ``BEF_NB`` is the one timing running in force adds, as
    ``basiclife.BasicTerm_SE`` names it; the other two are :mod:`~.ADE_FR_S`'s, and any
    other raises.  The intermediate points of the other models have no single-population
    meaning here, because four states are moving at once; the ``pols_*`` cells expose them
    instead.
    """
    if timing == BEF_NB:                                             # noqa: F821
        return pols_if(t) - pols_new_biz(t)
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if(t)
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t) or duration_mth(t) >= loan_term_months() - 1:
            return 0.0
        return pols_if_at(t + 1, BEF_NB)                             # noqa: F821
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a contract
    issued at the valuation date, ``t = k`` for one issued ``k`` months later.  They enter
    healthy, and are exposed to that month's transitions.  A point already in force at the
    valuation date has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_exit(t):
    """The population leaving the model altogether at the end of month t.

    Deaths from all three states, PTIA claims, *résiliations*, and - on the ``crd`` IPT
    basis - the lives that took an IPT capital.  Inceptions, recoveries, IPT transitions
    and the cover-cessation transfer are **moves between states** and are absent, which
    is the point of running the identity on the whole policy count.
    """
    return (pols_death_healthy(t) + pols_ptia(t) + pols_lapse(t)
            + pols_itt_death(t) + pols_ipt_death(t) + pols_ipt_capital(t))


def pols_exit_cum(t):
    """Cumulative exits from the model from :func:`t_entry` to the start of month t.

    Zero at :func:`t_entry` and before it: the exits a contract in force made before the
    valuation date are counted nowhere, the opening state holding the policies left.
    """
    if t <= t_entry():
        return 0.0
    return pols_exit_cum(t - 1) + pols_exit(t - 1)


def pols_maturity(t):
    """The population still in force when the loan reaches its contractual expiry.

    Non-zero only in the loan's last month, ``duration_mth(t) = loan_term_months() - 1`` on
    the policy clock, the frame's last row, where all cover **and any claim in
    payment** terminate without value.  Not a decrement and not a benefit - but without
    it the last month appears to lose lives with no cause and
    :func:`check_pols_roll_fwd` would not close.
    """
    if duration_mth(t) != loan_term_months() - 1:
        return 0.0
    return pols_healthy_close(t) + pols_itt_close(t) + pols_ipt_close(t)


# -- Benefits, expenses and net cash flow ------------------------------------

def benefit_deces_pp(t):
    """The Décès and PTIA capital per policy in month t: the closing balance x quotite.

    ``crd(duration_mth(t) + 1) x quotite``.  The benefit falls at the **end** of month t, so
    it is written on that month's closing balance - the instalment falling on the day of
    death being deemed due - and the loan's time point there is one past the policy months
    completed at its start.  One expression for both guarantees, because they pay the
    identical amount - what separates them is :func:`cover_deces` against
    :func:`cover_ptia`, not the benefit.  Zero outside cover.
    """
    return crd(duration_mth(t) + 1) * quotite() if is_active(t) else 0.0


def benefit_itt_pp():
    """The monthly ITT and IPT amount per policy: ``ech x Q x IR x claim_admission``.

    Level for the whole term, because the *échéance* it replaces is.  ``claim_admission``
    is 1.00 in the base run **[std]**: the model has no way to distinguish an admitted
    claim from a declined one, the only public French figures being portfolio decline
    rates by guarantee and contract type with no split between late notice, cover-age
    breach and medical dispute.

    It scales every claim the model holds in ITT or IPT, and so those a contract in force
    opens with, which an extract takes from a register of claims already admitted
    (:func:`pols_itt_dur_init`).  On an extract it therefore stays at 1.00, and a portfolio
    calibration carries the refusals to come in ``selection_load``
    (``products/assurance_emprunteur/model-sec.md``).
    """
    return echeance() * quotite() * indemnity_ratio() * claim_admission  # noqa: F821


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the six kinds' total.

    ``DEATH``
        :func:`benefit_deces_pp` on deaths from **all three states**, while
        :func:`cover_deces` holds.  A life dying in ITT or IPT is still a
        death claim.

    ``PTIA``
        :func:`benefit_deces_pp` on PTIA claims out of ``healthy``.  The same
        capital as death, on a decrement that switches off fifteen years
        earlier.

    ``ITT``
        ``ech x Q x IR`` on the mass in payment throughout the month,
        monthly in arrears.

    ``IPT``
        on the ``echeance`` basis, ``ech x Q x IR`` on the IPT survivors
        **plus the month's ITT to IPT transitions** - so a life moving at
        the end of month t is paid exactly once for it.  On the ``crd``
        basis, :func:`benefit_deces_pp` once on every entrant, after which
        they leave.

    ``LAPSE``, ``MATURITY``
        zero.  There is **no surrender value** at any time and **no
        maturity benefit**: *résiliation* and expiry both end the cover
        without payment.

    ``ALL``
        the six kinds' total, :mod:`~.ADE_FR_S`'s ``claims(t)``, whose
        ``kind=None`` adds them with Python's ``sum``, in this order.  The
        sum is written out as :func:`pols_itt_raw` writes its own, over the
        codes, which are numbered from 0 in that order, to the last bit.

    The two zero kinds are published rather than omitted so that the product facts are
    stated instead of inferred from a missing column.  The kinds are int References, 0 to 6,
    named as the text :mod:`~.ADE_FR_S` spells (the Space docstring's *Codes*), and any
    other raises.
    """
    if kind == DEATH:                                                # noqa: F821
        deaths = pols_death_healthy(t) + pols_itt_death(t) + pols_ipt_death(t)
        return benefit_deces_pp(t) * deaths * cover_deces(t)
    if kind == PTIA:                                                 # noqa: F821
        return benefit_deces_pp(t) * pols_ptia(t)
    if kind == ITT:                                                  # noqa: F821
        return benefit_itt_pp() * pols_itt_stay(t)
    if kind == IPT:                                                  # noqa: F821
        if not is_ipt_capital():
            return benefit_itt_pp() * (pols_ipt_stay(t) + pols_itt_to_ipt(t))
        return (benefit_deces_pp(t) * pols_ipt_capital(t)
                * claim_admission)                                   # noqa: F821
    if kind == LAPSE or kind == MATURITY:                            # noqa: F821
        return 0.0
    if kind == ALL:                                                  # noqa: F821
        f = 0.0
        c = 0.0
        for k in range(DEATH, MATURITY + 1):                         # noqa: F821
            x = claims(t, k)
            s = f + x
            if abs(f) >= abs(x):
                c = c + ((f - s) + x)
            else:
                c = c + ((x - s) + f)
            f = s
        if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
            f = f + c
        return f
    raise ValueError("invalid kind")


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the expense
    loads it inflates are in the euros of the valuation date, whatever the contract's age,
    and every point of a block inflates alike, stepping on each anniversary of the valuation
    date (USLIB-SEC-PLAN.md D7).  :mod:`~.ADE_FR_S` steps on policy anniversaries,
    ``(1 + pi)^(y - 1)``, which is how the notes write it; the step stays annual here and
    only its clock moves, so on a contract issued at ``t = 0`` the two are the same.

    The exponent is a whole number of years, so the power is real whatever the base.  Within
    the longest frame, 540 months, it passes the largest float only where ``inflation_rate``
    is above about 10,134,000 a year; there the cell raises Python's ``OverflowError`` in
    both engines, C's power giving an infinity where Python's raises
    (USLIB-SEC-PLAN.md §7.7, *Record — M22*).
    """
    base = 1.0 + float(inflation_rate)                               # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def expenses(t):
    """Maintenance and claim-management expense in month t **[std]**.

    EUR 30 per policy a year on every policy in force, plus EUR 250 a year on every claim
    in payment, both a twelfth at a time, in the euros of the valuation date, and both
    inflating at 1.8 % from it.  No French ADE expense study was retrieved; EUR 30 is about
    1.8 % of the anchor cell's annual premium, and the claim load reflects that an
    incapacity claim is medically managed while a death claim is not.
    """
    maint = expense_maint / 12.0 * inflation_factor(t) * pols_if(t)   # noqa: F821
    claim_mgmt = (expense_claim / 12.0 * inflation_factor(t)          # noqa: F821
                  * (pols_itt(t) + pols_ipt(t)))
    return maint + claim_mgmt


def liability_cf(t):
    """The notes' outgo-positive liability cash flow of month t.

    ``ben_deces + ben_ptia + ben_itt + ben_ipt + expenses - prem``, printed in exactly
    that orientation in the technical notes.  It is published verbatim so that the notes
    and the model can be compared line by line, and :func:`net_cf` is its negative.
    """
    return claims(t, ALL) + expenses(t) - premiums(t)                # noqa: F821


def net_cf(t):
    """The net cash flow of month t, **income positive**: ``-liability_cf(t)``.

    The library-wide sign convention.  Death, PTIA, *résiliation* and expiry generate no
    payment beyond what :func:`claims` carries: there is no surrender value and no
    maturity benefit.

    A month whose flow is not a finite number raises ``ValueError``, naming the point, the
    month and the three amounts.  Only an amount or a Reference next to the largest float
    makes one: past it a product is an infinity, in both engines and in :mod:`~.ADE_FR_S`,
    which carries it on without a word, and the difference of two is not a number.
    :func:`result_cf` asks for every month's flow, so no frame holds one.
    """
    net = -liability_cf(t)
    if net - net != 0.0:
        raise ValueError(
            f"point_id {point_id()}: net_cf({t}) is {net}, not a finite number: "
            f"premiums of {premiums(t)}, claims of {claims(t, ALL)} and "  # noqa: F821
            f"expenses of {expenses(t)}")
    return net


# -- Checks ------------------------------------------------------------------

def check_crd_resid(t):
    """The amortisation roll-forward residual over month t; zero everywhere.

    ``crd(k + 1) - (crd(k) (1 + i) - ech)`` at ``k = duration_mth(t)``: the instalment of
    month t falls at its end, carrying the balance the month opens on to the one it closes
    on.  The loan spine, two ways: the annuity form against the recursion.  This is the
    check a pasted *échéancier* fails - and it also catches the wrong rate conversion, since
    computing ``i`` as ``(1 + nominal)^(1/12) - 1`` moves the *échéance* and breaks the
    roll-forward against the annuity form.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    k = duration_mth(t)
    return crd(k + 1) - (crd(k) * (1.0 + loan_rate_mth()) - echeance())


def check_crd():
    """True when the loan amortises exactly: the roll-forward closes and crd(T) = 0.

    Three statements at once - ``crd(0) = capital_initial``, ``crd(T) = 0`` at the final
    instalment, and ``crd(k) = crd(k-1)(1 + i) - ech`` at every instalment of the loan,
    those paid before the valuation date among them.  Over the frame alone the balances of a
    point in force are held to one another and never to the capital borrowed, and an
    *échéance* wrong by any part of itself would pass.  The whole product hangs off the
    *capital restant du*, so this is the first thing that must be true.
    :func:`check_crd_resid` gives the signed residual of the month that failed, on the
    frame.  Each is a comparison no NaN passes.  :func:`proj_len` is asked first: a loan of
    no month, or one past its expiry, has instalments no balance rolls over, and is refused
    by name rather than found wrong.
    """
    proj_len()
    tol = 1e-9 * max(capital_initial(), 1.0)
    if not abs(crd(loan_term_months())) <= tol:
        return False
    if not abs(crd(0) - capital_initial()) <= tol:
        return False
    for k in range(duration_mth_init()):
        if not abs(crd(k + 1) - (crd(k) * (1.0 + loan_rate_mth()) - echeance())) <= tol:
            return False
    for t in range(proj_len()):
        if not abs(check_crd_resid(t)) <= tol:
            return False
    return True


def check_states_resid(t):
    """The four-state population identity residual at the start of month t; zero.

    ``healthy + ITT + IPT + cumulative exits`` must equal the population on the books in
    every month: what the opening state holds, :func:`pols_states_init`, or the policies
    issued.  This is the check that catches a leak in the cohort machinery: a mis-indexed
    duration shift, or a cover-cessation transfer that deletes the in-claim mass instead
    of moving it, drops population with no corresponding exit and nothing else in the
    model would notice.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_healthy(t) + pols_itt(t) + pols_ipt(t) + pols_exit_cum(t)
            - (pols_states_init() + pols_new_biz(t_entry())))


def check_states():
    """True when the four-state population identity holds in every projected month.

    No argument, one bool over all t, the library-wide shape of a ``check_*`` cells;
    :func:`check_states_resid` gives the signed residual of the month that failed.  The
    tolerance scales with ``policy_count()``, the policies in force at the valuation date or
    issued after it.
    """
    for t in range(proj_len()):
        if not abs(check_states_resid(t)) <= 1e-10 * max(policy_count(), 1.0):
            return False
    return True


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t+1, BEF_NB)`` less exits and, in the last month, the
    expiry, where the count carried into the next month is taken before its new business,
    which is no part of month t's movement.  Inceptions, recoveries, IPT transitions and
    the cover-cessation transfer are absent because they move lives *between* states rather
    than out of the policy count - which is the point of running the check on the whole
    population rather than on one state.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_exit(t) - pols_maturity(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    The tolerance scales with ``policy_count()``, since the residual accumulates rounding on
    that many policies, in force at the valuation date or issued after it.
    """
    for t in range(proj_len()):
        if not abs(check_pols_roll_fwd_resid(t)) <= 1e-10 * max(policy_count(), 1.0):
            return False
    return True


def check_benefit_split_resid(t):
    """The residual of the ITT / IPT paying-mass identity in month t; zero everywhere.

    The paying mass equals the **closing** disabled population, less the month's new
    inceptions, plus the share of the capped cohort that went back to ``healthy``::

        ben_itt + ben_ipt = ech Q IR (l_itt(t+1) - n_itt(t) + l_ipt(t+1) + cap_return(t))

    on the ``echeance`` IPT basis, and ``ben_itt = ech Q IR (l_itt(t+1) - n_itt(t) +
    cap_itt(t))`` on the ``crd`` one, where the entrants take a capital instead.

    The ``cap_return`` term is the one an implementation forgets: those lives were in ITT
    throughout the month and are paid for it, but they end the month in ``healthy`` and so
    appear in neither closing disabled state.  The check is **not** an identity by
    construction, because :func:`pols_itt_close` reads the next month's opening claims out
    of the recursion while the benefit sums the survivals directly - a mis-indexed duration
    shift moves one and not the other.  It also catches paying the
    ITT to IPT movers twice, or not at all, and paying a claim in the month it incepts.
    """
    paid = claims(t, ITT)                                            # noqa: F821
    if not is_ipt_capital():
        paid = paid + claims(t, IPT)                                 # noqa: F821
        mass = (pols_itt_close(t) - pols_itt_inception(t)
                + pols_ipt_close(t) + pols_cap_return(t))
    else:
        mass = pols_itt_close(t) - pols_itt_inception(t) + pols_itt_cap(t)
    return paid - benefit_itt_pp() * mass


def check_benefit_split():
    """True when the ITT / IPT paying-mass identity holds in every projected month.

    The tolerance scales with the benefit and with ``policy_count()``, the most policies it
    is paid on.  Where their product overflows it is infinite and passes nothing: the bound
    is met by ``float()`` of it, a ``claim_admission`` in single precision making a
    tolerance beside which numpy would cast the bound itself to an infinity
    (:func:`proj_len`).  :func:`proj_len` is asked first, which refuses by name a loan that
    has no instalment.
    """
    proj_len()
    tol = 1e-10 * (max(benefit_itt_pp(), 1.0) * max(policy_count(), 1.0))
    if not float(tol) <= 1.7976931348623157e308:
        return False
    for t in range(proj_len()):
        if not abs(check_benefit_split_resid(t)) <= tol:
            return False
    return True


def check_cover_end_resid(t):
    """ITT and IPT benefit and population after the ITT/IPT cover has ceased; zero.

    **Zero by construction in this implementation**, because :func:`pols_itt`, the exits out
    of ITT and :func:`pols_ipt` return zero from the cover-end month and every ITT and IPT
    quantity is computed off them.  It is published anyway because the mis-implementation it
    names is the notes' fourth pitfall and is invisible from anywhere else: a model that
    gates only the *premium* on the guarantee, or that keeps paying the annuity to a life
    whose cover expired, produces a plausible-looking projection that is wrong by the whole
    post-70 in-claim liability.  The companion facts - that the mass is moved rather than
    deleted, and that the premium does **not** stop - are asserted by
    :func:`check_states` and by the premium column respectively.
    """
    if cover_itt(t):
        return 0.0
    return (claims(t, ITT) + claims(t, IPT)                          # noqa: F821
            + pols_itt(t) + pols_ipt(t))


def check_cover_end():
    """True when no ITT or IPT benefit is paid after the guarantee's age limit."""
    for t in range(proj_len()):
        if not abs(check_cover_end_resid(t)) <= 1e-12:
            return False
    return True


# -- Discounting: a companion, not part of the projection --------------------

def disc_factor(t):
    """v(t) = (1 + i)^(-(t + 1)/12): the notes' flat discount factor **[std]**.

    The cash flows of month t fall at its end, time ``t + 1`` months from the valuation
    date, so ``disc_factor(0)`` discounts one month and ``disc_factor(11)`` exactly one
    year.  On a contract issued at the valuation date that is the notes' month from
    adhesion.

    A **companion to** the cash flow projection, not part of it: no line of
    :func:`result_cf` is discounted, and every other model in this library projects
    undiscounted gross cash flows and leaves discounting to the layer that consumes them.
    It exists because the notes' Checks quote present values.  A Solvabilité II best
    estimate discounts these same cash flows on the EIOPA risk-free term structure
    instead of a flat 2.5 %; no numeric EIOPA curve value was extracted anywhere in this
    library, which is why the reference rate here is a modeling convention.

    ``1 + disc_rate`` is above 0, which :func:`proj_len`, asked first, holds, so the power
    is real.  Within the longest frame, 540 months, it passes the largest float only at a
    rate within about 1.4e-7 of -1; there the cell raises Python's ``OverflowError`` in
    both engines, as :func:`inflation_factor` does.
    """
    proj_len()
    base = 1.0 + float(disc_rate)                                    # noqa: F821
    y = -(t + 1) / 12.0
    factor = base ** y
    if factor - factor != 0.0:
        raise float.__pow__(base, y)
    return factor


def pv_premiums():
    """The present value of premium income over the whole projection, at ``disc_rate``.

    A value at the valuation date, of the premiums from it on.  EUR 12 602.19 on the anchor
    cell, against EUR 12 588.82 for the same cover on the CRD premium basis - a ratio of
    1.001062, which is the calibration of the CRD scale.  :mod:`~.ADE_FR_S`'s ``sum`` over
    the months, in their order, written out as :func:`pols_itt_raw` writes its own, to the
    last bit.
    """
    f = 0.0
    c = 0.0
    for t in range(proj_len()):
        x = premiums(t) * disc_factor(t)
        s = f + x
        if abs(f) >= abs(x):
            c = c + ((f - s) + x)
        else:
            c = c + ((x - s) + f)
        f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pv_claims(kind):
    """The present value of benefit outgo, by kind, and at ``ALL`` of the six kinds' total,
    :mod:`~.ADE_FR_S`'s ``pv_claims()``.

    On the anchor cell: Décès 7 170.56, PTIA 635.87, ITT 1 932.71 and IPT 1 293.18, so
    death and PTIA are 70.8 % of the benefit present value and the incapacity side 29.2 %.
    A kind :func:`claims` does not take is refused by it.  Summed as :func:`pv_premiums`
    sums.
    """
    f = 0.0
    c = 0.0
    for t in range(proj_len()):
        x = claims(t, kind) * disc_factor(t)
        s = f + x
        if abs(f) >= abs(x):
            c = c + ((f - s) + x)
        else:
            c = c + ((x - s) + f)
        f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pv_expenses():
    """The present value of expenses over the whole projection, at ``disc_rate``.

    EUR 334.17 on the anchor cell - second-order for the total and first-order for the
    margin.  Summed as :func:`pv_premiums` sums.
    """
    f = 0.0
    c = 0.0
    for t in range(proj_len()):
        x = expenses(t) * disc_factor(t)
        s = f + x
        if abs(f) >= abs(x):
            c = c + ((f - s) + x)
        else:
            c = c + ((x - s) + f)
        f = s
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        f = f + c
    return f


def pv_outgo():
    """The present value of all outgo: benefits plus expenses.

    EUR 11 366.49 on the anchor cell against EUR 12 602.19 of premium, a margin of 9.81 %.
    """
    return pv_claims(ALL) + pv_expenses()                            # noqa: F821


# -- Result tables -----------------------------------------------------------

def result_cf():
    """Result table of cashflows, one row per month ``t = 0 ... proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row, and a point issued after the valuation date has zeros in every column
    until its issue month.  ``pols_if`` is healthy plus ITT plus IPT at the start of the
    month.  ``pols_healthy`` is published beside it because it, and not ``pols_if``, is the
    weight on premium income - the difference between the two columns is the population
    whose premiums are waived.  ``crd`` is the loan balance at the **end** of the month,
    ``crd(duration_mth(t) + 1)`` on the loan's own time-point index, which is the sum
    insured for the Décès and PTIA columns.  Nothing here is discounted; see
    :func:`disc_factor`.  The columns are :mod:`~.ADE_FR_S`'s.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_itt": [pols_itt(t) for t in ts],
            "pols_ipt": [pols_ipt(t) for t in ts],
            "crd": [crd(duration_mth(t) + 1) if is_active(t) else 0.0 for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_ptia": [claims(t, PTIA) for t in ts],            # noqa: F821
            "claims_itt": [claims(t, ITT) for t in ts],              # noqa: F821
            "claims_ipt": [claims(t, IPT) for t in ts],              # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "claims_maturity": [claims(t, MATURITY) for t in ts],    # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_states():
    """Result table of state movements and rates, one row per month ``t``.

    The same rows as :func:`result_cf`, ``t = 0 ... proj_len() - 1``, and
    :mod:`~.ADE_FR_S`'s columns.  The closing states are the notes' own ``l_h(t + 1)``,
    ``l_itt(t + 1)`` and ``l_ipt(t + 1)`` - the state at the end of month t - so the worked
    example's table can be read straight off this frame.  Every column is 0 before issue,
    where no table is read.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_healthy_close": [pols_healthy_close(t) for t in ts],
            "pols_itt_close": [pols_itt_close(t) for t in ts],
            "pols_ipt_close": [pols_ipt_close(t) for t in ts],
            "pols_death_healthy": [pols_death_healthy(t) for t in ts],
            "pols_ptia": [pols_ptia(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_itt_inception": [pols_itt_inception(t) for t in ts],
            "pols_itt_recovery": [pols_itt_recovery(t) for t in ts],
            "pols_itt_to_ipt": [pols_itt_to_ipt(t) for t in ts],
            "pols_itt_death": [pols_itt_death(t) for t in ts],
            "pols_itt_cap": [pols_itt_cap(t) for t in ts],
            "pols_ipt_death": [pols_ipt_death(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "itt_inception_rate": [itt_inception_rate(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_pols():
    """Result table of policy counts, state by state, and of the amounts per policy.

    The same rows as :func:`result_cf`, ``t = 0 ... proj_len() - 1``.  First the counts
    :func:`result_cf` weights its rows by, and how they move, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets them out: ``pols_if``, the count of
    month t; ``pols_new_biz``, the part of it issued in month t, all healthy; and the three
    states it is the sum of.  Then what moved into health at the start of the month because
    the ITT/IPT cover had ceased, out of ITT and out of IPT; the month's movements out of
    each state, in the notes' processing order; and the expiry of the last month.  Row by
    row, ``pols_if`` at ``t + 1`` is ``pols_if`` less its deaths in the three states, its
    PTIA claims, its *résiliations*, its IPT capitals and its expiry of month t, plus the
    new business of month ``t + 1``; every other movement is between states.  Then the
    premium and the Décès capital per policy.  Every column is 0 before issue.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_healthy": [pols_healthy(t) for t in ts],
            "pols_itt": [pols_itt(t) for t in ts],
            "pols_ipt": [pols_ipt(t) for t in ts],
            "pols_itt_transfer": [pols_itt_transfer(t) for t in ts],
            "pols_ipt_transfer": [pols_ipt_transfer(t) for t in ts],
            "pols_death_healthy": [pols_death_healthy(t) for t in ts],
            "pols_ptia": [pols_ptia(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "pols_itt_inception": [pols_itt_inception(t) for t in ts],
            "pols_itt_recovery": [pols_itt_recovery(t) for t in ts],
            "pols_itt_to_ipt": [pols_itt_to_ipt(t) for t in ts],
            "pols_itt_death": [pols_itt_death(t) for t in ts],
            "pols_cap_to_ipt": [pols_cap_to_ipt(t) for t in ts],
            "pols_cap_return": [pols_cap_return(t) for t in ts],
            "pols_ipt_death": [pols_ipt_death(t) for t in ts],
            "pols_ipt_capital": [pols_ipt_capital(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "prem_pp": [prem_pp(t) for t in ts],
            "benefit_deces_pp": [benefit_deces_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

AFT_DECR = 2

DEATH = 0

PTIA = 1

ITT = 2

IPT = 3

LAPSE = 4

MATURITY = 5

ALL = 6

issue_age_min = 18

issue_age_max = 64

loan_term_min = 12

loan_term_max = 420

itt_max_days_max = 1095

ptia_ratio = 0.1

ipt_mort_factor = 3.0

ipt_share_at_cap = 0.35

selection_load = 0.0

claim_admission = 1.0

market_prem_ratio = 1.0

lapse_beta = 3.0

lapse_rate_max = 0.35

subst_acceptance = 0.88

expense_maint = 30.0

expense_claim = 250.0

inflation_rate = 0.018

disc_rate = 0.025

pd = ("Module", "pandas")
