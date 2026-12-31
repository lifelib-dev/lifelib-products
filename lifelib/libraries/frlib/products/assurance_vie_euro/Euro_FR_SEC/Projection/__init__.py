# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.Euro_FR_SEC` model.

The Space is parameterized by ``idx``, the position of a model point in the table and in
every :mod:`~.Euro_FR_SEC.Data` vector, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]``
is an ItemSpace projecting the table's first row, model point 1, the twin of
:mod:`~.Euro_FR_S`'s anchor cell, and :func:`point_id` is its label::

    >>> Projection[0].result_cf()          # the worked example's anchor cell
    >>> Projection[6].result_pb()          # the same cell on the low scenario
    >>> Projection[0].result_pols()        # the counts, the rates and the balances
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

This is :mod:`~.Euro_FR_S` taught to run in force at a valuation date, as lifelib's
``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``, and then made to compile, as
``basiclife.BasicTerm_SC`` is made from ``basiclife.BasicTerm_S``. A formula of
:mod:`~.Euro_FR_S` is rewritten where it depends on where the projection starts, where it
must answer for a month or a year the contract is not on the books, where it took the
financial year for the policy year, and where rounding alone would decide what an account
its withdrawals have emptied is credited; and a check of it is rewritten where it lost a
NaN, allowed for no more rounding than the opening account's, or did not look at the last
close. Every other formula is :mod:`~.Euro_FR_S`'s own.
``products/assurance_vie_euro/model-sec.md`` lists the rewritten cells with the reason for
each. Making it compile changed how each cells reads its inputs and spells its codes, and no
number: every model point attribute a projection cells uses is read as a number from a
``Data`` vector, every table as an array indexed by integers, every timing and kind is an
int code (*Codes*, below), every text column is decoded into the number a formula branches
on or reads a table by, a vintage of the PPB is named by its age instead of its year, and
every sum Python's ``sum`` took over the months of a year or the vintages is written out as
the loop ``sum`` runs.

``t`` counts **months from the valuation date**, 0-based: ``t = 0`` is the first projected
month for every model point, however old the contract, and the frame is
``t = 0 … proj_len() - 1`` with ``proj_len() = 12 * proj_years = 480``. Row ``t`` is the
same month for every point, so the frames of a block line up and sum row by row. Month
``t`` runs from time ``t / 12`` to time ``(t + 1) / 12``. `Versements` and `rachats
partiels` fall at the beginning of the month; the insurer's expense accrues through it; the
revalorisation and the `prélèvements sociaux` land at 31 December only; deaths and
`rachats totaux` act at the end of the month, deaths first.

Underneath that monthly grid the product carries an **annual layer**, and the two are
not the same clock. ``proj_year(t) = t // 12`` is the 0-based projection year, a
**financial year**, and ``is_anniv(t)`` — ``t % 12 == 11`` — is its 31 December. So the
valuation date is a 31 December close, on every point: the `taux servi` is fixed for a
financial year and credited at 31 December, and the PPB's eight years are the insurer's
financial years, facts of the calendar that every contract shares.

The policy anniversary is the contract's own date, which :mod:`~.Euro_FR_S` makes the
31 December and this model does not. ``duration_mth(t) = duration_mth_init() + t`` counts
the contract's months since issue, from the ``duration_mth`` of its model point, and
``duration(t) = duration_mth(t) // 12`` its completed policy years, so a contract may be
valued in any month of its policy year. The attained age is
``age(t) = issue_age() + duration(t)``, and the contract's own 1-based policy year — which
the lapse table is indexed by — is ``policy_year(t) = duration(t) + 1``: the two facts of
this product that run on the contract's clock. For a cell issued at the valuation date that
is the library's ``t // 12 + 1``. Nothing is indexed by the policy year.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent
directory, ``products/assurance_vie_euro/``, read at run time rather than stored inside
the model. The model folder therefore holds nothing but formulas — no ``_data/``, no
IOSpec, no embedded values — so a diff of the model shows logic changes only, and an
input can be edited or swapped without rewriting the model. This follows
``annuallife.TradLife_A``; contrast ``basiclife.BasicTerm_S``, which keeps its inputs
*inside* the model through modelx's IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``Euro_FR_SEC`` folder without its parent's CSVs produces a model that reads and then
fails on first evaluation.

The mortality and lapse tables are the files :mod:`~.Euro_FR_S` reads, read in place; the
model point table, the PPB vintages of the points in force and the scenario paths are this
model's own. Each table has a filename Reference and a reader Cells, both on
:mod:`~.Euro_FR_SEC.Data`, reached here through the ``data`` Reference:

======================  ==============================  ==========================
Reference               Cells                           File
======================  ==============================  ==========================
model_point_file        data.model_point_table()        model_point_table_sec.csv
ppb_vintages_file       data.ppb_vintages()             ppb_vintages_sec.csv
mort_table_file         data.mort_table()               mort_table.csv
lapse_table_file        data.lapse_table()              lapse_table.csv
fin_rate_file           data.fin_rate_table()           fin_rate_table_sec.csv
======================  ==============================  ==========================

No cells here but :func:`model_point` and the labels reads the readers' DataFrames, but for
:func:`proj_len`, whose refusals name the sex as the model point does. Every other reads
:mod:`~.Euro_FR_SEC.Data`'s vectors and arrays, one element at a time: a model point's
attribute at its position, ``data.issue_age()[idx]``, decoded already into the number the
formula needs; the mortality table at the row of the point's sex and the attained age less
the sex's first; the lapse table at the policy year; the scenario paths at the row of the
point's own and the year less its first; and the vintages a contract in force brings at its
position and their age. ``Data``'s docstring lists them.

.. rubric:: The month and the financial year, and which cells carries which

A monthly grid is not a monthly product. The **crediting machinery** is a financial-year
statement — art. A132-11 and A132-12 build one `compte de participation aux résultats`
per financial year, art. A132-16 counts financial years, the `taux servi` is fixed by
the board for the closing year and credited at 31 December value date, and the levy is
withheld as that interest is inscribed — and none of it becomes monthly. What the finer
grid resolves is everything that is *not* contractually annual: the `versements libres
programmés` and `rachats partiels programmés` the contract bills monthly, the insurer's
expenses, and the decrements, which now fall in the month they happen.

So the argument of a cells says which clock it is on:

* cells that state a **financial-year account** take ``y``, the projection year —
  :func:`pm_avg_pp`, :func:`fee_pp`, :func:`expenses_pp`, the whole `compte de
  participation` block, :func:`ppb_pp` and its vintage ledger, :func:`ts_net`,
  :func:`int_credited_pp`, :func:`soc_levy_pp`, :func:`r_fin`, :func:`ref_rate`,
  :func:`prem_gross_pp`, :func:`prem_to_av_pp`, :func:`withdrawals_pp`,
  :func:`inflation_factor`;
* cells that state a **month** take ``t`` — the account and its ledgers, the in force,
  the claims, every ``result_cf()`` column, and the ``*_mth_pp`` instalments that carry
  a year's amount into its twelve months;
* the **decrement rates take ``t`` and return an annual rate**, which is the
  library-wide convention and is not the same thing as an annual statement.

The two-speed structure that follows is the library's convention, asserted by
``tests/test_model_conventions_fr.py``: :func:`mort_rate` and :func:`lapse_rate` are the
**annual** rates in force in month ``t`` — the vectors the technical notes tabulate — and
:func:`mort_rate_mth` and :func:`lapse_rate_mth` are the monthly rates actually applied,
``1 - (1 - r)^(1/12)``, so that twelve of them compound back to exactly the annual rate.

The contract's own clock enters through those two rates alone. The mortality rate and the
base surrender rate step at the **policy anniversary**, whichever month it falls in; the
dynamic surrender term, struck on the `taux servi`, steps on **1 January**. On a contract
valued on an anniversary the two dates are one, as they are throughout :mod:`~.Euro_FR_S`,
and each annual rate holds for a financial year. On one valued between two anniversaries the
annual rates step inside the financial year, and nothing may read one clock at the other's
step: :func:`check_decrements_compound` therefore looks at every month.

.. rubric:: In force, issued at the valuation date, or issued later

