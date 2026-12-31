# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.TD_FR_SEC` model; holds all formulas.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.TD_FR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is
an ItemSpace projecting the table's first row, model point 1, the twin of
:mod:`~.TD_FR_S`'s anchor cell, issued at the valuation date, and :func:`point_id` is its
label::

    >>> Projection[0].result_cf()          # one row per month from the valuation date
    >>> Projection[0].result_pols()        # the counts and rates behind it
    >>> Projection[12].point_id()          # 13, the thirteenth row's point_id
    >>> Projection.idx = 12                # or switch the default, before it computes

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

This is :mod:`~.TD_FR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.TD_FR_S` is rewritten where it depends on where the projection starts, where it
must answer for a month outside cover, where it read a policy month as ``t``, or where it
rebuilt a fact of the contract from today's References; every other formula is
:mod:`~.TD_FR_S`'s own. ``products/temporaire_deces/model-sec.md`` lists the rewritten cells
with the reason for each. Making it compile changed how each cells reads its inputs and
spells its codes, and no number: every model point attribute a projection cells uses is read
as a number from a ``Data`` vector, every table as an array indexed by integers, every
timing and kind is an int code (*Codes*, below), every text column is decoded into the
number a formula branches on or reads a table by, and every sum Python's ``sum`` took over
the policy years or the months is written out as the loop ``sum`` runs.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent
directory, ``products/temporaire_deces/``, read at run time rather than stored inside
the model. The model folder therefore holds nothing but formulas — no ``_data/``, no
IOSpec, no embedded values — so a diff of the model shows logic changes only, and an
input can be edited or swapped without rewriting the model. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``TD_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

The five assumption tables are the files :mod:`~.TD_FR_S` reads, read in place; the model
point table is this model's own. Each table has a filename Reference and a reader Cells,
both on :mod:`~.TD_FR_SEC.Data`, reached here through the ``data`` Reference:

========================  =================================  ==============================
Reference                 Cells                              File
========================  =================================  ==============================
model_point_file          data.model_point_table()           model_point_table_sec.csv
premium_rate_file         data.premium_rate_table()          premium_rate_table.csv
mort_table_file           data.mort_table()                  mort_table.csv
lapse_file                data.lapse_table()                 lapse_table.csv
freq_loading_file         data.freq_loading_table()          freq_loading_table.csv
benefit_schedule_file     data.benefit_schedule()            benefit_schedule.csv
========================  =================================  ==============================

No cells here but the labels, :func:`model_point` and the accessors that read through it,
reads the readers' DataFrames, but for :func:`prem_rate_py`, whose refusal names the card as
the model point does. Every other reads :mod:`~.TD_FR_SEC.Data`'s vectors and arrays, one
element at a time: a model point's attribute at its position, ``data.issue_age()[idx]``,
decoded already into the number the formula needs; the rate card at the point's card and the
attained age less the card's first, ``data.premium_rate_table_array()[c, a - first]``; the
mortality table at the age less its first; the lapse table at the policy year; and the
benefit schedule at the point's schedule and the policy year. ``Data``'s docstring lists
them.

.. rubric:: Two clocks

``t`` counts months from the **valuation date**, 0-based, the clock
``basiclife.BasicTerm_SE`` runs on: ``t = 0`` is the valuation month for every model
point, however old the policy, month ``t`` runs from time ``t`` to time ``t + 1``, and the
frame is ``t = 0, 1, ..., proj_len() - 1``, where :func:`proj_len` counts the months from
the valuation date to the end of cover. Row ``t`` is the same month for every point, so the
frames of a block line up and sum row by row. Within a month the cotisation instalment, the
maintenance expense and the commission fall at the **beginning**; deaths and PTIA claims at
the **end**, settled there; lapses at the end, after both insured decrements.

``duration_mth(t)`` counts **policy months**, the months the policy has been in force at
time ``t``: ``duration_mth(t) = duration_mth_init() + t``, where :func:`duration_mth_init`
is read from the model point — positive for a policy in force at the valuation date, 0 for
one issued at it, ``-k`` for one issued ``k`` months later, at most ten years later. It is
the technical notes' ``t``. Everything *contractual* about this product is on an **annual**
cycle of that clock — the one-year risk renewed by *tacite reconduction*, the repricing at
the new attained age, the benefit schedule, the art. L. 132-7 suicide year, the first-year
commission rate and the zero lapse of the final year — and the model keeps all of them
there: ``duration(t) = duration_mth(t) // 12`` is the completed policy years,
``policy_year(t) = duration(t) + 1`` the contractual 1-based label, and the attained age is
``age(t) = issue_age() + duration(t)``, stepping on the anniversary, whichever ``t`` it
falls on, and not monthly. The modal premium cycle and the *délai d'attente* count its
months. Model point 13, the anchor cell in force 54 months, is in policy year 5 at attained
age 62 at ``t = 0`` and has 150 months of cover left.

A cells that answers for a policy year rather than a month is named ``_py`` and takes ``y``,
the 0-based policy year, ``duration(t)`` of any of its months: the ``constante`` equivalence
asks for every year of cover from issue, and the premium shock for the year before, where
:mod:`~.TD_FR_S` passes a policy month as ``t``, which on this clock is another month.