``duration_mth`` is positive for a contract in force at the valuation date, 0 for one issued
at it, and ``-k`` for one issued ``k`` months later, on a 1 January, at most ten years on.
The first month on the books is :func:`t_entry` and the first financial year
:func:`y_entry`: every recursion opens there, and before it every rate, amount and flow is 0
and every statement of a year is nil, no table being read at a year or an age the contract
does not have. A contract is issued on a 1 January because the crediting base takes the
balance its financial year opens on: an initial `versement` paid inside the year would earn
nothing until the next, and neither the 4.5%-of-premiums limb nor the withdrawal cap has a
form for part of a year in :mod:`~.Euro_FR_S` or its notes.

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, BEF_DECR)``, the count
carried in from ``t - 1`` (``BEF_NB``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force opens with
:func:`pols_if_init`, its ``policy_count``; any other opens with none, and takes its
``policy_count`` as new business in its issue month. The account a contract opens with, its
initial `versement`, is not in :func:`premiums`, in :mod:`~.Euro_FR_S` or here:
:func:`check_av_roll_fwd` closes each month on the count carried in, before the next month's
new business.

.. rubric:: The opening state

A contract in force carries, beside its count, what :mod:`~.Euro_FR_S` carries into the year
it is valued at, each an amount per policy, so that the count is the one weight on every
flow. All of it is measured at one instant, the 31 December of the valuation date, after
that day's revalorisation and the levy on it and before the `versement` of month 0:

* :func:`av_pp_init`, the `épargne acquise`;
* :func:`ppb_vintage_pp_init`, the open vintages of the PPB, by age, and
  :func:`ppb_pp_init`, the total they come to;
* :func:`guar_floor_pp_init`, the contractual capital floor;
* :func:`soc_levy_cum_pp_init`, the `prélèvements sociaux` withheld since issue, and
  :func:`pb_cum_pp_init`, the `participation aux bénéfices` credited.

Each is history, read from the model point and its vintages, never recomputed from a
Reference or a table, which is an assumption from the valuation date on. Four of them
:mod:`~.Euro_FR_S` can only restart: the floor at the account, the two ledgers at 0, and the
vintages as equal shares of the balance. Nothing else is carried, because
nothing else is read: every balance of the projection opens on one of these, and no formula
reads a rate, a charge, a premium or a statement of a year before the valuation date. The
`taux servi` last declared is among what is not read. The surrender term compares the market
rate with the rate of the year **under way**, which that year's 31 December will declare
(:func:`lapse_dyn_add`), and the next declaration is struck on the balances alone.

.. rubric:: Codes

What :mod:`~.Euro_FR_S` spells as text, a timing or a kind, is here an int Reference named
as the text it replaces, so that every cells takes and returns C numbers. A call site reads
as it did, less the quotes: ``av_pp_at(t, AFT_WD)``, ``claims(t, DEATH)``.

=============  =====  ==============================================================
Reference      Value  Meaning
=============  =====  ==============================================================
BEF_NB         0      :func:`pols_if_at`: the count carried in from month t - 1
BEF_DECR       1      :func:`pols_if_at`: that count plus month t's new business
BEF_LAPSE      2      :func:`pols_if_at`: after the month's deaths, before its
                      `rachats totaux`
AFT_DECR       3      :func:`pols_if_at`: the end of the month, after both
BEF_PREM       4      :func:`av_pp_at`, :func:`av_at`: the month's opening balance
AFT_PREM       5      :func:`av_pp_at`, :func:`av_at`: after its `versement`
AFT_WD         6      :func:`av_pp_at`, :func:`av_at`: after its `rachat partiel`
AFT_INT        7      :func:`av_pp_at`, :func:`av_at`: after the revalorisation of a
                      31 December
DEATH          0      :func:`claim_pp`, :func:`claims`: the payout on death
LAPSE          1      :func:`claim_pp`, :func:`claims`: the payout on a `rachat total`
ALL            2      :func:`claims`: the two kinds' total
=============  =====  ==============================================================

A code a cells takes indexes that cells' cache, a C array, so codes are numbered densely
from 0. The timings are one family, so that no number means two of them: the count's first,
``BEF_NB`` before ``BEF_DECR`` as in every SEC model, and then the account's, each in the
order :mod:`~.Euro_FR_S` steps through the month. Kinds are numbered in :func:`result_cf`'s
order, the order :mod:`~.Euro_FR_S` adds them in its total, and then ``ALL``, which is
:mod:`~.Euro_FR_S`'s ``kind=None``. A code a cells does not take raises, ``invalid timing``
or ``invalid kind``: the other ladder's timings, and ``ALL`` of :func:`claim_pp`, which has
no payout for two kinds at once. They are References, not cells, so the symbol map below
does not list them.

.. rubric:: Reporting cells

:func:`model_point`, the label accessors :func:`policy_id`, :func:`sex`,
:func:`guarantee_form` and :func:`scenario_id`, and the reports :func:`result_cf`,
:func:`result_cf_annual`, :func:`result_pb` and :func:`result_pols` return Python values, a
table row, a column's own value and DataFrames, for a reader and for the comparison with
:mod:`~.Euro_FR_S`, which has every one of them. No cells but these calls a label or a
report: every other reads the number ``Data`` decoded from the same column instead, the row
of the mortality table, the guarantee's flag and the row of the path. So they stay Python
when the model compiles, and every other cells returns a C ``bint``, ``long long`` or
``double``. The eight checks, ``check_*`` with no argument, are reporting cells too, which
no cells calls, and each compiles to a ``bint``, a verdict over residual cells that compile.

.. rubric:: Naming

Cells names follow lifelib's ``savings.CashValue_SE`` and ``basiclife.BasicTerm_S``
wherever those models have an analogue — ``av_pp_at(t, timing)`` for the within-month
account value, ``pols_*`` for policy counts, plural nouns for cash flows, ``*_rate`` for
annual rates and ``*_rate_mth`` for monthly ones, ``*_pp`` for per-policy amounts,
``*_mth_pp`` for the monthly instalment of a per-policy annual amount,
``claims(t, kind)`` with a ``kind`` code. What running in force adds is named
as ``basiclife.BasicTerm_SE`` names it: ``duration_mth`` read from the model point,
``policy_count``, ``pols_new_biz``, ``pols_if_at``'s ``BEF_NB`` timing and ``is_active``;
and each opening-state cells is the cells it opens with ``_init`` added. What compiling adds
is named as ``basiclife.BasicTerm_SC`` names it: ``idx``, ``point_id`` and the ``Data``
vectors under their columns' names; a decoded text column is the number it selects,
``sex_code`` and ``scenario_code`` the rows of the mortality table and of the paths, and
``is_gross`` the guarantee's flag. The technical notes use compact symbols instead. The
mapping is:

=========================  ==============================  ==========================
Notes symbol               Cells                           Meaning
=========================  ==============================  ==========================
t                          (the cells argument)            Projection month, 0-based
y                          proj_year(t)                    Projection year, ``t // 12``
(none)                     duration_mth_init()             Policy months at ``t = 0``
(none)                     duration_mth(t)                 Policy months at month t
(none)                     duration(t)                     Completed policy years
(none)                     is_anniv(t)                     31 December, ``t % 12 == 11``
(none)                     proj_len()                      Number of projected months
(none)                     t_entry()                       First month on the books
(none)                     y_entry()                       First year on the books
(none)                     is_active(t)                    Whether month t is on the books
(none)                     is_active_year(y)               Whether year y is on the books
(the row)                  model_point()                   The selected model point
(none)                     point_id()                      The model point's label
(sex)                      sex_code()                      The mortality table's row
(guarantee)                is_gross()                      Whether it is `brute`
(scenario)                 scenario_code()                 The financial path's row
x                          issue_age()                     Age at `adhésion` (ALB)
x + d + y                  age(t)                          Attained age in month t
d                          duration_init()                 Completed years at valuation
d + y + 1                  policy_year(t)                  Contractual policy year, 1-based
AV(0)                      av_pp_init()                    `Épargne acquise` at t = 0
AV(t)                      av_pp(t)                        `Épargne acquise`, start of t
(the steps)                av_pp_at(t, timing)             The balance inside month t
(fund level)               av_at(t, timing)                The same times pols_if(t)
P_g(y)                     prem_gross_pp(y)                `Versements` before charges
P(y)                       prem_to_av_pp(y)                `Versements` credited, year y
(instalment)               prem_to_av_mth_pp(t)            One twelfth of it, month t
W(y)                       withdrawals_pp(y)               `Rachats partiels`, year y
(instalment)               withdrawals_mth_pp(t)           One twelfth of it, month t
(the weights)              prem_wt_mth(k)                  Mid-month weight, sums to 0.5
B(y)                       pm_avg_pp(y)                    `Pro rata temporis` base
c, F(y)                    fee_rate(), fee_pp(y)           `Frais de gestion sur encours`
b(t)                       pm_ytd_pp(t)                    B(y) run up to the end of t
f(t)                       fee_exit_pp(t)                  Charge on an exit in month t
E(y)                       expenses_pp(y)                  Insurer expenses, year y
(instalment)               expenses_mth_pp(t)              One twelfth of it, month t
r(y)                       r_fin(y)                        Fund financial return
Phi(y)                     fin_acct_pp(y)                  `Compte financier` balance
T(y)                       tech_acct_pp(y)                 `Compte technique` balance
s(y)                       insurer_tech_share_pp(y)        Insurer's technical share
A(y)                       pb_acct_pp(y)                   `Compte de participation`
A+(y)                      pb_min_pp(y)                    Statutory minimum PB
s*                         ts_target()                     Target `taux servi`
(target amount)            pb_target_pp(y)                 What the target costs
Q(0)                       ppb_pp_init()                   PPB at t = 0, or at issue
(none)                     ppb_vintage_pp_init(a)          Its vintage a years old
Q(y)                       ppb_pp(y)                       PPB, start of year y
Q_v(y), v = y - a          ppb_vintage_pp(y, a)            The vintage ledger, by age
(ledger total)             ppb_ledger_pp(y)                The ledger rebuilt
D(y)                       ppb_dotation_pp(y)              PPB dotation in year y
(discretionary)            ppb_discr_rel_pp(y)             Release the target wants
(the clock)                ppb_forced_pp(y)                Release the clock forces
R(y)                       ppb_release_pp(y)               max of the two
(FIFO draw)                ppb_vintage_release_pp(y, a)    Which vintage paid it
X(y)                       pb_credited_pp(y)               PB credited, gross of F(y)
(before the floor)         ts_raw(y)                       Rate that implies
g                          tmg_rate()                      `Taux minimum garanti`
(the floor)                ts_guar(y)                      Least rate the contract allows
(the floor's cost)         insurer_topup_pp(y)             What it costs the insurer
(none)                     pb_unalloc_pp(y)                X(y) with no account to credit
sigma(y)                   ts_net(y)                       `Taux servi` credited
s^(y)                      ts_stat(y)                      Statutory floor rate
I(y)                       int_credited_pp(y)              Net revalorisation credited
(at 31 December)           int_credited_mth_pp(t)          I(y) in month t, else nil
L(y)                       soc_levy_pp(y)                  `Prélèvements sociaux`
(at 31 December)           soc_levy_mth_pp(t)              L(y) in month t, else nil
(cumulative)               soc_levy_cum_pp(t)              The levy ledger
(at t = 0)                 soc_levy_cum_pp_init()          Levies withheld to date
(cumulative)               pb_cum_pp(t)                    The `effet cliquet` ledger
(at t = 0)                 pb_cum_pp_init()                PB credited to date
G(t)                       guar_floor_pp(t)                Contractual capital floor
G(0)                       guar_floor_pp_init()            The floor at t = 0
(none)                     mort_age_cap()                  Last age the table is read at
q(y)                       mort_rate(t)                    Annual mortality rate
q_m(y)                     mort_rate_mth(t)                Monthly mortality rate
w(y)                       lapse_rate(t)                   Annual surrender rate
w_m(y)                     lapse_rate_mth(t)               Monthly surrender rate
(table)                    lapse_rate_base(t)              Base rate by policy year
(dynamic)                  lapse_dyn_add(t)                The `taux servi` gap term
(none)                     policy_count()                  Policies the point stands for
l(0)                       pols_if_init()                  Count in force at t = 0
l(t)                       pols_if(t)                      In force, start of month t
(none)                     pols_if_at(t, timing)           BEF_NB / BEF_DECR / BEF_LAPSE
                                                           / AFT_DECR
(none)                     pols_new_biz(t)                 Policies issued in month t
(none)                     pols_death(t), pols_lapse(t)    Decrements in month t
DB(t)                      db_pp(t)                        Death benefit per policy
CV(t)                      cv_pp(t)                        Surrender value per policy
(payout)                   claim_pp(t, kind)               Either of the two, by kind
(weighted)                 claims(t, kind)                 Benefit outgo
CF(t)                      liability_cf(t)                 The notes' outgo-positive flow
(none)                     net_cf(t)                       Its negative, income-positive
(none)                     result_cf_annual()              result_cf() summed into years
(none)                     result_pols()                   Counts, rates, balances by month
=========================  ==============================  ==========================

Six names needed care in :mod:`~.Euro_FR_S`, and keep their reasons here.

``pm_avg_pp`` is the notes' ``B(y)``, and it is not an average of anything the model
computes: it is the `pro rata temporis` base, the opening balance plus each month's
movement weighted by the fraction of the year still to run from the middle of that
month. On a level programmed schedule the twelve weights sum to exactly one half, so it
is the notes' ``AV + 0.5 P - 0.5 W`` to the last bit — **derived** on the monthly grid
rather than asserted. Calling it ``av_avg_pp`` would suggest it was read off
``av_pp_at``; it is a statement about *when* money moved, and the name says which
provision it stands in for.

``prem_wt_mth(k) = (11.5 - k) / 12`` is that weight. The mid-month convention is the
only one of the three candidates that reproduces the notes: beginning-of-month weights
``(12 - k)/12`` sum to 0.541667 and end-of-month ``(11 - k)/12`` to 0.458333, and either
would move the base by EUR 100 on the anchor cell's first year — small enough to look
like rounding and large enough to break the annual equivalence.

``ts_stat`` and ``ts_net`` are both rates **net of the management charge**, and that is
the single likeliest place to go wrong. ``pb_min_pp`` is gross of ``fee_pp`` because the
charge is a credit to the `compte technique`; the charge is subtracted **once**, on the
way from the PB amount to the rate the account actually grows by. Applying
``(1 + ts_net) (1 - fee_rate)`` afterwards would cost the policyholder 0.60% a year that
was already taken.

``ts_raw``, ``ts_guar`` and ``insurer_topup_pp`` are the parts of the notes'
``max(ts_guar, ...)``. ``ts_raw`` is what the allocation alone produces; ``ts_guar`` is
the least the contract allows, the TMG on the `garantie brute` and the TMG **less the
charge** on the `garantie nette`; ``ts_net`` is the greater of the two; and
``insurer_topup_pp`` is the difference in euros — what the guarantee costs the insurer
out of its own resources in a year the allocation cannot fund it. At a TMG of 0 that is, on
the `garantie brute`, the part of the `frais de gestion` the year's PB does not cover, the
whole of it in a year that credits none. It is nil on every model point shipped here, whose
every year covers the charge, and see below for why no positive-TMG cell is shipped.

``withdrawals`` is an **owner election, not a claim**. A `rachat partiel` is money the
policyholder asked for out of a balance the policyholder owns; a `rachat total` is the
same money, but it ends the contract and is a decrement, so it appears as
``claims_lapse``. Both leave the fund and both are in ``liability_cf``; keeping them
apart is what lets a reader see the difference between elective drawdown and exit.

``claims_lapse`` rather than ``claims_surr``: the column is named for the ``kind``
argument that produces it, and the decrement that produces it is the library's
``pols_lapse``.

.. rubric:: What a mid-year `dénouement` is paid

**A death or `rachat total` in any month but December is paid the `épargne acquise`
with no in-year revalorisation, less its share of the year's charge.** The claim is
always struck on the balance closing the month of exit, ``db_pp(t) = cv_pp(t) =
av_pp(t + 1) - fee_exit_pp(t)``, and on a monthly grid that balance carries the year's
`taux servi` only in December. The other eleven months carry the contractual rule instead:
the announced floor rate `pro rata temporis`, which at ``tmg_rate() = 0``, the value every
shipped model point carries, is nil; and the `frais de gestion` `pro rata temporis`, which
the notices take from a contract that closes before the 31 December they fall due on [S1]
[S2] [S3] [S4]. :func:`fee_exit_pp` is that charge, ``c`` on the base run up since
1 January, the valuation date being a 31 December close, so that a contract in force brings
no part of a year's charge into the projection. It is nil in December, whose `taux servi` is
net of the whole year's, and nil on the `garantie brute`, where the insurer bears it.

This is the one place the finer grid changes an answer rather than its resolution. An
annual step could only pay a March exit the following 31 December's balance, which is a
forward-looking payment at a date it is not yet due; it did so because the exit and the
crediting were the same instant, and the technical notes listed it as a pitfall, a
sensitivity and an out-of-scope item at once. The monthly grid removes the constraint,
so the model implements the contract. The documented alternative — the [S11] reading, in
which the declared rate accrues `pro rata temporis` so that
``int_credited_mth_pp(t) = int_credited_pp(y) / 12`` in every month — is a variant named
in the notes, not the base; it preserves the year-end equivalence just as exactly,
because the year's interest still sums to ``I(y)``, so only the sources decide between
them. Its rate is net of the charge, so an exit would bear no other. At a **positive** TMG
the in-year floor would be credited month by month and squared up at 31 December against
``ts_net``; no such cells is shipped, because no positive-TMG model point is (see below).

.. rubric:: What the monthly grid changes, and what it does not

Because the monthly decrement rates compound back to their annual values,
``[(1 - q_m)(1 - w_m)]^12 = (1 - q)(1 - w)``, the in force **at every 1 January** is, on
a contract valued on its anniversary, the annual-step recursion term for term —
``pols_if(12k)`` here is what an annual-step model carried at its year ``k``. On one valued
between two anniversaries it takes each month at the annual rates in force in it, which no
annual step can. Because the twelve mid-month weighted
twelfths sum to exactly one half, the crediting base is the notes'
``AV + 0.5 P - 0.5 W``. And because the
`participation aux bénéfices` is a financial-year account that lands whole at 31
December, every quantity built on it — the `compte financier`, the `compte technique`,
the statutory minimum, the PPB and its vintages, the `taux servi`, the revalorisation,
the `prélèvements sociaux` and the closing `épargne acquise` — is the same number on the
two grids.

What the finer grid changes is the **cash flows**, and that is the point of it.
`Versements` and `rachats partiels` are collected in twelve instalments from a block
that decrements every month; expenses accrue on the in force of each month rather than
of the year's first day; claims fall at the end of the month of exit, without the year's
interest and less its charge to date; and that interest is weighted by the December in
force rather than the January one. On the anchor cell over forty years that is premiums
-3.6%, withdrawals -4.0%, expenses -3.7%, death claims -4.4%, surrender claims -0.8% and
``liability_cf`` -1.8% against the annual-step model. :func:`result_cf_annual` sums the
frame into projection years so the two can be laid side by side.

.. rubric:: The crediting rule is an allocation with three levers

::

    fin_acct_pp(y)           = r_fin(y) (pm_avg_pp(y) + ppb_pp(y))
    tech_acct_pp(y)          = fee_pp(y) - expenses_pp(y)
    insurer_tech_share_pp(y) = max(0.10 max(tech_acct_pp(y), 0), 0.045 prem_gross_pp(y))
    pb_acct_pp(y)            = 0.85 fin_acct_pp(y) + tech_acct_pp(y)
                               - insurer_tech_share_pp(y)
    pb_min_pp(y)             = max(0, pb_acct_pp(y) - tmg_rate() pm_avg_pp(y))

Not one operator in this block is touched by the grid: it is a financial-year statement
indexed by ``y``, and it reproduces the annual-step model exactly.

Four points of substance, each of which is a listed pitfall.

**The 85% attaches to the financial account and the 90% to the technical account, not
the other way round.** "90% of the financial account and 85% of the technical result" is
the popular form and it is wrong.

**The insurer's technical share has two limbs and the 4.5%-of-premiums limb often
binds.** In the worked example's ``y = 5`` it is EUR 108.00 against EUR 28.43 for the
10% limb. Two model points identical but for their premium stream credit different rates,
and that is the article working as written: the premiums limb vanishes on a paid-up
contract and can exceed the whole technical result on a heavily premium-paying one.

**The PPB sits inside the financial base**, because art. A132-14 computes the financial
result on average technical provisions and the PPB is one of them. Omitting it
understates the distributable amount by ``0.85 r_fin ppb_pp`` — EUR 41.81 at
worked-example ``y = 5``. The mirror error is *accreting the vintages as well*, which
distributes the PPB's return twice: :func:`ppb_vintage_pp` changes only by releases.

**``ts_stat`` is net of the charge.** For the euro support the underwriting result is nil
— the death benefit is the account value — so ``tech_acct_pp`` is the loading result
alone.

Then the three levers::

    pb_target_pp(y)      = ts_target() pm_avg_pp(y) + fee_pp(y)
    ppb_dotation_pp(y)   = max(0, pb_min_pp(y) - pb_target_pp(y))
    ppb_discr_rel_pp(y)  = min(max(0, pb_target_pp(y) - pb_min_pp(y)), ppb_pp(y))
    ppb_forced_pp(y)     = sum of the vintages whose eight years are up
    ppb_release_pp(y)    = max(ppb_discr_rel_pp(y), ppb_forced_pp(y))
    pb_credited_pp(y)    = pb_min_pp(y) - ppb_dotation_pp(y) + ppb_release_pp(y)

The **statutory floor** is what the year's result alone obliges the insurer to credit.
The **PPB** moves the credited rate above or below it: a dotation parks this year's
excess, a release spends an earlier year's. The **TMG** is a hard floor under the result,
and because it guarantees technical interest *plus* PB together it is a floor on the rate,
not a separate credit stacked on top. A dotation and a forced release can
coexist in one year — this year's excess goes in while an eight-year-old vintage comes
out — and both happen in the worked example's first three rows.

**Which side of the charge that floor stands on is what the two guarantees differ in**, and
:func:`ts_guar` is where the model says so. On the `garantie nette` the TMG floors the PB
rate and the charge then comes off it [S1], ``tmg_rate() - fee_rate()``: at a nil TMG a year
without PB takes the account down by the charge, as the minimum surrender values published
for that case do [S1] [S2] [S3] [S4]. On the `garantie brute` it stands after the charge,
``tmg_rate()``: the published values stand still [S4] [S9], and the insurer pays what the PB
does not cover.

Note what a dotation year does: it credits **less** than ``ts_stat(y)``, and that is
legal, because the balance goes to the PPB and not to the insurer. The invariant is an
allocation identity, not a rate inequality, and :func:`check_pb_allocation` states it as
one.

.. rubric:: The PPB vintage ledger, and why it is a ledger

A dotation carried in financial year ``v`` must be applied to mathematical provisions or
paid to policyholders **within the eight financial years following**. The model
therefore carries :func:`ppb_vintage_pp`, a per-vintage balance released FIFO by
:func:`ppb_vintage_release_pp`, so that ``v + 8`` is a real deadline on a real balance.
A single-pot PPB with an average age satisfies the rule on average and breaches it on
every vintage; :func:`check_ppb_clock` asserts that nothing survives the year after its
deadline.

**The vintage clock is not made finer by the monthly grid**, and that is deliberate: art.
A132-16 counts *financial years*, so both the year ``v`` a vintage is carried in and the
balance's own index ``y`` stay on the financial-year clock and the deadline stays a year
deadline on a year balance.

**A vintage is named by its age.** ``ppb_vintage_pp(y, a)`` is the balance, at the start of
year ``y``, of the vintage carried ``a`` financial years before it, the one
:mod:`~.Euro_FR_S` names by that year, ``v = y - a``: the same balance under another key.
The ages are 1 to 9 in every year, eight a vintage may stand at and the ninth, at which
:func:`check_ppb_clock` asserts nothing is left, so the ledger is as wide on every point,
where its years ``v`` run from eight before the contract's first to the last of the frame.
There is no vintage of any other age, and the balance of one is 0: a dotation is a year old
when the year it was carried in has closed, and what is left of a vintage at 8 is released
in that year whole.

The opening balance is held the same way: the vintage carried ``a``
financial years before the first one on the books, ``a`` from 1 to 8, falls due at its
``y = 8 - a``, so the eldest is out within the year. A contract in force states each one,
:func:`ppb_vintage_pp_init`, the dotations and releases of the years before the valuation
date having left what they left. A contract not yet in force has none of its own, and the
PPB attributed to it at issue is split into ``ppb_vintages_init`` equal ones — a
steady-state construction, and **[std]**, since no insurer publishes its vintage profile —
which is how :mod:`~.Euro_FR_S` opens every contract. It matters: model point 6 carries the
same EUR 4 000 as the anchor cell in four vintages instead of eight, and nothing is forced
out until ``y = 4``.

The vintages do **not** accrete. The return on PPB assets enters the `compte financier`
through :func:`fin_acct_pp`, which is struck on ``pm_avg_pp + ppb_pp``; accreting the
vintages as well would distribute that return twice.

.. rubric:: Where the account runs out

A programmed `rachat partiel` is capped at the balance it comes out of, so an election the
account cannot bear empties it, the year's twelve instalments leaving 0 or a rounding of
either sign. The contract stays on the books, the euro support having no term, and its
vintages still fall due. :mod:`~.Euro_FR_S` credits any base above 0. A vintage that falls
due on a base of 1e-15 is credited whole and refills the account, and on one of -1e-15 it is
credited to nobody and :func:`check_pb_allocation` fails; and where nothing falls due, the
`taux servi` of such a base, which the surrender rate follows, is one rounding over another.
So a cent on the opening account can move the contract's cash flows by thousands of euros.
This model credits nothing to a base at or below ``depletion_threshold``, half a cent
**[std]**, far above that rounding and far below any account worth crediting, and its `taux
servi` is the TMG.

What such a year releases reaches nobody here (:func:`pb_unalloc_pp`). The PPB is the
fund's, and a contract's share of it a device of the projection (:func:`ppb_pp_init`), so a
release the contract has no account to take stays with the fund's other contracts: it is no
PB credited, no cash flow and no part of the `effet cliquet`.

.. rubric:: The `effet cliquet` is not "the account never falls"

What is ratcheted is **credited PB**, not the balance. A `rachat partiel` takes the balance
down, and under the `garantie nette` so does the management charge in a nil-PB year — the
tables insurers publish for exactly that case prove it: ``ts_net(y)`` is then
``-fee_rate()`` and ``int_credited_pp(y)`` is the charge, taken.
:func:`check_cliquet` therefore asserts the ledger :func:`pb_cum_pp` is non-decreasing,
that ``pb_credited_pp(y) >= 0`` and that ``int_credited_pp(y)`` is no less than
:func:`ts_guar` allows, while
:func:`check_guar_floor` separately asserts the weaker contractual floor at **every month's
opening and the last month's close**. The floor is compared to
``av_pp(t) + soc_levy_cum_pp(t)``, because the published minimum surrender-value tables are
stated **before** social and tax levies; so the levies withheld before the valuation date
are carried in beside the floor, or a contract in force would be measured after them.

The floor of the `garantie nette` falls by the charge every year, and the account by no more
than the part of it the PB does not cover. On the `garantie brute` neither falls by it: in a
nil-PB year the account stands still and the insurer pays the charge, as
``insurer_topup_pp``. So the account before levies never comes nearer its floor than it
opens.

.. rubric:: Behaviour keys on the gap, not on the level

::

    lapse_dyn_add(t) = lapse_dyn_a max(0, ref_rate(y) - ts_net(y) - lapse_dyn_tol)
    lapse_rate(t)    = min(lapse_cap, lapse_rate_base(t) + lapse_dyn_add(t))
    lapse_rate_mth(t) = 1 - (1 - lapse_rate(t))^(1/12)

French surrender behaviour keys on the gap between the `taux servi` and the rate
available elsewhere, most visibly the Livret A. The gap is read **once a year**, at the
financial year the month falls in, so the addition is one number from January to December,
while the base rate steps at the policy anniversary: the annual rate moves on both dates,
and on no other. The term is **one-sided**: a `taux servi`
above the reference rate does not push surrenders below the base, because the base
already reflects needs-driven withdrawals. The sign of the relationship is observed — in
2025 the euro rate was 2.63% against a 2.20% Livret A average and euro supports turned to
a net inflow after five years of net outflow — but the **magnitude** has no public
calibration and ``lapse_dyn_a``, ``lapse_dyn_tol`` and ``lapse_cap`` are the most
consequential standardizations in the model. Because the credited rate and the surrender
rate move together, the model has a feedback loop the deterministic run only samples
once.

The table rate itself is keyed by :func:`policy_year`, the contract's own 1-based label,
so the duration-8 tax step is **twelve months wide**, policy months 84 to 95, wherever they
fall in the financial year: on the anchor cell, valued on its fifth anniversary, they are
``t = 24 … 35``, and valued five months later ``t = 19 … 30``. Reading the table at ``t``
rather than at ``duration(t)`` would put the step in the third *month*, and that is the
likeliest indexing error on this grid.

.. rubric:: What is out of scope, and why

**No positive-TMG model point is shipped.** No contract in the source set publishes a
TMG — two notices state no guaranteed rate at all [S3] [S4], one names a TMG without its
value [S1], one a board-set art. A132-3 rate without giving it [S2], and one a
`Taux Plancher Garanti` without giving it [S11] — so the composite's TMG is 0.00% and
every model point carries it. The lever is implemented as the notes specify, and at
``tmg_rate() = 0`` the two things the notes call the TMG coincide: the art. A132-12
subtraction of "interest already credited to mathematical provisions", which belongs to a
`taux technique` fixed at subscription, and the floor on the year's total revalorisation,
which is what art. A132-3 actually guarantees. Above zero they are different quantities
and a model point would have to choose; the product specification is explicit that the
`taux technique` must not be substituted for the TMG, so no such cell is shipped.

Also out of scope, per the notes: the HCSF surrender-suspension power, which is precisely
what would change a mass-lapse answer, so a mass-lapse run here is a
**pre-management-action** result; the exceptional PPB `reprise` of art. A132-16-1, a
supervised recovery measure with no published trigger; `avances`, whose terms all three
insurers push into a separate document, so ``Data`` refuses a point electing one rather than
guesses; `arbitrages` to and from the UC compartment, which is the sibling product; the
UC-holding bonus, since no contract publishes its grid; and sub-annual crediting
mechanics finer than the month, such as one carrier's daily compounding [S1] — an
approximation the monthly grid narrows rather than removes.

There is **no maturity decrement**: the euro support has no term, and the contract's
stated maturity, where one exists, is renewable annually without limit. The projection
simply stops at :func:`proj_len`, and the survivors there are paid nothing, because that
ending is a modelling truncation and not a contractual event.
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
    :mod:`~.Euro_FR_S`'s columns, for a reader who wants every column at once: a reporting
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
    """The model point's policy identifier: a label no formula reads."""
    return str(model_point()["policy_id"])


def sex():
    """The sex (M / F) of the model point; the mortality table is sex-distinct.

    A reporting cells, :mod:`~.Euro_FR_S`'s: :func:`mort_rate` reads the table by its row,
    :func:`sex_code`.
    """
    v = model_point()["sex"]
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def sex_code():
    """The row of the mortality table the point's ``sex`` selects, 0 for M and 1 for F, from
    ``Data.sex_code``."""
    return int(data.sex_code()[idx])                                 # noqa: F821


def issue_age():
    """x: the age at `adhésion`, age last birthday **[std]**.

    No retrieved French document fixes an age basis, and it matters little here:
    mortality drives the *timing* of the `dénouement`, not the benefit amount, because
    the death benefit is the `épargne acquise` itself.

    The age at issue, not at the valuation date: ``age(0)`` is the attained age then.
    :func:`proj_len` refuses a point issued below ``issue_age_min``, 18, the youngest age
    the mortality table rates.
    """
    return int(data.issue_age()[idx])                                # noqa: F821


def policy_count():
    """The number of policies the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the policies in force then; any other
    counts the policies it issues.  Either way the count enters the projection once: as
    :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the issue month for the
    second.  It is the one weight on every flow, every column of the opening state being an
    amount per policy, and the scale of the roll-forward tolerances.

    Model point 11 carries 250, which is the only difference between it and the
    anchor cell: every per-policy amount is identical and every cash flow is 250 times
    as large.
    """
    return float(data.policy_count()[idx])                           # noqa: F821


def pols_if_init():
    """l(0): policies in force at the valuation date, before any month-0 event.

    ``policy_count()`` for a point already in force at ``t = 0``
    (``duration_mth_init() > 0``), and 0 for one issued at or after it, whose policies
    enter through :func:`pols_new_biz` in the issue month instead, as in
    ``basiclife.BasicTerm_SE``.  So on a point issued at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the issued count, which is what :mod:`~.Euro_FR_S`'s ``pols_if_init``
    is.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def duration_mth_init():
    """Completed policy months at the valuation date, the ``duration_mth`` column.

    The contract's age in months at ``t = 0``: 60 for the anchor cell, five years in, and
    any whole number of months for a contract in force, whose anniversary need not be the
    31 December the valuation date is; 0 for one issued at the valuation date; and ``-k``
    for one to be issued ``k`` months after it, on a 1 January, which ``Data`` admits up to
    ``future_horizon_mth`` months ahead.  It is read as ``basiclife.BasicTerm_SE`` reads
    it, and is the one fact the policy clock takes from the model point.
    """
    return int(data.duration_mth()[idx])                             # noqa: F821


def duration_init():
    """d: completed policy years at the valuation date; 0 on a contract not yet in force.

    ``max(duration_mth_init(), 0) // 12``, the notes' ``d``, which :mod:`~.Euro_FR_S` reads
    from the model point.  With :func:`issue_age` it gives the attained age the contract
    comes onto the books at, the youngest the mortality table must rate for it
    (:func:`proj_len`).

    The anchor cell is five years in, so the eighth policy anniversary - the tax
    threshold that drives the surrender step - falls inside the projection, in the twelve
    months ``t = 24 ... 35``.
    """
    return max(duration_mth_init(), 0) // 12


def av_pp_init():
    """AV(0): the `épargne acquise` per policy entering month 0, or at issue.

    On a contract in force, the balance the 31 December of the valuation date leaves: after
    that day's revalorisation and the levy on it, before the `versement` of month 0.  On one
    not yet in force, the balance it opens with, its initial `versement` net of the entry
    charge.  :func:`av_pp` opens on it in the first month on the books, and ``Data``
    requires it above 0.
    """
    return float(data.av_pp_init()[idx])                             # noqa: F821


def ppb_pp_init():
    """Q(0): the PPB attributed to the model point entering month 0, or at issue.

    4.0% of the account value on the anchor cell, the ACPR's end-2025 ratio for
    individual contracts.  The PPB is **collective** and is not attributed to individual
    contracts in law; attributing a per-policy share is the device that makes the
    eight-year clock visible at model-point level **[std]**.

    On a contract in force it is a **control total**.  The projection opens on the vintages
    (:func:`ppb_vintage_pp_init`), and :func:`ppb_pp` on their sum, so that the balance and
    the ledger start as one number; ``Data`` holds this column to that sum, to half a cent
    an amount, so that an extract stated to the cent is read and one that has lost a vintage
    is refused.  On a contract not yet in force it is the balance its vintages are equal
    shares of.
    """
    return float(data.ppb_pp_init()[idx])                            # noqa: F821


def ppb_vintages_init():
    """The number of equal open vintages the PPB attributed at issue is split across.

    A column of the contracts not yet in force, from 1 to 8, and 0 on one in force, whose
    vintages are known one by one (:func:`ppb_vintage_pp_init`).  Eight on model point 9 - a
    steady-state construction, since a fund that has run the art. A132-16 clock for eight
    years carries roughly one eighth of its PPB in each open vintage, and a contract that
    joins it is attributed its share of each.  **[std]**: no insurer publishes its own
    vintage profile, and this is the assumption that decides *when* the clock bites.
    """
    return int(data.ppb_vintages_init()[idx])                        # noqa: F821


def ppb_vintage_pp_init(a):
    """The PPB vintage ``a`` years old entering the first month on the books, per policy.

    The **age** ``a``, from 1 to 8, counts the financial years since the one the vintage was
    carried in: 1 for the year just closed, 8 for the vintage art. A132-16 has out by the
    end of the year now opening.  Eight is the article's, not the contract's: the fund's
    vintages are attributed to a contract whatever its own age.

    On a contract in force it is what is left of the vintage at the valuation date, from
    *ppb_vintages_sec.csv*, and 0 where the file holds none.  History: the dotations and the
    releases of the years before.  :mod:`~.Euro_FR_S` splits the balance equally instead,
    which moves the forced release of each of the eight years to come, and with it every
    `taux servi` it lifts.  On a contract not yet in force it is an equal share of
    :func:`ppb_pp_init` in each of its ``ppb_vintages_init`` youngest vintages, and 0 in the
    older ones: :mod:`~.Euro_FR_S`'s own construction **[std]**.

    There is no vintage of another age to bring, and one asked for is refused by name: the
    ages index ``Data.ppb_vintages_array``, whose column 0 is no vintage's and which a
    negative age would read from its other end.
    """
    if a < 1 or a > 8:
        raise ValueError(
            f"point_id {point_id()}: a contract brings PPB vintages 1 to 8 financial years "
            f"old, not {a}")
    if duration_mth_init() > 0:
        return float(data.ppb_vintages_array()[idx, a])              # noqa: F821
    if a > ppb_vintages_init():
        return 0.0
    return ppb_pp_init() / ppb_vintages_init()


def guar_floor_pp_init():
    """G(0): the contractual capital floor per policy entering month 0, or at issue.

    The `versements` paid since issue, net of entry charges, less the `rachats partiels`
    and, on the `garantie nette`, the `frais de gestion` of every year closed, the valuation
    date's included.  History, which the model point states: it carries neither the payments
    nor the charges it is made of, so :mod:`~.Euro_FR_S` seeds the floor at the account
    **[std]** instead, above the true one by the interest credited since issue.  Restated at
    its fifth projected year the anchor cell carries 108,674.44, where its account is
    124,354.88.

    Of either sign: under the `garantie brute` a contract in drawdown can have taken out
    more than it paid in, since what is withdrawn is interest too.  On a contract not yet in
    force it is the account at issue, which ``Data`` requires.
    """
    return float(data.guar_floor_pp_init()[idx])                     # noqa: F821


def soc_levy_cum_pp_init():
    """The `prélèvements sociaux` withheld since issue, per policy, entering month 0.

    :func:`soc_levy_cum_pp` opens on it, the levy withheld at the valuation date included.
    History, at the rates of the years it was withheld in.  It meets the floor in
    :func:`check_guar_floor`, which compares the floor with the account **before** levies:
    restarted at 0, as :mod:`~.Euro_FR_S` restarts it, it would set a floor stated before
    them against an account already short of them.  0 on a contract not yet in force, which
    ``Data`` requires.
    """
    return float(data.soc_levy_cum_pp_init()[idx])                   # noqa: F821


def pb_cum_pp_init():
    """The `participation aux bénéfices` credited since issue, per policy, entering month 0.

    The `effet cliquet` ledger the contract brings, gross of the `frais de gestion` as
    :func:`pb_credited_pp` is, the credit of the valuation date included; :func:`pb_cum_pp`
    opens on it.  History: it is definitively acquired, and a rate assumed from the
    valuation date on cannot reach back to it.  0 on a contract not yet in force, which
    ``Data`` requires.
    """
    return float(data.pb_cum_pp_init()[idx])                         # noqa: F821


def prem_charge_rate():
    """The `frais sur versement` (entry charge) deducted from each `versement`.

    0.00% on the composite, which is what the bank-distributed and direct contracts
    charge; 0.50% on model point 9, the observed association-contract level.
    """
    return float(data.prem_charge_rate()[idx])                       # noqa: F821


def wd_prog_pp():
    """The `rachat partiel programmé` elected per year, before it starts running.

    An **annual** election, billed in twelve monthly instalments: the product
    specification's minimum for a programmed partial surrender is EUR 150 a month, which
    every shipped model point clears.  :func:`withdrawals_pp` is what is actually paid in
    a year - nil before ``wd_start_year`` and capped at the balance it comes out of - and
    :func:`withdrawals_mth_pp` is the month's twelfth of it.
    """
    return float(data.wd_pp()[idx])                                  # noqa: F821


def wd_start_year():
    """The first **projection year** in which the programmed `rachat partiel` runs.

    A point on the annual layer's time axis, so it is 0-based like ``proj_year(t)``: 5 on
    the anchor cell means the sixth projected year, the months ``t = 60 ... 71``, and 98
    is the "never" sentinel a paid-up cell carries.  It is compared against
    ``proj_year(t)``, never against ``t``.

    It counts financial years from the valuation date, as the whole of that axis does, so it
    is stated afresh at each one: an election that starts in five years is 5 today, 4 at the
    next 31 December, and 0 once its withdrawals are under way.
    """
    return int(data.wd_start_year()[idx])                            # noqa: F821


def fee_rate():
    """c: the `frais de gestion sur encours`, per year of the euro-support balance.

    0.60% on the composite - a real contract rate in the middle of the observed 0.475% to
    0.80% band, and close to the ACPR's *actual* ratio of charges paid to average
    mathematical provisions, 0.63% for individual contracts in 2025.  The level is
    **[std]**; the charge itself and its timing are sourced, `pro rata temporis` at
    31 December or when the contract closes, if that is sooner (:func:`fee_exit_pp`).
    """
    return float(data.fee_rate()[idx])                               # noqa: F821


def tmg_rate():
    """g: the `taux minimum garanti`, a floor on the year's credited rate.

    0.00% on every model point shipped here.  **No public figure exists for the TMG of
    any contract in the source set**, and the nearest public anchor - the ACPR's average
    `taux technique` of 0.32% - is a different quantity, the maximum rate at which the
    insurer's commitments are discounted, and must not be substituted.  See the Space
    docstring for why no positive-TMG cell is shipped, and for what a positive TMG would
    have to do inside the year.  Whether the management charge comes off it is the
    guarantee's to say, :func:`ts_guar`.
    """
    return float(data.tmg_rate()[idx])                               # noqa: F821


def ts_target():
    """s*: the insurer's target `taux servi`, net of charges on the balance.

    2.30% on the composite: the **bottom of the band covering 50% of encours** in 2025
    (2.3% to 2.9%), which is where an unbonused contract sits when the market mean is
    2.63%.  A target, not an outcome - the model credits it only where the statutory
    floor and the PPB allow.  Model point 3 targets 2.90%, the top of that band, and
    drains its PPB in a handful of years trying to pay it.  **[std]**: no insurer's
    forward crediting policy is public.
    """
    return float(data.ts_target()[idx])                              # noqa: F821


def soc_levy_rate():
    """The `prélèvements sociaux` rate, 17.2%, withheld as interest is credited."""
    return float(data.soc_levy_rate()[idx])                          # noqa: F821


def guarantee_form():
    """``net`` or ``gross``: which capital guarantee the contract carries.

    ``net`` is the `garantie nette` - the floor is `versements` net of entry charges
    **less** the annual management charges - and is the modern design, the one whose
    arithmetic the published minimum surrender-value tables actually show.  ``gross``
    drops the charge term.  The retrieved documents split cleanly between the two, and
    both designs run inside one insurer and even inside one notice, so the model carries
    the choice on the model point rather than fixing it.

    It sets two floors, and both say who bears the charge of a year whose PB does not cover
    it: the capital one, :func:`guar_floor_pp`, and the one under the `taux servi`,
    :func:`ts_guar`.  Those two and :func:`fee_exit_pp` branch on ``Data``'s decode of the
    column, :func:`is_gross`: this is a reporting cells (the Space docstring),
    :mod:`~.Euro_FR_S`'s, which returns the column as read.
    """
    v = model_point()["guarantee_form"]
    if v not in ("net", "gross"):
        raise ValueError("invalid guarantee_form")
    return v


def is_gross():
    """Whether the guarantee is the `garantie brute`, from ``Data.is_gross``.

    ``Data`` decodes the column as :mod:`~.Euro_FR_S`'s ``guarantee_form() == "gross"``
    compares it, and refuses a form other than the two.
    """
    return bool(data.is_gross()[idx])                                # noqa: F821


def avance_on():
    """Whether an `avance` (policy loan) is outstanding; always False here.

    Every retrieved notice pushes the `avance` terms - the rate, the ceiling, the
    duration - into a separate document that was not retrieved, so a model point electing
    one would have to invent them.  ``Data.model_point_table`` refuses such a point by name
    as the table is read, before any cells of any point has a value, so no formula asks
    this one: :mod:`~.Euro_FR_S`, whose reader checks nothing, calls it from every report
    and every check instead.
    """
    return bool(data.avance_on()[idx])                               # noqa: F821


def scenario_id():
    """The financial scenario the model point runs on, a path of *fin_rate_table_sec.csv*.

    ``base``, ``low`` or ``high``, :mod:`~.Euro_FR_S`'s three, or one of them from a later
    year on, such as ``base-M60``, on a row restated from :mod:`~.Euro_FR_S` at that date.

    A reporting cells, :mod:`~.Euro_FR_S`'s: :func:`r_fin` and :func:`ref_rate` read the
    path by its row, :func:`scenario_code`.
    """
    v = str(model_point()["scenario_id"])
    if v not in tuple(data.fin_rate_table().index.levels[0]):        # noqa: F821
        raise ValueError("unknown scenario_id")
    return v


def scenario_code():
    """The row of the path the point's ``scenario_id`` names, from ``Data.scenario_code``,
    which numbers the paths in the order their file first names them."""
    return int(data.scenario_code()[idx])                            # noqa: F821


def proj_len():
    """The number of projected **months**: ``12 * proj_years`` = 480 **[std]**.

    The **count**, so the frame is ``t = 0 ... proj_len() - 1`` - lifelib's
    ``for t in range(proj_len())`` - and ``result_cf()`` has ``proj_len()`` rows, from the
    valuation date, whether the contract is in force then or issued later.
    ``proj_years`` stays 40 and stays in **years**, because the horizon is an annual-layer
    fact: the euro support has no term, so it is a modelling choice rather than a contract
    fact, and each of :mod:`~.Euro_FR_S`'s scenarios carries exactly forty rows.  Forty
    years carries the anchor cell from attained age 60 to 99 and covers five full turns of
    the eight-year PPB clock.  It is a float, 40.0, as is every Reference a formula computes
    with, and the frame takes its ``int``: a Python call the compiled model makes once a
    point, as it does :func:`mort_age_cap`'s.

    These raise here, naming the point, rather than project nothing, a frame the model is
    not sized for or numbers no contract can have, each checked in this order:

    * ``issue_age_min`` or ``proj_years_max`` that is not a whole number below ``2**53``, 0
      or more for the first and 1 or more for the second: a NaN bound fails every
      comparison, and so refuses nothing;
    * a point issued below ``issue_age_min``, 18, the youngest age the mortality table
      rates, where :mod:`~.Euro_FR_S` raises the table's ``KeyError``;
    * ``proj_years`` that is not a whole number from 1 to ``proj_years_max``, 40, the
      longest frame the compiled model's caches are sized from;
    * a point issued at or past the end of the frame, which would project nothing;
    * a point whose sex *mort_table.csv* does not rate; ``omega_age`` that is not a whole
      number, or not an age the table rates for that sex, since every older age is read at
      it; and an attained age, on the day the contract comes onto the books, below the first
      the table rates;
    * any point while a Reference is off its domain, which the message names.  NaN and the
      infinities are outside every one:

      - ``mort_be_factor``, 0 or more, a factor on a probability;
      - ``expense_maint`` and ``expense_prop_rate``, 0 or more, below which an expense is an
        income;
      - ``expense_inflation``, -1 or more, below which the charge changes sign every year;
      - ``lapse_dyn_a``, 0 or more, below which a `taux servi` short of the market rate
        would hold policies in force; and ``lapse_dyn_tol``, any finite number, whose NaN
        :func:`lapse_dyn_add`'s ``max`` would lose;
      - ``lapse_cap``, from 0 to 1, the cap on a probability, which :func:`lapse_rate`'s
        ``min`` keeps where a NaN meets it;
      - ``depletion_threshold``, 0 or more, the base at or below which a year credits
        nothing: below 0 no base would count as emptied, and a rate would be struck on one
        of 0.

    The rules read this Space's References, which ``Data`` cannot see, so they are checked
    here.  Every report and every check reads this cells first, and so do every balance and
    every rate, through :func:`is_active`, so no point outside them is projected.  Each
    check is a comparison no NaN passes, a finite bound written as the largest float,
    1.7976931348623157e308, and met by the Reference as a double, ``float()`` of it: beside
    a number in single precision numpy casts the bound itself to an infinity, which an
    infinite one is not past.  Each Reference is printed as the compiled model types it,
    whichever engine refuses it: one its own domain refuses through ``float()``, and a bound
    a point is past through ``int()``.  ``issue_age_min`` and ``proj_years_max``, which this
    cells alone reads, to refuse, are the two int References besides the codes.
    """
    x = issue_age()
    if not (issue_age_min >= 0 and issue_age_min < 9007199254740992.0  # noqa: F821
            and issue_age_min == issue_age_min // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: issue_age_min must be a whole number "
            f"below 2**53, 0 or more, not {float(issue_age_min)}")   # noqa: F821
    if not (proj_years_max >= 1                                      # noqa: F821
            and proj_years_max < 9007199254740992.0                  # noqa: F821
            and proj_years_max == proj_years_max // 1):              # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: proj_years_max must be a whole number "
            f"below 2**53, 1 or more, not {float(proj_years_max)}")  # noqa: F821
    if x < issue_age_min:                                            # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the issue age, {x}, is below "
            f"issue_age_min, {int(issue_age_min)}")                  # noqa: F821
    if not (proj_years >= 1 and proj_years < 9007199254740992.0      # noqa: F821
            and proj_years == proj_years // 1):                      # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: proj_years must be a whole number "
            f"below 2**53, 1 or more, not {float(proj_years)}")      # noqa: F821
    if proj_years > proj_years_max:                                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the frame, proj_years "
            f"{int(proj_years)}, is longer than proj_years_max, "    # noqa: F821
            f"{int(proj_years_max)}")                                # noqa: F821
    if t_entry() >= 12 * proj_years:                                 # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: the contract is issued {t_entry()} months "
            f"after the valuation date, at or past the end of the frame, month "
            f"{12 * int(proj_years)}")                               # noqa: F821
    s = sex_code()
    first = data.mort_age_first()[s]                                 # noqa: F821
    last = data.mort_age_last()[s]                                   # noqa: F821
    if last < first:
        raise ValueError(
            f"point_id {point_id()}: mort_table.csv rates no age for sex "
            f"{data.model_point_table()['sex'][point_id()]}")        # noqa: F821
    if not (omega_age >= 0 and omega_age < 9007199254740992.0        # noqa: F821
            and omega_age == omega_age // 1):                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: omega_age must be a whole number below "
            f"2**53, 0 or more, not {float(omega_age)}")             # noqa: F821
    if omega_age < first or omega_age > last:                        # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: omega_age, {int(omega_age)}, is not "  # noqa: F821
            f"an age mort_table.csv rates for sex "
            f"{data.model_point_table()['sex'][point_id()]}, "       # noqa: F821
            f"{first} to {last}")
    a = x + duration_init()
    if a < first:
        raise ValueError(
            f"point_id {point_id()}: the attained age, {a}, is below {first}, the first "
            f"mort_table.csv rates for sex "
            f"{data.model_point_table()['sex'][point_id()]}")        # noqa: F821
    if not (mort_be_factor >= 0.0                                    # noqa: F821
            and float(mort_be_factor) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: mort_be_factor must be a finite number, 0 "
            f"or more, not {float(mort_be_factor)}")                 # noqa: F821
    if not (expense_maint >= 0.0                                     # noqa: F821
            and float(expense_maint) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_maint must be a finite number, 0 "
            f"or more, not {float(expense_maint)}")                  # noqa: F821
    if not (expense_prop_rate >= 0.0                                 # noqa: F821
            and float(expense_prop_rate) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_prop_rate must be a finite "
            f"number, 0 or more, not {float(expense_prop_rate)}")    # noqa: F821
    if not (expense_inflation >= -1.0                                # noqa: F821
            and float(expense_inflation) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: expense_inflation must be a finite "
            f"number, -1 or more, not {float(expense_inflation)}")   # noqa: F821
    if not (lapse_dyn_a >= 0.0                                       # noqa: F821
            and float(lapse_dyn_a) <= 1.7976931348623157e308):       # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lapse_dyn_a must be a finite number, 0 or "
            f"more, not {float(lapse_dyn_a)}")                       # noqa: F821
    if not (float(lapse_dyn_tol) >= -1.7976931348623157e308          # noqa: F821
            and float(lapse_dyn_tol) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lapse_dyn_tol must be a finite number, "
            f"not {float(lapse_dyn_tol)}")                           # noqa: F821
    if not (lapse_cap >= 0.0 and lapse_cap <= 1.0):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: lapse_cap must be a number from 0 to 1, "
            f"not {float(lapse_cap)}")                               # noqa: F821
    if not (depletion_threshold >= 0.0                               # noqa: F821
            and float(depletion_threshold) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id()}: depletion_threshold must be a finite "
            f"number, 0 or more, not {float(depletion_threshold)}")  # noqa: F821
    return 12 * int(proj_years)                                      # noqa: F821


def t_entry():
    """The first month the contract is on the books: ``max(0, -duration_mth_init())``.

    0 for a point in force at the valuation date or issued at it, ``k`` for one issued ``k``
    months later.  It is the base of every recursion over months: the account, the floor,
    the two ledgers and the count open there, from the opening state, and none reads a month
    before it.
    """
    return max(0, -duration_mth_init())


def y_entry():
    """The first financial year the contract is on the books: ``proj_year(t_entry())``.

    0 for a point in force at the valuation date or issued at it, 2 for one issued 24 months
    later.  A contract is issued on a 1 January, so the year opens in its issue month and is
    on the books whole.  It is the base of the recursions over years, the PPB and its
    vintages.
    """
    return proj_year(t_entry())


def is_active(t):
    """Whether the contract is on the books in month t: issued, and inside the frame.

    ``t_entry() <= t < proj_len()``.  Before issue, and past the last projected month, no
    rate is read and every rate and flow is 0.  What runs on is what the last month closes
    on, the balances and the count at ``t = proj_len()``.
    """
    return t_entry() <= t < proj_len()


def is_active_year(y):
    """Whether the contract is on the books in financial year y, ``is_active(12 * y)``.

    A contract is issued on a 1 January and the frame is whole years, so a financial year is
    on the books from its first month to its last or not at all, and its first answers for
    it.  Where it is not, the year has no crediting base, no charge, no expense and no PPB,
    and no path or premium is read for it.
    """
    return is_active(12 * y)


def proj_year(t):
    """y: the 0-based projection year containing month t, ``t // 12``.

    The index of the model's **annual layer**.  The `compte de participation aux
    résultats`, the PPB and its vintage ledger, the declared `taux servi`, the
    revalorisation and the `prélèvements sociaux` are financial-year statements and are
    indexed by ``y``; everything that moves inside the year is indexed by the month ``t``.
    It is also the key of ``fin_rate_table_sec.csv`` and the axis ``wd_start_year`` is
    stated on.  It counts from the valuation date, a 31 December, so it is one calendar year
    for every point, and says nothing of how old the contract is.
    """
    return t // 12


def duration_mth(t):
    """Completed policy months at the start of month t, the **policy** clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and
    ``duration_mth(t)`` months from issue, and the two move together.  A closed form, where
    ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers, without a
    chain of calls as long as the frame.  Negative before issue.  In :mod:`~.Euro_FR_S` it
    is ``t`` itself, and the policy time before the valuation date is whole years, added in
    :func:`duration`.
    """
    return duration_mth_init() + t


def duration(t):
    """Completed policy years at the start of month t: ``duration_mth(t) // 12``.

    0-based, as ``duration`` is throughout lifelib.  It counts from the contract's
    inception rather than from the valuation date, because everything read off it - the
    attained age, the lapse table's eight-year tax threshold - is a fact about the
    contract and not about the frame.

    It steps at the **policy anniversary**, in whichever month of the financial year that
    falls: at ``t = 7`` and every twelve months after on a contract 53 months in force.  On
    one valued on its anniversary it is :mod:`~.Euro_FR_S`'s ``duration_init + t // 12``,
    and steps with the financial year.
    """
    return duration_mth(t) // 12


def is_anniv(t):
    """True in the **last month of a projection year**: ``t % 12 == 11``.

    The 31 December of year ``proj_year(t)``, whichever month the contract's own
    anniversary falls in; the name is :mod:`~.Euro_FR_S`'s, where the two are one date.  It
    is where the whole year's revalorisation and `prélèvements sociaux` land, where the
    `frais de gestion` steps the `garantie nette` floor down, and where the art. A132-16
    eight-year clock ticks.  The other eleven months of the year carry none of it.
    """
    return t % 12 == 11


def age(t):
    """The attained age in month t: ``issue_age() + duration(t)`` **[std]**.

    Age last birthday, stepping at the **policy anniversary** rather than on the
    insured's birthday, which is the library's convention.  It is constant across the
    twelve months of a policy year, so ``mort_rate`` reads one annual rate a policy year and
    ``mort_rate_mth`` spreads it.
    """
    return issue_age() + duration(t)


def policy_year(t):
    """The contract's 1-based policy year in month t: ``duration(t) + 1``.

    The **contractual label**, not the frame's index, and the library's 1-based
    ``policy_year`` rather than its 0-based ``duration``.

    This is the index the lapse table is read by, and the reason is the tax threshold:
    the eight-year clock that switches on the reduced rate and the annual allowance runs
    from the contract's inception, not from the valuation date.  On the anchor cell, five
    completed years in, policy year 8 covers the twelve months ``t = 24 ... 35``.  It is
    derived from the policy clock and never indexed by.
    """
    return duration(t) + 1


def r_fin(y):
    """r(y): the fund's financial return rate in projection year y, from the scenario.

    A **scenario**, not a forecast.  The base path is anchored to the ACPR's observed
    `taux de rendement de l'actif` and to the reinvestment picture behind it: the 10-year
    OAT averaged 3.4% in 2025 while about 60% of fixed-coupon bonds maturing within four
    years still carried a coupon below 3%.  It dominates everything downstream - it sets
    the `compte financier`, hence the statutory floor, hence how fast the PPB drains.

    The scenario table is an **annual** path and stays one; the month reaches it through
    ``proj_year(t)``.  It runs from the valuation date, so a contract in force earns today's
    path from its first projected year, whatever was earned before.  It is read from
    ``Data.r_fin_array`` at the row of the point's path, :func:`scenario_code`, and the
    column of the year, which is the year less the path's first, every year past its last at
    its last.  0 in a year the contract is not on the books.
    """
    if not is_active_year(y):
        return 0.0
    s = scenario_code()
    x = min(y, data.fin_rate_last()[s]) - data.fin_rate_first()[s]   # noqa: F821
    return float(data.r_fin_array()[s, x])                           # noqa: F821


def ref_rate(y):
    """The market reference rate the dynamic surrender term keys off, in year y.

    2.20% throughout, the 2025 average Livret A rate.  It is carried in the scenario
    table rather than as a Reference because in a different financial scenario the rate
    available elsewhere is a different rate too.  Read as :func:`r_fin` is, from
    ``Data.ref_rate_array``, and 0 in a year the contract is not on the books.
    """
    if not is_active_year(y):
        return 0.0
    s = scenario_code()
    x = min(y, data.fin_rate_last()[s]) - data.fin_rate_first()[s]   # noqa: F821
    return float(data.ref_rate_array()[s, x])                        # noqa: F821


def prem_gross_pp(y):
    """P_g(y): the `versements libres programmés` received in year y, before charges.

    Level, and nil on a paid-up cell.  It stays an **annual** amount because it is the
    base of the **4.5%-of-premiums limb** of the insurer's technical share, which art.
    A132-11 states per financial year - so a paid-up contract and a premium-paying one
    credit different rates on identical funds.  :func:`prem_to_av_mth_pp` is what reaches
    the account in a month.  Nil in a year the contract is not on the books, and with it the
    two amounts struck on it.
    """
    if not is_active_year(y):
        return 0.0
    return float(data.prem_gross_pp()[idx])                          # noqa: F821


def prem_to_av_pp(y):
    """P(y): the year's `versements` credited to the account, net of the entry charge."""
    return prem_gross_pp(y) * (1.0 - prem_charge_rate())


def prem_to_av_mth_pp(t):
    """The `versement` credited at the beginning of month t: ``P(y) / 12``.

    The contract bills `versements libres programmés` monthly - the product
    specification's minimum is EUR 50 a month - so the year's amount is collected in
    twelve equal instalments rather than as one lump.  This is one of the two places the
    finer grid changes a cash flow rather than its resolution: the second to twelfth
    instalments are paid by fewer policies than an annual grid charged the whole year's
    premium to.
    """
    return prem_to_av_pp(proj_year(t)) / 12.0


def withdrawals_pp(y):
    """W(y): the `rachat partiel` paid during year y, per policy.

    Nil before ``wd_start_year``, then the programmed annual amount, and nil in a year the
    contract is not on the books.  Capped at the
    balance it comes out of - a physical constraint rather than a product rule, but an
    uncapped level election against a fund being run down eventually drives the account
    negative and every number downstream of it stays plausible enough to read past.  The
    cap is struck **once a year, on the year-open balance**, so that a within-year
    feedback from the balance into the crediting base is not introduced; it binds on no
    shipped model point.

    This is an **owner election, not a claim**.  The money leaves the fund and is in
    ``liability_cf``, but it comes out of a balance the policyholder owns and it does not
    end the contract; a `rachat total` does, and appears as ``claims_lapse``.
    """
    if not is_active_year(y) or y < wd_start_year():
        return 0.0
    return min(wd_prog_pp(), max(0.0, av_pp(12 * y) + prem_to_av_pp(y)))


def withdrawals_mth_pp(t):
    """The `rachat partiel` paid at the beginning of month t: ``W(y) / 12``.

    A `rachat partiel programmé` is billed monthly - the product specification's minimum
    is EUR 150 a month - so the year's election is paid in twelve equal instalments, from
    the block in force in each of those months.
    """
    return withdrawals_pp(proj_year(t)) / 12.0


def prem_wt_mth(k):
    """The crediting-base weight of a movement in month k of the year: ``(11.5 - k)/12``.

    The fraction of the financial year still to run from the **middle** of month ``k``,
    which is where a movement spread evenly through that month sits on average.  Each
    instalment is one twelfth of the year's amount, so the twelve weighted twelfths sum
    to exactly ``72/144 = 0.5`` of it - which is what turns the notes'
    ``B = AV + 0.5 P - 0.5 W`` from a **[std]** assertion into an arithmetic consequence
    of "spread evenly through the year".

    The two neighbouring conventions do not: beginning-of-month weights ``(12 - k)/12``
    give 0.541667 and end-of-month ``(11 - k)/12`` give 0.458333, either of which moves
    the anchor cell's first-year base by EUR 100 and its interest by EUR 2.79 - small
    enough to look like rounding and large enough to break the year-end equivalence.
    """
    return (11.5 - k) / 12.0


def pm_avg_pp(y):
    """B(y): the crediting base of year y, `pro rata temporis` **[std]**.

    ``AV(12y)`` plus each of the year's twelve monthly movements weighted by
    :func:`prem_wt_mth`.  The PB is allocated "weighted by the time the sums were present
    on the fund during the year", so a payment made evenly through the year earns half a
    year's interest; crediting on the closing balance instead would give a full year's
    interest on a December payment.  The same base carries the management charge, which
    is what reproduces the published minimum surrender-value tables.

    On the level programmed schedules shipped here the twelve weighted twelfths collapse
    to the notes' ``AV + 0.5 P - 0.5 W`` exactly.  A withdrawal election that has emptied
    the account leaves it 0 or a rounding of either sign, and at or below
    ``depletion_threshold``, half a cent, the year credits nothing: the two rates struck on
    it, :func:`ts_stat` and :func:`ts_raw`, are 0 (the Space docstring).

    Nil, too, in a year the contract is not on the books, before its issue and after the
    frame, and with it every amount struck on it: the `frais de gestion`, the two accounts,
    the statutory minimum, the dotation and the interest.

    :mod:`~.Euro_FR_S` adds the twelve up with Python's ``sum``, which compensates from
    Python 3.12, Neumaier's improvement of Kahan's summation; here the loop is written out,
    the error of each addition carried and added back at the end where it is a finite number
    other than zero, ``abs(float(c)) <= 1.7976931348623157e308``, the largest double, so the
    total is ``sum``'s, bit for bit, and compiled it is C on doubles, added in the order
    written.  The error is met as a double, ``float()`` of it: beside a number in single
    precision numpy casts the bound itself to an infinity, which an infinite one is not
    past.  :func:`ppb_ledger_pp` and :func:`ppb_vintage_release_pp` add their vintages the
    same way.
    """
    if not is_active_year(y):
        return 0.0
    total = 0.0
    c = 0.0
    for k in range(12):
        x = prem_wt_mth(k) * (prem_to_av_mth_pp(12 * y + k)
                              - withdrawals_mth_pp(12 * y + k))
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        total = total + c
    return av_pp(12 * y) + total


def pm_ytd_pp(t):
    """b(t): the crediting base run up from 1 January to the end of month t **[std]**.

    The notices run the charge up daily, on the day's balance [S3] [S4].  Here each month
    adds a twelfth of its average balance: what it opens on and half of its own movement,
    which is made in the middle of the month on average, as :func:`prem_wt_mth` has it.  A
    year's twelve come to ``B(y)``, :func:`pm_avg_pp`, so the charge run up on it reaches
    the whole of ``F(y)`` at 31 December.  0 in a month the contract is not on the books.
    """
    if not is_active(t):
        return 0.0
    prev = 0.0 if t % 12 == 0 else pm_ytd_pp(t - 1)
    return prev + (av_pp(t) + 0.5 * (prem_to_av_mth_pp(t)
                                     - withdrawals_mth_pp(t))) / 12.0


def fee_pp(y):
    """F(y): the `frais de gestion sur encours` charged in year y, ``c B(y)``.

    Levied **whole at 31 December value date** on the average balance of a contract that
    reaches it: for that contract the sourced "pro rata temporis" is about the *base*, which
    :func:`pm_avg_pp` already carries, not about the date.  One that closes during the year
    is charged as it leaves, :func:`fee_exit_pp`.  It is never a cash flow - it is a credit
    to the `compte technique` - and it is **inside** :func:`ts_net`, not a further deduction
    from it.  The one place it is visible monthly is :func:`guar_floor_pp`, where the
    `garantie nette` floor steps down once a year, at 31 December.
    """
    return fee_rate() * pm_avg_pp(y)


def fee_exit_pp(t):
    """f(t): the `frais de gestion` a contract closed at the end of month t bears.

    A contract that closes during the year, by `rachat total` or by death, is gone before
    the 31 December ``F(y)`` is levied on, and the notices take the charge as it leaves,
    `pro rata temporis` since 1 January [S1] [S3] [S4], or deduct it in the surrender value,
    saying nothing of it on death [S2]: ``c b(t)``, the rate on :func:`pm_ytd_pp`.

    Nil in December, whose `taux servi` is net of the whole of ``F(y)``, and nil on the
    `garantie brute`, which stands after the charge: no interest is credited during the year
    for it to come out of, so the insurer bears it, as :func:`ts_guar` has the insurer do in
    a year without PB.  It takes no more than the account holds **[std]**, the limit
    :func:`ts_guar` sets on the year's.  0 in a month the contract is not on the books,
    which has no base.

    It is no cash flow of its own: the claim is paid net of it, and the insurer keeps it.
    Nor is it in the `compte technique`, whose every amount, like the return in the `compte
    financier`, is that of a contract which reaches 31 December **[std]**.
    """
    if is_gross() or is_anniv(t):
        return 0.0
    return min(fee_rate() * pm_ytd_pp(t), av_pp(t + 1))


def inflation_factor(y):
    """The expense inflation factor in projection year y: ``(1 + pi)^y`` **[std]**.

    Unity in the first projected year, ``y = 0``.  It steps **on 1 January, not
    monthly**, which is the house rule in this library (``ADE_FR_S``, ``Obseques_FR_S``
    and ``Dep_FR_S`` all do the same) and which keeps the year's expense - and therefore
    the `compte technique` and the `taux servi` - identical to the annual-step model's.

    On the **valuation** clock, as in :mod:`~.Euro_FR_S`: ``expense_maint`` is in the euros
    of the valuation date for every point, however old its contract or late its issue, and
    every point of a block inflates alike (USLIB-SEC-PLAN.md D7).

    Python refuses a power past the largest float, where C hands back an infinity: there the
    cells raises Python's ``OverflowError`` in both engines, asking Python's own power for
    it.  The Reference is read through ``float()``, as a compiled model holds it: a base in
    single precision passes its own largest float sooner, and Python's power refuses to take
    it.
    """
    base = 1.0 + float(expense_inflation)                            # noqa: F821
    factor = base ** y
    if factor - factor != 0.0 and base - base == 0.0:
        raise float.__pow__(base, y)
    return factor


def expenses_pp(y):
    """E(y): the insurer's expenses in year y, per policy **[std]**.

    EUR 24 a policy a year inflating at 1.5%, plus 0.35% of the average balance.  Actual
    unit expenses are not public.  The proportional part is sized so that the loading
    margin leaves the statutory `compte technique` small relative to the `compte
    financier`, which is what the market outturn implies: a 0.63% average charge rate
    against a 2.8% asset return and a 2.63% credited rate leaves little technical margin
    once distribution costs on encours are paid.  The fixed/proportional split is a
    modelling choice, and it is why a small-balance model point credits materially less:
    the fixed part dominates its `compte technique`.

    This is the **year's** amount and the one the `compte technique` needs;
    :func:`expenses_mth_pp` is the month's twelfth of it, which is the reported cash flow.
    Nil in a year the contract is not on the books, where the fixed part would otherwise be
    charged to a contract that has no balance.
    """
    if not is_active_year(y):
        return 0.0
    return (expense_prop_rate * pm_avg_pp(y)                         # noqa: F821
            + expense_maint * inflation_factor(y))                   # noqa: F821


def expenses_mth_pp(t):
    """The insurer's expense incurred in month t, per policy: ``E(y) / 12``.

    One twelfth of the annual charge accrues each month, so a policy that runs a full
    year carries the same expense as it did on the annual grid - but it is now borne by
    the in force of **each month** rather than of the year's first day, which is what
    makes a decrementing block cost less.  The amount entering the `compte technique`
    stays the year's total, so the `taux servi` does not move.
    """
    return expenses_pp(proj_year(t)) / 12.0


def fin_acct_pp(y):
    """Phi(y): the `compte financier` balance, ``r(y) (B(y) + Q(y))``.

    **The PPB is inside the base.**  Art. A132-14 computes the financial result on
    average technical provisions and the PPB is one of them, so PPB assets earn inside
    this account.  Omitting it understates the distributable amount by
    ``0.85 r_fin ppb_pp``.  The mirror error is accreting the vintage balances as well,
    which would distribute the same return twice; :func:`ppb_vintage_pp` changes only by
    releases.
    """
    return r_fin(y) * (pm_avg_pp(y) + ppb_pp(y))


def tech_acct_pp(y):
    """T(y): the `compte technique` balance, ``F(y) - E(y)``.

    For the euro support the underwriting result is nil - the death benefit is the
    `épargne acquise` and nothing more - so this is the loading result alone.
    """
    return fee_pp(y) - expenses_pp(y)


def insurer_tech_share_pp(y):
    """s(y): the insurer's share of the technical account, art. A132-11.

    ``max(0.10 max(T(y), 0), 0.045 P_g(y))``: **the greater of** 10% of the credit
    balance and 4.5% of annual premiums.  The second limb is the one implementations
    drop, and with a small technical result and a live premium stream it takes the larger
    bite - EUR 108.00 against EUR 28.43 at the worked example's ``y = 5``.  It vanishes on
    a paid-up contract, leaving the insurer only 10% of the technical result, and it can
    exceed the whole technical result on a heavily premium-paying one, which is the
    article working as written.
    """
    return max(0.10 * max(tech_acct_pp(y), 0.0),
               0.045 * prem_gross_pp(y))


def pb_acct_pp(y):
    """A(y): the `compte de participation aux résultats`, art. A132-11.

    ``0.85 Phi(y) + T(y) - s(y)``.  **The 85% attaches to the financial account** and the
    90% - what is left after the 10% limb - to the technical account, not the other way
    round.  A contract with a contractual PB percentage, 90% on one carrier's fund [S4] or
    100% on another's [S9], would replace the first term with that percentage of
    the ring-fenced fund's net financial profits; the composite keeps the insurer's
    discretion and floors it at the statutory minimum.
    """
    return (0.85 * fin_acct_pp(y) + tech_acct_pp(y)
            - insurer_tech_share_pp(y))


def pb_min_pp(y):
    """A+(y): the statutory minimum `participation aux bénéfices`, art. A132-12.

    The credit balance of the participation account, less interest already credited to
    mathematical provisions, floored at zero.  With ``tmg_rate() = 0`` on every model
    point shipped here the subtraction is nil and this is ``max(0, pb_acct_pp(y))``.
    """
    return max(0.0, pb_acct_pp(y) - tmg_rate() * pm_avg_pp(y))


def ts_stat(y):
    """s^(y): the statutory floor rate, ``(A+(y) - F(y)) / B(y)``.

    What the year's result alone obliges the insurer to credit, expressed as a rate the
    account grows by - so **net of the management charge**, which is subtracted once here
    because ``pb_min_pp`` is gross of it.

    Note that ``ts_net(y) >= ts_stat(y)`` is **not** an invariant.  A dotation year
    credits less than this and that is legal: the balance goes to the PPB, not to the
    insurer.  It happens to hold on every row of the worked example only because the
    forced release always exceeds the dotation there.  0 where the base is at or below
    ``depletion_threshold``, as :func:`ts_raw` is.
    """
    if pm_avg_pp(y) <= depletion_threshold:                          # noqa: F821
        return 0.0
    return (pb_min_pp(y) - fee_pp(y)) / pm_avg_pp(y)


def pb_target_pp(y):
    """What crediting the target `taux servi` would cost, ``s* B(y) + F(y)``.

    Gross of the management charge, because ``pb_min_pp`` is, so that the two are
    comparable and the dotation and discretionary release fall out of their difference.
    """
    return ts_target() * pm_avg_pp(y) + fee_pp(y)


def ppb_pp(y):
    """Q(y): the PPB attributed to the model point at the start of year y.

    ``Q(y+1) = Q(y) + D(y) - R(y)``.  Bounded below by zero, and it never has to be
    floored: both candidate releases are bounded by the balance, so the recursion cannot
    take it negative.  A negative PPB is not a permitted state, and the exceptional
    `reprise` of art. A132-16-1 - available only on a negative technical account **and**
    an uncovered SCR, under an ACPR-approved recovery plan - is a supervised recovery
    measure, not a projection lever.

    This is the aggregate balance, and it is a **financial-year** balance: art. A132-16
    counts financial years, so the monthly grid leaves it alone.  :func:`ppb_ledger_pp`
    rebuilds the same number from the vintage ledger, and :func:`check_ppb_roll_fwd`
    asserts the two agree - which is the point of keeping them separate.

    It opens in :func:`y_entry` on the sum of the vintages the contract brings
    (:func:`ppb_vintage_pp_init`), so the two start as one number, and each then runs its
    own recursion.  0 before, and carried one year past the frame, the balance its last year
    closes on.
    """
    if y < y_entry() or 12 * y > proj_len():
        return 0.0
    if y == y_entry():
        return ppb_ledger_pp(y)
    return ppb_pp(y - 1) + ppb_dotation_pp(y - 1) - ppb_release_pp(y - 1)


def ppb_vintage_first():
    """The oldest vintage index the ledger carries: ``y_entry() - 8``.

    The vintage index runs on the same 0-based **projection-year** clock as ``y``: a
    dotation in year ``v`` opens vintage ``v``, and the vintages the contract brings sit in
    the years before its first on the books, the oldest one art. A132-16 can leave standing
    eight years before it.  On a contract in force at the valuation date they are carried in
    years -1, -2, ... , -8 and fall due at ``y = 7, 6, ... , 0``.  A vintage the contract
    does not hold is a balance of 0.

    No formula asks it here: the ledger is named by age, and its oldest vintage in year
    ``y`` is ``y - ppb_vintage_first()`` years old, or no longer in it.
    """
    return y_entry() - 8


def ppb_vintage_pp(y, a):
    """Q_v(y): the remaining balance of the vintage ``a`` years old, at the start of year y.

    The vintage carried in year ``v = y - a``, by which :mod:`~.Euro_FR_S` names it.  The
    age and the year are both **financial years**, which is what art. A132-16 counts: the
    monthly grid does not reach into this ledger.  At the start of its first year on the
    books the contract's vintages are the ones it brings, by age
    (:func:`ppb_vintage_pp_init`).  A dotation is a vintage one year old at the start of the
    year after it, and each vintage is a year older in each year that follows, drawn down by
    :func:`ppb_vintage_release_pp`.

    The ages are 1 to 9, and any other is a balance of 0.  At 8 the vintage is due, and its
    year releases all that is left of it, so at 9 there is nothing: the check on the clock
    reads that age, :func:`check_ppb_clock_resid`, and nothing is older.

    It **changes only by releases**.  The return on PPB assets is earned inside the
    `compte financier`, which is struck on ``pm_avg_pp + ppb_pp``; accreting the vintages
    as well would distribute that return twice.
    """
    if a < 1 or a > 9:
        return 0.0
    if y < y_entry() or 12 * y > proj_len():
        return 0.0
    if y == y_entry():
        return ppb_vintage_pp_init(a) if a <= 8 else 0.0
    if a == 1:
        return ppb_dotation_pp(y - 1)
    return ppb_vintage_pp(y - 1, a - 1) - ppb_vintage_release_pp(y - 1, a - 1)


def ppb_vintage_release_pp(y, a):
    """How much of year y's release is drawn from the vintage ``a`` years old.

    **FIFO, oldest vintage first.**  The statute prescribes no release order, but FIFO is
    the only order that satisfies the eight-year constraint without slack, and it is what
    makes the ledger testable: releasing LIFO would let an old vintage age past its
    deadline behind a young one that keeps being spent.

    What the older vintages have paid is added up from the oldest, in the loop
    :func:`pm_avg_pp` writes out, so it is ``sum``'s total, bit for bit.  0 at an age the
    ledger does not hold, as :func:`ppb_vintage_pp` is.
    """
    if a < 1 or a > 9:
        return 0.0
    drawn = 0.0
    c = 0.0
    for b in range(9, a, -1):
        x = ppb_vintage_release_pp(y, b)
        u = drawn + x
        if abs(drawn) >= abs(x):
            c = c + ((drawn - u) + x)
        else:
            c = c + ((x - u) + drawn)
        drawn = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        drawn = drawn + c
    return min(max(0.0, ppb_release_pp(y) - drawn), ppb_vintage_pp(y, a))


def ppb_ledger_pp(y):
    """The PPB rebuilt from the vintage ledger: the sum of the open vintages.

    Computed independently of :func:`ppb_pp`, which runs its own aggregate recursion, so
    that :func:`check_ppb_roll_fwd` compares two things rather than restating one.  Added up
    from the oldest age, in :func:`pm_avg_pp`'s loop, which is ``sum``'s; 0.0 in a year
    before the contract brings any vintage.
    """
    total = 0.0
    c = 0.0
    for a in range(9, 0, -1):
        x = ppb_vintage_pp(y, a)
        u = total + x
        if abs(total) >= abs(x):
            c = c + ((total - u) + x)
        else:
            c = c + ((x - u) + total)
        total = u
    if c != 0.0 and abs(float(c)) <= 1.7976931348623157e308:
        total = total + c
    return total


def ppb_dotation_pp(y):
    """D(y): the dotation carried to the PPB in year y, ``max(0, A+(y) - target)``.

    The excess of the year's statutory minimum over what the target `taux servi` costs.
    It opens vintage ``y``, whose eight-year clock starts running now.  No insurer
    publishes its dotation policy; only the outer bounds are public **[std]**.
    """
    return max(0.0, pb_min_pp(y) - pb_target_pp(y))


def ppb_discr_rel_pp(y):
    """The release the target `taux servi` wants, capped at the PPB balance.

    ``min(max(0, target - A+(y)), Q(y))``: what the insurer would choose to spend to
    reach its target.  When the PPB is exhausted this is nil and the model credits
    ``ts_stat(y)`` - which is exactly what happens from ``y = 8`` of the worked example,
    and the step down is a model result, not a market forecast.
    """
    return min(max(0.0, pb_target_pp(y) - pb_min_pp(y)), ppb_pp(y))


def ppb_forced_pp(y):
    """The release the eight-year clock forces in year y.

    The sum of every vintage 8 years old or more, those carried in a year ``v`` with
    ``v + 8 <= y``: sums carried to the PPB must be applied to mathematical provisions or
    paid to policyholders within the eight financial **years** following the one they were
    carried in.  This is a **deadline**, and it can exceed what the insurer would have
    chosen to release - which is the whole reason the ledger is per vintage.  One of the two
    ages it adds is empty (:func:`check_ppb_clock`), so the total is ``sum``'s with no
    rounding to carry.  Nil in a year the contract is not on the books: the release of the
    year after the frame is not projected.
    """
    if not is_active_year(y):
        return 0.0
    total = 0.0
    for a in range(9, 7, -1):
        total = total + ppb_vintage_pp(y, a)
    return total


def ppb_release_pp(y):
    """R(y): the PPB released in year y, ``max(discretionary, forced)``.

    A dotation and a forced release can coexist in one year - this year's excess goes in
    while an eight-year-old vintage comes out - and both happen in the worked example's
    first three rows.  Where the forced release wins, the credited rate goes **above** the
    target: ``y = 5`` of the worked example wants EUR 426.99 and must release EUR 500.00.
    """
    return max(ppb_discr_rel_pp(y), ppb_forced_pp(y))


def pb_credited_pp(y):
    """X(y): the `participation aux bénéfices` credited in year y, gross of F(y).

    ``A+(y) - D(y) + R(y)``.  The whole of the year's statutory minimum is allocated -
    credited, or carried to the PPB - and nothing of it is lost: that identity, not a
    rate inequality, is what :func:`check_pb_allocation` asserts.
    """
    return pb_min_pp(y) - ppb_dotation_pp(y) + ppb_release_pp(y)


def ts_raw(y):
    """The credited rate the allocation alone produces, before the contract's floor.

    ``(X(y) - F(y)) / B(y)``.  The management charge is subtracted **once**, here, on the
    way from a PB amount to the rate the account actually grows by; the charge is a credit
    to the `compte technique` and is already inside ``X(y)``.  0 where the base is at or
    below ``depletion_threshold``: there is no account to credit, and what the year
    allocates is :func:`pb_unalloc_pp`.
    """
    if pm_avg_pp(y) <= depletion_threshold:                          # noqa: F821
        return 0.0
    return (pb_credited_pp(y) - fee_pp(y)) / pm_avg_pp(y)


def pb_unalloc_pp(y):
    """What year y's allocation, net of F(y), leaves nobody: nil but on an emptied account.

    ``X(y) - F(y)`` in a year whose base ``B(y)`` is at or below ``depletion_threshold``,
    where :func:`ts_raw` is 0 because there is no account to credit, and 0 in any other
    year.  The vintages of an emptied contract still fall due, and this is what they
    release: it stays with the fund's other contracts, the PPB being collective, and no cash
    flow of this projection carries it.  :func:`check_pb_allocation` counts it, so that the
    year is accounted for whole, and :func:`pb_cum_pp` leaves it out, since nobody has been
    credited with it.
    """
    if not is_active_year(y) or pm_avg_pp(y) > depletion_threshold:  # noqa: F821
        return 0.0
    return pb_credited_pp(y) - fee_pp(y)


def ts_guar(y):
    """The least `taux servi` the contract allows for year y, net of the charge.

    The TMG guarantees technical interest *plus* PB together, and which side of the
    management charge it stands on is what the two guarantees differ in.  On the `garantie
    nette` it floors the PB rate and the charge then comes off it [S1], ``g - c``: at a nil
    TMG a year without PB takes the account down by the charge, as the minimum surrender
    values published for that case do [S1] [S2] [S3] [S4].  On the `garantie brute` it
    stands after the charge, ``g``: the published values stand still [S4] [S9], and the
    insurer pays what the PB does not cover, :func:`insurer_topup_pp`.

    The charge takes no more than the account holds **[std]**.  It is struck on the average
    balance, so in a year whose `rachats partiels` all but empty the account it can exceed
    what is left at 31 December.  It then takes what is left and the insurer bears the rest;
    taken in full, it would carry the account below zero, and the claims paid on it.  A base
    at or below ``depletion_threshold`` is no account to charge, and the floor is ``g``.  0
    in a year the contract is not on the books, where nothing is guaranteed.
    """
    if not is_active_year(y):
        return 0.0
    if is_gross() or pm_avg_pp(y) <= depletion_threshold:            # noqa: F821
        return tmg_rate()
    left = av_pp(12 * y) + prem_to_av_pp(y) - withdrawals_pp(y)
    return max(tmg_rate() - fee_rate(), -left / pm_avg_pp(y))


def ts_net(y):
    """sigma(y): the `taux servi` credited for year y, ``max(ts_guar(y), ts_raw(y))``.

    A **net** rate in the ACPR's sense - net of charges on the balance and before social
    levies - and the `frais de gestion sur encours` is *inside* it.  Applying
    ``(1 + ts_net) (1 - fee_rate)`` afterwards would cost the policyholder 0.60% a year
    that was already taken, which is the likeliest implementation error on this product.
    Being net of it, the rate is **negative** in a `garantie nette` year whose PB does not
    cover the charge, down to ``-fee_rate()`` where there is no PB and the TMG is nil.

    It is a **rate for the financial year**, fixed by the board for the closing year and
    credited at 31 December value date, so it takes the year index and not the month's.
    The guarantee enters as a floor, :func:`ts_guar`, rather than as a separate credit,
    because the TMG guarantees technical interest *plus* PB together.  Both are 0 in a year
    the contract is not on the books.
    """
    return max(ts_guar(y), ts_raw(y))


def insurer_topup_pp(y):
    """What the contract's floor costs the insurer out of its own resources in year y.

    ``(sigma(y) - ts_raw(y)) B(y)``: the amount the allocation could not fund and the
    guarantee obliges the insurer to add.  At a nil TMG it is the part of the charge the
    year's PB does not cover, on the `garantie brute`; on the `garantie nette` the account
    bears that part, as far as the account goes (:func:`ts_guar`).  Nil on every model point
    shipped here, whose every year covers its charge; it is published so that the floor's
    cost is a number rather than an invisible adjustment, and so that
    :func:`check_pb_allocation` can close exactly when it is not nil.
    """
    return (ts_net(y) - ts_raw(y)) * pm_avg_pp(y)


def int_credited_pp(y):
    """I(y): the net revalorisation credited at 31 December, ``sigma(y) B(y)``.

    The amount the contract's value actually moves by at the close of the financial year,
    and the base of the `prélèvements sociaux`.  Negative where ``sigma(y)`` is: the account
    then falls by the part of the charge the year's PB does not cover, and no levy is struck
    on it.  :func:`int_credited_mth_pp` is where it lands.
    """
    return ts_net(y) * pm_avg_pp(y)


def int_credited_mth_pp(t):
    """The revalorisation credited in month t: ``I(y)`` at 31 December, nil otherwise.

    The `participation aux bénéfices` is fixed for the **closing financial year** and
    credited at 31 December value date, so the whole of the year's interest arrives in
    one month and eleven months of twelve carry none of it.  That is what an annual
    contractual event looks like on a finer grid, and it is why a mid-year exit is paid
    without the year's `taux servi` - see the Space docstring.
    """
    return int_credited_pp(proj_year(t)) if is_anniv(t) else 0.0


def soc_levy_pp(y):
    """L(y): the `prélèvements sociaux` withheld in year y, ``0.172 max(I(y), 0)``.

    Taken **as the interest is credited**, every year, whether or not anything is
    withdrawn, because the rights are expressed in euros; only the UC part is deferred to
    `dénouement`.  Levying it only at surrender is the commonest foreign-model error on
    this product, and levying it on the *account* rather than on the year's interest is
    the next one: 17.2% of EUR 100 000 is EUR 17 200, while 17.2% of the worked example's
    first year's interest - ``y = 0``, EUR 2 827.60 - is EUR 486.35.

    The base is the interest actually inscribed on the contract, i.e. **net** of the
    management charge, which is **[std]**: art. L136-7 fixes the timing but not the base,
    and no retrieved product document says which it is.
    """
    return soc_levy_rate() * max(int_credited_pp(y), 0.0)


def soc_levy_mth_pp(t):
    """The `prélèvements sociaux` withheld in month t: ``L(y)`` at 31 December, else nil.

    Art. L136-7 II charges the products "lors de leur inscription au bon ou contrat", and
    the inscription is the 31 December crediting, so the levy lands in the same month as
    the interest it is struck on and never before it.  Spreading the levy without
    spreading the interest would tax interest not yet credited.
    """
    return soc_levy_pp(proj_year(t)) if is_anniv(t) else 0.0


def soc_levy_cum_pp(t):
    """Cumulative `prélèvements sociaux` deducted before the start of month t.

    Non-decreasing, and it moves only in the January after a 31 December.  It is added
    back to the account in :func:`check_guar_floor`, because the published minimum
    surrender-value tables are stated **before** social and tax levies.  It opens in
    :func:`t_entry` on the levies withheld since issue (:func:`soc_levy_cum_pp_init`), and
    is 0 before.
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    if t == t_entry():
        return soc_levy_cum_pp_init()
    return soc_levy_cum_pp(t - 1) + soc_levy_mth_pp(t - 1)


def pb_cum_pp(t):
    """The `effet cliquet` ledger: PB credited since issue, before month t.

    Non-decreasing by construction, since credited PB is definitively acquired and cannot
    be called back.  It steps once a year, in the month after the 31 December that
    credited the PB.  What is ratcheted is **this**, not the account balance - see
    :func:`check_cliquet`.  It opens in :func:`t_entry` on the PB credited since issue
    (:func:`pb_cum_pp_init`), and is 0 before.  What a year releases on an emptied account
    is credited to nobody, and is not in it (:func:`pb_unalloc_pp`).
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    if t == t_entry():
        return pb_cum_pp_init()
    prev_y = proj_year(t - 1)
    step = (max(pb_credited_pp(prev_y) - pb_unalloc_pp(prev_y), 0.0)
            if is_anniv(t - 1) else 0.0)
    return pb_cum_pp(t - 1) + step


def av_pp_at(t, timing):
    """The `épargne acquise` per policy at a point inside month t.

    ``BEF_PREM``
        the opening balance, ``AV(t)``; the same number as :func:`av_pp`.

    ``AFT_PREM``
        after the month's `versement`, credited net of the entry charge.

    ``AFT_WD``
        after the month's `rachat partiel`.

    ``AFT_INT``
        after the 31 December revalorisation - which is nil in eleven months of twelve,
        so in those months this equals ``AFT_WD``.  **The `frais de gestion`
        is inside** ``I(y)``, not a further deduction from this balance.

    The `prélèvements sociaux` are withheld after this last point, and
    ``av_pp(t + 1) = av_pp_at(t, AFT_INT) - soc_levy_mth_pp(t)``.  The levy is not given
    a timing of its own because it is not a movement on the contract in the same
    sense: it is a tax the insurer withholds and remits, and keeping it out of the timing
    ladder is what keeps it out of ``net_cf``.  :func:`av_pp` takes the month's movements in
    this order in one step, so the ladder reads the account and the account never reads it.

    These are int References, 4 to 7, named as :mod:`~.Euro_FR_S`'s strings (the Space
    docstring's *Codes*), and any other raises.
    """
    if timing == BEF_PREM:                                           # noqa: F821
        return av_pp(t)
    if timing == AFT_PREM:                                           # noqa: F821
        return av_pp(t) + prem_to_av_mth_pp(t)
    if timing == AFT_WD:                                             # noqa: F821
        return av_pp_at(t, AFT_PREM) - withdrawals_mth_pp(t)         # noqa: F821
    if timing == AFT_INT:                                            # noqa: F821
        return av_pp_at(t, AFT_WD) + int_credited_mth_pp(t)          # noqa: F821
    raise ValueError("invalid timing")


def av_pp(t):
    """AV(t): the `épargne acquise` per policy at the start of month t.

    ``AV(t+1) = AV(t) + P_m(t) - W_m(t) + I_m(t) - L_m(t)``, where the last two terms are
    nil except at 31 December.  The social levy is **inside** this recursion,
    because it is money that genuinely leaves the contract; a model that defers it to
    surrender overstates the account and every benefit measured on it.

    It opens in :func:`t_entry` on the balance the contract brings, :func:`av_pp_init`; 0
    before, and carried one month past the frame, the balance its last month closes on.  One
    cells a month, the movements added in the order of :func:`av_pp_at`'s ladder, where
    :mod:`~.Euro_FR_S` asks the ladder and spends four: the same number to the last bit, and
    a quarter of the chain of calls a late month hangs from (USLIB-SEC-PLAN.md D5).
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    if t == t_entry():
        return av_pp_init()
    return (av_pp(t - 1) + prem_to_av_mth_pp(t - 1) - withdrawals_mth_pp(t - 1)
            + int_credited_mth_pp(t - 1) - soc_levy_mth_pp(t - 1))


def av_at(t, timing):
    """The fund-level `épargne acquise` at a point inside month t: per policy times l(t).

    Every aggregate in this model is the per-policy amount times the start-of-month in
    force, which is what makes :func:`check_av_roll_fwd` an exact identity: claims, and the
    charge the exits bear, are struck on ``av_pp(t + 1)``, the same balance the survivors
    carry forward.
    """
    return av_pp_at(t, timing) * pols_if(t)


def av(t):
    """The fund-level `épargne acquise` at the start of month t."""
    return av_pp(t) * pols_if(t)


def guar_floor_pp(t):
    """G(t): the contractual capital guarantee floor at the start of month t.

    ``G(t+1) = G(t) + P_m(t) - W_m(t) - F(y) 1{31 December}`` on the `garantie nette`,
    which is the composite's form: `versements` net of entry charges, **less** the
    **annual** management charges - so the charge term steps once a year, at
    31 December, which is what "less the annual management charges" says.  A contract that
    closes during the year is guaranteed this less the charge it bears as it leaves,
    :func:`fee_exit_pp`.  The ``gross`` variant drops the charge term.

    It opens in :func:`t_entry` on the floor the contract brings, the `versements` before
    the valuation date less what has left it since issue (:func:`guar_floor_pp_init`), and
    is 0 before.  It is a contractual amount and not a balance, so it may be negative: on
    the ``gross`` form a drawdown takes it below 0 while the account still stands.
    """
    if t < t_entry() or t > proj_len():
        return 0.0
    if t == t_entry():
        return guar_floor_pp_init()
    prev = (guar_floor_pp(t - 1) + prem_to_av_mth_pp(t - 1)
            - withdrawals_mth_pp(t - 1))
    if not is_gross() and is_anniv(t - 1):
        prev = prev - fee_pp(proj_year(t - 1))
    return prev


def mort_age_cap():
    """The last age the mortality table is read at, every older one being read at it.

    ``int(omega_age)``, 120, once :func:`proj_len` has held the Reference to a whole number
    and to an age the table rates for the point's sex.  ``omega_age`` is a float, as is
    every Reference a formula computes with, so that one which is not whole meets
    :func:`proj_len`'s refusal in the compiled model as in modelx; and the age it caps is an
    index, which has to be an int.  A Python call the compiled model makes once a point,
    where :func:`mort_rate` would make it every month.
    """
    proj_len()
    return int(omega_age)                                            # noqa: F821


def mort_rate(t):
    """q(y): the **annual** best-estimate mortality rate of the policy year of month t.

    The shipped table rate at ``age(t)`` times ``mort_be_factor``, and it is the rate the
    technical notes tabulate - one rate for the twelve months of a policy year.
    :func:`mort_rate_mth` is the rate actually applied in the month.  Both are
    placeholders: the statutory tables annexed to the arrêté du 1er août 2006 are cited in
    the documents but not redistributed here, so the table is an INSEE-shaped population
    proxy and the factor a crude allowance for population mortality being heavier than
    insured experience.  The two together give the notes' placeholder ``q = 0.0060`` at
    male age 60 exactly **[std]**.

    Mortality here is a **timing** assumption, not an amount assumption: the death
    benefit is the `épargne acquise`, so the basis affects only *when* the account is
    released - far less than in any protection product.  Capped at 1, the bound second,
    ``min(q, 1.0)``, so that a missing input, a NaN, stays NaN, where ``min(1.0, q)``
    would read it as 1.  0 in a month the contract is not on the books.

    Read from ``Data.mort_table_array`` at the row of the point's sex, :func:`sex_code`, and
    the column of the attained age, which is the age, no older than :func:`mort_age_cap`,
    less the first the table rates for that sex: :func:`proj_len` has refused a contract
    younger than that on any day it is on the books.
    """
    if not is_active(t):
        return 0.0
    s = sex_code()
    x = min(age(t), mort_age_cap()) - data.mort_age_first()[s]       # noqa: F821
    return min(float(data.mort_table_array()[s, x]) * mort_be_factor, 1.0)  # noqa: F821


def mort_rate_mth(t):
    """q_m = 1 - (1 - q)^(1/12): the monthly mortality rate applied in month t **[std]**.

    Derived **geometrically** from the policy year's annual rate and not by dividing by
    twelve, which is what makes twelve months compound back to exactly that rate.  No
    retrieved French source states a conversion convention for any decrement, so the
    constant-force conversion is a standardization - and it is the one that makes the
    monthly grid reproduce the annual-step model at every year-end.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def lapse_rate_base(t):
    """The table **annual** surrender rate at the contractual policy year **[std]**.

    4% at durations 1-7, **8% at duration 8**, 5% at durations 9 and beyond; durations
    past the table take its last row.  The duration-8 step is the tax threshold, not a
    behavioural guess.  The key is :func:`policy_year`, the 1-based contractual label,
    which is what ``lapse_table.csv``'s ``policy_duration`` column is stated on - so the
    step is **twelve months wide**, ``t = 24 ... 35`` on the anchor cell, from the
    contract's own seventh anniversary to its eighth whichever month of the financial year
    they fall in.  It is an element of ``Data.lapse_table_array``, whose last is
    ``Data.lapse_last_year``.  0 in a month the contract is not on the books.
    """
    if not is_active(t):
        return 0.0
    x = min(policy_year(t), data.lapse_last_year())                  # noqa: F821
    return float(data.lapse_table_array()[x])                        # noqa: F821


def lapse_dyn_add(t):
    """The dynamic surrender addition for the financial year of month t **[std]**.

    ``a max(0, ref_rate(y) - ts_net(y) - tol)``: additive in the gap between the market
    reference rate and the `taux servi`, both of which are **annual** quantities read at
    ``proj_year(t)``, so the addition is one number for the whole financial year rather than
    drifting month by month.  **One-sided** - a `taux servi` above the reference rate does
    not push surrenders below the base, because the base already reflects needs-driven
    withdrawals.  A two-sided variant is a scenario switch, not the base.

    ``a`` and ``tol`` have no public calibration and are the largest unanchored numbers
    in this model.

    The `taux servi` it compares is the one the year **under way** will be credited at its
    31 December, up to eleven months after month t, which :mod:`~.Euro_FR_S` reads too: a
    policyholder is taken to see it coming.  So nothing here asks what the year before was
    credited, and a contract in force brings no rate declared before the valuation date.  0
    in a month the contract is not on the books.
    """
    if not is_active(t):
        return 0.0
    y = proj_year(t)
    return lapse_dyn_a * max(0.0, ref_rate(y) - ts_net(y)            # noqa: F821
                             - lapse_dyn_tol)                        # noqa: F821


def lapse_rate(t):
    """w(y): the **annual** `rachat total` rate in force in month t.

    The base rate plus the dynamic addition, capped - the rate the technical notes
    tabulate, and the one :func:`lapse_rate_mth` converts for the month.  The base steps at
    the policy anniversary and the addition on 1 January, so on a contract valued between
    two anniversaries it moves twice in a financial year.  The cap is what
    stops a wide `taux servi` gap producing a surrender rate no fund could meet in an
    orderly way - and a mass-lapse run here is a **pre-management-action** number, because
    the HCSF's power to freeze surrenders for up to six consecutive months is precisely
    what would change the answer and is not modelled.
    """
    return min(float(lapse_cap), lapse_rate_base(t) + lapse_dyn_add(t))  # noqa: F821


def lapse_rate_mth(t):
    """w_m = 1 - (1 - w)^(1/12): the monthly `rachat total` rate in month t **[std]**.

    The same constant-force conversion :func:`mort_rate_mth` takes, on the month's
    annual rate, so twelve months of it compound back to exactly that rate.  There is no
    shock or contractual surrender date inside a policy year on this product - the
    duration-8 tax threshold is itself a policy-year boundary - so nothing about the
    surrender decrement clusters on a month, and the whole of the year's rate is spread.
    """
    return 1.0 - (1.0 - lapse_rate(t)) ** (1.0 / 12.0)


def pols_if(t):
    """l(t): the number of policies in force at the **start** of month t.

    ``pols_if_at(t, BEF_DECR)``: the count carried in from ``t - 1`` and the month's new
    business, before any decrement.  It is the weight on every flow of the month.
    """
    return pols_if_at(t, BEF_DECR)                                   # noqa: F821


def pols_if_at(t, timing):
    """The number of policies in force at a point inside month t.

    ``BEF_NB``
        the count carried in from month ``t - 1``, before the policies issued in month t.
        It opens in :func:`t_entry` on :func:`pols_if_init` and is one cells a month, where
        :mod:`~.Euro_FR_S` spends three: the survivors of month ``t - 1`` take both of its
        decrements in one step, to the same last bit (USLIB-SEC-PLAN.md D5).

    ``BEF_DECR``
        the start of the month, before any decrement; :func:`pols_if`.

    ``BEF_LAPSE``
        after deaths, before `rachats totaux` - the processing order is
        death before surrender **[std]**.

    ``AFT_DECR``
        the end-of-month count.

    Both decrements act at the **end of every month**, on the monthly rates, and after
    whatever crediting that month carried - which is the year's revalorisation in
    December and nothing in the other eleven.  So an exit takes the balance its
    month actually closes on: see the Space docstring on what a mid-year `dénouement` is
    paid.

    0 before issue, and past the frame but for the count its last month closes on,
    ``BEF_NB`` at ``t = proj_len()``.  The euro support has no term, so those survivors
    are paid nothing: the end of the frame is a truncation.

    These are int References, 0 to 3, named as :mod:`~.Euro_FR_S`'s strings (the Space
    docstring's *Codes*), and any other raises.
    """
    if timing == BEF_NB:                                             # noqa: F821
        if t < t_entry() or t > proj_len():
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, BEF_NB) + pols_new_biz(t - 1))    # noqa: F821
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - lapse_rate_mth(t - 1)))
    if timing == BEF_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_NB) + pols_new_biz(t)               # noqa: F821
    if timing == BEF_LAPSE:                                          # noqa: F821
        if not is_active(t):
            return 0.0
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == AFT_DECR:                                           # noqa: F821
        return pols_if_at(t, BEF_LAPSE) * (1.0 - lapse_rate_mth(t))  # noqa: F821
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The policies issued in month t: ``policy_count()`` in the issue month, else 0.

    The issue month is ``duration_mth(t) = 0``, month 0 for a contract issued at the
    valuation date and month ``k`` for one issued ``k`` months later; a contract in force
    has none.  They are on the books from the start of the month, with the account and the
    PPB they open with, and bear its decrements.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_death(t):
    """Deaths at the end of month t, against the start-of-month in force."""
    return pols_if(t) * mort_rate_mth(t)


def pols_lapse(t):
    """`Rachats totaux` at the end of month t, from the survivors of mortality."""
    return pols_if_at(t, BEF_LAPSE) * lapse_rate_mth(t)              # noqa: F821


def db_pp(t):
    """DB(t): the death benefit per policy, the `épargne acquise` and nothing more.

    ``av_pp(t + 1) - f(t)``: the balance closing the month of death, because the decrement
    acts at the end of the month after whatever that month credited, less the charge the
    contract has run up since 1 January, :func:`fee_exit_pp`.  In December the balance has
    the whole year's `taux servi` in it, net of the charge; in the other eleven months it
    has no in-year interest at all, which is the contractual floor rate `pro rata temporis`
    at a nil TMG.  There is **no additional death guarantee** on the euro support - the
    optional riders price the *UC* capital at risk - and adding an uplift here is a listed
    pitfall.  0 in a month the contract is not on the books, the month before its issue
    among them, whose close is the account it is about to open with.
    """
    return av_pp(t + 1) - fee_exit_pp(t) if is_active(t) else 0.0


def cv_pp(t):
    """CV(t): the surrender value per policy, with **no penalty**.

    The same amount as the death benefit: the balance closing the month of exit, less the
    year's `frais de gestion` to date, :func:`fee_exit_pp`.  That is the charge every
    contract bears and not one for leaving: the `frais de rachat` is 0.00% on every
    retrieved contract.  Settlement is two months by statute and thirty days by contract.
    0 in a month the contract is not on the books.
    """
    return av_pp(t + 1) - fee_exit_pp(t) if is_active(t) else 0.0