One input reads the valuation clock instead: expense inflation,
``inflation_factor(t) = (1 + expense_infl) ** (t // 12)``, stepping on each anniversary of
the valuation date, so that the maintenance charge is in the euros of that date for every
point alike. Acquisition is charged per policy issued, in the issue month, and not inflated,
as in ``basiclife.BasicTerm_SE``.

On a point issued at ``t = 0`` the two clocks coincide and this model computes what
:mod:`~.TD_FR_S` computes: every cells the two share agrees at every argument
:mod:`~.TD_FR_S` evaluates in its sweep, but for the two whose meaning changed —
``pols_if_init``, now the count already in force at the valuation date, and
``model_point``, a row of another table — and :func:`result_pols`, which gains a column.
``tests/test_model_conventions_fr.py`` asserts it cells by cells.

The two-speed structure of the rates is the library's convention: :func:`mort_rate`,
:func:`ptia_rate` and :func:`lapse_rate` are the **annual** rates of the policy year
containing month ``t`` — the vectors the technical notes tabulate — and
:func:`mort_rate_mth`, :func:`ptia_rate_mth` and :func:`lapse_rate_mth` are the monthly
rates actually applied, derived at ``1 - (1 - r)^(1/12)`` so that twelve of them compound
back to exactly the year's rate. :func:`result_cf_annual` sums the monthly frame into policy
years, which is the view the notes' worked example is stated on.

.. rubric:: Counts

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the
count carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force at the valuation
date opens with :func:`pols_if_init`, its ``policy_count``; one issued at or after the
valuation date opens with none, and takes its ``policy_count`` as new business in its
issue month. The recursion's base is :func:`t_entry`, the first month on the books.
:mod:`~.TD_FR_S`'s three timings are kept, ``BEF_DECR``, ``BEF_LAPSE`` and ``AFT_DECR``,
and ``BEF_NB`` is the one running in force adds.

Cover is :func:`is_active`. Outside it, before issue and from ``t = proj_len()`` on, every
rate, factor, amount and flow is 0 and every flag False, and no table is read at a policy
year or an age the policy does not have. The count alone runs on, one month: at
``t = proj_len()`` it is the expiring cohort, as in :mod:`~.TD_FR_S`.

.. rubric:: The opening state

A point in force carries, beside its count, what :mod:`~.TD_FR_S` carries into the month it
is valued at, each an amount per policy or a ratio, so that the count is the one weight on
every flow. Each is measured at the valuation instant, the start of month 0, before any
month-0 event, but two that look back from it, :func:`lapse_cum_prev_anniv_init` to the
anniversary that opened the policy year and :func:`prem_pp_prev_init` to the year before:

* :func:`lapse_cum_init`, the share of the issued cohort that has lapsed, and
  :func:`lapse_cum_prev_anniv_init`, the same at the anniversary that opened the policy year
  under way, which the year's selective-lapsation loading is struck on;
* :func:`cohort_frac_init`, the share of the issued cohort in force, which turns each later
  month's lapses into a share of the cohort;
* :func:`tariff_factor_init`, the re-ratings given since issue that the file of the rate
  card does not hold;
* :func:`prem_pp_init`, the annual cotisation of the policy year under way, and
  :func:`prem_pp_prev_init`, that of the year before, read mid-year alone;
* :func:`prem_refund_pp_init`, the cotisations collected since issue, which a death inside
  the *délai d'attente* returns;
* :func:`level_premium`, on the ``constante`` form, the level cotisation struck at issue.

Each is history, read from the model point, never recomputed from a Reference or a table,
which is an assumption from the valuation date on. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References of the valuation date,
as on a policy issued then (USLIB-SEC-PLAN.md D6): on a point valued on its anniversary,
that anniversary reprices at ``t = 0`` on today's card, drift and fee, and the factor and
the cotisation carried in are those of the year it closes (:func:`duration_init`). Nothing
is carried for PTIA, the suicide void or the waiting period's end, which the policy clock
and the attained age decide.

.. rubric:: Codes

What :mod:`~.TD_FR_S` spells as text, a timing or a kind, is here an int Reference named as
the text it replaces, so that every cells takes and returns C numbers. A call site reads as
it did, less the quotes: ``pols_if_at(t, BEF_DECR)``, ``claims(t, DEATH)``.

=============  =====  ==============================================================
Reference      Value  Meaning
=============  =====  ==============================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths and PTIA claims,
                      before its lapses
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after its lapses
DEATH          0      :func:`claims`: the capital on death
PTIA           1      :func:`claims`: the capital on PTIA
LAPSE          2      :func:`claims`: the lapse benefit, nil by statute
ALL            3      :func:`claims`: the three kinds' total
=============  =====  ==============================================================

A code a cells takes indexes that cells' cache, a C array of four timings a month for
:func:`pols_if_at` and four kinds a month for :func:`claims`, so codes are numbered densely
from 0. Timings are numbered in the order of their instants within the month, ``BEF_NB``
before ``BEF_DECR``, as in every SEC model, then :mod:`~.TD_FR_S`'s two others in its
processing order; kinds in :func:`result_cf`'s order, the order :mod:`~.TD_FR_S` adds them
in its total, and then ``ALL``, which is :mod:`~.TD_FR_S`'s ``kind=None``. A code a cells
does not take raises, ``invalid timing`` or ``invalid kind``. They are References, not
cells, so the symbol map below does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`premium_form`,
:func:`benefit_shape`, :func:`benefit_schedule_id`, :func:`sex`, :func:`smoker`,
:func:`premium_rate_id`, :func:`prem_freq` and :func:`issue_date`, and the reports
:func:`result_cf`, :func:`result_cf_annual` and :func:`result_pols` return Python values, a
table row, a column's own value and DataFrames, for a reader and for the comparison with
:mod:`~.TD_FR_S`, which has every one of them. No cells but these calls a label or a report:
every other reads the number ``Data`` decoded from the same column instead, the form's flag,
the rows of the card and the schedule, and what the payment mode's row holds. So they stay
Python when the model compiles, and every other cells returns a C ``bint``, ``long long``
or ``double``. The four checks, :func:`check_pols_roll_fwd`,
:func:`check_decrement_closure`, :func:`check_ptia_gate` and :func:`check_no_cash_value`,
are reporting cells too, which no cells calls, and each compiles to a ``bint``, a verdict
over residual cells that compile.

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` wherever that model has an
analogue — ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
**annual** rates and ``*_rate_mth`` for the monthly ones derived from them, ``*_pp`` for
per-policy amounts, ``claims(t, kind)`` with a ``kind`` code, ``pols_if_at(t, timing)`` for
the within-month in-force reads — and, for the monthly grid, the ``duration_mth`` /
``duration`` / ``policy_year`` triple that ``Obseques_FR_S``, ``ADE_FR_S`` and
``savings.CashValue_SE`` use. What running in force adds is named as
``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing and ``is_active``.
Each opening-state cells is the cells it opens with ``_init`` added, and ``_prev_anniv`` is
the anniversary on or before the month asked. What compiling adds is named as
``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data`` vectors under
their columns' names; a decoded text column is the number it selects, ``is_constante`` the
form's flag, ``premium_rate_code`` and ``benefit_schedule_code`` the rows of the card and
the schedule its key names, and ``has_level_premium`` is the flag beside ``level_premium``.
The technical notes use compact actuarial symbols instead. The mapping is:

=========================  ==============================  ==========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ==========================
(none)                     model_point()                   The selected model point row
(none)                     point_id()                      The model point's label
n = cover - issue          proj_len_y()                    Policy years of cover
12n                        expiry_mth()                    Policy month cover ends at
(frame)                    proj_len()                      Months to the end of cover
(none)                     policy_count()                  Policies the point stands for
(none)                     duration_mth_init()             Policy months at t = 0
t                          duration_mth(t)                 Policy months at month t
(none)                     t_entry()                       First month on the books
(none)                     is_active(t)                    Whether month t is in cover
(none)                     duration_init()                 Policy year entering month 0
dur(t)                     duration(t)                     Completed policy years
y = dur(t) + 1             policy_year(t)                  Policy year, the 1-based label
x(t)                       age(t)                          Attained age of month t's year
SA                         sum_assured()                   Guaranteed capital
r(x)                       prem_rate(t)                    Tariff rate at that age
r(x) in year y             prem_rate_py(y)                 Tariff rate of policy year y
(card named)               premium_rate_code()             The card's row in Data
(drift given at t = 0)     tariff_factor_init()            Re-ratings the file lacks
(table)                    mort_rate_base(t)               Table death rate at that age
(table, in year y)         mort_rate_base_py(y)            Table death rate of year y
f                          rating_factor()                 Surprime multiplier
phi                        prem_freq_load()                Fractionation multiplier
F                          prem_freq_fee()                 Fixed annual frais d'echeance
P_tar(t) = SA r(x) f phi   prem_tariff_pp(t)               Tariff cotisation, before F
P_tar in year y            prem_tariff_pp_py(y)            Tariff cotisation of year y
(form of the cotisation)   is_constante()                  Whether it is constante
P_lev                      prem_level_pp()                 Level cotisation, constante
(P_lev supplied)           level_premium()                 The level the point carries
(P_lev supplied)           has_level_premium()             Whether it carries one
P(t) = P_tar(t) + F        prem_pp(t)                      Annual cotisation of the year
P in year y                prem_pp_py(y)                   Annual cotisation of year y
(P entering t = 0)         prem_pp_init()                  Cotisation of the year under way
(P the year before)        prem_pp_prev_init()             Cotisation of the year before it
(instalments)              prem_instalments()              Instalments per policy year
(modal cycle)              prem_cycle()                    Months between instalments
(due month)                prem_due(t)                     Is an instalment due at BOM
P_inst(t)                  prem_inst_pp(t)                 Instalment collected in month t
v                          disc_factor(y)                  (1 + tech_rate)^-y, y a year
p_tau(y)                   pols_tariff(y)                  Tariff survivorship, no lapse
(denominator)              tariff_annuity()                Sum of v^y p_tau(y)
(numerator)                tariff_prem_pv()                PV of the revisable stream
(schedule named)           benefit_schedule_code()         The schedule's row in Data
(schedule)                 benefit_factor(t)               Benefit schedule factor
B(t)                       benefit_pp(t)                   Contractual capital in period t
(none)                     benefit_death_pp(t)             What a death claim pays
(none)                     benefit_ptia_pp(t)              What a PTIA claim pays
(none)                     prem_refund_pp(t)               Cotisations returned in the
                                                           delai d'attente
(collected at t = 0)       prem_refund_pp_init()           Cotisations collected to date
(none)                     accident_extra_pp(t)            Additional accidental capital
sigma(t)                   suicide_factor(t)               First-year death exclusion
q_d(t)                     mort_rate(t)                    Annual dependent death rate
q_p(t)                     ptia_rate(t)                    Annual dependent PTIA rate
q_d(t) + q_p(t)            decr_rate(t)                    Annual insured decrement
q_m(t)                     decr_rate_mth(t)                Monthly insured decrement
q_dm(t)                    mort_rate_mth(t)                Monthly death rate applied
q_pm(t)                    ptia_rate_mth(t)                Monthly PTIA rate applied
(tariff basis)             ptia_rate_base(t)               PTIA rate before the loading
(tariff basis, year y)     ptia_rate_base_py(y)            The same in policy year y
(table)                    lapse_rate_base(t)              Annual table lapse rate
M_shock(t)                 shock_lapse_factor(t)           Premium-shock multiplier
w(t)                       lapse_rate(t)                   Annual lapse rate of the year
w_m(t)                     lapse_rate_mth(t)               Monthly lapse rate applied
w_cum(t)                   lapse_cum(t)                    Cumulative lapse proportion
w_cum(12 dur(t))           lapse_cum_prev_anniv(t)         The same at the anniversary
(w_cum at t = 0)           lapse_cum_init()                Lapse proportion at t = 0
(w_cum, year's opening)    lapse_cum_prev_anniv_init()     The same, its year's opening
lambda                     sel_lapse_lambda                Selective-lapsation loading
w_ref                      sel_lapse_ref                   Selective-lapsation threshold
(none)                     sel_lapse_factor(t)             Mortality loading on persisters
l(t) per policy issued     cohort_frac(t)                  Share of the cohort in force
(l at t = 0)               cohort_frac_init()              That share at t = 0
l(t)                       pols_if(t)                      In force at the start of month t
(l(0))                     pols_if_init()                  Count in force at t = 0
(none)                     pols_new_biz(t)                 Policies issued in month t
l(t)(1-q), l(t+1)          pols_if_at(t, timing)           BEF_NB / BEF_DECR / BEF_LAPSE
                                                           / AFT_DECR
pols_death(t)              pols_death(t)                   Expected deaths in month t
pols_ptia(t)               pols_ptia(t)                    Expected PTIA claims in month t
pols_lapse(t)              pols_lapse(t)                   Expected lapses in month t
premiums(t)                premiums(t)                     Cotisation income
claims_death, claims_ptia  claims(t, kind)                 Benefit outgo by kind
ec x (D + P)               claim_expenses(t)               Claim handling expense
(none)                     inflation_factor(t)             Expense inflation factor
c0, c_r                    commissions(t)                  Commission outgo
E0, e(t), ec, commission   expenses(t)                     Total expense, incl. commission
net_cf(t)                  net_cf(t)                       Net cash flow, income positive
liability_cf(t)            liability_cf(t)                 The same stream, outgo positive
(none)                     result_cf_annual()              result_cf() summed into years
(none)                     result_pols()                   Counts, rates, amounts by month
=========================  ==============================  ==========================

Six names needed care in :mod:`~.TD_FR_S`, and keep their reasons here.

``P(t)`` in the notes is the cotisation actually charged, which on the ``revisable``
form is ``SA r(x(t)) f phi`` and on the ``constante`` form is a level ``P_lev``. Both
then carry the fixed *frais d'échéance*. :func:`prem_tariff_pp` is the tariff amount,
:func:`prem_level_pp` the level one and :func:`prem_pp` what is charged, so the three
have somewhere to live and the fee is added exactly once — the notes' pitfall 13, which
is about applying the fractionation *loading* and the fee both as percentages. In force the
distinction gains a second use: the tariff amount is today's card's, and what is charged in
the policy year under way was struck on another day's.

``q_d(t)`` and ``q_p(t)`` are **dependent** rates of a two-decrement table, not
independent single-decrement rates, so they are additive: ``l(t+1) = l(t)(1 - q_d -
q_p)(1 - w)``. An implementation using ``1 - (1 - q_d)(1 - q_p)`` gets 0.00479680
against 0.00480000 in the first year of the worked configuration — immaterial there,
material at older ages. :func:`mort_rate_base` is the table rate and :func:`mort_rate` the
rate applied after the selective-lapsation loading; :func:`ptia_rate_base` is the
tariff-basis PTIA rate that the ``constante`` equivalence is struck on, and
:func:`ptia_rate` the one the projection applies. Keeping the two pairs apart is also what
keeps the level-premium derivation acyclic: the equivalence is struck on the tariff basis,
so it cannot depend on a behavioural loading that depends on the lapse path that depends on
the premium.

``q_d`` and ``q_p`` being additive is also why they are converted to the month
**together** and split afterwards rather than converted apart. :func:`decr_rate` is their
sum, refused past 1, :func:`decr_rate_mth` is ``1 - (1 - q_d - q_p)^(1/12)``, and
:func:`mort_rate_mth` / :func:`ptia_rate_mth` are that rate split in the two rates' own
proportion. Converting each rate separately and adding the results gives a twelve-month
insured survival of 0.9952029339 against the annual model's 0.9952000000 at the anchor
cell — an error of 2.6e-6 at the very first anniversary and 1.0e-5 in ``pols_if`` over
the run, which is what would break the anniversary equivalence. The proportional split
also keeps ``ptia_rate_mth / mort_rate_mth = ptia_ratio`` exactly wherever
:func:`ptia_rate`'s cap does not bind, ``ptia_ratio * q_d <= 1``, so the acceleration
ratio the product is built on survives the conversion untouched.

``B(t)`` is the *contractual* capital. What a claim actually pays is not always ``B(t)``:
inside a *délai d'attente* an illness-caused death pays back the cotisations collected
and PTIA pays nothing, and in policy year 1 the death cover is void for suicide. So
:func:`benefit_pp` is ``B(t)``, :func:`benefit_death_pp` and :func:`benefit_ptia_pp` are
what is payable, and :func:`suicide_factor` is applied on top of the first of them alone.

``w(t)`` is the lapse rate and ``w_cum(t)`` the cumulative lapse proportion that drives
the selective-lapsation loading on *mortality*. Spelling them :func:`lapse_rate` and
:func:`lapse_cum` keeps the second from reading as a running total of the first, which it
is not: it is a proportion of the issued cohort, and the loading it feeds moves claims,
not lapses.

``expenses(t)`` in the notes **includes** the commission, and :func:`result_cf` publishes
:func:`commissions` beside it because the notes' worked-example table does. The
commission is therefore a *part* of the expense column, not a further line: subtracting
both from :func:`premiums` charges the commission twice. The notes' worked example fixes
the reading — ``expenses(0) = 882.14`` is ``250 + 2.08 + 0.06 + 630``, the maintenance
term being one twelfth of the annual charge, and the last of those four is the 40 %
initial commission.

.. rubric:: The cotisation rises with attained age

This is the French delta, and it is visible in the cash flows rather than buried in a
parameter. On the ``revisable`` form — the default of every retrieved French contract —
the cotisation is recomputed at *every* annual renewal from the tariff rate at the new
attained age, so it moves every policy year, and only at the anniversary: it is flat across
the twelve months of a policy year, because the contracts say "à chaque échéance annuelle"
and not "chaque mois". The published grid steps 38 % from age 59 to 60 against a trend of
about 8 % a year, and a fitted curve would smooth that away, so :func:`prem_rate_py` is a
table lookup and nothing else. Over the worked configuration the cotisation runs from
1 575,00 € to 7 290,00 €, a factor of 4,6286 — which is exactly ``r(74)/r(58)`` and does not
depend on the capital at all.

Because it is struck once a year, a policy in force always has one cotisation that no
assumption of today decides: the year under way's. A point valued mid-year pays the
instalments left of :func:`prem_pp_init`, and a card, a drift or a fee changed at the
valuation date reaches it at its next renewal. The premium shock compares that renewal with
it, and until then compares it with :func:`prem_pp_prev_init`.

The ``constante`` form is the level alternative, and it is a **[std]** construction: no
French standalone contract in the corpus writes one. At issue, with ``level_premium = 0``,
it is derived by actuarial equivalence with the revisable stream over the whole cover
period, on **tariff survivorship** — insured decrements only, no lapse — at ``tech_rate``:

    P_lev = sum v^y p_tau(y) SA r(x(y)) f phi / sum v^y p_tau(y)

which on the worked configuration is ``60,476.2476 / 15.449728 = 3,914.3891``. With
``level_premium > 0`` that figure is supplied instead and no equivalence is struck, as it
always is on a point in force, whose equivalence was struck when it was written. The two
forms do **not** collect the same projected premium total, the equivalence ignoring lapse:
issued at ``t = 0``, the ``constante`` projection collects 36 367,46 € against the revisable
31 999,13 €, and the identity that holds is the discounted one on tariff survivorship.

.. rubric:: PTIA is an acceleration, not an addition

*Perte totale et irréversible d'autonomie* pays the **same** capital, early, to the insured,
and its payment ends the contract. Arithmetically that means one two-decrement table: a life
that leaves through ``ptia_rate`` is gone from ``pols_if`` and can never generate a death
claim, and the two rates add rather than compound. :func:`check_decrement_closure` asserts
the consequence at every ``t`` — claim events plus lapses plus survivors equal the policies
that entered the books, those in force at the valuation date or those issued after it — so a
PTIA life left in force, or counted twice, fails there. The notes require ``q_d + q_p < 1``,
and :func:`decr_rate` refuses a sum above 1.

PTIA cover also **stops earlier than death cover**, at ``ptia_end_age``, and the switch is a
hard gate on the attained age rather than a taper: ``ptia_rate(t)`` — and with it
``ptia_rate_mth(t)`` — is exactly zero in every month with ``age(t) >= ptia_end_age()``.
Because the age steps on the anniversary, the gate closes on an anniversary too: at policy
month 84 on the worked configuration, whichever ``t`` that is, while model point 11 enters
at exactly ``ptia_end_age``, so its PTIA cover never attaches at all, and model point 17 is
valued past the age, its PTIA cover closed from ``t = 0``. :func:`check_ptia_gate` asserts
it.

The suicide exclusion never touches PTIA. Art. L. 132-7 voids the **death** cover for
suicide in the first year, and PTIA is not death, so :func:`suicide_factor` multiplies
:func:`benefit_death_pp` alone and only through policy year 1. Nor does the model carry the
art. R. 132-5 immediate-cover ceiling of 120 000 €: that alinéa belongs to
principal-residence loan cover and does not apply to a standalone temporaire décès.

.. rubric:: No cash value, anywhere

Art. L. 132-23 forbids both *rachat* and *réduction* on a temporaire décès. There is no
account value, no surrender value, no reduced-paid-up state and no maturity value at any
duration, so a lapse is a pure decrement: it moves ``pols_if`` and pays nothing, and a point
in force carries no balance. ``claims(t, LAPSE)`` exists, returns zero, and appears in
:func:`result_cf` as a zero column, because a non-zero lapse row is the pitfall a reader
arriving from a US model with cash surrender values will import. A column of zeros states
the product fact where a missing column would only hide it, and :func:`check_no_cash_value`
asserts it on every model point.

The same statutory fact is why the whole of the exit machinery is lapse. The 30-day
*renonciation* window sits inside the year-1 lapse rate **[std]**; there is no surrender
charge, no dynamic surrender behaviour and no paid-up election to model.

.. rubric:: The final policy year has no lapse, and why

The notes' processing order puts lapses at the **end** of the month, after both insured
decrements. At the end of the final policy year the cover expires, and a lapse and an expiry
are then the same event paying the same nothing. So :func:`lapse_rate` returns 0 through the
**whole** of that policy year — ``duration(t) >= proj_len_y() - 1``, policy months 192 to
203 on the worked configuration — and the whole surviving population leaves as an expiry:
``pols_if(proj_len())`` is that cohort, 27,887 % of the worked configuration's. The notes
set out the same convention, ``w(n - 1) = 0`` **[std]**, under *Lapse* and in step 9 of
their processing order, and they state it of a **policy year**; zeroing only the final month
would leave eleven months of 6 % lapse inside that year and move the expiring cohort to
about 26,6 %. No cash flow depends on the split.

The expiring cohort is read by the two roll-forward checks and by nothing else, as the
count carried past the last covered month, ``pols_if_at(proj_len(), BEF_NB)``. It is never
a weight on a cash flow, and :func:`result_cf` stops at ``t = proj_len() - 1``.

.. rubric:: The délai d'attente

A *délai d'attente* delays the start of cover: 12 months for illness-caused death and
PTIA where the adhesion carried no medical formality, with the cotisations collected
returned to the heirs on a death inside the window, and 3 months at another carrier
waived for accidental causes. Five of the eight retrieved carriers have none, and the
composite runs with ``waiting_period_y = 0``.

Where it is switched on — model point 9, and points 16 and 19 restated from it — the
implementation is **[std]** in its arithmetic and cited in its shape: inside the window a
death claim pays :func:`prem_refund_pp`, the cotisations collected since issue up to and
including the **month** of claim, in place of the capital, and a PTIA claim pays nothing.
The window is counted in policy months, ``duration_mth(t) < 12 * waiting_period_y()``, which
is the unit the sources state it in, so on a point valued inside it the months already
waited are waited. The accidental capital is *not* suppressed inside the window, which is
the one carrier's express waiver for accidental death. The decrements are untouched: the
window changes what a claim pays, never who leaves.

.. rubric:: Modules that are off in the base run

Four constructions are implemented and switched off, as in :mod:`~.TD_FR_S`, so the base run
reproduces the worked example while the machinery stays visible and testable. Each carries
its state in force, so a point valued at any month continues as it would have from issue:

- **Tariff drift**, ``tariff_drift = 0``, a re-rating of the class at each anniversary from
  the valuation date on, the re-ratings before it being :func:`tariff_factor_init`. Two of
  the eight retrieved carriers reserve an explicit right to reprice the class for
  experience. A drift assumption is a premium-income assumption, not a mortality one.
- **Premium-shock lapse**, ``shock_lapse_beta = 0``, with ``shock_lapse_g0 = 0.10``:
  ``M_shock = 1 + beta max(0, P(t)/P(t-12) - 1 - g0)``, the ratio being between consecutive
  **renewals**. Switched on it bites through the whole of policy year 3 of the worked
  configuration, where the grid steps 38 %, and nowhere else.
- **Selective lapsation**, ``sel_lapse_lambda = 0``, with ``sel_lapse_ref = 0.30``:
  ``q_d_eff = q_d (1 + lambda max(0, w_cum - w_ref))``, with ``w_cum`` read **at the
  anniversary** so that the loaded rate stays one annual rate for its policy year. Lapsers
  are healthier, so persisters are progressively impaired, and cumulative lapse reaches
  64,9 % of the issued cohort over the worked configuration's seventeen years.
- **The accidental capital**, ``acc_share = 0``: an *additional* capital on the accidental
  share of claims, not a uniform uplift on every claim. No retrieved source gives an
  accidental share of deaths, and with the share at zero ``accident_multiplier`` has no
  effect on any cash flow, which model point 6 shows.

Indexation on the PASS or an insurer rate is described in the sources and is **not**
implemented, as in :mod:`~.TD_FR_S`.

.. rubric:: Sign convention

:func:`net_cf` is **income positive** — cotisations in, claims and expenses out — which
is the notes' own orientation and the library-wide sign. :func:`liability_cf` publishes
the same stream outgo-positive, ``liability_cf(t) = -net_cf(t)`` exactly, so a
best-estimate liability is ``sum v(t) liability_cf(t)`` over whatever discount curve the
valuation layer supplies. Both are columns of :func:`result_cf`, so the identity is
verifiable in the frame rather than only in prose.

.. rubric:: What the monthly grid changes, and what it does not

As in :mod:`~.TD_FR_S`, the grid is monthly and the **product is not**: the repricing, the
benefit schedule, the suicide year, the first-year commission rate, the ``constante``
equivalence and the zero lapse of the final year each land whole on the policy year, and
what the finer grid resolves is everything that is not a contract term — claims at the end
of the month of claim, a twelfth of the maintenance charge on each month's in-force, and a
fractionated cotisation collected on a block that has already lost lives. Because the
monthly insured decrement and the monthly lapse rate each compound back to the year's annual
rate, the in-force at every policy anniversary is what an annual-step model would carry,
however far into its policy year the point was valued.

.. rubric:: What a sibling may inherit

``ADE_FR_S`` and ``Obseques_FR_S`` sit on :mod:`~.TD_FR_S`'s chassis, and what running in
force settles here their in-force models may take: the revisable cotisation as a policy-year
path, :func:`prem_pp_py`, its last two years history and an anniversary at ``t = 0``
repriced at today's card; PTIA with no state, and ``q_d + q_p`` refused past 1; the suicide
void and the waiting period on the policy clock, each False or 0 before issue; the
cotisations collected as an opening column; and the selective lapse counted without the
count, from its year-opening ratio. What does **not** carry over is the benefit: an ADE
capital follows the **outstanding loan balance**, and an obsèques capital is a small fixed
sum over a lifetime horizon behind a twelve-month *carence*.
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
    :mod:`~.TD_FR_S`'s columns, for a reader who wants every column at once: a reporting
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
    """The policy identifier of the selected model point: a label no formula reads."""
    return model_point()["policy_id"]


def premium_form():
    """The cotisation form: ``revisable`` or ``constante``.

    ``revisable`` is the French default and the product's signature — the cotisation is
    recomputed at every annual renewal on the new attained age.  ``constante`` is a
    **[std]** construction: no French standalone contract in the corpus writes a level
    cotisation, and it is carried because the contrast between the two is the largest
    structural lever in the model and the reason a *provision mathématique* exists on one
    form and not the other.

    A reporting cells (the Space docstring), :mod:`~.TD_FR_S`'s, which returns the column as
    read: no projection cells reads it here, and :func:`prem_pp_py` branches on ``Data``'s
    decode of the same column instead, :func:`is_constante`.
    """
    v = model_point()["premium_form"]
    if v not in ("revisable", "constante"):
        raise ValueError("invalid premium_form")
    return v


def is_constante():
    """Whether the form is ``constante``, from ``Data.is_constante``.

    ``Data`` decodes the column as :mod:`~.TD_FR_S`'s ``premium_form() == "constante"``
    compares it, and refuses a form other than the two.
    """
    return bool(data.is_constante()[idx])                            # noqa: F821


def benefit_shape():
    """The capital's shape over the cover period: ``constant``, the only one modelled.

    No retrieved French standalone contract amortizes the capital — a decreasing capital is
    the *assurance emprunteur* shape, and it lives in ``ADE_FR_S`` against a real loan
    balance rather than here against an invented one.  ``Data.model_point_table`` refuses a
    model point carrying any other shape, by name: no formula of :mod:`~.TD_FR_S` reads its
    ``benefit_shape``, and it projects a ``decreasing`` point on whatever schedule the point
    names.  None reads it here either: a label, for a reader.
    """
    v = model_point()["benefit_shape"]
    if v != "constant":
        raise ValueError("invalid benefit_shape")
    return v


def benefit_schedule_id():
    """The key into *benefit_schedule.csv* naming this policy's benefit schedule.

    A reporting cells, :mod:`~.TD_FR_S`'s: :func:`benefit_factor` reads the schedule by its
    row, :func:`benefit_schedule_code`.
    """
    return model_point()["benefit_schedule_id"]


def benefit_schedule_code():
    """The row of the benefit schedule the point's ``benefit_schedule_id`` selects, from
    ``Data.benefit_schedule_code``, which numbers the schedules in the file's order."""
    return int(data.benefit_schedule_code()[idx])                    # noqa: F821


def sex():
    """The insured's sex, M or F.  **Reporting only — it must not enter pricing.**

    Art. L. 111-7 forbids sex-based premium and benefit differences for contracts written
    from 21 December 2012, so :func:`prem_rate` and :func:`mort_rate_base` are both
    indexed by attained age alone and neither reads this cells.  The tension worth knowing
    is that the homologated valuation tables remain sex-specific, so a French reserving
    basis is sex-dependent while the tariff may not be; ``products/rente_viagere/`` meets
    the same tension from the other side.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def smoker():
    """The insured's smoker status, N or S.

    Carried because underwriting asks, and because it is what a *surprime* would be
    struck on.  It feeds :func:`rating_factor` through the model point rather than through
    a formula: no French insurer publishes a smoker loading, or any *surprime* scale at
    all, so there is nothing to look up.
    """
    v = model_point()["smoker"]
    if v not in ("N", "S"):
        raise ValueError("invalid smoker")
    return v


def issue_age():
    """The issue age on the *différence de millésime* basis: calendar year less birth year.

    Not age nearest birthday and not age last birthday — an integer age that steps on
    1 January irrespective of birth month, and the single most important convention to get
    right in a French annual-step model.  A one-year shift moves the first year's cotisation
    of the worked configuration from 1 575,00 € to 1 695,00 €, a 7,6 % error in year one
    that compounds through the whole projection.  Here the age steps at the policy
    anniversary instead, so an implementation on real dates carries a fractional offset of
    at most one year **[std]**.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    :func:`proj_len` refuses a point issued below ``issue_age_min``, 18, or above
    ``issue_age_max``, 65, the product's entry ages [S3].
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def sum_assured():
    """SA: the guaranteed capital, in euros.

    Freely chosen rather than tied to a loan balance, subject to a carrier minimum that
    runs from 6 097,96 € to 100 000 € across the corpus.  Model point 12 sits at the
    representative carrier's 20 000 € minimum, where the year-one cotisation at age 58 is
    210 € against 250 € of acquisition expense **[std]** — on small capitals the expense
    assumption, not mortality, decides whether the cell is viable.
    """
    return float(data.sum_assured()[idx])                            # noqa: F821


def cover_end_age():
    """The attained age at which the death cover ceases.

    Nothing is payable at that boundary: no maturity value, no renewal, no conversion.
    :func:`proj_len` refuses a cover running past ``cover_end_age_max``, 75, the product's
    limit [S3], or ending at or before the issue age, which covers no month.
    """
    return int(data.cover_end_age()[idx])                            # noqa: F821


def ptia_end_age():
    """The attained age at which the PTIA cover ceases, earlier than the death cover.

    Earlier in five of the eight retrieved carriers, and the model treats it as a hard
    gate on the attained age rather than a taper; see :func:`ptia_rate`.
    """
    return int(data.ptia_end_age()[idx])                             # noqa: F821


def premium_rate_id():
    """The key into *premium_rate_table.csv* naming this policy's rate card.

    A reporting cells, :mod:`~.TD_FR_S`'s: :func:`prem_rate_py` reads the card by its row,
    :func:`premium_rate_code`.
    """
    return model_point()["premium_rate_id"]


def premium_rate_code():
    """The row of the rate card the point's ``premium_rate_id`` selects, from
    ``Data.premium_rate_code``, which numbers the cards in the file's order."""
    return int(data.premium_rate_code()[idx])                        # noqa: F821


def rating_factor():
    """f: the *surprime* multiplier on the tariff rate; 1.00 at standard rates.

    It scales the **cotisation only, never the capital** — a *surprime* buys the same
    capital at a higher price — so :func:`claims` is invariant to it.  No insurer
    publishes a *surprime* scale; the only public French price evidence on rated lives is
    on borrower cover, which bounds a standard rate from above rather than giving one.
    Model point 5 carries 1.50 **[std]**.
    """
    return float(data.rating_factor()[idx])                          # noqa: F821


def prem_freq():
    """The cotisation payment frequency, a key into *freq_loading_table.csv*.

    Annual, half-yearly, quarterly or monthly.  The frequency buys two separate charges —
    a percentage loading and a fixed euro fee — and they must not be conflated; see
    :func:`prem_pp`.

    A reporting cells, :mod:`~.TD_FR_S`'s: ``Data`` reads the mode's row for every point at
    once, into :func:`prem_instalments`, :func:`prem_cycle`, :func:`prem_freq_load` and
    :func:`prem_freq_fee`.
    """
    v = model_point()["prem_freq"]
    if v not in data.freq_loading_table().index:                     # noqa: F821
        raise ValueError("no fractionation loading for prem_freq " + str(v))
    return v


def level_premium():
    """The level cotisation supplied on the ``constante`` form; 0 means derive it.

    Zero on every ``revisable`` point, where it is never read.  On a point not yet in force,
    0 strikes ``P_lev`` by equivalence at issue, as model point 2 does, and model point 3
    supplies 3 900,00 € directly, so both branches of :func:`prem_level_pp` are exercised.
    On a ``constante`` point in force it is history, the cotisation struck when the policy
    was written, and ``Data`` requires it above 0: :mod:`~.TD_FR_S` strikes the equivalence
    again at today's References, under which a ``tech_rate`` of 1 % set at the valuation
    date would move model point 2's 3 914,39 € by -1,00 %.
    """
    return float(data.level_premium()[idx])                          # noqa: F821


def has_level_premium():
    """Whether the point carries its level cotisation, ``level_premium`` above 0, from
    ``Data.has_level_premium``: :mod:`~.TD_FR_S`'s ``level_premium() > 0``."""
    return bool(data.has_level_premium()[idx])                       # noqa: F821


def waiting_period_y():
    """The *délai d'attente* in policy years; 0 in the base run.

    Inside the window an illness-caused death pays back the cotisations collected and PTIA
    pays nothing.  See the Space docstring for the arithmetic, which is **[std]**, and
    model point 9, which switches it on for one year.
    """
    return int(data.waiting_period_y()[idx])                         # noqa: F821


def accident_multiplier():
    """The accidental-capital option; 1.00 means the option is off.

    An *additional* capital payable where death or PTIA follows an accident — observed as
    100 % of the death capital, as 50 % at one carrier and as x2 or x3 by cause at
    another — not a uniform uplift on every claim.  With ``acc_share = 0`` in the base run
    it has **no effect on any cash flow**, which is the invariance model point 6 asserts.
    """
    return float(data.accident_multiplier()[idx])                    # noqa: F821


def issue_date():
    """The issue date, carried for identification and not read by any formula.

    On the *différence de millésime* basis the age driving both the tariff and the cover
    limits is calendar year less birth year, so a projection on policy years needs
    :func:`issue_age` and nothing else.  The policy clock opens from the ``duration_mth``
    column (:func:`duration_mth_init`), the months from issue to the valuation date, and
    never from this one, so an extract states both.  A real-dates implementation would need
    this cells and would carry the fractional offset :func:`issue_age` describes.
    """
    return model_point()["issue_date"]


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then, before any
    month-0 event; any other point counts the policies it issues.  Either way the count
    enters the projection once: as :func:`pols_if_init` for the first, as
    :func:`pols_new_biz` in the issue month for the second.  It is the one weight on every
    flow, every opening-state column being an amount per policy or a ratio, and the scale of
    the roll-forward tolerances.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """Policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count, which is what :mod:`~.TD_FR_S`'s ``pols_if_init``
    is.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The policy's age in months at ``t = 0``: 54 for model point 13, 0 for a policy issued at
    the valuation date, and -13 for one to be issued 13 months after it, which ``Data``
    admits up to ``future_horizon_mth`` months ahead.  It is read as
    ``basiclife.BasicTerm_SE`` reads it, and is the one fact the policy clock takes from the
    model point: a policy may be valued in any month of its policy year.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def lapse_cum_init():
    """w_cum at the valuation instant: the share of the issued cohort that has lapsed.

    :func:`lapse_cum`'s value entering month 0, a ratio to the policies issued, so the count
    does not move it.  The block's own experience, read from the model point:
    :mod:`~.TD_FR_S` can only replace it with the lapses it expects from issue at today's
    assumptions, under which a response to the premium shock set at the valuation date would
    rewrite every renewal already past.  0 on a point not yet in force, which ``Data``
    requires.
    """
    return float(data.lapse_cum_init()[idx])                         # noqa: F821


def lapse_cum_prev_anniv_init():
    """w_cum at the anniversary that opened the policy year under way entering month 0.

    The selective-lapsation loading reads ``w_cum`` at the anniversary and loads the whole
    policy year with it, so a point valued mid-year needs the ratio at that second, earlier
    instant: :func:`lapse_cum_prev_anniv` returns this until the frame's first anniversary.
    On a point valued on an anniversary the year opens at the valuation date and the two
    instants are one, so the two columns agree, which ``Data`` checks; in the first policy
    year the year opened at issue, and this is 0.  At month 54 the anchor cell has shed
    33,28 % of its cohort, and its loading is struck on the 31,25 % of month 48.
    """
    return float(data.lapse_cum_prev_anniv_init()[idx])              # noqa: F821


def cohort_frac_init():
    """l at the valuation instant per policy issued: the issued cohort's share in force.

    :func:`cohort_frac`'s value entering month 0, which turns the lapses of each month after
    it into a share of the policies issued, as :func:`lapse_cum` counts them.  A point in
    force counts the policies still in force and not those issued, so the share is a column
    of its own; what it and :func:`lapse_cum_init` leave of 1 is the share already claimed,
    by death or PTIA.  1 on a point not yet in force, which ``Data`` requires.
    """
    return float(data.cohort_frac_init()[idx])                       # noqa: F821


def tariff_factor_init():
    """The re-ratings given before month 0 that the rate card's file does not hold.

    One factor on the file's rates, which every renewal from month 0 on is struck on
    (:func:`prem_rate_py`).  Beside the card the policy was issued on, it is every re-rating
    of the class since, ``1.02^5`` after five of 2 %; beside the card in force, which holds
    them already, it is 1, and the same factor there would re-rate the policy twice.  The
    re-ratings are, mid-year, those of the policy year under way; on a valuation on an
    anniversary, those of the year the anniversary closes, its own re-rating being month 0's
    event, which :func:`prem_rate_py` makes at ``tariff_drift``, the Reference of the
    valuation date (USLIB-SEC-PLAN.md D6).  History, read from the model point and never
    recomputed from ``tariff_drift``, which is the drift assumed from the valuation instant
    on: :mod:`~.TD_FR_S` compounds it from issue, so that a drift of 2 % set at month 66
    would lift the anchor cell's cotisation of the year under way from 2 955,00 € to
    3 262,56 €.  1 on a point not yet in force, and on one in force 12 months or fewer,
    whose first anniversary is month 0's or later, which ``Data`` requires.
    """
    return float(data.tariff_factor_init()[idx])                     # noqa: F821


def prem_pp_init():
    """P of the policy year under way entering month 0: its annual cotisation, fee included.

    What the last renewal before month 0 struck, on the card, the drift and the *frais
    d'échéance* of its day, in euros a year.  The year's remaining instalments are a share
    of it, and :func:`shock_lapse_factor` measures the next renewal's rise against it.  On a
    valuation on an anniversary it is the closing year's cotisation, and the anniversary
    reprices at ``t = 0``, on today's card and References, as it does on a policy issued
    then (USLIB-SEC-PLAN.md D6).  History, read from the model point: a card changed at the
    valuation date reaches the policy at its next renewal, and not before.  ``Data``
    requires it above 0 on a point in force, and 0 on one not yet in force, which has struck
    none.
    """
    return float(data.prem_pp_init()[idx])                           # noqa: F821


def prem_pp_prev_init():
    """P of the policy year before the one under way entering month 0, fee included.

    The other side of the last renewal's rise.  :func:`shock_lapse_factor` compares
    consecutive renewals, and on a point valued mid-year both of those that set the rate of
    the year under way were struck before the valuation date: a drift of 2 % set at month 30
    would move that year's factor on the anchor cell from 1,420796 to 1,462212, for a rise
    the policyholder has already been billed.  Read on a point valued mid-year from its
    second policy year on, and nowhere else: on an anniversary the rise at ``t = 0`` is
    measured against :func:`prem_pp_init`, and the first policy year has no renewal behind
    it.  ``Data`` requires it above 0 there and blank everywhere else, where this is NaN and
    no formula asks for it.
    """
    return float(data.prem_pp_prev_init()[idx])                      # noqa: F821


def prem_refund_pp_init():
    """The cotisations collected since issue and before month 0, per policy, in euros.

    :func:`prem_refund_pp`'s total entering month 0: every instalment collected so far, each
    at the cotisation of its day, month 0's own not among them.  History, read from the
    model point, where :mod:`~.TD_FR_S` adds them up again at today's card, drift and fee.
    It is paid back on a death inside the *délai d'attente*, so a point past its window
    carries a total no claim reads.  ``Data`` holds it to the cotisations the point carries
    (:func:`~.TD_FR_SEC.Data.model_point_table`, rule 16), and to 0 on a point not yet in
    force.
    """
    return float(data.prem_refund_pp_init()[idx])                    # noqa: F821


def proj_len_y():
    """n: the **number** of policy **years** of cover, ``cover_end_age() - issue_age()``.

    17 on the worked configuration, counted from issue and not from the valuation date.  The
    contract states its own horizon in years, so this cells keeps it in years and everything
    annual is written against it: the ``constante`` equivalence sums over
    ``range(proj_len_y())``, and :func:`lapse_rate` compares ``duration(t)`` against
    ``proj_len_y() - 1`` to find the final policy year.  :func:`expiry_mth` is twelve times
    this, and :func:`proj_len`, the frame, is what the valuation date leaves of that.
    """
    return cover_end_age() - issue_age()


def expiry_mth():
    """12n: the policy month cover ends at, ``12 * proj_len_y()``, on the policy clock.

    :mod:`~.TD_FR_S`'s frame from issue, 204 on the worked configuration.  The last covered
    month is ``duration_mth(t) = expiry_mth() - 1``, the twelfth of the policy year at
    attained age ``cover_end_age() - 1``, and :func:`is_active` is false from
    ``duration_mth(t) = expiry_mth()`` on.  There is no benefit, no cotisation and no
    maturity value at that boundary, and the survivors who reach it are the expiring cohort,
    ``pols_if(proj_len())``.
    """
    return 12 * proj_len_y()


def proj_len():
    """The number of months from the valuation date to the end of cover.

    ``expiry_mth() - duration_mth_init()``: 204 for the worked configuration issued at
    ``t = 0``, 150 for model point 13, the same cell in force 54 months, and the months of
    cover plus ``k`` for a point issued ``k`` months after the valuation date.  The frame is
    ``t = 0, 1, ..., proj_len() - 1``: ``proj_len()`` is its exclusive end and the row count
    of :func:`result_cf`, and the loop is lifelib's ``for t in range(proj_len())``.  There
    is no benefit, no cotisation and no maturity value at ``t = proj_len()``, and
    ``pols_if`` there is the expiring cohort rather than a cash-flow weight; see the Space
    docstring.

    These raise here, naming the point, rather than project nothing, a frame the contract
    does not have or numbers no policy can have, each checked in this order:

    * any point while a bound of the contract, ``issue_age_min``, ``issue_age_max`` or
      ``cover_end_age_max``, is not a whole number below ``2**53``, 0 or more: a NaN bound
      fails every comparison, and so refuses nothing;
    * a point issued below ``issue_age_min``, 18, or above ``issue_age_max``, 65;
    * one whose cover runs past attained age ``cover_end_age_max``, 75;
    * one whose cover ends at or before its issue age, which covers no month;
    * one whose cover had ended by the valuation date, ``duration_mth`` at or past
      :func:`expiry_mth`, which an in-force extract should not carry;
    * any point while a Reference is off its domain, which the message names.  NaN and the
      infinities are outside every one:

      - ``ptia_ratio``, 0 or more: below 0 a PTIA rate is negative, and a NaN makes every
        count NaN;
      - ``suicide_year1_factor`` and ``acc_share``, from 0 to 1: the share of the first
        year's deaths the cover answers for, and the share of claims that are accidental;
      - ``tech_rate`` and ``tariff_drift``, above -1: the discount factor and the card each
        raise 1 plus the rate to a number of years, which at -1 divides by 0 or takes the
        card to nothing, and below it changes sign every year;
      - ``shock_lapse_beta``, 0 or more, below which a rise in the cotisation would hold
        policies in force; and ``shock_lapse_g0``, any finite number, whose NaN
        :func:`shock_lapse_factor`'s ``max`` would lose;
      - ``sel_lapse_lambda``, 0 or more, a loading; and ``sel_lapse_ref``, from 0 to 1, a
        share of the cohort, whose NaN :func:`sel_lapse_factor`'s ``max`` would lose;
      - ``acq_expense``, ``maint_expense``, ``claim_expense``, ``comm_rate_init`` and
        ``comm_rate_renew``, 0 or more, below which an expense is an income;
      - ``expense_infl``, -1 or more, below which the charge changes sign every year;
      - ``roll_fwd_tol``, 0 or more: at an infinity every check passes anything.

    The rules read this Space's References, which ``Data`` cannot see, so they are checked
    here.  The bounds are the product's limits (``product-spec.md``), the contract the
    compiled model's caches are sized from (``spec_sec.py``): a frame of at most 57 years
    and the future horizon, and attained ages 18 to 74 on both age tables.  Every report and
    every check reads this cells first, so no point outside them is projected.  Each check
    is a comparison no NaN passes, a finite bound written as the largest float,
    1.7976931348623157e308, and met by the Reference as a double, ``float()`` of it: beside
    a number in single precision numpy casts the bound itself to an infinity, which an
    infinite one is not past.  Each Reference is printed as the compiled model types it, so
    that the messages are the same in both engines whether it is set as an int or a float:
    one its own domain refuses through ``float()``, and a bound a point is past through
    ``int()``.  The three bounds are ints there, which a fraction set on one is cut to,
    where modelx refuses it: they are set as whole numbers.  That ``q_d + q_p`` stays at 1
    or less depends on the table and the lapse path too, so :func:`decr_rate` holds it,
    month by month.
    """
    x = issue_age()
    end = cover_end_age()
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
    if not (cover_end_age_max >= 0                                   # noqa: F821
            and cover_end_age_max < 9007199254740992.0               # noqa: F821
            and cover_end_age_max == cover_end_age_max // 1):        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: cover_end_age_max must be a whole number "
            f"below 2**53, 0 or more, not {float(cover_end_age_max)}")  # noqa: F821
    if x < issue_age_min:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is below "
            f"issue_age_min, {int(issue_age_min)}")                  # noqa: F821
    if x > issue_age_max:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is above "
            f"issue_age_max, {int(issue_age_max)}")                  # noqa: F821
    if end > cover_end_age_max:                                      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the cover runs to attained age {end}, "
            f"past cover_end_age_max, {int(cover_end_age_max)}")     # noqa: F821
    if end <= x:
        raise ValueError(
            f"point_id {point_id()}: the cover ends at attained age {end}, at "
            f"or before the issue age, {x}: it covers no month")
    if d >= expiry_mth():
        raise ValueError(
            f"point_id {point_id()}: duration_mth {d} is at or past the end of "
            f"cover, policy month {expiry_mth()}")
    if not (ptia_ratio >= 0.0                                        # noqa: F821
            and float(ptia_ratio) <= 1.7976931348623157e308):        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: ptia_ratio must be a finite number, 0 or "
            f"more, not {float(ptia_ratio)}")                        # noqa: F821
    if not (suicide_year1_factor >= 0.0 and suicide_year1_factor <= 1.0):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: suicide_year1_factor must be a number "
            f"from 0 to 1, not {float(suicide_year1_factor)}")       # noqa: F821
    if not (acc_share >= 0.0 and acc_share <= 1.0):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: acc_share must be a number from 0 to 1, "
            f"not {float(acc_share)}")                               # noqa: F821
    if not (tech_rate > -1.0                                         # noqa: F821
            and float(tech_rate) <= 1.7976931348623157e308):         # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: tech_rate must be a finite number above "
            f"-1, not {float(tech_rate)}")                           # noqa: F821
    if not (tariff_drift > -1.0                                      # noqa: F821
            and float(tariff_drift) <= 1.7976931348623157e308):      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: tariff_drift must be a finite number "
            f"above -1, not {float(tariff_drift)}")                  # noqa: F821
    if not (shock_lapse_beta >= 0.0                                  # noqa: F821
            and float(shock_lapse_beta) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: shock_lapse_beta must be a finite number, "
            f"0 or more, not {float(shock_lapse_beta)}")             # noqa: F821
    if not (float(shock_lapse_g0) >= -1.7976931348623157e308         # noqa: F821
            and float(shock_lapse_g0) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: shock_lapse_g0 must be a finite number, "
            f"not {float(shock_lapse_g0)}")                          # noqa: F821
    if not (sel_lapse_lambda >= 0.0                                  # noqa: F821
            and float(sel_lapse_lambda) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: sel_lapse_lambda must be a finite number, "
            f"0 or more, not {float(sel_lapse_lambda)}")             # noqa: F821
    if not (sel_lapse_ref >= 0.0 and sel_lapse_ref <= 1.0):          # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: sel_lapse_ref must be a number from 0 to "
            f"1, not {float(sel_lapse_ref)}")                        # noqa: F821
    if not (acq_expense >= 0.0                                       # noqa: F821
            and float(acq_expense) <= 1.7976931348623157e308):       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: acq_expense must be a finite number, 0 or "
            f"more, not {float(acq_expense)}")                       # noqa: F821
    if not (maint_expense >= 0.0                                     # noqa: F821
            and float(maint_expense) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: maint_expense must be a finite number, 0 "
            f"or more, not {float(maint_expense)}")                  # noqa: F821
    if not (claim_expense >= 0.0                                     # noqa: F821
            and float(claim_expense) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: claim_expense must be a finite number, 0 "
            f"or more, not {float(claim_expense)}")                  # noqa: F821
    if not (comm_rate_init >= 0.0                                    # noqa: F821
            and float(comm_rate_init) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: comm_rate_init must be a finite number, 0 "
            f"or more, not {float(comm_rate_init)}")                 # noqa: F821
    if not (comm_rate_renew >= 0.0                                   # noqa: F821
            and float(comm_rate_renew) <= 1.7976931348623157e308):   # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: comm_rate_renew must be a finite number, "
            f"0 or more, not {float(comm_rate_renew)}")              # noqa: F821
    if not (expense_infl >= -1.0                                     # noqa: F821
            and float(expense_infl) <= 1.7976931348623157e308):      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_infl must be a finite number, -1 "
            f"or more, not {float(expense_infl)}")                   # noqa: F821
    if not (roll_fwd_tol >= 0.0                                      # noqa: F821
            and float(roll_fwd_tol) <= 1.7976931348623157e308):      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: roll_fwd_tol must be a finite number, 0 "
            f"or more, not {float(roll_fwd_tol)}")                   # noqa: F821
    return expiry_mth() - d


def t_entry():
    """The first month the policy is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion over months: the count, the lapse
    ratio, the cohort's share in force and the cotisations collected open there, from the
    opening state, and none reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether month t is inside cover: issued, and not yet expired.

    ``0 <= duration_mth(t) < expiry_mth()``.  False before issue, and from
    ``t = proj_len()`` on, where cover has ceased.  Outside cover every rate, factor, amount
    and flow is 0 and every flag False, and no table is read at a policy year or an attained
    age the policy does not have; the one quantity that runs on is the count, which holds
    the expiring cohort at ``t = proj_len()``.
    """
    return 0 <= duration_mth(t) < expiry_mth()


def duration_init():
    """The policy year entering month 0, 0-based: the one the history columns are struck in.

    ``max(duration_mth_init() - 1, 0) // 12``, the completed policy years of the month
    before the valuation date, since :func:`tariff_factor_init` and :func:`prem_pp_init` are
    measured before month 0's own events.  Mid-year it is ``duration(0)``, the year under
    way; on a valuation on an anniversary it is one less, the year the anniversary closes,
    so that the years from ``duration_init() + 1`` on are repriced inside the frame, at
    today's card and References, the one opening at ``t = 0`` among them.  0 on a point not
    yet in force, whose first year is struck in the frame too, at issue.
    """
    return max(duration_mth_init() - 1, 0) // 12


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from issue, and the two move together.  A closed form, where
    ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers, without a
    chain of calls as long as the frame.  Negative before issue.  It is the ``t`` of the
    technical notes and of :mod:`~.TD_FR_S`, and what the modal premium cycle and the
    *délai d'attente* window are counted in.
    """
    return duration_mth_init() + t


def duration(t):
    """Completed policy years at the start of month t: ``duration_mth(t) // 12``.

    0-based, as ``duration`` is throughout lifelib: 0 through the whole of the first
    policy year, and negative before issue, where nothing reads it.  Every contractual
    schedule in this product is annual, so this is what the attained age, the tariff
    re-read, the suicide year and the commission year are keyed on, and the ``y`` of every
    ``_py(y)`` cells.
    """
    return duration_mth(t) // 12


def policy_year(t):
    """y: the contractual **1-based** policy year containing month t, ``duration(t) + 1``.

    1 through a policy's first twelve months, 6 at ``t = 0`` on a policy valued on its fifth
    anniversary.  Derived from the policy clock and never indexed by: it exists because two
    shipped inputs are keyed by a contractual policy year — *lapse_table.csv* (years 1-4)
    and *benefit_schedule.csv* (years 1-57) — and those lookups must map through this cells
    rather than pass ``t`` raw.  See :func:`lapse_rate_base` and :func:`benefit_factor`.
    Expense inflation, which :mod:`~.TD_FR_S` keys on it, runs on the valuation clock here
    (:func:`inflation_factor`).
    """
    return duration(t) + 1


def age(t):
    """x(t): the attained age in month t's policy year, ``issue_age() + duration(t)``.

    The age steps on the **policy anniversary** — at policy months 12, 24, ..., whichever
    ``t`` they fall on — not on 1 January and not monthly; the monthly grid does not make it
    finer.  On the *différence de millésime* basis — see :func:`issue_age` for why that
    matters more here than the choice would in a UK or US model.
    """
    return issue_age() + duration(t)


def prem_rate_py(y):
    """r(x): the tariff rate of **policy year** y, 0-based, as a fraction of SA.

    The card's rate, as its file holds it, at the attained age of policy year ``y``,
    ``issue_age() + y``, times the re-ratings the file does not hold by then.  Keyed by the
    policy year, as :func:`disc_factor` is, and not by a month: the ``constante``
    equivalence asks for every year of cover from issue, and a policy month passed as ``t``
    is another month on the valuation clock (USLIB-SEC-PLAN.md R1a).  It is the one cells
    that reads the rate card.

    A **table lookup and nothing else**.  The published grid steps +38 % from age 59 to 60
    against a trend of about +8 % a year, and a fitted curve smooths that step away — so
    ``1.56/1.13 = 1.380531`` between the third policy year and the second of the worked
    configuration is a test of the premium engine, not a coincidence.

    ``tariff_drift`` is 0 in the base run: two of the eight retrieved carriers reserve an
    express right to reprice the class for experience, but freezing the card at its vintage
    is what keeps the base run reproducible from cited data alone.  A re-rating of the card
    is an annual act, so the factor steps at the policy anniversary:
    :func:`tariff_factor_init`, the re-ratings before month 0 that the file does not hold,
    then one factor of ``1 + tariff_drift`` for each anniversary from month 0 on,
    ``y - duration_init()``, one at the valuation date among them.  On a point not yet in
    force that is :mod:`~.TD_FR_S`'s ``(1 + drift)^duration(t)``, from 1 at issue.  The card
    itself is a 2019-2021 edition — use it for shape, not for level.  What a policy in force
    pays for its year under way is :func:`prem_pp_init`, whatever the card says of that
    year, and a year closed before the valuation date is read by no projection of a point in
    force.

    The card is a row of ``Data.premium_rate_table_array``, held from the card's first age.
    An age the point's card does not rate raises ``ValueError``, naming the point, the age
    and the card, where :mod:`~.TD_FR_S`'s lookup raises ``KeyError``.

    The drift's exponent is a whole number of years, so the power is real whatever the base,
    which :func:`proj_len` holds above 0.  Within the frame it passes the largest float only
    where ``tariff_drift`` is above about 320,000 a year.  Python's float power raises
    ``OverflowError`` past the largest float, where C's ``pow`` gives an infinity, so where
    the power is infinite from a finite base the cells calls Python's own, which raises the
    platform's message in the compiled model as in modelx (USLIB-SEC-PLAN.md,
    *Record -- M22*); modelx never reaches the call, its own power raising first.  The
    Reference is read through ``float()``, as a compiled model holds it: a base in single
    precision passes its own largest float sooner, and Python's power refuses to take it.
    """
    c = premium_rate_code()
    a = issue_age() + y
    first = data.card_age_first()[c]                                 # noqa: F821
    if a < first or a > data.card_age_last()[c]:                     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: premium_rate_table.csv has no rate at "
            f"attained age {a} on the card "
            f"{data.model_point_table()['premium_rate_id'][point_id()]}")  # noqa: F821
    base = 1.0 + float(tariff_drift)                                 # noqa: F821
    n = y - duration_init()
    drift = base ** n
    if drift - drift != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return (float(data.premium_rate_table_array()[c, a - first])     # noqa: F821
            * (tariff_factor_init() * drift))


def prem_rate(t):
    """r(x): the tariff rate at the attained age of month t's policy year, a fraction of SA.

    :func:`prem_rate_py` of the policy year containing month t: the card is re-read on the
    **anniversary only**, so the rate is constant across the twelve months of a policy year,
    like everything else contractual here, and
    ``prem_rate(24)/prem_rate(12) = 1.56/1.13 = 1.380531`` on the worked configuration
    issued at ``t = 0``.  It is the card's rate and not the policy's: in the months a point
    in force has left of its year under way, the cotisation charged was struck before the
    valuation date (:func:`prem_pp`), on the card of that day.  Zero outside cover.
    """
    return prem_rate_py(duration(t)) if is_active(t) else 0.0


def prem_freq_load():
    """phi: the fractionation multiplier for this policy's payment frequency.

    1.0000 annual, 1.0250 half-yearly, 1.0400 quarterly and monthly.  A multiplier
    embedded in the cotisation TTC, and one of only three disclosed charge figures in the
    whole source corpus.
    """
    return float(data.prem_freq_load()[idx])                         # noqa: F821


def prem_freq_fee():
    """The fixed annual *frais d'échéance* for this policy's payment frequency, in euros.

    3 € half-yearly, 6 € quarterly, 18 € monthly over twelve instalments, nil annual.  A
    **euro amount, not a second percentage** — applying it as a percentage load, or
    applying the fractionation loading and then billing the fee on top of it as a
    percentage, overstates premium income.  See :func:`prem_pp`.
    """
    return float(data.prem_freq_fee()[idx])                          # noqa: F821


def prem_instalments():
    """The number of cotisation instalments per policy year: 1 / 2 / 4 / 12.

    Read from the ``instalments`` column of *freq_loading_table.csv*, which ships beside
    the loading and the fee and names the cycle those two charges exist to price.  On the
    annual grid :mod:`~.TD_FR_S` first ran on, the column could not be used for anything —
    the whole loaded cotisation was charged once at the start of the year whatever the mode,
    which made the fractionation loading a charge for a service the model never rendered.
    On the monthly grid it drives :func:`prem_cycle` and :func:`prem_inst_pp`.
    """
    return int(data.prem_instalments()[idx])                         # noqa: F821


def prem_cycle():
    """Months between instalments: 12 annual, 6 half-yearly, 3 quarterly, 1 monthly.

    ``12 // prem_instalments()`` — arithmetic of the elected mode rather than an
    assumption, so it is written in ``Data.prem_cycle``, for every point at once, rather
    than held in a Reference.
    """
    return int(data.prem_cycle()[idx])                               # noqa: F821


def prem_due(t):
    """Whether a cotisation instalment falls due at the **beginning** of month t.

    ``duration_mth(t) % prem_cycle() == 0``.  An annual payer is due in the first month of
    every policy year and nowhere else; a monthly payer is due in every month.  The
    *fractionnement* is the one cycle in this product the **model point** chooses rather
    than the contract, so it is collected on its own cycle and not on the anniversary, and
    it is counted from issue: a half-yearly payer valued at month 72 is due at ``t = 0``,
    and one valued at 75 at ``t = 3``.  False outside cover: Python's remainder makes policy
    month -12, a year before issue, a due month like any other.
    """
    return is_active(t) and duration_mth(t) % prem_cycle() == 0


def prem_tariff_pp_py(y):
    """SA r(x) f phi: the tariff cotisation per policy of **policy year** y, before the fee.

    The rule the source states in its own worked examples: 20 000 € at attained age 34
    gives 20 000 x 0,15/100 = 30 € for one year, and 150 000 € at attained age 49 gives
    900 €.  The same rule at attained age 58 gives 1 575,00 €.  On :func:`prem_rate_py`'s
    rate, and keyed by the policy year as it is.
    """
    return sum_assured() * prem_rate_py(y) * rating_factor() * prem_freq_load()


def prem_tariff_pp(t):
    """SA r(x(t)) f phi: the tariff cotisation per policy in period t, before the fee.

    :func:`prem_tariff_pp_py` of the policy year containing month t, and zero outside cover.
    On the ``revisable`` form :func:`prem_pp` is this plus the fee in every policy year
    repriced inside the frame; in the year a point in force has under way it is what today's
    card would ask, and :func:`prem_pp_init` what is charged.
    """
    return prem_tariff_pp_py(duration(t)) if is_active(t) else 0.0


def disc_factor(y):
    """v^y: the discount factor at ``tech_rate`` for **policy year** y, 0-based.

    The argument is a policy year and not a month: the ``constante`` equivalence is an
    annual construction and stays one on the monthly grid, so re-striking it month by
    month would move ``P_lev`` and break the identity the notes assert.  The published
    cash flows are undiscounted; this rate exists to strike the level cotisation and for
    nothing else.  0,5 % p.a. **[std]**, which is what the Institut des actuaires' own
    illustrations for a death cover use and is well inside the art. A. 132-1 cap of
    min(3,5 %, 60 % TME).

    The exponent is a whole number of years, so the power is real whatever the base, which
    :func:`proj_len` holds above 0.  Over the longest cover it passes the largest float only
    where ``tech_rate`` is within about 3e-6 of -1; there the cells raises Python's
    ``OverflowError`` in both engines, as :func:`prem_rate_py` does.
    """
    base = 1.0 + float(tech_rate)                                    # noqa: F821
    v = base ** (-y)
    if v - v != 0.0 and base - base == 0.0:
        raise float.__pow__(base, -y)
    return v


def pols_tariff(y):
    """p_tau(y): tariff survivorship entering **policy year** y, with no lapse.

    ``p_tau(0) = 1``, ``p_tau(y+1) = p_tau(y) (1 - q_d - q_p)`` on the **table** rates of
    that policy year, :func:`mort_rate_base_py` and :func:`ptia_rate_base_py`.  Like
    :func:`disc_factor` this is a policy-year recursion and not a monthly one: it is the
    tariff basis of an annual equivalence struck at issue, and spreading it over months
    would change the level cotisation the notes publish while adding nothing.  Using the
    table rates rather than the behaviourally loaded ones is both the actuarially right
    basis and what keeps the derivation acyclic — the loaded death rate depends on the lapse
    path, which on the ``constante`` form would depend on the premium the equivalence is
    about to produce.
    """
    if y <= 0:
        return 1.0
    return pols_tariff(y - 1) * (
        1.0 - mort_rate_base_py(y - 1) - ptia_rate_base_py(y - 1))


def tariff_annuity():
    """The annuity-due factor of the equivalence: ``sum v^y p_tau(y)`` over the cover years.

    15,449728 on the worked configuration, and ``P_lev x 15,449728 = 60 476,25 €`` is the
    present value of the revisable stream on the same basis — the identity that *does*
    hold between the two premium forms, as against the projected premium totals, which do
    not.  Summed over ``range(proj_len_y())``: the equivalence is annual, so it is struck
    over policy years and is unchanged by the monthly grid.

    :mod:`~.TD_FR_S` sums the terms with Python's ``sum``, which compensates from Python
    3.12, Neumaier's improvement of Kahan's summation; here the loop is written out, the
    error of each addition carried and added back at the end where it is a finite number
    other than zero, ``abs(float(c)) <= 1.7976931348623157e308``, the largest double, so the
    sum is ``sum``'s, bit for bit, and compiled it is C on doubles, added in the order
    written.  The error is met as a double, ``float()`` of it: beside a number in single
    precision numpy casts the bound itself to an infinity, which an infinite one is not
    past.  A plain sum would part from ``sum``'s, and the level cotisation is struck on it.
    """
    total = 0.0
    c = 0.0
    for y in range(proj_len_y()):
        x = disc_factor(y) * pols_tariff(y)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        total = total + c
    return total


def tariff_prem_pv():
    """The present value of the revisable cotisation stream on tariff survivorship.

    ``sum v^y p_tau(y) SA r(x(y)) f phi``; 60 476,2476 € on the worked configuration, the
    tariff cotisation being read at each policy year, :func:`prem_tariff_pp_py`.  The
    fixed *frais d'échéance* is deliberately outside it: the fee is the same amount under
    either premium form, so it neither belongs in the equivalence nor changes it.  Summed as
    :func:`tariff_annuity` sums.
    """
    total = 0.0
    c = 0.0
    for y in range(proj_len_y()):
        x = disc_factor(y) * pols_tariff(y) * prem_tariff_pp_py(y)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        total = total + c
    return total


def prem_level_pp():
    """P_lev: the level cotisation of the ``constante`` form, before the fee.

    ``level_premium()`` where the model point supplies one, otherwise
    ``tariff_prem_pv() / tariff_annuity()`` — a survivorship-and-discount-weighted average
    of the same grid rates, 3 914,3891 € on the worked configuration, unchanged by the
    monthly grid because the equivalence never left the annual one.  Read another way,
    ``P_lev / SA`` is the ``v^y p_tau(y)``-weighted mean of the seventeen grid rates,
    2,60959276 %, which reaches the same figure without ever forming the premium stream.

    The equivalence is struck once, at issue, so a point in force always supplies its own
    (:func:`level_premium`), and only new business strikes one, at the References of the
    valuation date.  Not read at all on the ``revisable`` form.

    An annuity of 0, which only a ``ptia_ratio`` that takes the tariff survivorship below 0
    makes, divides by zero, which raises Python's ``ZeroDivisionError`` in both engines.
    """
    if has_level_premium():
        return level_premium()
    pv = tariff_prem_pv()
    annuity = tariff_annuity()
    if annuity == 0.0:
        raise ZeroDivisionError("float division by zero")
    return pv / annuity


def prem_pp_py(y):
    """P: the **annual** cotisation per in-force policy of **policy year** y, 0-based.

    Struck at the renewal that opens the year, on the card and References of that day, so on
    a point in force the years struck before the valuation date are history: the year
    entering month 0, :func:`duration_init`, is :func:`prem_pp_init`, and on a point valued
    mid-year the one before it is :func:`prem_pp_prev_init`.  No earlier year is carried,
    since no formula reads one, and asking for it raises ``ValueError``, naming the point.

    Every later year is struck inside the frame, the year an anniversary at the valuation
    date opens among them: the tariff amount :func:`prem_tariff_pp_py` on the ``revisable``
    form and ``P_lev`` on the ``constante`` form, **plus the fixed frais d'échéance once**.
    The two fractionation charges are of different kinds and are applied in different
    places: ``prem_freq_load`` is a multiplier inside :func:`prem_tariff_pp_py`, and
    ``prem_freq_fee`` is a euro amount added here.  Charging the fee as a further
    percentage, or loading the already-loaded cotisation with it, overstates premium income.
    """
    if duration_mth_init() > 0 and y <= duration_init():
        if y == duration_init():
            return prem_pp_init()
        if y >= 0 and y == duration_init() - 1 and duration_mth_init() % 12 != 0:
            return prem_pp_prev_init()
        raise ValueError(
            f"point_id {point_id()}: the cotisation of policy year {y + 1} was "
            f"struck before the valuation date, and the model point carries none")
    base = prem_level_pp() if is_constante() else prem_tariff_pp_py(y)
    return base + prem_freq_fee()


def prem_pp(t):
    """P(t): the **annual** cotisation per in-force policy, month t's policy year, in euros.

    :func:`prem_pp_py` of the policy year containing month t, and zero outside cover.  It is
    the **annual** charge of that policy year and is flat across its twelve months, because
    the contract reprices "à chaque échéance annuelle" and not monthly; what is actually
    collected in month ``t`` is :func:`prem_inst_pp`, the instalment the elected
    *fractionnement* makes due.

    On the ``revisable`` form this cells is the whole French delta: it changes every year
    because the card is read at the new attained age, and over the worked configuration it
    runs from 1 575,00 € to 7 290,00 € — a factor of 4,6286 that depends only on the grid
    and not on the capital.  On a point in force, the year under way keeps the cotisation
    its last renewal struck, and every renewal from the valuation date on reads today's
    card.
    """
    return prem_pp_py(duration(t)) if is_active(t) else 0.0


def prem_inst_pp(t):
    """P_inst(t): the cotisation instalment actually collected per policy in month t.

    ``prem_pp(t) / prem_instalments()`` in a month :func:`prem_due` makes due, zero
    otherwise, so the instalments of a policy year sum to exactly the year's annual
    cotisation — the fee included, which is what *freq_loading_table.csv* itself says of
    the monthly mode ("18 EUR frais d'echeance over 12 instalments").  An annual payer
    therefore collects the whole 1 575,00 € in the first month of the policy year and
    nothing in the other eleven, which is what an annual-mode policy looks like on a
    monthly grid; model point 4 is the contrast, twelve instalments of 77,77 €.  On a
    fractionated point valued mid-year, the instalments left of the year under way are
    shares of the cotisation its last renewal struck, :func:`prem_pp_init`.

    This is what the fractionation loading and the *frais d'échéance* were charging for
    all along, and it is the one place the finer grid changes an answer rather than its
    resolution: on a fractionated point the instalments after the first are collected on
    a block that has already lost lives, so the premium-cessation rule of the contracts
    finally bites where an annual grid could not express it.
    """
    return prem_pp(t) / prem_instalments() if prem_due(t) else 0.0


def mort_rate_base_py(y):
    """The **annual** table death rate at the attained age of **policy year** y, 0-based.

    A **[std]** Gompertz-form proxy, ``0.00400 x 1.09^(age - 58)``, not a homologated or
    fitted table: the regulatory TH 00-02 / TF 00-02 tables are annexed to an *arrêté* and
    are cited by name rather than redistributed, and no French insurer publishes a basis.
    Indexed by attained age alone — sex may not enter a French tariff written from
    21 December 2012, and the proxy carries no *décalage d'âge* — the annexed shifts are
    required only for *contrats en cas de vie* other than annuities, which a temporaire
    décès is not, and a shift applied to a table that was never homologated would be
    theatre in any case.

    Keyed by the policy year, as :func:`prem_rate_py` is, because the ``constante``
    equivalence asks for every year of cover from issue.  It is the one cells that reads
    *mort_table.csv*, from ``Data.mort_table_array`` at the age less the table's first, and
    an age outside the table's, ``Data.mort_age_first`` to ``Data.mort_age_last``, raises
    ``ValueError``, naming the point and the age, where :mod:`~.TD_FR_S`'s lookup raises
    ``KeyError``.
    """
    a = issue_age() + y
    first = data.mort_age_first()                                    # noqa: F821
    if a < first or a > data.mort_age_last():                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv has no rate at attained "
            f"age {a}")
    return float(data.mort_table_array()[a - first])                 # noqa: F821


def mort_rate_base(t):
    """The **annual** table death rate at the attained age of month t's policy year.

    :func:`mort_rate_base_py` of the policy year containing month t, and zero outside cover,
    where the policy has no age the table is read at.
    """
    return mort_rate_base_py(duration(t)) if is_active(t) else 0.0


def sel_lapse_factor(t):
    """The selective-lapsation loading on mortality in period t **[std]**.

    ``1 + lambda max(0, w_cum - w_ref)``, ``w_cum`` the cumulative lapse ratio at the
    anniversary that opened the policy year.  Lapsers are healthier than persisters, so a
    block that has already shed a large proportion of its lives carries impaired mortality
    on the remainder.  The effect is larger on this product than on a UK level-premium
    term policy, because cumulative lapse reaches 64,9 % of the original cohort over the
    worked configuration's seventeen years.

    ``w_cum`` is read **at the anniversary**, :func:`lapse_cum_prev_anniv`, so the
    loading is one number for the whole policy year and :func:`mort_rate` stays the
    *annual* rate of that year, as the library's ``*_rate`` / ``*_rate_mth`` split
    requires.  Letting it drift month by month would be a second modelling change
    smuggled in beside the grid change: the module was only ever calibrated as an annual
    experience statement, and a within-year drift would break the anniversary
    equivalence without buying anything.  On a point valued mid-year that anniversary
    precedes the valuation date, and its ratio is an opening-state column.

    Off in the base run (``sel_lapse_lambda = 0``), where it returns 1 in every covered
    month without reading the lapse ratio at all — the short circuit is what keeps the
    ``constante`` premium derivation from depending on the lapse path it feeds.  Zero
    outside cover.
    """
    if not is_active(t):
        return 0.0
    if sel_lapse_lambda == 0.0:                                      # noqa: F821
        return 1.0
    return 1.0 + sel_lapse_lambda * max(                             # noqa: F821
        0.0, lapse_cum_prev_anniv(t) - sel_lapse_ref)                # noqa: F821


def mort_rate(t):
    """q_d(t): the **annual** dependent death rate of the policy year containing month t.

    The table rate times the selective-lapsation loading, capped at 1 — the vector the
    technical notes tabulate, kept annual as the library-wide convention requires.
    :func:`mort_rate_mth` is the rate actually applied in the month.  Dependent means a
    rate of decrement in a two-decrement table rather than an independent
    single-decrement rate, so it **adds** to :func:`ptia_rate` rather than compounding
    with it: an implementation using ``1 - (1 - q_d)(1 - q_p)`` gets 0.00479680 against
    0.00480000 in the first year of the worked configuration.  That additivity is also
    why the two rates are converted to the month **together** rather than apart; see
    :func:`decr_rate_mth`.

    The cap puts its bound second, ``min(q, 1.0)``, so that a missing input, a NaN,
    stays NaN, where ``min(1.0, q)`` would read it as 1.
    """
    return min(mort_rate_base(t) * sel_lapse_factor(t), 1.0)


def ptia_rate_base_py(y):
    """The PTIA rate on the tariff basis in **policy year** y, before any loading.

    ``ptia_ratio x mort_rate_base_py(y)`` while the cover is on, and **exactly zero** from
    the first policy year with ``issue_age() + y >= ptia_end_age()``.  Used by
    :func:`pols_tariff`, so that the ``constante`` equivalence is struck on the tariff
    decrements alone.

    Left uncapped, unlike :func:`ptia_rate`: it feeds the pricing survivorship
    :func:`pols_tariff` alone, and no decrement of the projection reads it.
    """
    if issue_age() + y >= ptia_end_age():
        return 0.0
    return ptia_ratio * mort_rate_base_py(y)                         # noqa: F821


def ptia_rate_base(t):
    """The PTIA decrement rate on the tariff basis, before any behavioural loading.

    :func:`ptia_rate_base_py` of the policy year containing month t, and zero outside cover.
    No formula of the projection reads it: the equivalence it feeds in :mod:`~.TD_FR_S` is
    struck on policy years, and here asks :func:`ptia_rate_base_py` for them.
    """
    return ptia_rate_base_py(duration(t)) if is_active(t) else 0.0


def ptia_rate(t):
    """q_p(t): the **annual** dependent PTIA rate of the policy year containing month t.

    ``ptia_ratio x mort_rate(t)`` while the cover is on, and **exactly zero** from the
    first period with ``age(t) >= ptia_end_age()`` — a hard gate on the attained age,
    not a taper, because "the PTIA capital is an anticipated payment of the death capital
    and its payment ends the contract" means the life is gone from ``pols_if``, and the
    cover either attaches at that age or does not.  Zero outside cover too.  The gate reads
    the policy clock and nothing else, so a point in force past it carries no state for it.

    ``ptia_ratio = 0.20`` is a pure placeholder **[std]**: no retrieved French source
    gives a PTIA incidence rate at any age, and the only public French figure touching
    PTIA at all is an underwriting-outcome statistic that says nothing about incidence.
    It is the assumption in this model most in need of a real source, and it moves 7,1 %
    of total claims on the worked configuration.

    Capped at 1, the bound second, ``min(q, 1.0)``, as :func:`mort_rate` is, so that a
    NaN ``ptia_ratio`` stays NaN and a ratio that takes the product past 1 gives 1: either
    way :func:`decr_rate` refuses the month.
    """
    if not is_active(t) or age(t) >= ptia_end_age():
        return 0.0
    return min(ptia_ratio * mort_rate(t), 1.0)                       # noqa: F821


def decr_rate(t):
    """q_d(t) + q_p(t): the **annual** insured decrement of month t's policy year.

    The two-decrement table's total rate of exit through a claim.  It is named because
    the additive dependent-rate convention needs somewhere to live on a monthly grid: it
    is this sum, and not either rate alone, that the annual recursion applies and that the
    monthly conversion must reproduce.  See :func:`decr_rate_mth`.

    The notes require ``q_d + q_p < 1``, and each rate is capped at 1 on its own, so their
    sum can still pass it.  A sum above 1, or one that is not a number, raises
    ``ValueError`` here, naming the point, the month, the two rates and ``ptia_ratio``, in
    the first month it is met, where :mod:`~.TD_FR_S` caps it at 1 and projects every life
    out through a claim: a decrement no table can hold is a fault of the inputs, not a
    certainty of claiming.  At exactly 1 every life in force does claim in the month, and
    the sum is accepted.
    """
    q = mort_rate(t) + ptia_rate(t)
    if not q <= 1.0:
        raise ValueError(
            f"point_id {point_id()}: the insured decrement decr_rate({t}) is "
            f"{q}, not a number from 0 to 1: an annual death rate of {mort_rate(t)} "
            f"and an annual PTIA rate of {ptia_rate(t)}, under ptia_ratio "
            f"{float(ptia_ratio)}")                                  # noqa: F821
    return q


def decr_rate_mth(t):
    """The monthly insured decrement applied in month t **[std]**.

    ``1 - (1 - q_d - q_p)^(1/12)``: the constant-force conversion of the **combined**
    annual rate, derived geometrically and not by dividing by twelve, so that twelve
    months of it compound back to exactly ``q_d + q_p`` — the factor the annual-step
    model applied at the anniversary.

    Converting the two rates **separately** and adding the results is the tempting
    reading and it is wrong here, because ``q_d`` and ``q_p`` are dependent rates of one
    table: ``(1-(1-q_d)^(1/12)) + (1-(1-q_p)^(1/12))`` gives a twelve-month insured
    survival of 0.9952029339 against the annual model's 0.9952000000 at the anchor cell,
    an error already 2.6e-6 at the first anniversary and 1.0e-5 in ``pols_if`` by the end
    of the run.  No French source states a conversion convention for any decrement, so
    the choice is a standardization; what is not optional is that it reproduce the annual
    factor.  :func:`mort_rate_mth` and :func:`ptia_rate_mth` split this back in the rates'
    own proportion.
    """
    return 1.0 - (1.0 - decr_rate(t)) ** (1.0 / 12.0)


def mort_rate_mth(t):
    """q_dm(t): the monthly death rate applied in month t **[std]**.

    The combined monthly insured decrement split in the annual rates' own proportion,
    ``decr_rate_mth(t) * q_d(t) / (q_d(t) + q_p(t))``, and zero where the whole insured
    decrement is.  Splitting proportionally is what keeps
    ``ptia_rate_mth(t) / mort_rate_mth(t) = ptia_ratio`` exactly wherever
    :func:`ptia_rate`'s cap does not bind — the acceleration ratio the product is built on
    — while twelve months of ``q_dm + q_pm`` still compound back to the year's
    ``q_d + q_p``.  Where the PTIA gate has closed, ``q_p = 0`` and this
    degenerates to the house form ``1 - (1 - q_d)^(1/12)``.

    The denominator is the sum ``q_d + q_p`` as :mod:`~.TD_FR_S` writes it, which keeps it
    apart from a :func:`decr_rate` it caps; here :func:`decr_rate` is that same sum, refused
    past 1.
    """
    d = mort_rate(t) + ptia_rate(t)
    return 0.0 if d == 0.0 else decr_rate_mth(t) * mort_rate(t) / d


def ptia_rate_mth(t):
    """q_pm(t): the monthly PTIA rate applied in month t **[std]**.

    ``decr_rate_mth(t) * q_p(t) / (q_d(t) + q_p(t))``, and zero where the whole insured
    decrement is — in particular exactly zero from the first month at or beyond
    ``ptia_end_age()``, because :func:`ptia_rate` is.  Identically
    ``ptia_ratio * mort_rate_mth(t)`` while the cover is on and :func:`ptia_rate`'s cap does
    not bind, ``ptia_ratio * q_d(t) <= 1``, which is the acceleration ratio surviving the
    conversion untouched.  The denominator is the sum of the two rates, as in
    :func:`mort_rate_mth`.
    """
    d = mort_rate(t) + ptia_rate(t)
    return 0.0 if d == 0.0 else decr_rate_mth(t) * ptia_rate(t) / d


def lapse_rate_base(t):
    """The **annual** table lapse rate of month t's policy year **[std]**, before any shock.

    12 / 10 / 8 / 6 per cent **a year**, elevated in the first three years to absorb the
    30-day *renonciation* window and early-duration attrition, then flat.
    *lapse_table.csv* is keyed by the **contractual policy year**, 1 to 4, so the lookup
    maps through :func:`policy_year` — a policy's first twelve months read the file's policy
    year 1 — and policy years beyond the table take its last row, ``Data.lapse_last_year``.
    The rates stay annual; :func:`lapse_rate_mth` does the spreading.  **No observed range
    exists**: not one of the eight retrieved contracts and neither secondary guide publishes
    a lapse rate, so the shape is a modeler's construction and the levels are unsourced.
    What the contracts do tell us is that voluntary exit is easy and cheap, because there is
    nothing to forfeit.

    Zero outside cover: before issue :func:`policy_year` is 0 or less, where the file has no
    row.
    """
    if not is_active(t):
        return 0.0
    y = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[y])                        # noqa: F821


def shock_lapse_factor(t):
    """M_shock(t): the premium-shock lapse multiplier **[std]**; 1 in the base run.

    ``1 + beta max(0, P / P' - 1 - g0)``, ``P`` the annual cotisation of the policy year
    containing month t and ``P'`` that of the year before, each :func:`prem_pp_py`: the
    ratio is between **consecutive renewals**, which the notes write ``P(t)/P(t-12)``.
    Between consecutive months it would be 1 in eleven months of twelve and the module would
    never fire at all.  Where the last renewal fell before the valuation date both sides are
    history, :func:`prem_pp_init` over :func:`prem_pp_prev_init`; at the next one, which on
    a point valued on its anniversary is month 0's own, the closing year's alone is,
    :func:`prem_pp_init`.

    The revisable form hands the policyholder a rising bill, and the published grid's own
    +38 % step at age 60 is exactly where an affordability response would show; switched on
    it takes the value 1.420796 through the whole of policy year 3 of the worked
    configuration and 1 in every other year — the annual model's own behaviour in its third
    year, spread over that year's twelve months by :func:`lapse_rate_mth`.  Off by
    default (``shock_lapse_beta = 0``), and 1 through the whole of policy year 1, which has
    no previous renewal to compare with.  Zero outside cover.

    A multiplier past the largest float, which only a ``beta`` or a rise far outside the
    product makes, raises ``ValueError``, naming the point, the month and the two
    References: on a lapse rate of 0 the product would be NaN, which :func:`lapse_rate`'s
    bound reads as certain lapse.  The bound is met by the multiplier as a double,
    ``float()`` of it: beside a number in single precision, which either Reference given so
    can make it, numpy casts the bound itself to an infinity, which an infinite one is not
    past.  And a cotisation of 0 the year before, which only a ``tariff_drift`` next to -1
    makes, its powers falling below the smallest float, divides by zero, which raises
    Python's ``ZeroDivisionError`` in both engines.
    """
    if not is_active(t):
        return 0.0
    if shock_lapse_beta == 0.0 or duration(t) <= 0:                  # noqa: F821
        return 1.0
    now = prem_pp_py(duration(t))
    before = prem_pp_py(duration(t) - 1)
    if before == 0.0:
        raise ZeroDivisionError("float division by zero")
    f = 1.0 + shock_lapse_beta * max(                                # noqa: F821
        0.0, now / before - 1.0 - shock_lapse_g0)                    # noqa: F821
    if not float(f) <= 1.7976931348623157e308:
        raise ValueError(
            f"point_id {point_id()}: the premium-shock multiplier "
            f"shock_lapse_factor({t}) is {f}, not a finite number, under "
            f"shock_lapse_beta {float(shock_lapse_beta)} and shock_lapse_g0 "  # noqa: F821
            f"{float(shock_lapse_g0)}")                              # noqa: F821
    return f


def lapse_rate(t):
    """w(t): the **annual** lapse rate of the policy year containing month t.

    The table rate times the shock multiplier, capped at 1 — the vector the technical notes
    tabulate; :func:`lapse_rate_mth` is the rate actually applied at the end of the month.
    **Zero through the whole of the final policy year**, ``duration(t) >= proj_len_y() - 1``
    (policy months 192 to 203 on the worked configuration, whichever ``t`` they fall on):
    the end of that year is also the moment the cover expires, so a lapse and an expiry are
    the same event paying the same nothing, and the whole surviving population leaves as an
    expiry.  That is the notes' ``w(n - 1) = 0`` **[std]** — stated under *Lapse* and in
    step 9 of their processing order — and it is what reproduces their split of the closure
    identity, survivor term included.  The zero covers the **year** and not just its last
    month, because the notes name a policy year: zeroing only its last month would leave
    eleven months of 6 % lapse in the final year and move the expiring cohort from
    0,27886852 to about 0,266, contradicting the notes' own figure.  It moves no cash flow,
    only the split.  A lapse pays nothing at any duration; see :func:`claims`.  Zero outside
    cover too.

    The bound keeps :mod:`~.TD_FR_S`'s order, ``min(1.0, ...)``, as every lapse bound in the
    library does: it is no cap on mortality, and no NaN reaches it, ``Data`` holding the
    table's rates to 0 to 1 and :func:`shock_lapse_factor` its multiplier to a finite
    number.
    """
    if not is_active(t) or duration(t) >= proj_len_y() - 1:
        return 0.0
    return min(1.0, lapse_rate_base(t) * shock_lapse_factor(t))


def lapse_rate_mth(t):
    """w_m(t): the lapse rate applied at the **end** of month t **[std]**.

    ``1 - (1 - w)^(1/12)`` on the policy year's annual rate, derived geometrically and
    not by dividing by twelve, so that twelve months of it compound back to exactly that
    rate.  No exception is made for any month: unlike ``Term_US_S``, this product has no
    shock lapse tied to a named date inside a policy year, and the one rate the notes do
    put on a boundary — the zero of the final policy year — is a rate for the whole year
    rather than for a month of it.  No French source states a conversion convention for
    any decrement **[std]**.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def lapse_cum(t):
    """w_cum(t): the cumulative lapse proportion of the issued cohort before month t.

    A proportion of the policies issued, **not** a running total of :func:`lapse_rate`,
    and it drives a loading on *mortality* rather than on lapse.  A monthly recursion, read
    only at anniversaries — see :func:`lapse_cum_prev_anniv`.  At :func:`t_entry` it is
    :func:`lapse_cum_init`, the ratio reached at the valuation date, 0 on a point issued at
    or after it; each month after adds that month's lapses as a share of the issued cohort,
    :func:`cohort_frac` times the month's survivors' lapse rate, which :mod:`~.TD_FR_S`
    writes ``pols_lapse(t - 1) / pols_if_init()``, the same number.  Written without the
    count, it needs none of the policies issued, which a point in force does not carry.
    Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return lapse_cum_init()
    return (lapse_cum(t - 1)
            + cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1) - ptia_rate_mth(t - 1))
            * lapse_rate_mth(t - 1))


def lapse_cum_prev_anniv(t):
    """w_cum at the anniversary that opened the policy year containing month t.

    What the selective-lapsation loading of the year reads, which :mod:`~.TD_FR_S` writes
    ``lapse_cum(12 * duration(t))``, a policy month passed as ``t``: here that anniversary
    is month ``t - duration_mth(t) % 12``.  Where it falls before the first month on the
    books, through the rest of the year under way on a point valued mid-year, it is
    :func:`lapse_cum_prev_anniv_init`.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    s = t - duration_mth(t) % 12
    return lapse_cum(s) if s >= t_entry() else lapse_cum_prev_anniv_init()


def cohort_frac(t):
    """l(t) per policy issued: the issued cohort's share in force at the start of month t.

    The notes' in-force probability, ``l(0) = 1`` at issue, which :func:`lapse_cum` weights
    a month's lapse rate by.  At :func:`t_entry` it is :func:`cohort_frac_init`, the share
    still in force at the valuation date, 1 on a point issued at or after it; then the
    notes' recursion on the monthly rates, one cells a month.  It holds no count, so the
    count moves none of it: on a point standing for policies issued together it is
    ``pols_if(t)`` over the number issued.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return cohort_frac_init()
    return (cohort_frac(t - 1) * (1.0 - mort_rate_mth(t - 1) - ptia_rate_mth(t - 1))
            * (1.0 - lapse_rate_mth(t - 1)))


def pols_if(t):
    """l(t): the number of policies in force at the **start** of month t, row t's weight.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from month t - 1, plus month t's new
    business, before month t's decrements.  On a point issued at ``t = 0`` that is
    :mod:`~.TD_FR_S`'s ``pols_if``, the notes' recursion on the monthly rates,
    ``l(t+1) = l(t)(1 - q_dm(t) - q_pm(t))(1 - w_m(t))``.  This is the weight on every
    cash flow of the same :func:`result_cf` row.  Because the monthly rates compound back
    to the annual ones, the count at every policy anniversary is what an annual-step model
    would carry there.

    ``pols_if(proj_len())`` is defined and is the **expiring cohort** — the survivors
    whose cover simply runs out — because the notes' closure identity needs it.  It is
    read by the two roll-forward checks alone: it is never a weight on a cash flow, and
    :func:`result_cf` stops at ``t = proj_len() - 1``.  Zero before issue and after
    ``proj_len()``.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        the count carried in from month t - 1, before month t's new business:
        the survivors of month t - 1's two insured decrements and its lapses,
        out of month t - 1's ``BEF_DECR`` count.  At :func:`t_entry`, the
        first month on the books, it is :func:`pols_if_init`, the count in
        force at the valuation date (0 for a point issued at or after it),
        and the recursion reads no earlier month.  At ``t = proj_len()`` it
        is the expiring cohort, and zero before issue and after that.

    ``BEF_DECR``
        ``BEF_NB`` plus :func:`pols_new_biz`: l(t), the start of the month,
        before any decrement; what :func:`pols_if` returns, and the weight on
        that month's cash flows.

    ``BEF_LAPSE``
        after both insured decrements, before lapses — the notes' processing
        order takes deaths and PTIA claims at the end of the month and lapses
        after them **[std order]**, so this is the population lapses are
        taken from.  The two insured **monthly** rates are subtracted rather
        than compounded, because they are the proportional split of one
        two-decrement table's combined monthly rate.  Zero outside cover.

    ``AFT_DECR``
        l(t+1), the end-of-month state, which is ``BEF_NB`` at t + 1
        exactly, one product in one order.  In the final policy year
        :func:`lapse_rate` is zero, so in the last covered month this is the
        expiring cohort.  Zero outside cover.

    These are int References, 0 to 3, named as :mod:`~.TD_FR_S`'s strings (the Space
    docstring's *Codes*).  ``BEF_NB`` is the one timing running in force adds, as
    ``basiclife.BasicTerm_SE`` names it; the other three are :mod:`~.TD_FR_S`'s, and any
    other raises.  ``BEF_NB`` forms month t - 1's ``BEF_DECR`` count itself, as ``BEF_NB``
    plus :func:`pols_new_biz` at t - 1, the same sum in the same order, rather than calling
    for it, so the chain of calls from month t back to :func:`t_entry` is one cells a month,
    where :mod:`~.TD_FR_S`'s runs three: a compiled model runs that chain on the C stack.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if duration_mth(t) < 0 or duration_mth(t) > expiry_mth():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1))    # noqa: F821
                * (1.0 - mort_rate_mth(t - 1) - ptia_rate_mth(t - 1))
                * (1.0 - lapse_rate_mth(t - 1)))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t) - ptia_rate_mth(t))
    if timing == AFT_DECR:                                           # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))  # noqa: F821
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The number of policies issued in month t: ``policy_count()`` in the issue month.

    The issue month is the one with ``duration_mth(t) == 0``: ``t = 0`` for a point issued
    at the valuation date, ``t = k`` for one issued ``k`` months later.  A point already in
    force at the valuation date has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_death(t):
    """l(t) q_dm(t): expected deaths in month t, claimed at the **end of that month**.

    The monthly rate, not the annual one: a death now falls in the month it happens and
    the claim is settled there, which is the resolution the finer grid buys and the reason
    the death-claim total is below the annual-step model's — an anniversary weighting
    exposes the whole opening cohort for the whole year.

    The claimant has already paid the instalment that fell due in advance at the start of
    the month; that is this model's reading of "premium payment ceases on death"
    **[std]**.  Multiplying :func:`premiums` by ``(1 - q_dm - q_pm)`` on top of it applies
    the rule twice.  Zero outside cover, before any rate is read.
    """
    return pols_if(t) * mort_rate_mth(t) if is_active(t) else 0.0


def pols_ptia(t):
    """l(t) q_pm(t): expected PTIA claims in month t, claimed at the end of that month.

    A **second exit from the same table**, not a second cover: the capital is the death
    capital paid early to the insured, and its payment ends the contract.  A life counted
    here is gone from :func:`pols_if` and can never generate a death claim.  Zero outside
    cover, before any rate is read.
    """
    return pols_if(t) * ptia_rate_mth(t) if is_active(t) else 0.0


def pols_lapse(t):
    """Lapses at the end of month t, taken from the survivors of both insured decrements.

    Pays nothing — art. L. 132-23 forbids both *rachat* and *réduction* on a temporaire
    décès — so this moves :func:`pols_if` and nothing else.  Zero through the whole of the
    final policy year, where the survivors leave as an expiry instead; see
    :func:`lapse_rate`.  Zero outside cover, before any rate is read.
    """
    if not is_active(t):
        return 0.0
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def benefit_factor(t):
    """The benefit schedule factor of month t's policy year, from *benefit_schedule.csv*.

    1.0 in every year on the ``constant`` schedule, the only one shipped.  The file is
    keyed by the **contractual policy year**, 1 to 57, so the lookup maps through
    :func:`policy_year` — a policy's first twelve months read the file's policy year 1 — and
    policy years beyond the table take its last row, ``Data.schedule_last_year``.  The
    schedule is a contract term and steps on the anniversary, never within a year.
    ``Data.model_point_table`` refuses a model point naming a schedule the file does not
    carry, by name, where :mod:`~.TD_FR_S`'s lookup here raises ``KeyError``.  Zero outside
    cover.
    """
    if not is_active(t):
        return 0.0
    s = benefit_schedule_code()
    y = min(policy_year(t), data.schedule_last_year()[s])            # noqa: F821
    return float(data.benefit_schedule_array()[s, y])                # noqa: F821


def benefit_pp(t):
    """B(t): the **contractual** capital payable on a month-t claim, in euros.

    ``sum_assured() x benefit_factor(t)``.  It is invariant to :func:`rating_factor`: a
    *surprime* scales the cotisation only, never the capital.  What a claim actually pays
    is :func:`benefit_death_pp` or :func:`benefit_ptia_pp`, which differ from this inside
    a *délai d'attente*.
    """
    return sum_assured() * benefit_factor(t)


def in_waiting(t):
    """Whether month t falls inside the *délai d'attente*.

    ``waiting_period_y`` is a length in **contractual policy years**, so the window is
    ``duration_mth(t) < 12 * waiting_period_y()`` — a one-year window covers a policy's
    first twelve months, exactly the annual model's first year.  Counting the window in
    months is what the sources actually state (12 months at one carrier, 3 months at
    another), and the monthly grid makes a sub-annual window expressible for the first time;
    no shipped model point uses one, so no ``waiting_period_m`` column is introduced, and
    ``Data`` refuses a length that is not a whole number of years.  It runs from issue, so a
    point in force past it needs no state to say so.  False everywhere when the window is
    not elected, which is the base run and every model point but point 9 and the rows
    restated from it, and False outside cover: before issue there is no cover to delay,
    though every month there is below the window's length.
    """
    return is_active(t) and duration_mth(t) < 12 * waiting_period_y()


def prem_refund_pp(t):
    """The cotisations **actually collected** since issue, month t's included, per policy.

    Paid back to the heirs on a death inside the *délai d'attente*, in place of the
    capital.  It accumulates :func:`prem_inst_pp` and not :func:`prem_pp`, because the
    contract returns "les cotisations collectées": on a fractionated point a claimant part
    way through a policy year has paid only the instalments billed so far, which is both
    the literal reading and the only one that stays a cash quantity.  On an annual-mode
    point — model point 9, the only one of :mod:`~.TD_FR_S`'s that elects the window — the
    whole year's cotisation is collected in its first month, so this is 296,00 € through the
    whole window, exactly the annual model's figure.  Accumulated at nil interest **[std]**:
    no source gives a rate.

    At :func:`t_entry` it opens from :func:`prem_refund_pp_init`, what was collected before
    the valuation date, 0 on a point issued at or after it, and adds that month's own
    instalment.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    if t == t_entry():
        return prem_refund_pp_init() + prem_inst_pp(t)
    return prem_refund_pp(t - 1) + prem_inst_pp(t)


def benefit_death_pp(t):
    """What a death claim in month t actually pays, per claim, in euros.

    ``B(t)`` outside the *délai d'attente*; inside it, the cotisations collected, because
    an illness-caused death inside the window is not covered and the contract returns what
    was paid.  The first-year suicide exclusion is applied on top of this by
    :func:`claims`, not here, so the two exclusions stay separable.
    """
    if in_waiting(t):
        return prem_refund_pp(t)
    return benefit_pp(t)


def benefit_ptia_pp(t):
    """What a PTIA claim in month t actually pays, per claim, in euros.

    ``B(t)`` — the same capital as a death claim, which is what "acceleration" means —
    and **zero** inside a *délai d'attente*, where the PTIA cover has not yet attached.
    The suicide factor never touches it: art. L. 132-7 voids the *death* cover in year
    one, and PTIA is not death.
    """
    if in_waiting(t):
        return 0.0
    return benefit_pp(t)


def accident_extra_pp(t):
    """The additional accidental capital per claim in month t **[std]**.

    ``(accident_multiplier() - 1) x acc_share x B(t)``.  The option pays an *additional*
    capital on the **accidental share** of claims, not a uniform uplift on every claim, so
    it carries ``acc_share`` and not just the multiplier.  No retrieved source gives an
    accidental share of deaths, so ``acc_share = 0`` in the base run and the whole term is
    zero however large the multiplier — model point 6 asserts that invariance.

    It is not suppressed inside a *délai d'attente*: the one carrier that publishes a
    waiting period waives it for accidental causes.
    """
    return (accident_multiplier() - 1.0) * acc_share * benefit_pp(t)  # noqa: F821


def suicide_factor(t):
    """sigma(t): the death-benefit exclusion factor; below 1 through policy year 1 only.

    Art. L. 132-7 makes the death cover "de nul effet" for suicide "au cours de la
    **première année** du contrat", so the exclusion covers the whole of policy year 1 — a
    policy's first twelve months, ``duration(t) == 0`` — and not merely the first month.
    The statute names a year; a monthly grid does not make it a month, and a valuation date
    inside it does not restart it.  0.98 **[std]** stands for "about 2 % of first-year
    deaths are excluded suicides" — no retrieved source gives a suicide share of deaths at
    any age, and setting it to 1.000 is a defensible variant.  What is not defensible is
    applying it to PTIA, or beyond the first year, or importing the art. R. 132-5
    immediate-cover ceiling of 120 000 €, which belongs to principal-residence loan cover.

    It is worth 11,33 € on the worked configuration — immaterial to the result, material
    to correctness, because it is the *only* thing standing between expected claim events
    and expected claim amounts there.  Zero outside cover, where no claim is answered for.
    """
    if not is_active(t):
        return 0.0
    return float(suicide_year1_factor) if duration(t) == 0 else 1.0  # noqa: F821


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the three kinds' total.

    ``DEATH``
        the capital paid at the end of the **month** of death,
        ``sigma(t) x benefit_death_pp(t) x pols_death(t)``, plus any
        accidental capital.  The suicide factor applies here and nowhere
        else.

    ``PTIA``
        the **same** capital paid early on a PTIA claim, with no suicide
        factor.  Zero from the first month at or beyond
        ``ptia_end_age()``, and zero inside a *délai d'attente*.

    ``LAPSE``
        zero, always.  Art. L. 132-23 forbids both *rachat* and *réduction*
        on a temporaire décès, so there is no surrender value and no
        reduced-paid-up value at any duration; the kind exists so that the
        zero is stated rather than left to inference.  See
        :func:`check_no_cash_value`.

    ``ALL``
        the three kinds' total, :mod:`~.TD_FR_S`'s ``claims(t)``, whose
        ``kind=None`` sums the three with Python's ``sum``, which compiles to
        no C.  It is written left to right, ``DEATH + PTIA + LAPSE``, which is
        ``sum``'s float wherever at most two kinds are non-zero in a month:
        ``sum`` carries the rounding error of each addition, Neumaier's way,
        and adds it back once at the end, and the error of a single addition,
        added back, rounds to the sum it came from.  The lapse kind is 0.0 in
        every month, so the total is :mod:`~.TD_FR_S`'s float in every one.

    These are int References, 0 to 3, named as :mod:`~.TD_FR_S`'s strings (the Space
    docstring's *Codes*), and any other raises.
    """
    if kind == DEATH:                                                # noqa: F821
        return pols_death(t) * (
            suicide_factor(t) * benefit_death_pp(t) + accident_extra_pp(t))
    if kind == PTIA:                                                 # noqa: F821
        return pols_ptia(t) * (benefit_ptia_pp(t) + accident_extra_pp(t))
    if kind == LAPSE:                                                # noqa: F821
        return 0.0
    if kind == ALL:                                                  # noqa: F821
        return claims(t, DEATH) + claims(t, PTIA) + claims(t, LAPSE)  # noqa: F821
    raise ValueError("invalid kind")


def premiums(t):
    """Cotisation income at the **beginning** of month t, an inflow.

    ``P_inst(t) l(t)``: the instalment the elected *fractionnement* makes due this month,
    weighted by the in-force entering it.  An annual payer therefore contributes the
    whole year's cotisation in the first month of the policy year and nothing in the
    other eleven, and a monthly payer contributes a twelfth each month on a block that has
    already lost lives — which is where the premium-cessation rule of the contracts
    finally bites.  Not further multiplied by ``(1 - q_dm - q_pm)``: claims fall at the
    end of the month, so a claimant has already paid the month's instalment, and applying
    the rule again here would charge it twice.
    """
    return prem_inst_pp(t) * pols_if(t)


def inflation_factor(t):
    """The expense inflation factor in month t, ``(1 + expense_infl)^(t // 12)`` **[std]**.

    On the **valuation** clock: ``t`` counts months from the valuation date, so the
    maintenance charge it inflates is in the euros of the valuation date, whatever the
    policy's age, and every point of a block inflates alike, stepping on each anniversary of
    the valuation date (USLIB-SEC-PLAN.md D7).  :mod:`~.TD_FR_S` inflates by policy year
    from issue, ``(1 + expense_infl)^duration(t)``, which is how ``Obseques_FR_S``,
    ``ADE_FR_S`` and ``Dep_FR_S`` all write it and how the notes tabulate the maintenance
    charge; the step stays annual here and only its clock moves, so on a point issued at
    ``t = 0`` the two are the same.  (``Term_US_S`` in uslib uses the continuous
    ``(1 + i)^(t/12)`` instead; frlib does not follow it there.)  Acquisition and the claim
    expense are not inflated (see :func:`expenses`).

    The exponent is a whole number of years, so the power is real whatever the base.  Within
    the longest frame it passes the largest float only where ``expense_infl`` is above about
    47,000 a year; there the cells raises Python's ``OverflowError`` in both engines, as
    :func:`prem_rate_py` does.
    """
    base = 1.0 + float(expense_infl)                                 # noqa: F821
    n = t // 12
    factor = base ** n
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, n)
    return factor


def claim_expenses(t):
    """ec x (D(t) + P(t)): the claim handling expense on the month's claims **[std]**.

    150 € per death or PTIA claim, uninflated.  A round-number placeholder: the
    *chargements de gestion* of a French tariff are not separately disclosed anywhere,
    which is precisely why art. R. 343-3 has to require the *provision mathématique* to
    carry an estimate of them.  Inside :func:`expenses`, and named separately because it
    is the only expense line that scales with claims rather than with policies.
    """
    return claim_expense * (pols_death(t) + pols_ptia(t))            # noqa: F821


def commissions(t):
    """Commission outgo in month t **[std]**, on the cotisation **collected** that month.

    40 % through the whole of policy year 1, ``duration(t) == 0``, then 5 % from policy
    year 2 — levels chosen so that the year-one acquisition cost is of the same order as
    the year-one cotisation at the anchor age.  No French insurer publishes a commission
    scale for this product.

    The *rate* is a policy-year rate and steps on the anniversary; the *base* is
    :func:`premiums`, the instalment actually collected, so a fractionated payer earns the
    commission in instalments too.  On an annual-mode point that reproduces the annual
    model's commission exactly, because both the rate and the collection sit on the
    anniversary.  A point valued inside its first policy year pays 40 % on the instalments
    it still has to collect of that year, and none on those already collected: nothing is
    clawed back, so what was paid before the valuation date is read by no later month.

    This is a **part of** :func:`expenses`, not a further line beside it: the notes' own
    expense column includes it, and subtracting both from :func:`premiums` charges the
    commission twice.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    rate = comm_rate_init if duration(t) == 0 else comm_rate_renew   # noqa: F821
    return rate * premiums(t)


def expenses(t):
    """Total expense outgo in month t, **including commission** **[std]**.

    Acquisition 250 € per policy issued, ``acq_expense * pols_new_biz(t)`` — a single amount
    in the issue month, not a fraction of any premium, never charged on a point already in
    force at the valuation date, and not inflated, as in ``basiclife.BasicTerm_SE`` —
    maintenance at **one twelfth** of the 25 € per in-force policy per year inflating at 2 %
    on the valuation clock, the claim expense, and the commission.  All four are
    round-number placeholders: no French insurer publishes an expense loading, an
    acquisition cost or a commission scale for this product, and the only disclosed charge
    figures in the whole corpus are the fractionation loadings, the *frais d'échéance* and a
    1,30 € association subscription — none of which is an expense assumption.
    :mod:`~.TD_FR_S` charges the acquisition on the count in force at ``t = 0``, which on a
    point issued then is the count issued.

    A twelfth of the annual maintenance charge accrues each month, so a policy that runs a
    full year carries the same charge as it did on the annual grid — but it is now borne
    by the in-force of **each month** rather than of the anniversary, which is what makes
    a decrementing block cost less: 254,60 € of maintenance over the worked configuration
    against the annual grid's 263,96 €.

    On the worked configuration issued at ``t = 0``, ``expenses(0) = 882.14`` is
    ``250 + 2.08 + 0.06 + 630``, and the twelve months of policy year 1 total 904,22 €.
    That last term is the initial commission, which is why :func:`net_cf` subtracts this
    cells and not :func:`commissions` as well.  Zero outside cover: the expiring cohort,
    still counted at ``t = proj_len()``, bears no maintenance.
    """
    if not is_active(t):
        return 0.0
    acq = acq_expense * pols_new_biz(t)                              # noqa: F821
    maint = (maint_expense / 12.0                                    # noqa: F821
             * inflation_factor(t) * pols_if(t))
    return acq + maint + claim_expenses(t) + commissions(t)


def net_cf(t):
    """The net liability cash flow of month t, **income positive**.

    Cotisations less death claims, PTIA claims and total expense — and total expense
    already carries the commission, so it is subtracted once.  The notes' own sign, and
    the library-wide one.

    On the ``revisable`` form the shape to expect, read on :func:`result_cf_annual`, is
    almost no new-business strain — policy year 1 is +2,58 € on the worked configuration,
    the year's cotisation very nearly paying the year's acquisition cost — then thin
    positive margins that grow as the tariff climbs.  Within policy year 1 the monthly
    frame shows the shape the annual grid could not: +633,73 € in month 0, where the whole
    annual cotisation is collected against the acquisition cost, then eleven negative
    months of claims and maintenance.  The ``constante`` form inverts the annual picture:
    strongly positive in the first year and carrying a real *provision mathématique*
    against the later years.

    A month whose flow is not a finite number raises ``ValueError``, naming the point, the
    month and the three amounts.  Only an amount, a multiple or a Reference next to the
    largest float makes one: past it a product is an infinity, in both engines and in
    :mod:`~.TD_FR_S`, which carries it on without a word, and the difference of two is not a
    number.  :func:`result_cf` asks for every month's flow, so no frame holds one.
    """
    net = premiums(t) - claims(t, ALL) - expenses(t)                 # noqa: F821
    if net - net != 0.0:
        raise ValueError(
            f"point_id {point_id()}: net_cf({t}) is {net}, not a finite number: "
            f"premiums of {premiums(t)}, claims of {claims(t, ALL)} and "  # noqa: F821
            f"expenses of {expenses(t)}")
    return net


def liability_cf(t):
    """The same stream as :func:`net_cf`, outgo positive: ``-net_cf(t)`` exactly.

    The orientation a valuation layer consumes: a Solvabilité II best estimate is
    ``sum v(t) liability_cf(t)`` over the relevant risk-free term structure, plus a risk
    margin.  Published as a column beside :func:`net_cf` so the sign convention is
    verifiable in the frame rather than only in prose.
    """
    return -net_cf(t)


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t) - pols_if_at(t+1, BEF_NB)`` less the month's deaths, PTIA claims and
    lapses, where the count carried into the next month is taken before its new business,
    which is no part of month t's movement.  The recursion multiplies
    ``(1 - q_dm - q_pm)(1 - w_m)`` while the three exits are formed separately, so the two
    agree by algebra when — and only when — every one of them is read at the same ``t``.
    What it catches is therefore a **misindexed recursion**: rolling forward with
    ``w_m(t-1)`` or ``q_dm(t+1)``, or dropping the PTIA decrement from the recursion while
    still paying PTIA claims, all leave a residual here.  On the monthly grid it must close
    **month by month**, not only at anniversaries.  In the final policy year ``pols_lapse``
    is zero and, at ``t = proj_len() - 1``, the count carried on is the expiring cohort, so
    the identity closes there too.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_ptia(t) - pols_lapse(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month.

    The library-wide form of a roll-forward check: no argument, one bool over all t, so
    one test can call it across every model.  :func:`check_pols_roll_fwd_resid` gives the
    signed residual of the month that failed.  The tolerance scales with ``policy_count()``,
    since the residual accumulates rounding on that many policies, in force at the valuation
    date or issued after it.  It is struck in double, by ``float()`` of ``roll_fwd_tol``:
    one in single precision, times a count past single precision's largest number, would be
    an infinity, which passes anything.
    """
    return all(abs(check_pols_roll_fwd_resid(t))
               <= float(roll_fwd_tol) * max(policy_count(), 1.0)     # noqa: F821
               for t in range(proj_len()))


def check_decrement_closure_resid(t):
    """The cumulative decrement-closure residual at the end of month t; zero.

    The deaths, PTIA claims and lapses from :func:`t_entry` up to t, plus the count carried
    into t + 1, less the policies that entered the books.  On a point issued in the frame it
    is the notes' own closure identity —
    ``0.06737020 + 0.00516859 + 0.64859269 + 0.27886852 = 1`` on the worked configuration —
    asserted at every ``t`` rather than only at the horizon, and on a point in force it is
    the same identity over the policies in force at the valuation date, since the exits
    before it are counted nowhere on the model point.  It is built by **direct summation
    over the exit cells**, with no reference to the recursion that produced ``pols_if``.
    The survivor term is exactly the annual-step model's 0,27886852; the three exit sums are
    not, because a decrementing block reaches the claim decrements later in the year and
    more of the cohort therefore leaves as a lapse.

    That independence is what makes it more than the telescope of
    :func:`check_pols_roll_fwd`.  It catches a wrong starting cohort, an exit counted in
    two places, and above all a **life that leaves through the PTIA decrement and
    reappears in force** — the arithmetic form of paying the capital twice, which is this
    product's first-order failure mode and which the cash flows alone would not reveal.
    The exits are summed from :func:`t_entry` in :mod:`~.TD_FR_S`'s order, as
    :func:`tariff_annuity` sums.  Zero outside cover.
    """
    if not is_active(t):
        return 0.0
    exits = 0.0
    c = 0.0
    for s in range(t_entry(), t + 1):
        x = pols_death(s) + pols_ptia(s) + pols_lapse(s)
        u = exits + x
        if abs(exits) >= abs(x):
            c = c + ((exits - u) + x)
        else:
            c = c + ((x - u) + exits)
        exits = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        exits = exits + c
    return exits + pols_if_at(t + 1, BEF_NB) - policy_count()        # noqa: F821


def check_decrement_closure():
    """True when claim events, lapses and survivors account for every policy at every t.

    No argument, one bool over all t, the library-wide shape;
    :func:`check_decrement_closure_resid` gives the signed residual of the month that
    failed.  The tolerance scales with ``policy_count()``, in double, as the roll-forward's
    does.
    """
    return all(abs(check_decrement_closure_resid(t))
               <= float(roll_fwd_tol) * max(policy_count(), 1.0)     # noqa: F821
               for t in range(proj_len()))


def check_ptia_gate_resid(t):
    """The PTIA cessation residual in month t; zero everywhere.

    ``ptia_rate(t) + pols_ptia(t) + claims(t, PTIA)`` in every covered month whose
    attained age has reached ``ptia_end_age()``, and zero in every other.

    **Trivially zero by construction** when the gate in :func:`ptia_rate` is right, since
    that cells returns exactly 0 past the cessation age.  It is published because the gate
    is written twice — there and here, each recomputed from ``age(t)`` and the model point —
    so the two disagree if either is wrong.  What it catches: a taper instead of a hard
    cut-off, ``>`` where ``>=`` belongs (which would keep PTIA cover for the whole of the
    year at the cessation age), a gate read off ``cover_end_age`` instead of
    ``ptia_end_age``, and a gate applied to the death decrement instead of the PTIA one.  On
    the worked configuration issued at ``t = 0`` it is exercised at ``t = 84 ... 203`` — the
    whole of the policy year at attained age 65 onwards — on a point valued past that age at
    every ``t``, and so on model point 11, which enters at exactly ``ptia_end_age``.
    """
    if not is_active(t) or age(t) < ptia_end_age():
        return 0.0
    return ptia_rate(t) + pols_ptia(t) + claims(t, PTIA)             # noqa: F821


def check_ptia_gate():
    """True when the PTIA cover is exactly off from the cessation age in every month.

    No argument, one bool over all t;  :func:`check_ptia_gate_resid` gives the signed
    residual of the month that failed.
    """
    return all(abs(check_ptia_gate_resid(t)) <= roll_fwd_tol         # noqa: F821
               for t in range(proj_len()))


def check_no_cash_value_resid(t):
    """The lapse-benefit residual in month t: ``claims(t, LAPSE)``; zero everywhere.

    **Trivially zero by construction**, because ``claims(t, LAPSE)`` returns a literal
    zero.  It is published because the zero is a statutory fact rather than a modelling
    choice — art. L. 132-23 forbids both *rachat* and *réduction* on a temporaire décès —
    and because the failure it guards against is not an arithmetic slip but an import: a
    reader arriving from a US model with cash surrender values wires an account value or a
    surrender scale into the lapse decrement, and every total in the frame still looks
    plausible.  A named check that must stay at zero makes that edit fail loudly.
    """
    return claims(t, LAPSE)                                          # noqa: F821


def check_no_cash_value():
    """True when a lapse pays nothing in every projected month.

    No argument, one bool over all t;  :func:`check_no_cash_value_resid` gives the signed
    residual of the month that failed.
    """
    return all(abs(check_no_cash_value_resid(t)) <= roll_fwd_tol     # noqa: F821
               for t in range(proj_len()))


def result_cf():
    """Result table of cashflows, one row per month ``t = 0 ... proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row, and a point issued after the valuation date has zeros until its issue
    month.  ``pols_if`` is the start-of-**month** count, which is the weight applied to
    every cash flow on the same row.  ``expenses`` is the notes' total and **includes**
    ``commissions``, which is published beside it because the notes' worked-example table
    prints both; ``net_cf`` subtracts the total once.  ``claims_lapse`` is a column of zeros
    by statute — there is no surrender value — and is published rather than dropped.
    ``liability_cf`` is ``net_cf`` outgo-positive.  The columns are :mod:`~.TD_FR_S`'s.

    The frame has ``proj_len()`` rows, 204 on the worked configuration issued at ``t = 0``,
    and stops: cover ceases at the *échéance* following ``cover_end_age`` with nothing
    payable.  :func:`result_cf_annual` sums it into policy years, which is the view the
    notes' worked example is stated on.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_ptia": [claims(t, PTIA) for t in ts],            # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "commissions": [commissions(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into **policy years**, indexed by ``policy_year``.

    Every cash flow column is the total of the year's projected months; ``pols_if`` is the
    count in the first of them, which on a whole year is the count at its **start**, the
    number an annual-step model carries on the same row.  The key is the contract's own, so
    on a point valued mid-year the first row is the rest of the policy year under way, its
    count the one at the valuation date, and every row after it a whole year; the months
    before issue belong to no policy year, and are left out on a point issued later.  Two
    points' annual frames therefore line up by policy year and not by date: a block is
    summed on :func:`result_cf`.  It is the monthly frame **regrouped and never a second
    projection**, which is what lets the notes' annual worked example stay in the notes and
    still be asserted.

    On the annual-mode model points an annual grid agrees exactly on three columns —
    ``pols_if``, ``premiums`` and ``commissions`` — because an annual cotisation is
    collected on the anniversary and weighted by the anniversary in-force under either
    grid, and the commission is a policy-year rate on it.  It does **not** agree on
    ``claims_death``, ``claims_ptia`` or ``expenses``, which here fall where they happen
    rather than at the anniversary, and so not on ``net_cf``: 10 094,20 € of death claims
    over the worked configuration against the annual grid's 10 396,90 €, and 2 666,69 € of
    expense against 2 676,38 €.  That gap is the point of the finer grid.
    """
    df = result_cf()
    df = df[df.index >= t_entry()]
    years = pd.Index([duration(t) + 1 for t in df.index],            # noqa: F821
                     name="policy_year")
    out = df.drop(columns="pols_if").groupby(years).sum()
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_pols():
    """Result table of policy counts, decrement rates and per-policy amounts, indexed by t.

    The same monthly frame as :func:`result_cf`: ``t = 0 ... proj_len() - 1``.  First the
    counts :func:`result_cf` weights its rows by, and how they move, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets them out: ``pols_if``, the count of
    month t; ``pols_new_biz``, the part of it issued in month t; then the month's deaths,
    PTIA claims and lapses in processing order.  Row by row, ``pols_if`` at ``t + 1`` is
    ``pols_if`` less the three exits of month t, plus the new business of month ``t + 1``,
    and what the last row leaves is the expiring cohort.

    Then :mod:`~.TD_FR_S`'s other columns.  Each annual rate is published beside the monthly
    rate derived from it, so the two speeds of the conversion can be read off one table:
    ``mort_rate`` / ``ptia_rate`` / ``lapse_rate`` are the **annual** rates of the policy
    year containing the month, and ``mort_rate_mth`` / ``ptia_rate_mth`` /
    ``lapse_rate_mth`` the rates actually applied in it.  ``prem_rate`` is the tariff rate
    at the year's attained age, the card's times its re-ratings (:func:`prem_rate_py`);
    ``prem_pp`` is the year's annual cotisation, which in the year a point in force has
    under way its last renewal struck, and ``prem_inst_pp`` the instalment collected in the
    month.  Every column is 0 before issue.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_ptia": [pols_ptia(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) for t in ts],
            "ptia_rate": [ptia_rate(t) for t in ts],
            "ptia_rate_mth": [ptia_rate_mth(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) for t in ts],
            "prem_rate": [prem_rate(t) for t in ts],
            "prem_pp": [prem_pp(t) for t in ts],
            "prem_inst_pp": [prem_inst_pp(t) for t in ts],
            "benefit_pp": [benefit_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

idx = 0

BEF_NB = 0

BEF_DECR = 1

BEF_LAPSE = 2

AFT_DECR = 3

DEATH = 0

PTIA = 1

LAPSE = 2

ALL = 3

issue_age_min = 18

issue_age_max = 65

cover_end_age_max = 75

ptia_ratio = 0.2

suicide_year1_factor = 0.98

tech_rate = 0.005

tariff_drift = 0.0

acc_share = 0.0

shock_lapse_beta = 0.0

shock_lapse_g0 = 0.1

sel_lapse_lambda = 0.0

sel_lapse_ref = 0.3

acq_expense = 250.0

maint_expense = 25.0

expense_infl = 0.02

claim_expense = 150.0

comm_rate_init = 0.4

comm_rate_renew = 0.05

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