def claim_pp(t, kind):
    """The payout per claim in month t, by kind.

    ``DEATH``
        :func:`db_pp` - the `épargne acquise`, no uplift.

    ``LAPSE``
        :func:`cv_pp` - the same amount, no penalty.

    They are equal, and that equality is the product statement: on the euro support the
    death benefit *is* the surrender value.  Both are computed so that an implementation
    which quietly added a death uplift or a surrender charge would show up as a
    difference rather than disappear into a shared cells.

    There is no kind for a maturity, the euro support having no term, and no payout for the
    two kinds together: ``ALL`` raises here, as every code but the two does.
    """
    if kind == DEATH:                                                # noqa: F821
        return db_pp(t)
    if kind == LAPSE:                                                # noqa: F821
        return cv_pp(t)
    raise ValueError("invalid kind")


def claims(t, kind):
    """Benefit outgo in month t, by kind, and the two kinds' total.

    ``DEATH`` and ``LAPSE`` weight :func:`claim_pp` by the corresponding decrement.
    `Rachats partiels` are **not** here: they are an owner election and live in
    :func:`withdrawals`.

    ``ALL`` is the two kinds' total, :mod:`~.Euro_FR_S`'s ``claims(t)``, whose ``kind=None``
    adds the two with Python's ``sum``.  It is written left to right from ``0.0``,
    ``sum``'s start, which turns a negative zero to ``0.0``; and the rounding error ``sum``
    carries from one addition of two amounts, added back, rounds to the total it came from.
    So it is :mod:`~.Euro_FR_S`'s float in every month.  The codes are int References (the
    Space docstring's *Codes*), and any other raises.
    """
    if kind == ALL:                                                  # noqa: F821
        return 0.0 + claims(t, DEATH) + claims(t, LAPSE)             # noqa: F821
    if kind == DEATH:                                                # noqa: F821
        return claim_pp(t, DEATH) * pols_death(t)                    # noqa: F821
    if kind == LAPSE:                                                # noqa: F821
        return claim_pp(t, LAPSE) * pols_lapse(t)                    # noqa: F821
    raise ValueError("invalid kind")


def premiums(t):
    """`Versements` credited to the fund in month t, an inflow.

    The month's instalment weighted by the in force **of that month**, which is why a
    decrementing block pays less over a year than an annual grid charged it.  The initial
    `versement` of a contract issued in the frame is not here: it is the account the
    contract opens with, :func:`av_pp_init`, as in :mod:`~.Euro_FR_S`.
    """
    return prem_to_av_mth_pp(t) * pols_if(t)


def withdrawals(t):
    """`Rachats partiels` paid in month t - an owner election, not a claim."""
    return withdrawals_mth_pp(t) * pols_if(t)


def expenses(t):
    """The insurer's expenses in month t, weighted by the in force of that month."""
    return expenses_mth_pp(t) * pols_if(t)


def int_credited(t):
    """The revalorisation credited to the fund in month t; nil but at 31 December.

    A **state movement**, reported beside the flows and not summed into
    :func:`liability_cf`: it moves the liability, it does not settle it.  At fund level it
    is weighted by the in force of **December**, the policies that actually
    reach the crediting date.
    """
    return int_credited_mth_pp(t) * pols_if(t)


def soc_levy(t):
    """The `prélèvements sociaux` withheld in month t; nil but at 31 December.

    Reported in its own column and **excluded from** :func:`net_cf`, because it is a
    policyholder tax the insurer withholds and remits to the State - neither a benefit nor
    an insurer expense.  A fund-level asset projection adds it back as an outflow in one
    step.
    """
    return soc_levy_mth_pp(t) * pols_if(t)


def liability_cf(t):
    """CF(t): the notes' **outgo-positive** liability cash flow in month t.

    ``claims_death + claims_lapse + withdrawals + expenses - premiums``.  The
    revalorisation and the social levy are not in it: the first is a state movement and
    the second is a tax.
    """
    return (claims(t, DEATH) + claims(t, LAPSE) + withdrawals(t)     # noqa: F821
            + expenses(t) - premiums(t))


def net_cf(t):
    """The net cash flow of month t, **income positive**: ``-liability_cf(t)``.

    The library's sign convention.  Both orientations are published so that neither the
    notes' reader nor the library's has to negate anything in their head.

    A flow that is not a finite number is refused here, naming the point, the month and the
    four amounts it is made of.  Each input is a finite number, and an amount built on them
    can still pass the largest a float holds, which arithmetic hands on as an infinity, or
    as a NaN where two meet.  The reports and the balances show such an amount as it is, and
    no check passes one: this is where a projection built on it stops.
    """
    net = -liability_cf(t)
    if net - net != 0.0:
        raise ValueError(
            f"point_id {point_id()}: net_cf({t}) is {net}, not a finite number: "
            f"premiums of {premiums(t)}, claims of {claims(t, ALL)}, "  # noqa: F821
            f"withdrawals of {withdrawals(t)} and expenses of {expenses(t)}")
    return net


def check_av_roll_fwd_resid(t):
    """The fund-level `épargne acquise` roll-forward residual in month t; zero everywhere.

    ``av(t) + premiums - withdrawals + int_credited - soc_levy - claims_death
    - claims_lapse`` less the `frais de gestion` the month's exits bear, ``f(t)`` each, and
    the balance the month hands on, ``av_pp(t + 1)`` over the count carried into ``t + 1``
    before that month's new business, rebuilt from the reported cash flows rather than from
    the per-policy recursion.  The charge leaves the fund with the claims and goes to the
    insurer.  What a contract issued in month ``t + 1`` opens with is no movement of
    month t.
    """
    return (av(t) + premiums(t) - withdrawals(t) + int_credited(t)
            - soc_levy(t) - claims(t, DEATH) - claims(t, LAPSE)      # noqa: F821
            - fee_exit_pp(t) * (pols_death(t) + pols_lapse(t))
            - av_pp(t + 1) * pols_if_at(t + 1, BEF_NB))              # noqa: F821


def check_av_roll_fwd():
    """True when the fund-level account roll-forward closes in every projected **month**.

    This is the check that catches a **misindexed recursion**.  The identity is exact only
    because claims, and the charge taken from them, are struck on ``av_pp(t + 1)`` - the
    same balance the survivors carry forward - and only because both decrements act after
    whatever the month credited.  Strike the claims on ``av_pp(t)`` instead, or apply a
    decrement before December's revalorisation, and the residual is that month's interest on
    the exiting policies: a number small enough to look like rounding and large enough to be
    wrong.

    The tolerance is 1e-9 of the largest amount the month adds up, the fund with its
    `versements` in and its interest credited or the fund it hands on, and at the least of
    the account the point opens with, whether its policies are in force at the valuation
    date or issued after it, and of one euro.  :mod:`~.Euro_FR_S` measures by that account
    alone, which rounding passes on a contract that opens on little and pays in much.  No
    residual is within an infinite tolerance, so an account past the largest float fails
    here in the month it is reached.  The bound that says so is met by the tolerance as a
    double, ``float()`` of it: beside a number in single precision numpy casts the bound
    itself to an infinity, which an infinite one is not past.
    """
    opened = max(av_pp_init() * policy_count(), 1.0)
    for t in range(proj_len()):
        tol = 1e-9 * max(av(t) + premiums(t) + int_credited(t),
                         av_pp(t + 1) * pols_if_at(t + 1, BEF_NB), opened)  # noqa: F821
        if not (abs(check_av_roll_fwd_resid(t)) <= tol
                and float(tol) <= 1.7976931348623157e308):
            return False
    return True


def check_ppb_roll_fwd_resid(y):
    """The PPB residual in projection year y: the ledger tie plus the roll-forward.

    Both terms are zero when the model is right.  They are reported as one signed number and
    asserted separately in :func:`check_ppb_roll_fwd`, so that a cancellation between them
    cannot pass.  A year the contract is not on the books rolls nothing forward, the PPB
    attributed at issue being no movement of the year before, and the tie alone is left: 0
    before issue, and at ``y = proj_len() // 12`` that of the balance the frame closes on.
    """
    tie = ppb_ledger_pp(y) - ppb_pp(y)
    if not is_active_year(y):
        return tie
    roll = (ppb_pp(y + 1) - ppb_pp(y) - ppb_dotation_pp(y)
            + ppb_release_pp(y))
    return roll + tie


def check_ppb_roll_fwd():
    """True when the PPB balance and its vintage ledger agree, every **financial year**.

    Two independent statements, asserted separately.  The **balance** runs its own
    recursion ``Q(y+1) = Q(y) + D(y) - R(y)``; the **ledger** is the sum of the per-vintage
    balances, each rolled forward by its own FIFO draw.  Nothing forces them to agree, and
    a release that drew more or less than the aggregate said - the ordinary consequence of
    an off-by-one in the FIFO loop - breaks the tie while leaving both numbers plausible.
    The PPB is also asserted non-negative here.

    The two open as one number, :func:`ppb_pp` on the sum of the vintages the contract
    brings, so a ``ppb_pp_init`` stated to the cent, which that sum misses by the rounding
    of its parts, is no break of either.

    The range is the financial years the contract is on the books, each at its opening, and
    the close of the last, not the months: this is a financial-year statement and restating
    it at 480 months would cost twelve times as much for the same answer.  The tolerance is
    1e-12 of the largest balance the PPB has had, and :mod:`~.Euro_FR_S`'s 1e-8 at the
    least: the two carry the rounding of every year before, so a balance since spent still
    counts.  Each comparison is written so that a NaN fails it, and so does an infinite
    tolerance, met as a double (:func:`check_av_roll_fwd`).
    """
    most = 0.0
    for y in range(y_entry(), proj_len() // 12 + 1):
        most = max(ppb_pp(y), most)
        tol = max(1e-12 * most, 1e-8)
        if not float(tol) <= 1.7976931348623157e308:
            return False
        if not ppb_pp(y) >= -max(1e-13 * most, 1e-9):
            return False
        if not abs(ppb_ledger_pp(y) - ppb_pp(y)) <= tol:
            return False
        if y > y_entry() and not (
                abs(ppb_pp(y) - ppb_pp(y - 1) - ppb_dotation_pp(y - 1)
                    + ppb_release_pp(y - 1)) <= tol):
            return False
    return True


def check_ppb_clock_resid(y):
    """What is left at the start of year y in the vintage whose eight years are up; zero.

    A vintage carried in year ``v`` must be exhausted by the end of year ``v + 8``, so at
    the start of year ``y`` nothing may survive in the one carried in ``y - 9``, nine years
    old.  Note the age: a vintage 8 years old is due *during* year y and is still standing
    at its start - that is what :func:`ppb_forced_pp` is about to take out.  Every vintage
    passes the age of nine at the start of one year or another, those the contract brings
    and those of the projection alike, and what one still holds there is seen in that year;
    :mod:`~.Euro_FR_S` adds up, in each year, all that have passed it.
    """
    return ppb_vintage_pp(y, 9)


def check_ppb_clock():
    """True when no PPB vintage survives the year after its eight-year deadline.

    This is the check that catches a **LIFO release**.  Releasing newest-first meets the
    aggregate PPB recursion exactly and satisfies :func:`check_ppb_roll_fwd`, while
    letting an old vintage sit past its statutory deadline behind young ones that keep
    being spent - a breach that is invisible in the balance and obvious in the ledger.
    The clock counts financial years, so the sweep does too, and it ends on the close of the
    last, by which the vintage due in that year is out.
    """
    return all(abs(check_ppb_clock_resid(y)) <= 1e-8
               for y in range(proj_len() // 12 + 1))


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``pols_if(t)`` less the month's deaths and `rachats totaux` and less the count carried
    into ``t + 1``, which is taken before that month's new business, no part of month t's
    movement.
    """
    return (pols_if(t) - pols_if_at(t + 1, BEF_NB)                   # noqa: F821
            - pols_death(t) - pols_lapse(t))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected **month**.

    Rebuilt from the decrements rather than from :func:`pols_if_at`, so that the
    processing order - deaths first, then surrenders on the survivors - is asserted
    rather than assumed.  Applying both decrements to the start-of-month count instead
    understates the exits by ``q_m w_m l(t)`` a month.  The tolerance scales with
    ``policy_count()``, the policies in force at the valuation date or issued after it.
    """
    scale = max(policy_count(), 1.0)
    return all(abs(check_pols_roll_fwd_resid(t)) <= 1e-10 * scale
               for t in range(proj_len()))


def check_decrements_compound_resid(t):
    """How far twelve monthly decrements miss the annual ones in force, in month t.

    ``[(1 - q_m)(1 - w_m)]^12 - (1 - q)(1 - w)``: zero to floating point, because both
    monthly rates are the constant-force conversion of the annual rate in force in month
    ``t``.
    """
    survive_mth = (1.0 - mort_rate_mth(t)) * (1.0 - lapse_rate_mth(t))
    survive_ann = (1.0 - mort_rate(t)) * (1.0 - lapse_rate(t))
    return survive_mth ** 12 - survive_ann


def check_decrements_compound():
    """True when twelve monthly decrements compound back to the annual ones, every month.

    The conversion itself, asserted directly rather than only through its consequence:
    on a contract valued on its anniversary it is what makes ``pols_if(12k)`` on this grid
    equal the annual-step model's ``pols_if(k)``, and therefore what makes every year-end
    quantity reconcile.  It is checked in every month, because an annual rate here belongs
    to no one year: the mortality and base surrender rates step at the policy anniversary
    and the dynamic term on 1 January, so on a contract valued between two anniversaries a
    look at each financial year's first month, which is :mod:`~.Euro_FR_S`'s, would miss
    every rate the year steps to.
    """
    return all(abs(check_decrements_compound_resid(t)) <= 1e-12
               for t in range(proj_len()))


def check_pb_allocation_resid(y):
    """The allocation residual in projection year y; zero everywhere.

    ``I(y) + F(y) + D(y) - R(y) - A+(y) - topup(y)``: the whole of the year's statutory
    minimum is either credited or carried to the PPB, plus whatever an earlier year's
    vintage released, plus whatever the guarantee obliged the insurer to add.  On an emptied
    account what is released is credited to nobody, and :func:`pb_unalloc_pp` accounts for
    it.
    """
    return (int_credited_pp(y) + fee_pp(y) + ppb_dotation_pp(y)
            - ppb_release_pp(y) - pb_min_pp(y) - insurer_topup_pp(y)
            + pb_unalloc_pp(y))


def check_pb_allocation():
    """True when the year's statutory minimum PB is fully accounted for, every year.

    **This residual is zero by construction in a correct implementation**, since
    ``pb_credited_pp`` is defined as ``A+(y) - D(y) + R(y)`` and ``int_credited_pp`` is
    that less the charge.  What it catches is the ways of getting there that are not
    correct, because the identity is stated in terms of the *rate* round trip rather than
    of the amounts: deducting the management charge a second time inside ``ts_net``,
    striking the rate on the closing balance instead of the `pro rata temporis` base,
    stacking the TMG on top of the allocation instead of flooring it, or dropping a
    dotation on the floor. Each of those leaves every printed number plausible and this
    residual non-zero.

    Note what the invariant is **not**.  ``ts_net(y) >= ts_stat(y)`` is not an invariant:
    a dotation year credits less than the statutory floor rate and that is legal, because
    the balance goes to the PPB and not to the insurer.

    The tolerance is 1e-9 of the largest amount the year allocates on or allocates, its
    base, its statutory minimum or its release, and at the least of the account the contract
    opens with, :mod:`~.Euro_FR_S`'s measure, and of one euro.  No residual is within an
    infinite one, met as a double (:func:`check_av_roll_fwd`).
    """
    opened = max(av_pp_init(), 1.0)
    for y in range(proj_len() // 12):
        tol = 1e-9 * max(pm_avg_pp(y), pb_min_pp(y), ppb_release_pp(y), opened)
        if not (abs(check_pb_allocation_resid(y)) <= tol
                and float(tol) <= 1.7976931348623157e308):
            return False
    return True


def check_cliquet_resid(y):
    """The `effet cliquet` residual in projection year y; zero everywhere.

    Three violations rolled into one signed number: a break in the cumulative-PB ratchet
    over the year, a negative credited PB, and a revalorisation below the least the contract
    allows, ``ts_guar(y) B(y)``.  The last two can only push it above zero.  The ratchet is
    read at the year's boundaries, ``pb_cum_pp(12(y+1))`` against ``pb_cum_pp(12y)``,
    because the ledger steps once a year; what it stood at when the contract came onto the
    books drops out of the two, and what an emptied account's year releases to nobody
    (:func:`pb_unalloc_pp`) is not in them.  Each ``min`` has its value first, so that a NaN
    reaches the check.
    """
    ratchet = (pb_cum_pp(12 * (y + 1)) - pb_cum_pp(12 * y)
               - max(pb_credited_pp(y) - pb_unalloc_pp(y), 0.0))
    return (ratchet - min(pb_credited_pp(y), 0.0)
            - min(int_credited_pp(y) - ts_guar(y) * pm_avg_pp(y), 0.0))


def check_cliquet():
    """True when credited PB is never negative and the ratchet never falls.

    Credited `participation aux bénéfices` is definitively acquired and cannot be called
    back, so the PB a year credits can never be negative, and no year is credited less than
    the contract guarantees.  **In this implementation both are enforced by construction**,
    by the ``max(0.0, ...)`` in :func:`pb_min_pp` and the ``max(ts_guar(y), ...)`` in
    :func:`ts_net`, so that part of the residual cannot move; the check is published
    because the constraints are contractual facts about the product and a re-implementation
    that let a bad year claw back PB - by carrying a negative ``pb_acct_pp`` through to the
    account, say, or by passing the charge on to a `garantie brute` contract - would break
    them. The ratchet part is not by construction: it compares two independent recursions.

    What this does **not** say is that the account never falls: a `rachat partiel` takes it
    down, and under the `garantie nette` so does the management charge in a nil-PB year,
    ``ts_net(y)`` being then ``-fee_rate()``.  Testing the cliquet as "``av_pp`` is
    non-decreasing", or as "``ts_net`` is never negative", is a listed pitfall;
    :func:`check_guar_floor` is the weaker and correct statement about the balance.

    The tolerance is 1e-12 of the ledger the year closes on, or of the largest account the
    contract has had, a year's `versements` in, and :mod:`~.Euro_FR_S`'s 1e-8 at the least:
    on an account its withdrawals have emptied, the target, and the PB with it, is struck on
    what rounding leaves of it, of either sign.  No residual is within an infinite one, met
    as a double (:func:`check_av_roll_fwd`).
    """
    most = 0.0
    for y in range(proj_len() // 12):
        most = max(av_pp(12 * y) + prem_to_av_pp(y), pb_cum_pp(12 * (y + 1)), most)
        tol = max(1e-12 * most, 1e-8)
        if not (abs(check_cliquet_resid(y)) <= tol
                and float(tol) <= 1.7976931348623157e308):
            return False
    return True


def check_guar_floor_resid(t):
    """The capital-guarantee shortfall entering month t; zero when the floor holds.

    ``G(t) - (AV(t) + cumulative levies)`` where that is above 0.  The floor is compared to
    the account **before** cumulative social levies, because the published minimum
    surrender-value tables are stated before social and tax levies.

    A contract in force states its floor, its account and its levies in amounts of its own,
    each to the cent in an extract, so where the account has never earned more than its
    charges the three can open a cent or two on the wrong side of each other, which ``Data``
    accepts.  That opening shortfall is allowed for in every month: nothing in the
    projection can widen it, since the floor takes every `versement` and withdrawal the
    account does and never a credit.  It is 0 wherever the three are stated to more places.
    The value comes first in each ``max``, so that a NaN reaches the check.
    """
    opening = max(guar_floor_pp_init()
                  - (av_pp_init() + soc_levy_cum_pp_init()), 0.0)
    return max(guar_floor_pp(t) - (av_pp(t) + soc_levy_cum_pp(t)) - opening, 0.0)


def check_guar_floor():
    """True when the contractual capital floor is met at every **month's** opening and at
    the last month's close.

    An inequality rather than an identity, and one the recursions keep: the floor takes
    every `versement` and withdrawal the account does, so the gap between the two moves at
    31 December alone, by ``I(y) + F(y)`` on the `garantie nette` and by ``I(y)`` on the
    `garantie brute`, neither of which is below 0 while :func:`ts_net` is floored at
    :func:`ts_guar`.  The account before levies therefore never comes nearer its floor than
    it opens, however many years go without PB, and the check catches what would let it: a
    charge taken twice in such a year, or passed on to a `garantie brute` contract, or a
    floor held against the account after levies.

    A 31 December's movements show in the balance that opens the next month, so the last
    one's show at ``t = proj_len()`` alone, where :mod:`~.Euro_FR_S`'s check does not look.
    The tolerance is 1e-12 of the largest account before levies the contract has had, and
    :mod:`~.Euro_FR_S`'s 1e-6 at the least: the three recursions carry the rounding of every
    month before.  No shortfall is within an infinite one, met as a double
    (:func:`check_av_roll_fwd`).
    """
    most = 0.0
    for t in range(proj_len() + 1):
        most = max(av_pp(t) + prem_to_av_mth_pp(t) + soc_levy_cum_pp(t), most)
        tol = max(1e-12 * most, 1e-6)
        if not (check_guar_floor_resid(t) <= tol
                and float(tol) <= 1.7976931348623157e308):
            return False
    return True


def result_cf():
    """Result table of cash flows, one row per **month**, ``t = 0 ... proj_len() - 1``.

    Row 0 is the month after the valuation date for every model point, so the frames of a
    block line up and sum row by row, and a point issued later has zeros until its issue
    month.  ``pols_if`` is the start-of-month count that weights every flow on the row.
    ``int_credited`` and ``soc_levy`` are published beside the flows and are **not** in
    ``net_cf``: the first is a state movement and the second is a policyholder tax the
    insurer remits, and both are nil in eleven months of twelve.  ``net_cf`` is
    income-positive; ``liability_cf`` is the notes' outgo-positive orientation, verbatim.
    :func:`result_cf_annual` sums the same frame into projection years.  The columns are
    :mod:`~.Euro_FR_S`'s.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "withdrawals": [withdrawals(t) for t in ts],
            "claims_death": [claims(t, DEATH) for t in ts],          # noqa: F821
            "claims_lapse": [claims(t, LAPSE) for t in ts],          # noqa: F821
            "expenses": [expenses(t) for t in ts],
            "int_credited": [int_credited(t) for t in ts],
            "soc_levy": [soc_levy(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into projection years, indexed by ``y``.

    Every cash flow column is the total of its twelve months; ``pols_if`` is the count at
    the **start** of the projection year, ``pols_if(12y)``, which on a contract valued on
    its anniversary is the number an annual-step model carries on the same row.  A
    projection year is a financial year, so the rows of a block are one calendar year each
    and sum row by row, and the policy anniversary falls inside them where it falls.  It is
    the monthly frame regrouped, never a second projection.

    ``pols_if`` is the one column the two grids agree on, because the monthly
    decrement rates compound back to the annual ones.  The flows do not agree and are not
    meant to: `versements` and `rachats partiels` are now collected from a block that
    decrements every month, expenses accrue on the in force of each month, claims fall at
    the end of the month of exit, and the year's revalorisation is weighted by the
    December in force.  That gap is the point of the finer grid.
    """
    df = result_cf()
    years = pd.Index([proj_year(t) for t in df.index], name="y")     # noqa: F821
    out = df.drop(columns="pols_if").groupby(years).sum()
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_pb():
    """The crediting machinery, per policy, indexed by the projection year y, 0-based.

    The two tables of the notes' worked example side by side: the `compte de
    participation aux résultats` and the statutory floor rate it implies, the PPB
    dotation, release and balance, the `taux servi` actually credited, and the
    `épargne acquise` the whole apparatus moves.  Every column is a **financial-year**
    quantity, so this table has ``proj_years`` rows however fine the grid underneath it
    is, and every figure in it is the one an annual-step model produces, in whatever month
    of its policy year the contract is valued.  A contract issued later has zeros until its
    issue year.

    A contract its withdrawals have emptied keeps a row a year.  Its PPB still runs down in
    ``ppb_release_pp`` and ``ppb_pp`` as its vintages fall due, beside a ``ts_net`` that is
    the TMG and an ``int_credited_pp`` below half a cent: what is released there is credited
    to nobody (:func:`pb_unalloc_pp`), an amount no column holds, the columns being
    :mod:`~.Euro_FR_S`'s.

    **One column is offset by a year.**  The ``ppb_pp`` column is ``ppb_pp(y + 1)``, the
    PPB at the **end** of year ``y`` - the notes' Table 1 header, which is literally
    ``ppb_pp(y+1)``, because the reader wants the balance the year's dotation and release
    leave behind.  ``av_pp`` and ``guar_floor_pp`` on the same row are the **start**-of-year
    values ``av_pp(12y)`` and ``guar_floor_pp(12y)``.  So on the anchor cell the ``y = 0``
    row shows ``ppb_pp`` 3 637.06 while the cells ``ppb_pp(0)`` is the 4 000.00 carried in.
    The PPB attributed at issue is not the end of the year before, whose row stays at 0.
    """
    ys = list(range(proj_len() // 12))
    return pd.DataFrame(                                             # noqa: F821
        {
            "r_fin": [r_fin(y) for y in ys],
            "pm_avg_pp": [pm_avg_pp(y) for y in ys],
            "fin_acct_pp": [fin_acct_pp(y) for y in ys],
            "tech_acct_pp": [tech_acct_pp(y) for y in ys],
            "insurer_tech_share_pp": [insurer_tech_share_pp(y) for y in ys],
            "pb_min_pp": [pb_min_pp(y) for y in ys],
            "ts_stat": [ts_stat(y) for y in ys],
            "ppb_dotation_pp": [ppb_dotation_pp(y) for y in ys],
            "ppb_release_pp": [ppb_release_pp(y) for y in ys],
            # End of year y, unlike av_pp / guar_floor_pp below - see the docstring.
            "ppb_pp": [ppb_pp(y + 1) if is_active_year(y) else 0.0 for y in ys],
            "ts_net": [ts_net(y) for y in ys],
            "av_pp": [av_pp(12 * y) for y in ys],
            "int_credited_pp": [int_credited_pp(y) for y in ys],
            "soc_levy_pp": [soc_levy_pp(y) for y in ys],
            "guar_floor_pp": [guar_floor_pp(12 * y) for y in ys],
        },
        index=pd.Index(ys, name="y"),                                # noqa: F821
    )


def result_pols():
    """Result table of counts, decrement rates and per-policy balances, indexed by t.

    The same monthly frame as :func:`result_cf`: ``t = 0 ... proj_len() - 1``.  First the
    counts :func:`result_cf` weights its rows by, and how they move, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets them out: ``pols_if``, the count of
    month t; ``pols_new_biz``, the part of it issued in month t; then the month's deaths and
    `rachats totaux` in processing order.  Row by row, ``pols_if`` at ``t + 1`` is
    ``pols_if`` less the two exits of month t, plus the new business of month ``t + 1``.

    Then each annual rate beside the monthly rate derived from it, so that the two speeds of
    the conversion can be read off one table, and the two dates the surrender rate steps on
    with them; then the month's `versement` and `rachat partiel` per policy; and then the
    five balances the opening state opens, at the start of the month: the account, the
    floor, the two ledgers, and the PPB, which is that of the financial year the month falls
    in.  Row 0 of a contract in force is therefore the state its model point brought.  Every
    column is 0 before issue.
    """
    ts = list(range(proj_len()))
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_lapse": [pols_lapse(t) for t in ts],
            "mort_rate": [mort_rate(t) for t in ts],
            "mort_rate_mth": [mort_rate_mth(t) for t in ts],
            "lapse_rate": [lapse_rate(t) for t in ts],
            "lapse_rate_mth": [lapse_rate_mth(t) for t in ts],
            "prem_to_av_mth_pp": [prem_to_av_mth_pp(t) for t in ts],
            "withdrawals_mth_pp": [withdrawals_mth_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "guar_floor_pp": [guar_floor_pp(t) for t in ts],
            "soc_levy_cum_pp": [soc_levy_cum_pp(t) for t in ts],
            "pb_cum_pp": [pb_cum_pp(t) for t in ts],
            "ppb_pp": [ppb_pp(proj_year(t)) for t in ts],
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

BEF_PREM = 4

AFT_PREM = 5

AFT_WD = 6

AFT_INT = 7

DEATH = 0

LAPSE = 1

ALL = 2

issue_age_min = 18

proj_years_max = 40

proj_years = 40.0

omega_age = 120.0

mort_be_factor = 0.8

expense_maint = 24.0

expense_inflation = 0.015

expense_prop_rate = 0.0035

lapse_dyn_a = 4.0

lapse_dyn_tol = 0.0025

lapse_cap = 0.3

depletion_threshold = 0.005

pd = ("Module", "pandas")
