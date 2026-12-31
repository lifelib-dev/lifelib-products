# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""The by-policy projection of the :mod:`~.PER_FR_SEC` model.

The Space is parameterized by ``point_id``, so ``Projection[1]`` is an ItemSpace
projecting model point 1, the twin of :mod:`~.PER_FR_S`'s anchor cell::

    >>> Projection[1].result_cf()             # one row a month from the valuation date
    >>> Projection[1].result_state_annual()   # the notes' worked-example table
    >>> Projection[1].result_pols()           # the counts behind the flows
    >>> Projection.point_id = 15              # a plan in its 123rd month, on two supports

This is :mod:`~.PER_FR_S` taught to run in force at a valuation date in any month of the
plan year, as lifelib's ``basiclife.BasicTerm_SE`` extends ``basiclife.BasicTerm_S``. A
formula of :mod:`~.PER_FR_S` is rewritten where it depends on where the projection starts,
where it must answer for a month the plan is not on the books, where it took the months
since the valuation date for the plan's own, where a month of a balance or of the count ran
through more than one cell, and where it asked for an annuity factor on a plan that
converts nothing; and a check of it is rewritten where it allowed for no more rounding than
a small plan's, or asked for a survivor. Every other formula is :mod:`~.PER_FR_S`'s own.
``products/per_assurance/model-sec.md`` lists the rewritten cells with the reason for each.

.. rubric:: Two clocks, and which cells reads which

``t`` counts **months from the valuation date**, 0-based: ``t = 0`` is the first projected
month for every model point, however old the plan, month ``t`` runs from time ``t`` to time
``t + 1``, and the frame is ``t = 0 … proj_len() - 1``, where :func:`proj_len` counts the
months from the valuation date to the plan anniversary at which the holder reaches the
declared age. Row ``t`` is the same month for every point, so the frames of a block line up
and sum row by row. The plan is liquidated in the last projected month and nothing this
model projects happens after it.

``duration_mth(t) = duration_mth_init() + t`` counts **plan months**, the months since the
first *versement*, from the ``duration_mth`` of the model point. It is the plan's own clock,
and :mod:`~.PER_FR_S`'s ``t`` only on a plan valued on its anniversary. A plan may be valued
in any month of its plan year.

Everything contractual about this product is on an **annual** cycle — the *versement*, the
glide-path rebalancing, the management charge, the liquidation at the horizon — and that
cycle is the plan's, so it is read on ``duration_mth(t)``: ``duration(t) =
duration_mth(t) // 12`` are the completed *ancienneté* years, ``plan_year(t) =
duration(t) + 1`` the contractual 1-based label, which keys the exit table and the transfer
indemnity, ``age(t) = age_at_entry() + duration(t)`` the attained age, which keys mortality
and ends the *garantie plancher*, and ``years_to_horizon(t) = retirement_age() - age(t)``
the key into the glide path. The frame is indexed by ``t``; the plan year is never indexed
by.

**The two annual events of this product land on different months of the plan year**, and
that is why there are two anniversary predicates rather than one.
``is_plan_boy(t)`` — ``duration_mth(t) % 12 == 0`` — marks the month that **opens** a plan
year, where the *versement* arrives and the balance is rebalanced onto the glide path.
``is_anniv(t)`` — ``duration_mth(t) % 12 == 11`` — marks the month that **closes** it,
where the management charge is levied on the post-crediting balance and, at
``t = proj_len() - 1``, where the plan is liquidated. The *garantie plancher* base moves in
the first of the two and in no other month, by the *versement* net of its loading.

Four things are on ``t``, for every point alike: the two credited returns, flat annual rates
earned a month at a time from the valuation date; the maintenance expense's inflation,
:func:`inflation_factor`, so that its load is in the euros of that date; and
:func:`result_cf_annual`, which sums the frame by the **projection year**, ``t // 12``,
whatever plan years it holds parts of.

The two-speed structure that follows is the library's convention. ``mort_rate(t)``,
``early_release_rate(t)`` and ``transfer_out_rate(t)`` are the **annual** rates of the plan
year containing month ``t`` — the vectors the technical notes tabulate and the CSVs hold —
and ``mort_rate_mth(t)``, ``early_release_rate_mth(t)`` and ``transfer_out_rate_mth(t)``
are the monthly rates actually applied, ``1 - (1 - q)^(1/12)``. The two credited returns
take the same constant-force treatment in interest form, ``(1 + r)^(1/12) - 1``, in
:func:`return_euro_mth` and :func:`return_uc_mth`.

.. rubric:: In force, opened at the valuation date, or opened later

``duration_mth`` is positive for a plan in force at the valuation date, 0 for one opened at
it, and ``-k`` for one opened ``k`` months later, at most ten years on. The first month on
the books is :func:`t_entry`, where every recursion opens, and :func:`is_active` says which
months are: before the first and from ``t = proj_len()`` on, every rate, amount, count and
flow is 0, and no table is read at a plan year, an age or a horizon the plan does not have.

``pols_if(t)`` is the count that weights row ``t``: ``pols_if_at(t, "BEF_DECR")``, the count
carried in from ``t - 1`` (``"BEF_NB"``) plus the month's new business,
:func:`pols_new_biz`, before the month's decrements. A point in force opens with
:func:`pols_if_init`, its ``policy_count``; any other opens with none, and takes its
``policy_count`` as new business in the month it is opened in.

The two supports, the *garantie plancher* base and the count are each one cell a month,
which asks its own value of the month before first, so that the chain of calls a cold cells
sets off is no longer than the frame and a few cells more: the two supports meet at the
rebalancing, once a plan year. :mod:`~.PER_FR_S` spends five cells a month on a support.

.. rubric:: The opening state

A plan in force opens with the three amounts :mod:`~.PER_FR_S` carries into the month it is
valued at: the balances of the two supports, :func:`av_euro_pp_init` and
:func:`av_uc_pp_init`, and the *garantie plancher* base, :func:`death_floor_pp_init`. They
are measured at the valuation instant, the start of month 0, **before any month-0 event**:
before the rebalancing and the *versement* of a plan year that opens then, and after the
charge of one that closed the month before. Between two anniversaries the balances are
therefore gross of the management charge accrued since the last, which the model levies
whole at the next, and which a plan that closes before it bears for every month gone by,
those before the valuation date among them (:func:`mgmt_charge_exit_pp`).

The base is history no Reference gives back: every *versement* since the first, net of the
loading it bore, less every benefit paid since, and no charge among them. The balances are
too, at the returns, the charges and the mixes of the past. Nothing else is carried, because
nothing else is read: the euro support is credited at the asset return, with no
*participation aux bénéfices* held back **[std]**, so its balance is all of its state.

On a plan not yet in force the same three columns are the **money at adhesion**, a transfer
from another plan, which is no *versement* and bears no loading here. It enters with the
plan in the month it is opened, and no report shows it before.

.. rubric:: Input data

Inputs are **external files**: plain CSVs living in the model folder's parent directory,
``products/per_assurance/``, read at run time rather than stored inside the model. The
model folder therefore holds nothing but formulas — no ``_data/``, no IOSpec, no embedded
values — so a diff of the model shows logic changes only, and an input can be edited or
swapped without rewriting the model. This follows ``annuallife.TradLife_A``; contrast
``basiclife.BasicTerm_S``, which keeps its inputs *inside* the model through modelx's
IOSpec machinery.

The consequence worth knowing: **the model is not portable on its own.** Copying the
``PER_FR_SEC`` folder without its parent's CSVs produces a model that reads and then fails
on first evaluation.

The four assumption tables are the files :mod:`~.PER_FR_S` reads, read in place; the model
point table is this model's own. Each table has a filename Reference and a reader Cells,
both on :mod:`~.PER_FR_SEC.Data`, reached here through the ``data`` Reference:

======================  ==================================  ==========================
Reference               Cells                               File
======================  ==================================  ==========================
model_point_file        data.model_point_table()            model_point_table_sec.csv
allocation_grid_file    data.allocation_grid()              allocation_grid.csv
mort_table_file         data.mort_table()                   mort_table.csv
exit_table_file         data.exit_table()                   exit_table.csv
annuity_factor_file     data.annuity_factor_table()         annuity_factor.csv
======================  ==================================  ==========================

.. rubric:: Naming

Cells names follow lifelib's ``basiclife.BasicTerm_S`` and ``savings.CashValue_SE``
wherever those models have an analogue — ``pols_*`` for policy counts, ``av_*`` for
account values, plural nouns for cash flows, ``*_rate`` for **annual** rates and
``*_rate_mth`` for the monthly ones derived from them, ``*_pp`` for per-policy amounts,
``*_at(t, timing)`` for a quantity read at a point inside the month,
``claims(t, kind)`` and ``claim_pp(t, kind)`` with an uppercase ``kind`` string, and the
``duration_mth`` / ``duration`` / ``plan_year`` triple the monthly models in this library
share. What running in force adds is named as ``basiclife.BasicTerm_SE`` names it:
``duration_mth`` read from the model point, ``policy_count``, ``pols_new_biz``,
``pols_if_at``'s ``"BEF_NB"`` timing and ``is_active``; and each opening-state cells is the
cells it opens with ``_init`` added. The technical notes use compact symbols instead, on a
plan valued on its anniversary. The mapping is:

=========================  ==================================  ==========================
Notes symbol               Cells                               Meaning
=========================  ==================================  ==========================
(the row of the table)     model_point()                       The selected model point
(none)                     policy_count()                      Plans the point stands for
(none)                     duration_mth_init()                 Plan months at t = 0
t                          (the cells argument)                Months from valuation date
(none)                     duration_mth(t)                     Plan months at start of t
T = 12n                    proj_len()                          Number of months projected
n                          proj_years()                        Plan years that start on the
                                                               frame
(none)                     t_entry()                           The first month on the books
(none)                     is_active(t)                        Month t on the books
k(t)                       years_to_horizon(t)                 Whole years to the horizon
(BOM of a plan year)       is_plan_boy(t)                      The month versement and
                                                               rebalancing fall in
(anniversary month)        is_anniv(t)                         The month charge and horizon
                                                               fall in
a(t)                       alloc_euro(t)                       Target euro share in month t
1 - a(t)                   alloc_uc(t)                         Target UC share, off the file
(profile)                  allocation_profile()                Which ladder of the grid
(none)                     age_at_entry()                      Age when the plan years start
x                          age(0)                              Attained age at t = 0
x + t//12                  age(t)                              Attained age, by plan year
duration_ifo               duration_mth_init() // 12           Completed years at t = 0
duration(t)                duration(t)                         Completed years at month t
y(t) = duration(t) + 1     plan_year(t)                        Plan year of month t, 1-based
V                          premium_pp(t)                       Gross versement, at plan BOM
V_net                      prem_to_av_pp(t)                    Versement net of the loading
load                       load_rate                           Entry loading, 2.50%
m(t)                       switch_pp(t)                        Amount switched, at plan BOM
arb(t)                     arbitrage_charge_pp(t)              Charge on the switch
rest(t)                    arbitrage_charge_rest_pp(t)         Of it, what the source lacks
arb_rate                   arb_rate                            0.30% of the amount switched
E_eu-(0), E_uc-(0)         av_euro_pp_init(), av_uc_pp_init()  The two balances at t = 0
E_eu-(t)                   av_euro_pp_at(t, "BEF_REBAL")       Euro balance carried into t
E_uc-(t)                   av_uc_pp_at(t, "BEF_REBAL")         UC balance carried into t
E_eu(t)                    av_euro_pp_at(t, "BOM")             Euro balance after BOM steps
E_uc(t)                    av_uc_pp_at(t, "BOM")               UC balance after BOM steps
r_eu, r_uc                 return_euro, return_uc              ANNUAL gross asset returns
r_eu,m(t)                  return_euro_mth()                   (1 + r_eu)^(1/12) - 1
r_uc,m(t)                  return_uc_mth()                     (1 + r_uc)^(1/12) - 1
c_eu, c_uc                 charge_euro, charge_uc              Management charges, per year
(gross return credited)    inv_income_pp(t)                    Investment return in month t
(charges levied)           mgmt_charge_pp(t)                   Charge, at the anniversary
f(t)                       mgmt_charge_exit_pp(t)              Charge on an exit in month t
A(t)                       av_pp(t)                            Account value at EOM t
A-(t)                      av_pp_at(t, "BEF_REBAL")            Value carried into month t
(post-crediting)           av_pp_at(t, "BEF_CHARGE")           Balance the charge falls on
(the steps)                av_pp_at(t, timing)                 BEF_REBAL / BOM /
                                                               BEF_CHARGE / EOM
l(t) x A(t)                av_at(t, timing)                    In-force weighted account
g-(0)                      death_floor_pp_init()               Garantie plancher base, t = 0
g(t)                       death_floor_pp(t)                   Garantie plancher base
g-(t)                      death_floor_pp_at(t, "BEF_REBAL")   Base carried into month t
(cover in force)           floor_in_force(t)                   False from the 70th birthday
max(A(t) - f(t), g(t))     death_benefit_pp(t)                 Death benefit, floored
q(t)                       mort_rate(t)                        ANNUAL mortality rate
q_m(t)                     mort_rate_mth(t)                    The monthly rate applied
w_e(t)                     early_release_rate(t)               ANNUAL deblocage decrement
w_e,m(t)                   early_release_rate_mth(t)           The monthly rate applied
w_r(t)                     transfer_out_rate(t)                ANNUAL transfer-out decrement
w_r,m(t)                   transfer_out_rate_mth(t)            The monthly rate applied
iota(t)                    transfer_indemnity_rate(t)          1% while y(t) <= 5
(none)                     pols_if_init()                      Plans in force at t = 0
(none)                     pols_new_biz(t)                     Plans opened in month t
l-(t)                      pols_if(t)                          In force at START of month t
l(t)                       pols_if_at(t, "AFT_DECR")           In force at END of month t
(intra-month l)            pols_if_at(t, timing)               BEF_NB / BEF_DECR /
                                                               BEF_RELEASE / BEF_TRANSFER /
                                                               AFT_DECR
d_death(t)                 pols_death(t)                       Deaths in month t
d_release(t)               pols_release(t)                     Early releases in month t
d_transfer(t)              pols_transfer(t)                    Transfers out in month t
l(T-1)                     pols_maturity(t)                    Survivors settling at T - 1
theta                      annuity_share()                     Share converted to a rente
a_x                        annuity_factor()                    Undiscounted factor
capital_leg                capital_leg_pp()                    (1 - theta) A(n-1)
annuity_cap                annuity_cap_pp()                    theta A(n-1)
rente_gross                rente_gross_pp()                    annuity_cap / a_x
rente_net                  rente_net_pp()                      After the frais d'arrerages
c_arr                      arrear_charge_rate                  1.50% of each instalment
C_thr                      commute_threshold_mth               EUR 110 a month
(the test)                 is_commuted()                       Whether the annuity commutes
commuted                   commuted_pp()                       The commutation lump sum
(instalment)               capital_instalment_pp()             Capital leg / instalments
(payouts)                  claim_pp(t, kind)                   Benefit per policy by kind
(cash flows)               premiums, claims, expenses          Probability-weighted flows
annuity_conversion         annuity_conversion(t)               Capital handed to Rente_FR_S
E(t)                       expenses(t)                         Maintenance expense, month t
CF(t)                      liability_cf(t)                     The notes' outgo-positive CF
(none)                     net_cf(t)                           Its negative, income-positive
(the notes' table)         result_state_annual()               result_state on the plan year
(none)                     result_cf_annual()                  result_cf summed into
                                                               projection years
(none)                     result_pols()                       Counts by movement, and what
                                                               an exit is paid
(none)                     rounding_pp(t)                      What a check in euros allows
=========================  ==================================  ==========================

Five names needed care.

**There is no** ``lapse_rate`` **and there is no** ``claims_lapse``, and that is a
product statement rather than an omission. The house vocabulary reserves those names for
a contractual surrender right, and this contract has none: the accumulation phase carries
no surrender right except in the statutory cases, the plan being blocked until the
L. 224-1 maturity. The two exits are named for what they are —
:func:`early_release_rate` and :func:`transfer_out_rate`, paying
``claims_early_release`` and ``claims_transfer`` — because they are not the same event
and they do not pay the same amount. An early release requires a listed triggering event,
bears **no charge of its own**, may be partial, and has its main-residence limb closed to
compartment 3. A transfer out ends the plan for this insurer but does **not** take the
savings out of the regime: the *blocage*, the compartments and the exit conditions travel
with the money, and it pays a transfer value that differs from the release amount by the
1% indemnity in the first five years. Using one decrement for both, or calling either a
lapse, silently attaches the wrong payment formula to half the exits.

``pols_if(t)`` is the in force at the **start** of month ``t``, the month's new business in
it, and it is the weight on that same ``result_cf()`` row's cash flows. This is the
library's settled convention: divide a flow by its own row's ``pols_if`` and you get a
per-policy amount for the same period. The technical notes index the in-force probability at
the **end** of the period and call it ``l(t)``; that is ``pols_if_at(t, "AFT_DECR")``, and
:func:`result_state` publishes it as the ``pols_if_eoy`` column so that the notes' table can
be read off the model. The two series are one period apart: ``pols_if_at(t, "AFT_DECR")`` is
``pols_if(t + 1)`` in every month but the last, whose survivors settle and are carried
nowhere, and the month before a plan is opened, whose own count is none.

``switch_pp`` is signed, and the sign decides which balance bears the arbitrage charge,
because the charge is taken from the **source** support in both directions. Under a
de-risking profile ``alloc_euro`` is non-decreasing and the euro support grows more
slowly than the UC bucket, so the switch is positive — UC to euro — in almost every year
of almost every cell. It turns negative where a cell arrives holding **more** euro
support than the grid's minimum asks for, which is what an incoming transfer can do:
model point 2 opens at 40% euro against a 20% minimum nine years out, and its first
rebalancing sells euro down to the grid. See :func:`check_euro_share_min` for what that
direction costs.

``annuity_factor`` is an **undiscounted expected-instalment count**, not a discounted
annuity factor, because a PER tariff may not use a technical rate above 0%. Nothing in
this model discounts it, and :func:`rente_gross_pp` is a plain division. A 2% rate would
shorten the factor to 17.66 and so inflate the annuity — which is ``annuity_cap`` divided
by the factor — by roughly a quarter on the anchor cell, which is the whole reason the
cap exists.

``annuity_conversion`` is an **outgo**, not a memo item. Where the annuity is not
commuted the converted capital leaves this model and is handed to ``Rente_FR_S``, so it
sits inside :func:`liability_cf` alongside the claims. Where it *is* commuted the same
money leaves as ``claims_maturity`` instead, and ``annuity_conversion`` is nil. The two
are mutually exclusive by construction and only one of them is ever non-zero on a cell.

.. rubric:: The glide path is an input table

::

    k(t) = retirement_age - age(t)
    a(t) = allocation_grid[allocation_profile, k(t)].euro_share

The grid's key is **whole years** to the horizon, so ``a(t)`` is constant through the
twelve months of a plan year and steps only at the plan anniversary, whichever month of the
frame that is. That is also the argument for keeping the rebalancing annual on a grid that
could express any frequency: a sub-annual rebalancing re-imposes the *same* target inside
the year, so it corrects drift rather than de-risking faster. See the rebalancing rubric
below for what it would cost.

The *équilibré* ladder is 0% for ``k > 10``, 20% for ``10 >= k > 5``, 50% for
``5 >= k > 2`` and 70% for ``k <= 2``, and **the boundary belongs to the tighter band**
**[std]**. That convention is the model's own. The arrêté's part (a) grid *was* extracted,
percentages and band headings both, but the headings as rendered read "≥ 10 years out"
and "from 10 years out" — which overlap at ``k = 10`` and so do not say which side of a
boundary year belongs to which band. Reading the boundaries the other way understates the
euro share for a full year at each of three transitions. :func:`alloc_euro` reads the file
rather than computing anything, so an insurer ladder on twenty one-year bands, or one of
the other three qualified profiles, substitutes without touching a formula.

"Low risk" is realised wholly as the euro support **[std]**. The definition of *actifs
présentant un profil d'investissement à faible risque* is delegated to an arrêté that was
not retrieved, and the two contract definitions found disagree — SRRI at most 3 against
at most 2 including the euro fund. Realising the bucket as the euro support is the most
conservative reading of both and keeps the model to two supports.

.. rubric:: The rebalancing, and which support pays for it

::

    m(t)    = a(t) A-(t) - E_eu-(t)                                 (is_plan_boy(t) only)
    arb(t)  = arb_rate |m(t)|
    rest(t) = max(arb(t) - [E_uc-(t) - m(t) + (1 - a(t)) V_net], 0)  (m >= 0)
    E_eu    = E_eu-(t) + m(t) + a(t) V_net - rest(t)
    E_uc    = E_uc-(t) - m(t) + (1 - a(t)) V_net - [arb(t) - rest(t)]

with the roles of the two supports exchanged when ``m(t) < 0``, and with ``m(t)``,
``arb(t)`` and ``V_net`` all nil in the eleven months of the plan year that are not its
first. Two conventions, both **[std]** and both load-bearing.

A trailing ``-`` marks a balance **carried into** month ``t``: the model point's opening
state in the first month on the books and the previous month's closing balance at every
later ``t``. That is the ``"BEF_REBAL"`` timing of :func:`av_euro_pp_at`,
:func:`av_uc_pp_at`, :func:`av_pp_at` and :func:`death_floor_pp_at`, and nothing in this
model is indexed at ``t = -1``. So on a plan valued on its anniversary the rebalancing onto
the new year's target is month 0's first event, at the arbitrage charge of today.

The arbitrage charge is taken from the **source** support, so the destination receives
the full switch and, on a de-risking switch, the post-rebalancing euro share lands at or
just above the regulatory minimum rather than just below it. On the anchor cell's band
crossing, the rebalancing month ``t = 84``, the BOM euro share is 50.0427% against a 50%
target, and taking the charge from the destination instead would put it under, at every
crossing, by the charge.

The two halves of that sentence come apart on a **reverse** switch, and the notes do not
say which half wins. Where the euro support is the source, charging the source leaves the
share below the minimum by ``(1 - a) arb`` — 9.60 on 19 988 for model point 2, which is
0.05% of the balance. This model implements the notes' formula literally, symmetric in
the two supports, rather than quietly charging the UC side in both directions to keep the
share above the line; :func:`check_euro_share_min` therefore asserts the property that is
actually true, direction by direction, instead of one that holds only one way. A firm
resolving the gap the other way would change one branch of :func:`av_euro_pp` and of
:func:`av_euro_pp_at`, which :func:`check_av_roll_fwd` holds to one another, and nothing
else.

The source bears it **as far as it has the money**. Where the grid asks for none of that
support, or for next to none, the switch empties it before the charge is taken, and what it
lacks of the charge, ``rest(t)``, falls on the support the switch arrives at **[std]**, so
that no support is carried below 0. The anchor contract takes the charge there from the
first on a switch into units, whose amount it invests net of it [S1]. No shipped point comes
to this. A plan does that arrives holding euro where its grid asks for none, and any plan in
the last year of a grid that ends wholly in the euro support, as the anchor contract's own
prudent ladder ends [S1].

The *versement* is allocated **directly at the target mix** and bears no arbitrage
charge: new money is not a switch. :func:`arbitrage_charge_pp` is therefore nil in a plan
year where the account opens exactly on target even though a *versement* was paid — the
first two plan years of the anchor cell, months ``t = 0`` and ``t = 12``, where the
*équilibré* grid asks for no euro support at all.

The minimum binds **at the rebalancing date**, not continuously. Between dates the mix
drifts with relative performance, through eleven months: the anchor cell is at
70.0006% euro after the rebalancing that opens its last plan year, month 132, and 69.67%
at the anniversary, month 143. :func:`check_euro_share_min` therefore iterates over
``is_plan_boy`` months alone; looping it over the whole frame fails on every model point
while nothing is wrong, and re-imposing the target every month would invent a rebalancing
frequency the contract does not have. Measured, that alternative is small: moving the
anchor cell to semi-annual, quarterly or monthly rebalancing changes its final balance by
−0.0095%, −0.0142% and −0.0175% and its twelve-year arbitrage charge from 95.75 to 96.06,
96.21 and 96.40.

.. rubric:: What the garantie plancher guarantees

::

    g(t) = g-(t) + V_net

*Versements* net of the entry loading, less the benefits already paid: the anchor contract's
drafting [S1]. **No charge comes off it.** That contract names its management charges where
it takes them off, in the guarantee of the capital held in its euro fund, which is another
clause. Nor is it a floor at gross premiums, which is what a second contract's option
guarantees [S2]; a third adds the euro fund's interest net of its management charge to the
net *versements* [S3], and a fourth's option is drafted as this one is [S7]. The technical
notes carry the comparison. It follows that

::

    A(t) - g(t) = [A-(0) - g-(0)] + sum of (return credited - charges taken) to date

so the floor bites only where the return net of the charges, the one a closing plan bears
among them, is negative to date, that of the years before the valuation date being the
opening gap. :func:`check_floor_identity` asserts the identity month by month, and it is the
check that catches the wrong drafting: a floor accumulated at gross ``V`` rather than
``V_net``, one a charge comes off, or one the euro fund's interest is added to, each breaks
it in the first year. On the anchor cell the floor never bites — the gap is 18 988.40 at the
horizon against an opening gap of 600.00 — and model point 10 is the same cell with a higher
opening floor, where it bites for thirty months, until the return net of the charges
overtakes it.

A plan a death closes during its plan year is paid its account less the charge it bears as
it leaves, ``f(t)``, or ``g(t)`` where that is more: the charge comes off the account and
not off what is guaranteed.

The cover ceases at the member's **70th birthday** and is capped at €762 245 across
contracts. Both are contractual, both are in :func:`death_benefit_pp`, and the age-70
cliff is not incidental: it is also the age at which a PER death benefit stops being
taxed as life insurance and enters the inheritance-duty base in its entirety.

.. rubric:: What is monthly, and what is not

**A monthly grid is not a monthly product.** Every contractual mechanic of this plan is
annual and the model keeps all of them there, on the plan's own year: the *versement* and
the glide-path rebalancing land whole in the month that opens the plan year, the management
charge lands whole in the month that closes it, and the liquidation lands whole at the
horizon. What the grid adds is everything that is *not* contractually annual — exits settled
in the month they happen, on the balance held **then** less the year's management charge to
date, the two supports accruing month by month so that a mid-year exit is not paid a
year-end balance, maintenance expense falling where it is incurred, and a valuation date in
any month of the plan year.

Four timing decisions were not forced by the sources and are recorded here because they
are the ones a reader would otherwise have to reverse-engineer.

**The two credited returns are spread, geometrically.** ``(1 + r)^(1/12) - 1`` each month
**[std]**, not ``r / 12``. The euro fund is contractually credited once a year with an
*effet cliquet*, which argues for the anniversary; but every sampled contract that says
what happens to a mid-year exit revalues it *pro rata temporis* at the served rate, or
credits weekly, or compounds daily. Spreading is the monthly realisation of that, and
spreading *geometrically* is what makes twelve months compound back to the published
annual rate exactly.

**The management charge is NOT spread.** It falls whole in the plan's anniversary month, the
[S3] date the product spec already adopts, on the post-crediting balance **[std]**. Levied
every month instead, at ``1 - (1 - c)^(1/12)``, it would leave the account value at every
anniversary and the settlement as they are, since the monthly factors still compound, and
the *garantie plancher* base too, which takes no charge. What a plan that closes during its
year is paid would move, by six millionths of it at the most on the points of
:mod:`~.PER_FR_S`. A monthly levy remains a documented variant; it is a new assumption, not
a finer grid, and it would take the place of the charge on the exit, which is the next
decision, and not come on top of it.

**A plan that closes before the charge falls bears it to date.** A death, a *déblocage
anticipé* or a transfer out in one of the plan year's first eleven months closes the plan,
and the notices do not let it go without the charge of the months gone by:
:func:`mgmt_charge_exit_pp` says what each of them states. It is the year's charge struck
on the month's own balances, times the plan months gone by over twelve **[std]**, so that
what a closing plan is paid comes to the anniversary without a step: through the anchor
cell's last plan year it rises by 0.2579% a month, the last month like the ten before it,
where the balance itself stands 0.387% above the anniversary value at month 142. The
accounts, the base and the counts are those of the plans that stay, and do not move.

**The rebalancing stays annual, and is a choice rather than a constraint.** See the
rebalancing rubric for the measured cost of the alternatives.

**The cover cessation at 70 stays a plan-year rule.** :func:`floor_in_force` tests
``age(t) + 1 < 70``, so the cover is off for the whole plan year that ends on the 70th
birthday — the notes' age basis is an integer attained age incremented once per plan year,
and a month-exact rule would need a sub-annual age the product does not have.

.. rubric:: Settlement: a capital leg, and a rente that usually is not one

At ``t = proj_len() - 1``, the last projected month and the horizon anniversary, the
survivors settle. The settlement is a contractual event on a contractual date and is
**not spread** over the final plan year: the capital leg, the annuity conversion and the
commutation test all fall whole in that month, on the survivors of that month. The
capital leg bears **no exit charge**. The annuity leg is converted at
:func:`annuity_factor`, charged the *frais d'arrérages*, and then tested against the €110
monthly *quittance* threshold — remembering that €110 is a **monthly** figure scaled by the
months in the payment period, so an annual frequency tests against €1 320.

Commuting at the conversion basis returns the converted capital less the *arrérage*
charge exactly::

    commuted = rente_net a_x = annuity_cap (1 - c_arr)

:func:`check_commutation_identity` asserts it. Commutation is therefore nearly
value-neutral, which is why it is common — a quarter of 2024 individual-PER benefit
amounts were small annuities commuted at outset — and why commuting at a *book* value
instead would manufacture a gain out of nothing. On the anchor cell the annuity is
€78.45 a month against the €110 threshold and duly commutes; the cliff sits at
``annuity_share = 42.06%``, and model point 6 is the same cell at 50%, where the annuity
is €130.75 a month, is not commuted, and leaves as ``annuity_conversion``.

.. rubric:: What is simplified, and where the rest of it lives

**The rente is cross-referenced, not re-implemented.** Where the annuity is not commuted
this model hands ``annuity_conversion`` to ``Rente_FR_S`` and records the amount. The
annuity reserve, the 0.80% p.a. charge on annuity reserves, reversion, *annuités
garanties* and revaluation through the profit-sharing account are specified in
``products/rente_viagere/technical-notes.md``, and duplicating the payout chassis here
would give the library two of them to keep in step.

**One table converts every plan.** The factor is read at the horizon, from the table the
file holds **[std]**. One contract converts what was deducted from income at the table in
force the day the plan was opened [S1]; plans written on such terms are run in a model whose
``Data.annuity_factor_file`` names their table (``products/per_assurance/model-sec.md``).

**A plan holds one compartment.** ``compartment`` selects the exit table's row and forces
the annuity on compartment 3, and the balances are by support, not by compartment. A plan
that holds two is two model points of one ``duration_mth``, one horizon and one profile,
exact but for what does not add across them: the larger of the account and the floor on a
death, the size of a switch, the *quittance* the commutation tests, and the maintenance
load, which each row bears.

**Staged capital is settled at the horizon.** The *capital fractionné* option changes
*when* the capital leg is paid, not how much: there is no exit charge, and the technical
notes fix the frame at the declared horizon. The monthly grid does not make the *fractionné*
schedule expressible, because its instalments fall **after** the horizon and the frame ends
there — the reason for the simplification is the frame's end, not the grid's coarseness.
The model therefore records the whole capital leg at ``t = proj_len() - 1``, publishes the
instalment size as :func:`capital_instalment_pp`, and credits nothing to the unpaid balance
— a **[std]** simplification that is exact on an undiscounted gross-cash-flow basis and is
not exact for anything that discounts. A discounting layer consuming these flows needs the
schedule, and this is where it would go.

**No PPB stock.** The euro support is credited at the asset return and charged on the
post-crediting balance; no *provision pour participation aux bénéfices* is carried. The
effective euro rate net of charge is ``1.0338 x 0.9930 - 1 = 2.6563%`` — not
``3.38 - 0.70 = 2.68%``, and not the 2.75% actually served in 2025, whose extra seven
basis points came from a PPB release this model does not carry. A PER's PPB release
horizon is fifteen years rather than eight, because the commitments sit in a
*comptabilité auxiliaire d'affectation*; modelling that stock is a fund-level scenario
extension, and four of the seven sampled contracts have no contractual profit-sharing
clause at all.

The machinery this stands in for is implemented next door in ``Euro_FR_S`` and specified
in ``products/assurance_vie_euro/technical-notes.md`` — the *compte de participation aux
résultats*, the PPB dotation-and-release lever and its vintage clock. Two things change on
the way across: the release deadline is eight years there and fifteen here, and a PER euro
fund carries a *garantie plancher* and a glide path that the euro-fund product does not.
Take the crediting chassis from those notes, not the liability.

**Tax is outside the projection.** The deductibility election changes the *holder's* exit
taxation, not the insurer's gross benefit. :func:`deduction_elected` is carried on the
model point so a downstream tax layer can find it and enters no cash flow anywhere in
this Space.

Also out of scope, per the notes: partial early release leaving the plan in force, the
15% transfer-value reduction on euro-denominated rights, profile and horizon changes
during the projection — which is the largest behavioural lever on this product and has no
public calibration — the unlisted-asset minimum inside the UC bucket, and the *provision
de diversification* supports, which are the ``eurocroissance`` product.
"""

from modelx.serialize.jsonvalues import *

_formula = lambda point_id: None

_bases = []

_allow_none = None

_spaces = []

# ---------------------------------------------------------------------------
# Cells

def model_point():
    """The selected model point, its row of ``model_point_table_sec.csv``, as a Series."""
    return data.model_point_table().loc[point_id]                    # noqa: F821


def policy_id():
    """The policy identifier of the model point; printed, never used in a formula."""
    return str(model_point()["policy_id"])


def sex():
    """The sex (M / F) of the member, the key into the mortality and annuity tables."""
    v = str(model_point()["sex"])
    if v not in ("M", "F"):
        raise ValueError("invalid sex")
    return v


def age_at_entry():
    """The member's age when the plan's years start, integer **[std]**.

    The age at the first *versement*, from which the plan months are counted, so
    ``age_at_entry() + duration(t)`` is the attained age in month t, incremented once per
    plan year, and ``age(0)``, the attained age at the valuation date, is
    :mod:`~.PER_FR_S`'s ``age``.  No retrieved French document fixes a model age basis; the
    regulatory non-annuity tables are applied with the annexed *décalage d'âge* age shifts,
    which the shipped proxy does not reproduce.

    On a plan in force it is a fact, and none is refused for it: eighteen is the least age a
    plan is **opened** at (art. L. 224-28), which :func:`proj_len` holds the plans opened
    from the valuation date on to, but the law speaks of holders under 18 too, who may pay
    in nothing of their own (art. L. 224-2) and may ask for their savings (art. L. 224-4).
    """
    return int(model_point()["age_at_entry"])


def retirement_age():
    """The declared *horizon* — the retirement age the member has declared.

    The holder may move it at any time, which re-cuts the whole allocation immediately;
    the base model holds it fixed and a scenario overlay would shift it and re-read the
    grid.  It is the single most important number on the model point: it sets both the
    length of the projection and, through ``years_to_horizon``, every year's target mix.

    The age declared **now**.  Where the holder has passed the age first declared and the
    contract rolls it forward a year at a time [S1], that is the age at the end of the year
    under way: :func:`proj_len` refuses one the plan has already reached.
    """
    return int(model_point()["retirement_age"])


def duration_mth_init():
    """Completed plan months at the valuation date, the ``duration_mth`` column.

    The months since the **first** *versement*: 24 on the anchor cell, valued on its second
    anniversary, 0 on a plan opened at the valuation date, and ``-k`` on one to be opened
    ``k`` months after it, which ``Data`` admits up to ``future_horizon_mth`` months ahead.
    It is read as ``basiclife.BasicTerm_SE`` reads it, and with :func:`age_at_entry` it is
    the one fact the plan's clock takes from the model point: a plan may be valued in any
    month of its plan year.

    Not the same thing as elapsed projection months, and the distinction is the whole
    content of the transfer indemnity window: the 1% indemnity runs to the fifth
    anniversary of the first *versement*, not of the projection start.  The anchor cell's
    window closes after three projected years rather than five.
    """
    return int(model_point()["duration_mth"])


def compartment():
    """``c1``, ``c2`` or ``c3`` — the origin of the money, and two operative rules.

    Compartment 3 holds rights arising from compulsory contributions, and it changes two
    things rather than one: those rights may be delivered **only** as a life annuity, so
    :func:`exit_form` refuses any other election on a c3 cell; and they are **excluded**
    from the main-residence early-release case, which is the only discretionary limb of
    the seven, so ``exit_table.csv`` carries a lower ``early_release_rate`` for them.
    """
    v = str(model_point()["compartment"])
    if v not in ("c1", "c2", "c3"):
        raise ValueError("invalid compartment")
    return v


def allocation_profile():
    """The *gestion pilotée par horizon* profile: which ladder of the grid applies.

    ``prudent``, ``equilibre``, ``dynamique`` or ``offensif`` — the four qualified
    profiles of the de-risking arrêté.  Validated against the shipped grid rather than
    against a hard-coded list, so adding an insurer profile to ``allocation_grid.csv``
    is enough to make it usable.
    """
    v = str(model_point()["allocation_profile"])
    if v not in set(data.allocation_grid().index.get_level_values(0)):  # noqa: F821
        raise ValueError("allocation_profile not in allocation_grid.csv")
    return v


def premium_init():
    """V: the gross annual *versement*, paid at the start of each plan year.

    Zero on a cell that has stopped contributing — a c2 or c3 compartment reached by an
    incoming transfer holds acquired rights and receives nothing further.
    """
    return float(model_point()["premium"])


def av_euro_pp_init():
    """E_eu-(0): the per-policy euro-support balance the plan opens with.

    On a plan in force the balance at the start of month 0, before any month-0 event: before
    the rebalancing and the *versement* of a plan year that opens then, and after the charge
    of one that closed the month before.  Between two anniversaries it is therefore gross of
    the management charge accrued since the last, which the model levies whole at the next.
    An extract adds back what its contract has taken since then, and takes off what had run
    up before then and is not yet taken (``products/per_assurance/model-sec.md``).

    History, read from the model point and never rebuilt from a Reference.  On a plan not
    yet in force it is the money the plan is opened with, a transfer from another plan,
    which is no *versement*: it enters in the month the plan is opened.
    """
    return float(model_point()["av_euro_pp_init"])


def av_uc_pp_init():
    """E_uc-(0): the per-policy *unités de compte* balance the plan opens with.

    Measured as :func:`av_euro_pp_init` is, at the start of month 0 and gross of the charge
    accrued since the last anniversary, or the money a plan not yet in force is opened with.
    """
    return float(model_point()["av_uc_pp_init"])


def death_floor_pp_init():
    """g-(0): the *garantie plancher* base the plan opens with.

    Every *versement* since the first, net of the loading each bore, and every transfer
    received, less every benefit already paid, as a partial release is, at the instant
    :func:`av_euro_pp_init` is measured at: a sum of what was paid in, each at the loading
    of its day, which no Reference gives back.  No charge taken since is in it.  On the
    anchor cell it is €16 000 against a €16 600 balance, and the €600 gap is the investment
    return accumulated before the valuation date, net of the charges.  A cell on which that
    is *negative* carries a base **above** its balance, the state in which the floor bites;
    model point 10 is that cell.

    It is a base and not an amount paid, so nothing bounds it below: a release from a
    balance that has grown can pass the *versements* it came from, and take it to 0 and
    under.  On a plan not yet in force it is what the guarantee counts of the money the plan
    is opened with: the whole, a part of it, or more than it, where the guarantee does not
    take off a charge the money bore on its way in.

    0 where the column is blank, which :func:`proj_len` accepts only where no claim reads
    the base, on a plan without the cover or whose holder is past the age it ceases at.  The
    base :func:`result_state` shows there is what the plan has added since the valuation
    date.
    """
    v = float(model_point()["death_floor_pp_init"])
    return v if v == v else 0.0


def death_floor_flag():
    """Whether the *garantie plancher* is in force on this cell at all.

    Included as standard in two sampled contracts, optional in three and an age-rated
    rider in one, so it is a model point column rather than a product constant.
    """
    return bool(model_point()["death_floor_flag"])


def exit_form():
    """``capital_single``, ``capital_staged``, ``annuity`` or ``mixed``.

    The statutory exit menu: capital "libéré en une fois ou de manière fractionnée", a
    *rente viagère*, or a mix.  A compartment-3 cell **must** elect the annuity — those
    rights may be delivered no other way — and a model point that says otherwise raises
    here rather than projecting a settlement the contract cannot make.
    """
    v = str(model_point()["exit_form"])
    if v not in ("capital_single", "capital_staged", "annuity", "mixed"):
        raise ValueError("invalid exit_form")
    if compartment() == "c3" and v != "annuity":
        raise ValueError(
            "compartment 3 rights may be delivered only as a life annuity")
    return v


def annuity_share():
    """theta: the share of the settlement balance converted to a *rente viagère*.

    Derived from :func:`exit_form` and cross-checked against the model point column, so
    the table cannot say ``capital_single`` in one column and 30% in the next.  A
    ``mixed`` election must be strictly between the two ends; at either end it is one of
    the pure forms and should say so.
    """
    theta = float(model_point()["annuity_share"])
    form = exit_form()
    if form == "mixed":
        if not 0.0 < theta < 1.0:
            raise ValueError("a mixed exit needs 0 < annuity_share < 1")
        return theta
    expected = 1.0 if form == "annuity" else 0.0
    if abs(theta - expected) > 1e-12:
        raise ValueError("annuity_share contradicts exit_form")
    return expected


def capital_instalments():
    """The number of annual instalments the capital leg is paid in.

    1 under ``capital_single``, and the *fractionné* count under ``capital_staged``.  It
    changes :func:`capital_instalment_pp` and nothing else — see the Space docstring on
    why staged capital is settled at the horizon.
    """
    j = int(model_point()["capital_instalments"])
    if j < 1:
        raise ValueError("capital_instalments must be at least 1")
    if j > 1 and exit_form() != "capital_staged":
        raise ValueError("only a capital_staged exit is paid in instalments")
    return j


def deduction_elected():
    """Whether the holder deducted the *versements* from taxable income.

    **Carried and never used.**  The election is the pivot of the whole exit tax
    treatment — pension regime with the 10% abatement against *rente viagère à titre
    onéreux* on an age-graded fraction — but it changes what the holder keeps, not what
    the insurer pays.  It appears in no recursion in this Space and exists so a
    downstream tax layer can find it.
    """
    return bool(model_point()["deduction_elected"])


def mort_basis():
    """``flat`` or ``table``: which mortality basis this cell is run on.

    ``flat`` reads the model point's own :func:`mort_rate_flat`, which is what the
    technical notes' worked example specifies — a flat 0.00500 placeholder, held constant
    across the twelve years so that the printed ``pols_if`` column can be re-derived by
    hand.  ``table`` reads the shipped **[std]** proxy at the attained age.

    The two are anchored to agree at the anchor cell's age at the valuation date: the
    table's level is set so that ``mort_be_factor x q(M, 52)`` is exactly 0.00500.  They
    diverge after that, because a table has a slope and a placeholder does not.
    """
    v = str(model_point()["mort_basis"])
    if v not in ("flat", "table"):
        raise ValueError("invalid mort_basis")
    return v


def mort_rate_flat():
    """The flat annual mortality rate of a ``flat``-basis cell **[std]**.

    0.00500 on the worked-example cells.  No sampled contract publishes a mortality basis,
    and the rate cards two of them print for an optional death cover are *gross premium*
    scales, which must not be read as one [S2] [S7].  Read on that basis alone, and it may
    be blank on the other.
    """
    return float(model_point()["mort_rate_flat"])


def policy_count():
    """The number of plans the model point stands for, its ``policy_count`` column.

    A point in force at the valuation date counts the plans in force then, before any
    month-0 event; any other counts the plans it opens.  Either way the count enters the
    projection once: as :func:`pols_if_init` for the first, as :func:`pols_new_biz` in the
    month they are opened for the second.  It is the one weight on every flow.
    """
    return float(model_point()["policy_count"])


def pols_if_init():
    """l-(0): the plans in force at the valuation date, before any month-0 event.

    ``policy_count()`` on a point already in force at ``t = 0``, one whose
    ``duration_mth_init()`` is above 0, and 0 on one opened at or after it, whose plans
    enter through :func:`pols_new_biz` in the month they are opened instead, as in
    ``basiclife.BasicTerm_SE``.  So on a plan opened at ``t = 0`` this is 0, and
    ``pols_if(0)`` is the count opened, which is what :mod:`~.PER_FR_S`'s ``pols_if_init``
    is.
    """
    return policy_count() if duration_mth_init() > 0 else 0.0


def proj_years():
    """n: the number of **plan years that start on the frame**.

    The plan years to the declared horizon, ``retirement_age - age_at_entry``, less those
    that had started before the first month on the books.  On a plan valued on its
    anniversary, or opened from the valuation date on, that is every year it has left, the
    declared horizon :mod:`~.PER_FR_S` counts from the valuation date.  On one valued
    between two anniversaries the year under way started before ``t = 0`` and is not
    counted, so this is 0 in a plan's last eleven months.  :func:`result_state_annual` has a
    row for each.  :func:`proj_len` is asked first, which refuses by name a plan with no
    month left.
    """
    proj_len()
    return (retirement_age() - age_at_entry()
            - (max(0, duration_mth_init()) + 11) // 12)


def proj_len():
    """T: the **number** of months from the valuation date to the declared horizon.

    ``12 x (retirement_age - age_at_entry) - duration_mth_init()``, the months to the plan
    anniversary at which the holder reaches the declared age: 144 on the anchor cell, 61 on
    the same cell 83 months on, and the plan's own months plus ``k`` on one opened ``k``
    months after the valuation date.  The frame is ``t = 0 … proj_len() - 1``, so ``T`` is a
    row count and not a row label and ``len(result_cf()) == proj_len()``: the last projected
    month is ``t = T - 1``, the horizon anniversary.  The plan is liquidated there and
    nothing this model projects happens afterwards: no *versement* arrives,
    ``years_to_horizon`` does not go negative, and a staged capital settlement is still
    recorded at ``t = T - 1``.  :func:`check_horizon` asserts it.

    These raise here, naming the point, rather than project nothing, a frame the plan does
    not have or numbers no plan can have, each checked in this order:

    * any point while a bound, ``issue_age_min``, ``retirement_age_max`` or
      ``proj_len_max``, is not a whole number below ``2**53``, 0 or more for the two ages
      and 1 or more for the months: a NaN bound fails every comparison, and so refuses
      nothing;
    * a declared age at or below the age at adhesion, which leaves the plan no month;
    * a plan **opened from the valuation date on** at an age below ``issue_age_min``, 18,
      the least the law opens one at (art. L. 224-28), or for a declared age above
      ``retirement_age_max``, 80, the latest the anchor contract admits [S1].  A plan in
      force is held to neither: the first is a fact of its past, and [S1] itself rolls a
      plan past 80 a year at a time;
    * a plan with no month left, ``duration_mth`` at or past its horizon, which an in-force
      extract should not carry: a plan rolled forward past its declared age is entered with
      the age it now runs to (:func:`retirement_age`);
    * one whose months on the books are more than ``proj_len_max``, 744, those from 18 to
      80, which a compiled model's caches will be sized from;
    * any point while a Reference is off its domain, which the message names.  NaN and the
      infinities are outside every one:

      - ``load_rate``, ``charge_euro``, ``charge_uc``, ``arb_rate``, ``arrear_charge_rate``
        and ``transfer_indemnity``, from 0 to 1, each a share of an amount;
      - ``return_euro``, ``return_uc`` and ``inflation_rate``, -1 or more, the least that
        one plus the rate has a twelfth root for;
      - ``mort_be_factor``, 0 or more, a factor on a probability;
      - ``death_floor_cap``, ``commute_threshold_mth`` and ``expense_maint``, 0 or more,
        amounts;
      - ``omega_age``, ``transfer_indemnity_years`` and ``floor_cease_age``, whole numbers,
        0 or more, compared with an age or a plan year that is one: half a year more would
        change nothing, without a word;
      - ``payment_mths``, a whole number, 1 or more, the months a *quittance* pays for;
      - ``roll_fwd_tol``, 0 or more: at an infinity every check passes anything;

    * a point on the mortality table that reads it at an age it does not rate for the
      point's sex, from the attained age on the day the plan comes onto the books, or
      ``omega_age``, to the last before the horizon.  The age a plan was opened at is not
      asked for;
    * a blank ``death_floor_pp_init`` on a plan whose *garantie plancher* is in force in the
      projection, whose base a death reads.

    The rules read this Space's References, which ``Data`` cannot see, so they are checked
    here.  Every report and every check reads this cells first, and so, through
    :func:`is_active`, does every balance, rate and count from the month the plan is opened
    in, so no point outside them is projected.  Each check is a comparison no NaN passes, a
    finite bound written as the largest float, 1.7976931348623157e308, and met by the
    Reference as a double, ``float()`` of it: beside a number in single precision numpy
    casts the bound itself to an infinity, which an infinite one is not past.  Each
    Reference is printed as the compiled model will type it: one its own domain refuses
    through ``float()``, and a bound a point is past through ``int()``.
    """
    x = age_at_entry()
    r = retirement_age()
    d = duration_mth_init()
    if not (issue_age_min >= 0 and issue_age_min < 9007199254740992.0  # noqa: F821
            and issue_age_min == issue_age_min // 1):                # noqa: F821
        raise ValueError(
            f"point_id {point_id}: issue_age_min must be a whole number "  # noqa: F821
            f"below 2**53, 0 or more, not {float(issue_age_min)}")   # noqa: F821
    if not (retirement_age_max >= 0                                  # noqa: F821
            and retirement_age_max < 9007199254740992.0              # noqa: F821
            and retirement_age_max == retirement_age_max // 1):      # noqa: F821
        raise ValueError(
            f"point_id {point_id}: retirement_age_max must be a whole number "  # noqa: F821
            f"below 2**53, 0 or more, not {float(retirement_age_max)}")  # noqa: F821
    if not (proj_len_max >= 1 and proj_len_max < 9007199254740992.0  # noqa: F821
            and proj_len_max == proj_len_max // 1):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: proj_len_max must be a whole number "  # noqa: F821
            f"below 2**53, 1 or more, not {float(proj_len_max)}")    # noqa: F821
    if r <= x:
        raise ValueError(
            f"point_id {point_id}: the declared age, {r}, is at or below the "  # noqa: F821
            f"age at adhesion, {x}: the plan has no month")
    if d <= 0 and x < issue_age_min:                                 # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the age at adhesion, {x}, is below "  # noqa: F821
            f"issue_age_min, {int(issue_age_min)}, on a plan opened from "  # noqa: F821
            f"the valuation date on")
    if d <= 0 and r > retirement_age_max:                            # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the declared age, {r}, is above "  # noqa: F821
            f"retirement_age_max, {int(retirement_age_max)}, on a plan "  # noqa: F821
            f"opened from the valuation date on")
    if d >= 12 * (r - x):
        raise ValueError(
            f"point_id {point_id}: duration_mth {d} is at or past the "  # noqa: F821
            f"declared horizon, plan month {12 * (r - x)}, at which the holder is {r}")
    if 12 * (r - x) - max(0, d) > proj_len_max:                      # noqa: F821
        raise ValueError(
            f"point_id {point_id}: the plan has {12 * (r - x) - max(0, d)} "  # noqa: F821
            f"months to its horizon, more than proj_len_max, "
            f"{int(proj_len_max)}")                                  # noqa: F821
    if not (load_rate >= 0.0 and load_rate <= 1.0):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: load_rate must be a number from 0 to 1, "  # noqa: F821
            f"not {float(load_rate)}")                               # noqa: F821
    if not (charge_euro >= 0.0 and charge_euro <= 1.0):              # noqa: F821
        raise ValueError(
            f"point_id {point_id}: charge_euro must be a number from 0 to 1, "  # noqa: F821
            f"not {float(charge_euro)}")                             # noqa: F821
    if not (charge_uc >= 0.0 and charge_uc <= 1.0):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: charge_uc must be a number from 0 to 1, "  # noqa: F821
            f"not {float(charge_uc)}")                               # noqa: F821
    if not (arb_rate >= 0.0 and arb_rate <= 1.0):                    # noqa: F821
        raise ValueError(
            f"point_id {point_id}: arb_rate must be a number from 0 to 1, "  # noqa: F821
            f"not {float(arb_rate)}")                                # noqa: F821
    if not (arrear_charge_rate >= 0.0 and arrear_charge_rate <= 1.0):  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: arrear_charge_rate must be a number from "  # noqa: F821
            f"0 to 1, not {float(arrear_charge_rate)}")              # noqa: F821
    if not (transfer_indemnity >= 0.0 and transfer_indemnity <= 1.0):  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: transfer_indemnity must be a number from "  # noqa: F821
            f"0 to 1, not {float(transfer_indemnity)}")              # noqa: F821
    if not (return_euro >= -1.0                                      # noqa: F821
            and float(return_euro) <= 1.7976931348623157e308):       # noqa: F821
        raise ValueError(
            f"point_id {point_id}: return_euro must be a finite number, -1 "  # noqa: F821
            f"or more, not {float(return_euro)}")                    # noqa: F821
    if not (return_uc >= -1.0                                        # noqa: F821
            and float(return_uc) <= 1.7976931348623157e308):         # noqa: F821
        raise ValueError(
            f"point_id {point_id}: return_uc must be a finite number, -1 or "  # noqa: F821
            f"more, not {float(return_uc)}")                         # noqa: F821
    if not (inflation_rate >= -1.0                                   # noqa: F821
            and float(inflation_rate) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id}: inflation_rate must be a finite number, "  # noqa: F821
            f"-1 or more, not {float(inflation_rate)}")              # noqa: F821
    if not (mort_be_factor >= 0.0                                    # noqa: F821
            and float(mort_be_factor) <= 1.7976931348623157e308):    # noqa: F821
        raise ValueError(
            f"point_id {point_id}: mort_be_factor must be a finite number, 0 "  # noqa: F821
            f"or more, not {float(mort_be_factor)}")                 # noqa: F821
    if not (death_floor_cap >= 0.0                                   # noqa: F821
            and float(death_floor_cap) <= 1.7976931348623157e308):   # noqa: F821
        raise ValueError(
            f"point_id {point_id}: death_floor_cap must be a finite number, "  # noqa: F821
            f"0 or more, not {float(death_floor_cap)}")              # noqa: F821
    if not (commute_threshold_mth >= 0.0                             # noqa: F821
            and float(commute_threshold_mth) <= 1.7976931348623157e308):  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: commute_threshold_mth must be a finite "  # noqa: F821
            f"number, 0 or more, not {float(commute_threshold_mth)}")  # noqa: F821
    if not (expense_maint >= 0.0                                     # noqa: F821
            and float(expense_maint) <= 1.7976931348623157e308):     # noqa: F821
        raise ValueError(
            f"point_id {point_id}: expense_maint must be a finite number, 0 "  # noqa: F821
            f"or more, not {float(expense_maint)}")                  # noqa: F821
    if not (omega_age >= 0 and omega_age < 9007199254740992.0        # noqa: F821
            and omega_age == omega_age // 1):                        # noqa: F821
        raise ValueError(
            f"point_id {point_id}: omega_age must be a whole number below "  # noqa: F821
            f"2**53, 0 or more, not {float(omega_age)}")             # noqa: F821
    if not (transfer_indemnity_years >= 0                            # noqa: F821
            and transfer_indemnity_years < 9007199254740992.0        # noqa: F821
            and transfer_indemnity_years == transfer_indemnity_years // 1):  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: transfer_indemnity_years must be a whole "  # noqa: F821
            f"number below 2**53, 0 or more, not "
            f"{float(transfer_indemnity_years)}")                    # noqa: F821
    if not (floor_cease_age >= 0 and floor_cease_age < 9007199254740992.0  # noqa: F821
            and floor_cease_age == floor_cease_age // 1):            # noqa: F821
        raise ValueError(
            f"point_id {point_id}: floor_cease_age must be a whole number "  # noqa: F821
            f"below 2**53, 0 or more, not {float(floor_cease_age)}")  # noqa: F821
    if not (payment_mths >= 1 and payment_mths < 9007199254740992.0  # noqa: F821
            and payment_mths == payment_mths // 1):                  # noqa: F821
        raise ValueError(
            f"point_id {point_id}: payment_mths must be a whole number below "  # noqa: F821
            f"2**53, 1 or more, not {float(payment_mths)}")          # noqa: F821
    if not (roll_fwd_tol >= 0.0                                      # noqa: F821
            and float(roll_fwd_tol) <= 1.7976931348623157e308):      # noqa: F821
        raise ValueError(
            f"point_id {point_id}: roll_fwd_tol must be a finite number, 0 "  # noqa: F821
            f"or more, not {float(roll_fwd_tol)}")                   # noqa: F821
    a = x + max(0, d) // 12
    if mort_basis() == "table":
        rated = data.mort_table().loc[sex()].index                   # noqa: F821
        young = int(min(a, omega_age))                               # noqa: F821
        old = int(min(r - 1, omega_age))                             # noqa: F821
        if young < rated[0] or old > rated[-1]:
            raise ValueError(
                f"point_id {point_id}: the projection reads the mortality "  # noqa: F821
                f"table from age {young} to {old}, and it rates sex {sex()} "
                f"from {rated[0]} to {rated[-1]}")
    if death_floor_flag() and a + 1 < floor_cease_age:               # noqa: F821
        v = float(model_point()["death_floor_pp_init"])
        if v != v:
            raise ValueError(
                f"point_id {point_id}: death_floor_pp_init is blank, and the "  # noqa: F821
                f"plan's garantie plancher is in force at age {a}")
    return 12 * (r - x) - d


def t_entry():
    """The first month the plan is on the books: ``max(0, -duration_mth_init())``.

    0 for a plan in force at the valuation date or opened at it, ``k`` for one opened ``k``
    months later.  It is the base of every recursion over months: the two supports, the
    *garantie plancher* base and the count open there, from the opening state, and none
    reads a month before it.
    """
    return max(0, -duration_mth_init())


def is_active(t):
    """Whether the plan is on the books in month t: opened, and not yet liquidated.

    ``t_entry() <= t < proj_len()``, on the plan's clock
    ``0 <= duration_mth(t) < 12 x (retirement_age - age_at_entry)``.  Outside those months
    every rate, amount, count and flow is 0 and both anniversary predicates are False, and
    no table is read at a plan year, an age or a horizon the plan does not have.  Python's
    remainder makes plan month -12 a plan-year start: without this a plan opened at
    ``t = 15`` would take a *versement* at ``t = 3``.
    """
    return t_entry() <= t < proj_len()


def duration_mth(t):
    """Completed plan months at the start of month t, the plan's own clock.

    ``duration_mth_init() + t``: ``t`` counts months from the valuation date and this the
    months since the first *versement*, and the two move together.  A closed form, where
    ``basiclife.BasicTerm_SE`` adds one a month by recursion: the same numbers, without a
    chain of calls as long as the frame.  Negative before the plan is opened.  It is the
    ``t`` of the technical notes only on a plan valued on its anniversary, and there but for
    whole years.
    """
    return duration_mth_init() + t


def age(t):
    """The attained age in month t: ``age_at_entry() + duration(t)``.

    The age **steps at the plan anniversary** — not on the birthday and not monthly, and not
    at the anniversary of the valuation date.  It is the attained age at the valuation date
    incremented once per plan year **[std]**, which is the notes' age basis and the only
    basis the shipped tables are keyed on.

    Every month of a plan year reads :func:`mort_rate` at ``age(t)``, the age the year
    opens with, and the *garantie plancher* ceases when the member turns 70 — tested at
    the end-of-year age ``age(t) + 1``, so the cover is off for the whole plan year that
    ends on the 70th birthday.  Nothing reads it before the plan is opened.
    """
    return age_at_entry() + duration(t)


def duration(t):
    """Completed years since the first *versement* at the start of month t.

    ``duration_mth(t) // 12``, 0-based in lifelib's sense: nil through the plan's first
    year.  It steps once a plan year, at the plan anniversary, whichever ``t`` that falls
    on, and is constant through the twelve months in between.  Through :func:`plan_year` it
    keys the exit decrements and the five-year transfer indemnity window, and it is what
    :func:`age` adds.  Negative before the plan is opened, where nothing reads it.
    """
    return duration_mth(t) // 12


def plan_year(t):
    """y(t): the plan's own year containing month t, 1-based — ``duration(t) + 1``.

    The contractual label the *ancienneté* schedules are written in: the plan is in its
    first year while ``duration(t) = 0``.  It is **not** the projection year ``t // 12``, it
    is derived from the plan's months and never indexed by.

    It is what ``exit_table.csv`` is keyed by — that file's ``duration`` column runs
    ``1, 2, …`` and its first row is the plan's first year — and what the transfer
    indemnity window is measured in, its first five plan years.
    """
    return duration(t) + 1


def years_to_horizon(t):
    """k(t): the whole years remaining to the declared horizon in month t.

    ``retirement_age() - age(t)``, so ``k = 1`` through the twelve months of the last plan
    year.  It is **constant inside a plan year**, because ``allocation_grid.csv`` is keyed
    by whole years to the horizon: the glide path steps at the plan anniversary and nowhere
    else, not at the anniversary of the valuation date.

    0 in a month the plan is not on the books: from the horizon on, where
    :mod:`~.PER_FR_S` floors it at 0, and before the plan is opened.
    """
    if not is_active(t):
        return 0
    return retirement_age() - age(t)


def is_plan_boy(t):
    """True in the **first month of a plan year**: ``duration_mth(t) % 12 == 0``.

    The month the plan-year cycle opens, and where the two events that open it land whole:
    the *versement* arrives and the glide path is re-read and the balance rebalanced onto
    it.  It is **not** the same month as :func:`is_anniv`, and that is why both exist —
    the annual events of this product sit at opposite ends of the plan year.  On the plan's
    clock: a plan valued 5 months into its year opens the next at ``t = 7``.  False in a
    month the plan is not on the books.
    """
    return bool(is_active(t) and duration_mth(t) % 12 == 0)


def is_anniv(t):
    """True in the **last month of a plan year**: ``duration_mth(t) % 12 == 11``.

    The month the plan-year cycle closes, and where the management charge is levied whole
    on the post-crediting balance; at ``t = proj_len() - 1`` it is also where the plan is
    liquidated.  The anniversary date itself sits between ``is_anniv(t)`` and
    ``is_plan_boy(t + 1)``.  On the plan's clock, and False in a month the plan is not on
    the books.
    """
    return bool(is_active(t) and duration_mth(t) % 12 == 11)


def alloc_euro(t):
    """a(t): the target euro (low-risk) share in month t, read from the grid.

    A lookup, not a formula, and one that steps **once a plan year**: its key
    :func:`years_to_horizon` is whole years, so every month of a plan year reads the same
    row and the glide path never moves between anniversaries.  The *équilibré* ladder is
    0 / 20 / 50 / 70% as the horizon closes, and **the boundary belongs to the tighter
    band** — ``k = 10`` reads 20%, ``k = 5`` reads 50%, ``k = 2`` reads 70% — a **[std]**
    convention, because the arrêté's band headings as extracted overlap at each boundary
    year and do not settle which band it falls in.

    Years beyond the last row of the grid take that row, which is the ``k > 10`` band in
    the shipped file.  0 in a month the plan is not on the books, where no row is read.
    """
    if not is_active(t):
        return 0.0
    grid = data.allocation_grid().loc[allocation_profile()]          # noqa: F821
    k = max(1, min(years_to_horizon(t), int(grid.index.max())))
    return float(grid.loc[k, "euro_share"])


def alloc_uc(t):
    """1 - a(t): the target *unités de compte* share in month t, from the grid's column.

    Constant through a plan year, like :func:`alloc_euro`, and 0 in a month the plan is not
    on the books.  Read rather than computed, so that the file's two columns are both live
    and a grid whose rows do not close is caught by :func:`check_glide_path_closes` instead
    of being silently half-ignored.
    """
    if not is_active(t):
        return 0.0
    grid = data.allocation_grid().loc[allocation_profile()]          # noqa: F821
    k = max(1, min(years_to_horizon(t), int(grid.index.max())))
    return float(grid.loc[k, "uc_share"])


def premium_pp(t):
    """V: the gross *versement* received at the beginning of month t.

    The *versement* is an **annual** amount and falls whole in the month that opens each
    plan year, ``is_plan_boy(t)``; it is nil in the other eleven **[std]**.  The model
    point column is an amount per year, the entry loading is a flat percentage that does
    not vary with frequency in any sampled *notice*, and no sourced modal factor exists
    for this product — so collecting it in instalments would be a new assumption rather
    than a finer grid.  Monthly *versements programmés* are common in the market and are a
    documented extension: a ``premium_freq`` model point column and a modal factor, not a
    change here.

    On a plan valued on its anniversary the year's *versement* is month 0's, and on one
    valued inside its plan year it has been paid, and the next falls at the next
    anniversary.  Nil before the plan is opened and after the horizon.  A plan that has been
    liquidated takes no further contributions, and from 1 January 2026 contributions after
    the holder's 70th birthday stop being deductible in any case.
    """
    if not is_plan_boy(t):
        return 0.0
    return premium_init()


def prem_to_av_pp(t):
    """V_net: the *versement* net of the entry loading, available to allocate.

    ``V (1 - load)``, at 2.50% **[std]**, and therefore nil in eleven months of twelve.  The
    sampled entry loadings span 0% to 4.80% and the *encadré* discloses maxima rather than
    capping levels, so this is a standardization and not a contractual constant.  It is also
    the amount that accrues to the *garantie plancher* base — the guarantee is a floor at
    *versements net of loading*, never at gross premiums.  A loading changed at the
    valuation date is borne by the *versements* to come alone: those made are in the opening
    balances and base, net of what each bore.
    """
    return premium_pp(t) * (1.0 - load_rate)                         # noqa: F821


def switch_pp(t):
    """m(t): the gross amount switched between supports at the plan-year rebalancing.

    ``a(t) A-(t) - E_eu-(t)`` in the month that opens a plan year, and **nil in the other
    eleven**: the rebalancing is a contractual annual event and is not spread over the
    year **[std]**.  It could be — the finer grid can express any frequency — but
    ``allocation_grid.csv`` is keyed by whole **years** to the horizon, so a sub-annual
    rebalancing re-imposes the *same* target inside the year: it corrects drift rather
    than de-risking faster, and it is an assumption change and not a grid change.

    What it is: what it takes to bring the balance carried into the month — the model
    point's opening state in the first month on the books, last month's closing balance
    afterwards — onto the plan year's target mix.  **Signed** — positive on the ordinary
    de-risking switch from UC to euro, negative if the euro support has run above target —
    and the sign decides which support bears :func:`arbitrage_charge_pp` first.

    Note what it is measured on: the **carried-in balance alone**.  The year's
    *versement* is allocated at the target mix directly and is not part of the switch,
    which is why a year that opens exactly on target carries no arbitrage charge however
    large the contribution.
    """
    if not is_plan_boy(t):
        return 0.0
    return (alloc_euro(t) * av_pp_at(t, "BEF_REBAL")
            - av_euro_pp_at(t, "BEF_REBAL"))


def arbitrage_charge_pp(t):
    """arb(t): the *frais d'arbitrage* on the plan year's rebalancing.

    ``arb_rate |m(t)|`` at 0.30% **[std]**, and therefore nil outside the rebalancing
    month, where ``m(t)`` is itself nil.  Horizon arbitrage is free at five of the
    eight sampled contracts and charged at 0.30% and 1% at the other two; a non-nil rate
    makes the cost of the glide path a visible line rather than an invisible one.

    Taken from the **source** support as far as it has the money, and what it lacks,
    :func:`arbitrage_charge_rest_pp`, from the destination — see :func:`av_euro_pp_at`.
    """
    return arb_rate * abs(switch_pp(t))                              # noqa: F821


def arbitrage_charge_rest_pp(t):
    """rest(t): the part of ``arb(t)`` the switch's source cannot bear, and its destination
    does.

    The charge falls on the support the switch leaves (:func:`av_euro_pp_at`).  Where the
    glide path asks for none of that support, or for next to none, the switch empties it
    before the charge is taken, and what it still holds, its share of the month's
    *versement* among it, may be less than the charge.  The rest falls on the support the
    switch arrives at **[std]**, so that no support is carried below 0.

    The destination can bear it: it receives ``|m(t)|`` and bears at most ``arb_rate``
    times that, so it stays at 0 or above while ``arb_rate`` is 1 or less, which
    :func:`proj_len` holds it to.

    Nil wherever the source can bear the whole charge, which is every month of every
    shipped point.  The account bears ``arb(t)`` whole either way, so :func:`av_pp` and
    :func:`check_av_roll_fwd` read :func:`arbitrage_charge_pp` and no part of it.
    """
    if not is_plan_boy(t):
        return 0.0
    m = switch_pp(t)
    if m < 0.0:
        left = (av_euro_pp_at(t, "BEF_REBAL") + m
                + alloc_euro(t) * prem_to_av_pp(t))
    else:
        left = (av_uc_pp_at(t, "BEF_REBAL") - m
                + alloc_uc(t) * prem_to_av_pp(t))
    return max(arbitrage_charge_pp(t) - left, 0.0)


def return_euro_mth():
    """r_eu,m: the monthly euro-support return, ``(1 + r_eu)^(1/12) - 1`` **[std]**.

    0.277395% at the base run's 3.38% annual rate.  Derived **geometrically** and not by
    dividing by twelve, so that twelve months compound back to exactly the annual rate the
    (b)-table publishes — ``r_eu / 12`` would credit 3.4335% a year against a stated
    3.38%, and would move every anniversary balance off the annual model's.

    The euro fund is contractually credited once a year with an *effet cliquet*, which
    argues for the anniversary; but every sampled contract that says what happens to a
    **mid-year exit** revalues it *pro rata temporis* at the served rate, credits weekly
    and definitively each Friday, or compounds daily.  Spreading geometrically is the
    monthly realisation of exactly that: without it, every mid-year death, release and
    transfer would be paid on a balance carrying no return since the last anniversary.
    """
    return (1.0 + return_euro) ** (1.0 / 12.0) - 1.0                 # noqa: F821


def return_uc_mth():
    """r_uc,m: the monthly UC return, ``(1 + r_uc)^(1/12) - 1`` **[std]**.

    0.407412% at the base run's 5.00% annual rate.  Same geometric conversion as
    :func:`return_euro_mth`, and for the same reason: unit values move continuously, and
    twelve months of it compound back to the annual rate exactly.
    """
    return (1.0 + return_uc) ** (1.0 / 12.0) - 1.0                   # noqa: F821


def av_euro_pp_at(t, timing):
    """The per-policy euro-support balance at a point inside month t.

    ``"BEF_REBAL"``
        the balance **carried into** the month, before any rebalancing and
        before any *versement*: :func:`av_euro_pp_init` in the first month on
        the books, ``av_euro_pp(t - 1)`` afterwards.  This is where the
        opening state enters, so that nothing is indexed at ``t = -1``.

    ``"BOM"``
        after the rebalancing and the allocation of the *versement*, both of
        which happen only in the month that opens a plan year.  The switch
        arrives in full and the arbitrage charge is deducted here **when the
        euro support is the source**, that is when ``m(t) < 0``, down to a
        balance of 0 and no further; when it is the destination, no more of
        it is than the units could not bear,
        :func:`arbitrage_charge_rest_pp`.  In the other eleven months ``m``,
        ``arb`` and ``V_net`` are all nil and this equals ``"BEF_REBAL"``.

    ``"BEF_CHARGE"``
        after the month's investment return at :func:`return_euro_mth`,
        before the management charge.  Every month credits; only the
        anniversary month charges, so this timing is where the two are
        separated.

    ``"EOM"``
        after the management charge, which is levied **only in the
        anniversary month** on this post-crediting balance; the same number
        as :func:`av_euro_pp`.  In the other eleven months it equals
        ``"BEF_CHARGE"``.

    The last is :func:`av_euro_pp`, which takes the other three again in one step a month,
    so the ladder reads the balance and the balance never reads it;
    :func:`check_av_roll_fwd` holds the two to one another.  0 at every timing in a month
    the plan is not on the books.

    The euro support is **not** monotone under this convention, and it is worth being
    exact about why.  The 0% of A. 142-1 is the *maximum* technical rate a PER tariff may
    use, not a floor on what is credited; what the sampled contracts guarantee is a
    capital floor gross of charges plus profit sharing, not an accumulation rate.  Since
    the charge is taken on the post-crediting balance, the balance grows over a plan year
    only while ``r_eu > charge_euro / (1 - charge_euro)`` — 0.7049% here.  The base run's
    3.38% clears that comfortably, so the euro support does rise every year; at a credited
    rate of 0% it would fall by the 0.70% charge.
    """
    if timing == "BEF_REBAL":
        if not is_active(t):
            return 0.0
        return av_euro_pp(t - 1) if t > t_entry() else av_euro_pp_init()
    if timing == "BOM":
        m = switch_pp(t)
        bom = (av_euro_pp_at(t, "BEF_REBAL") + m
               + alloc_euro(t) * prem_to_av_pp(t))
        if m < 0.0:
            return max(bom - arbitrage_charge_pp(t), 0.0)
        return bom - arbitrage_charge_rest_pp(t)
    if timing == "BEF_CHARGE":
        return av_euro_pp_at(t, "BOM") * (1.0 + return_euro_mth())
    if timing == "EOM":
        return av_euro_pp(t)
    raise ValueError("invalid timing")


def av_uc_pp_at(t, timing):
    """The per-policy *unités de compte* balance at a point inside month t.

    Same four timings as :func:`av_euro_pp_at`, and the mirror image of it: the UC bucket
    bears the arbitrage charge on the ordinary de-risking switch, where it is the source, as
    far as it has the money, and on a reverse one what the euro support could not bear.
    ``"BEF_REBAL"`` is :func:`av_uc_pp_init` in the first month on the books and
    ``av_uc_pp(t - 1)`` afterwards; ``"BEF_CHARGE"`` credits :func:`return_uc_mth` every
    month; ``"EOM"``, which charges only in the anniversary month, is :func:`av_uc_pp`.  0
    at every timing in a month the plan is not on the books.

    There is no guarantee on this bucket at all.  The insurer commits to the **number**
    of units, not to their value, and ``return_uc`` is stated net of the fund-level
    charges inside the units, which are large relative to the wrapper charge.
    """
    if timing == "BEF_REBAL":
        if not is_active(t):
            return 0.0
        return av_uc_pp(t - 1) if t > t_entry() else av_uc_pp_init()
    if timing == "BOM":
        m = switch_pp(t)
        bom = (av_uc_pp_at(t, "BEF_REBAL") - m
               + alloc_uc(t) * prem_to_av_pp(t))
        if m >= 0.0:
            return max(bom - arbitrage_charge_pp(t), 0.0)
        return bom - arbitrage_charge_rest_pp(t)
    if timing == "BEF_CHARGE":
        return av_uc_pp_at(t, "BOM") * (1.0 + return_uc_mth())
    if timing == "EOM":
        return av_uc_pp(t)
    raise ValueError("invalid timing")


def av_pp_at(t, timing):
    """A(t) at a point inside month t: the two supports added together.

    ``"BEF_REBAL"`` is the balance ``A-(t)`` carried into the month, ``"BOM"`` the balance
    the month invests, ``"BEF_CHARGE"`` that balance after the month's return, and
    ``"EOM"`` the balance the month's decrements are valued on.  The ``"BOM"`` split of a
    **rebalancing month** is what :func:`check_euro_share_min` measures the regulatory
    minimum against, because the minimum binds at the rebalancing date and not
    continuously — and on a monthly grid there are eleven months between those dates in
    which the residual is negative by construction.  0 in a month the plan is not on the
    books, the money a plan yet to be opened will bring among them.
    """
    return av_euro_pp_at(t, timing) + av_uc_pp_at(t, timing)


def av_euro_pp(t):
    """The per-policy euro-support balance at the end of month t.

    The month in one step: the balance carried in, :func:`av_euro_pp_init` in the first
    month on the books and last month's own after, the switch and the *versement* of a month
    that opens a plan year, the arbitrage charge where this support is the switch's source,
    down to a balance of 0, and where it is the destination what the source could not bear,
    the month's return, and the management charge of a month that closes one.  The
    operations are :func:`av_euro_pp_at`'s, in its order, written here inline and starting
    from this cells' own month before, so that the chain of calls from month t back to
    :func:`t_entry` is one cell a month, where :mod:`~.PER_FR_S` runs through
    :func:`av_euro_pp_at` at four timings, five cells a month (USLIB-SEC-PLAN.md D5): the
    same number to the last bit.  The two supports meet at :func:`switch_pp`, in the month
    that opens a plan year.  0 in a month the plan is not on the books.

    The balance the month *opens* with is ``av_euro_pp_at(t, "BEF_REBAL")``.
    """
    if not is_active(t):
        return 0.0
    carried = av_euro_pp(t - 1) if t > t_entry() else av_euro_pp_init()
    m = switch_pp(t)
    bom = carried + m + alloc_euro(t) * prem_to_av_pp(t)
    if m < 0.0:
        bom = max(bom - arbitrage_charge_pp(t), 0.0)
    else:
        bom -= arbitrage_charge_rest_pp(t)
    credited = bom * (1.0 + return_euro_mth())
    if not is_anniv(t):
        return credited
    return credited * (1.0 - charge_euro)                            # noqa: F821


def av_uc_pp(t):
    """The per-policy *unités de compte* balance at the end of month t.

    The month in one step, as :func:`av_euro_pp` takes it, in :func:`av_uc_pp_at`'s order
    and from this cells' own month before: the arbitrage charge falls here where this
    support is the switch's source, on the ordinary de-risking switch and where there is
    none, and on a reverse one what the euro support could not bear of it.  0 in a month the
    plan is not on the books.

    The balance the month *opens* with is ``av_uc_pp_at(t, "BEF_REBAL")``.
    """
    if not is_active(t):
        return 0.0
    carried = av_uc_pp(t - 1) if t > t_entry() else av_uc_pp_init()
    m = switch_pp(t)
    bom = carried - m + alloc_uc(t) * prem_to_av_pp(t)
    if m >= 0.0:
        bom = max(bom - arbitrage_charge_pp(t), 0.0)
    else:
        bom -= arbitrage_charge_rest_pp(t)
    credited = bom * (1.0 + return_uc_mth())
    if not is_anniv(t):
        return credited
    return credited * (1.0 - charge_uc)                              # noqa: F821


def av_pp(t):
    """A(t): the per-policy account value at the end of month t.

    **Per policy, and already net of decrements in the sense that matters**: it is the
    balance one surviving plan holds, not the balance the block holds.  Multiplying a
    claims column by ``pols_if`` again understates every benefit by the square of the
    survival factor, which is the quietest way to get this product wrong.
    :func:`av_at` is the in-force weighted quantity where one is wanted.

    This is the balance a mid-month exit is struck on, less the charge it bears,
    :func:`mgmt_charge_exit_pp`, and it is the one thing the monthly grid buys that the
    annual grid could not express: a death in month five of a plan year is now paid on the
    balance the plan actually holds in month five, not on the one it would have held at the
    anniversary.  At the anniversary month itself it reproduces the annual-step model's
    year-end value exactly.

    The balance the month *opens* with is ``av_pp_at(t, "BEF_REBAL")``, which in the first
    month on the books is the model point's opening state ``av_euro_pp_init() +
    av_uc_pp_init()``.
    """
    return av_pp_at(t, "EOM")


def av_at(t, timing):
    """The in-force weighted account value at a point inside month t.

    ``av_pp_at(t, timing)`` times the in force at that point — ``pols_if(t)``, the
    start-of-month count, at ``"BOM"``, and ``pols_if_at(t, "AFT_DECR")``, the
    end-of-month count, at ``"EOM"``.  Published for a reader who wants a block-level
    balance; no cash flow in this model reads it, because every claim is already the
    product of a decrement and a per-policy amount.
    """
    if timing == "BOM":
        return av_pp_at(t, timing) * pols_if(t)
    if timing == "EOM":
        return av_pp_at(t, timing) * pols_if_at(t, "AFT_DECR")
    raise ValueError("invalid timing")


def inv_income_pp(t):
    """The gross investment return credited to the two supports in month t.

    ``E_eu r_eu,m + E_uc r_uc,m`` on the start-of-month balances, before the management
    charge.  Credited **every month** at the geometric monthly rates, so the twelve months
    of a plan year sum to exactly the year's credit on the annual grid — nothing else
    touches the balance in between, so the monthly credits telescope.

    It opens the gap between the account value and the *garantie plancher* base, and the
    charges close it: :func:`check_floor_identity` holds the gap to the two.
    """
    return (av_euro_pp_at(t, "BOM") * return_euro_mth()
            + av_uc_pp_at(t, "BOM") * return_uc_mth())


def mgmt_charge_pp(t):
    """The management charge levied on the two supports in month t.

    **A contractual annual event, and it is not spread**: it falls whole in the
    anniversary month, ``is_anniv(t)``, on the post-crediting balance
    ``"BEF_CHARGE"``, at 0.70% on each support **[std]**, and is nil in the other eleven
    months.  The date is the [S3] convention the product spec adopts, "annually at
    31 December on both"; the balance is this model's own, [S3] striking the charge on the
    1 January balance and prorating the year's movements.  It is the same number, in the
    same place in the sequence, that the annual-step model levied.

    Levied monthly at ``1 - (1 - c)^(1/12)`` it would leave the account value at every
    anniversary unchanged, the two monthly factors still compounding back.  Charge timing
    differs across the sample — monthly on an end-of-month balance, quarterly on UC and
    annually on the euro fund, daily accrual with an annual levy — and the finer grid can
    now carry any of them; carrying a different one is a **new assumption** rather than a
    finer grid, and the product spec's footnote 12 is where it would be recorded.

    It is the charge of a plan that reaches the anniversary.  One that closes during the
    year is gone by then, and bears it to date as it leaves: :func:`mgmt_charge_exit_pp`.

    It does not come off the *garantie plancher* base, :func:`death_floor_pp`, which is
    stated net of the entry loading and of no other charge.
    """
    if not is_anniv(t):
        return 0.0
    return (av_euro_pp_at(t, "BEF_CHARGE") * charge_euro             # noqa: F821
            + av_uc_pp_at(t, "BEF_CHARGE") * charge_uc)              # noqa: F821


def mgmt_charge_exit_pp(t):
    """f(t): the management charge a plan closed at the end of month t bears.

    A plan that a death, a *déblocage anticipé* or a transfer out closes during its plan
    year is gone before the month :func:`mgmt_charge_pp` falls in, and the notices take the
    charge of the months gone by as it leaves.  One strikes the euro fund's *pro rata
    temporis* since 1 January at a death, a release, a transfer or the liquidation, and
    takes the units' every quarter [S2].  One runs both up daily and takes what has run up
    on any total exit, those among them [S7].  One levies at 31 December on both supports,
    and *pro rata temporis* on what a release takes out; it does not say so of a death or a
    transfer [S3].  And one has taken it already, at the end of every month [S1].

    The form is this model's own **[std]**: the year's charge struck on the month's
    post-crediting balances, times the months since the plan year opened, this one among
    them, over twelve.  A twelfth month of it is :func:`mgmt_charge_pp`, so that what a
    closing plan is paid comes to the anniversary without a step; and there it is nil, the
    balance being net of the whole year's charge already.  A base run up month by month
    would not come to it, because the year's charge falls on the balance that closes the
    year and not on the year's average.  The months are the plan's own, so a plan valued
    inside its plan year bears those before the valuation date too, which its opening
    balances are gross of.  0 in a month the plan is not on the books.

    It is no cash flow of its own: the account the three exits are paid on is net of it,
    :func:`claim_pp`, and the insurer keeps it.  It does not come off what the *garantie
    plancher* guarantees, so a death the floor pays bears none of it.  The accounts, the
    base and the settlement are those of a plan that stays, and do not see it.
    """
    if not is_active(t) or is_anniv(t):
        return 0.0
    months = duration_mth(t) % 12 + 1
    return months / 12.0 * (
        av_euro_pp_at(t, "BEF_CHARGE") * charge_euro                 # noqa: F821
        + av_uc_pp_at(t, "BEF_CHARGE") * charge_uc)                  # noqa: F821


def death_floor_pp_at(t, timing):
    """The *garantie plancher* base at a point inside month t.

    ``"BEF_REBAL"``
        the base ``g-(t)`` **carried into** the month:
        :func:`death_floor_pp_init` in the first month on the books,
        ``death_floor_pp(t - 1)`` afterwards.  This is where the opening
        base enters, so that nothing is indexed at ``t = -1``.

    ``"EOM"``
        the base after the month's *versement* net of loading,
        :func:`death_floor_pp`.

    Its one moving term, the *versement* net of loading, is non-zero in one month of the
    twelve, so the base is a step function that moves at the plan-year start and is flat in
    between.  0 in a month the plan is not on the books.
    """
    if timing == "BEF_REBAL":
        if not is_active(t):
            return 0.0
        return death_floor_pp(t - 1) if t > t_entry() else death_floor_pp_init()
    if timing == "EOM":
        return death_floor_pp(t)
    raise ValueError("invalid timing")


def death_floor_pp(t):
    """g(t): the *garantie plancher* base at the end of month t.

    ``g-(t) + V_net``: every *versement* net of its entry loading, less the benefits
    already paid, which are in the opening base alone, since this model releases a plan
    whole.  **Not a floor at gross premiums**, and not one net of the charges either: the
    anchor contract guarantees its "cotisations nettes de frais" less what it has paid, and
    takes its management charges off another guarantee, that of the capital in its euro fund
    [S1].  A second contract guarantees the gross *versements* [S2], and a third adds the
    euro fund's interest net of its management charge [S3]; implementing that means adding a
    term here and dropping :func:`check_floor_identity`, not moving a parameter.

    It is a *base*, not a benefit: :func:`death_benefit_pp` applies the cessation at 70 and
    the €762 245 cap to it.  The recursion itself keeps running past them, because the cover
    can be reinstated by a model point that carries the flag while the base cannot be
    reconstructed once it has stopped being accumulated.

    The base moves in exactly **one month of the twelve**, up by ``V_net`` in the month that
    opens the plan year, and is flat in between.  A mid-year death is therefore floored on
    the base as this year's *versement* left it, while the account value beside it has grown
    every month; that is why the month the floor stops biting can be located exactly.

    The base the month *opens* with is ``death_floor_pp_at(t, "BEF_REBAL")``, which in the
    first month on the books is :func:`death_floor_pp_init`.  One cell a month, from its own
    month before; 0 in a month the plan is not on the books.
    """
    if not is_active(t):
        return 0.0
    carried = death_floor_pp(t - 1) if t > t_entry() else death_floor_pp_init()
    return carried + prem_to_av_pp(t)


def floor_in_force(t):
    """Whether the *garantie plancher* covers a death in month t.

    The cell must carry the cover, and the member must still be under 70 at the end of the
    **plan year** containing the month — the year opens at ``age(t)`` and closes at
    ``age(t) + 1``: the guarantee **ceases at the 70th birthday**.

    The test stays on the plan year rather than on the month **[std]**, so the cover is
    off for the whole plan year that ends on the 70th birthday, exactly as on the annual
    grid.  The notes' age basis is an integer attained age incremented once per plan year,
    so there is no sub-annual age to test a month-exact rule against; the alternative
    reading — cover in force until the birthday month — was considered and declined
    because it would need one.  On model point 9, the only cell of the notes that retires at
    70, the two rules give identical cash flows to the cent.  The plan year is the plan's
    own, so on a plan valued inside its year the cover ceases at the anniversary and not a
    whole number of years from the valuation date.  False in a month the plan is not on the
    books.

    That is the same birthday at which a PER death benefit stops being taxed as life
    insurance and enters the inheritance-duty base in its entirety, and from 2026 the same
    one at which contributions stop being deductible — one cliff edge, three consequences.
    """
    return bool(is_active(t) and death_floor_flag()
                and age(t) + 1 < floor_cease_age)                    # noqa: F821


def death_benefit_pp(t):
    """The per-policy death benefit for a death in month t.

    The account value less the year's management charge to date,
    :func:`mgmt_charge_exit_pp`, floored by the *garantie plancher* while the cover is in
    force, the floor itself capped at €762 245 across contracts.  Death **closes the
    plan**, so this is the whole benefit and not a sum at risk.

    The charge comes off the account and not off what is guaranteed, the *versements* net of
    their loading less the benefits already paid.  So it can make the floor bite: a plan
    whose account stands above the base by less than the charge is paid the base, as model
    point 10 is in month 29.
    """
    charge = mgmt_charge_exit_pp(t)
    if not floor_in_force(t):
        return av_pp(t) - charge
    return max(av_pp(t) - charge,
               min(death_floor_pp(t), death_floor_cap))              # noqa: F821


def mort_rate(t):
    """q(t): the **annual** mortality rate of the plan year containing month t.

    The rate the technical notes tabulate, and it keeps the bare name for that reason —
    :func:`mort_rate_mth` is the rate actually applied in the month.  It is a property of
    the plan year and not of the month: it is constant across the twelve months of a plan
    year and steps at the anniversary, because :func:`age` does.

    On a ``flat`` cell the model point's own placeholder; on a ``table`` cell the shipped
    **[std]** proxy at ``age(t)`` — the attained age the plan year opens at — times
    ``mort_be_factor``.  Either is capped at 1, the bound second, ``min(q, 1.0)``, so that
    a missing input, a NaN, stays NaN, where ``min(1.0, q)`` would read it as 1; past 1
    the monthly rate would be complex.

    Both are placeholders.  TH 00-02 and TF 00-02 govern the death benefit during
    accumulation and are cited rather than shipped, their *décalage d'âge* age shifts are
    not reproduced, and no sampled contract publishes a mortality basis at all.  0 in a
    month the plan is not on the books, where no age is read.
    """
    if not is_active(t):
        return 0.0
    if mort_basis() == "flat":
        return min(mort_rate_flat(), 1.0)
    x = int(min(age(t), omega_age))                                  # noqa: F821
    return min(float(data.mort_table().loc[                          # noqa: F821
        (sex(), x), "mort_rate"]) * mort_be_factor, 1.0)             # noqa: F821


def mort_rate_mth(t):
    """q_m(t) = 1 - (1 - q)^(1/12): the monthly mortality rate applied in month t **[std]**.

    Derived **geometrically** from the plan year's annual rate and not by dividing by
    twelve, which is what makes twelve months compound back to exactly that rate — and so
    what makes the in force at every anniversary reproduce the annual-step model's.  On
    the anchor cell's 0.00500, ``q_m = 0.00041762`` while ``q / 12 = 0.00041667``: twelve
    of the latter would overstate the plan year's mortality by 0.23%.

    No retrieved French source states a conversion convention for any decrement in this
    product, so the constant-force reading is a standardization.
    """
    return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)


def early_release_rate(t):
    """w_e(t): the **annual** *déblocage anticipé* decrement of the plan year **[std]**.

    The annual rate ``exit_table.csv`` tabulates, keeping the bare name for that reason;
    :func:`early_release_rate_mth` is the rate actually applied in the month.  It is a
    property of the plan year, constant across its twelve months.

    **Not a lapse rate.**  A release requires one of the seven listed triggering events —
    death of a spouse, invalidity, serious illness of a dependent child,
    over-indebtedness, exhaustion of unemployment rights, business liquidation, purchase
    of the main residence — bears **no charge of its own**, and may be partial, leaving the
    plan in force.  The base model treats it as a full exit paying the whole account value,
    less the year's management charge to date, :func:`mgmt_charge_exit_pp`, which every plan
    that closes bears.

    Only the last of the seven cases is discretionary and none of them responds to
    investment performance, so a dynamic moneyness multiplier would be a category error
    on this decrement.  It is read from ``exit_table.csv`` at (``compartment``,
    ``duration``) — a 1-based *ancienneté* label, so the key is :func:`plan_year` and not
    the 0-based :func:`duration` — and compartment 3 carries a lower rate because the
    main-residence limb is closed to it.  The year is the plan's own, so a plan in force
    leaves at the rate of the year it has reached.  0 in a month the plan is not on the
    books.
    """
    if not is_active(t):
        return 0.0
    tbl = data.exit_table().loc[compartment()]                       # noqa: F821
    d = max(1, min(plan_year(t), int(tbl.index.max())))
    return float(tbl.loc[d, "early_release_rate"])


def early_release_rate_mth(t):
    """w_e,m(t) = 1 - (1 - w_e)^(1/12): the monthly release rate **[std]**.

    The same constant-force conversion :func:`mort_rate_mth` takes, on the plan year's
    annual rate: 0.00134321 a month on the anchor cell's 1.60% a year.  A release requires
    a listed triggering event and can fall in any month, which is what the finer grid
    resolves — and twelve of these compound back to 1.60% exactly, so the year's total
    decrement is unchanged.
    """
    return 1.0 - (1.0 - early_release_rate(t)) ** (1.0 / 12.0)


def transfer_out_rate(t):
    """w_r(t): the **annual** transfer-out decrement of the plan year **[std]**.

    The annual rate ``exit_table.csv`` tabulates, keeping the bare name for that reason;
    :func:`transfer_out_rate_mth` is the rate actually applied in the month.

    **Not a lapse rate either.**  The plan ends for this insurer but the savings do not
    leave the regime: rights under accumulation are transferable to any other PER, and
    the transfer does not alter the surrender or liquidation conditions.  It pays a
    transfer value, not a surrender value, and differs from the release amount by
    :func:`transfer_indemnity_rate`.

    Flat in the base run.  The indemnity falls to nil at the fifth anniversary and a
    rational holder waits, so the reference behavioural shape is a multiplier of 0.7 in
    the years before the anniversary and 1.3 in the anniversary year **[std]**, the pair
    chosen so that the two adjacent years average to 1.00 and the flat calibration is not
    quietly raised by turning the shape on.  It is switched off here so that the worked
    example stays transparent.  Note that the pair is mean-preserving over those two years
    only: applied over a longer pre-anniversary run it is below 1 on average, and a
    calibration that spans one would have to rescale.  0 in a month the plan is not on the
    books.
    """
    if not is_active(t):
        return 0.0
    tbl = data.exit_table().loc[compartment()]                       # noqa: F821
    d = max(1, min(plan_year(t), int(tbl.index.max())))
    return float(tbl.loc[d, "transfer_out_rate"])


def transfer_out_rate_mth(t):
    """w_r,m(t) = 1 - (1 - w_r)^(1/12): the monthly transfer-out rate **[std]**.

    0.00083718 a month on the base run's 1.00% a year, and twelve of them compound back to
    it exactly.
    """
    return 1.0 - (1.0 - transfer_out_rate(t)) ** (1.0 / 12.0)


def transfer_indemnity_rate(t):
    """iota(t): the transfer indemnity, 1% of acquired rights and then nil.

    The fee "ne peuvent excéder 1 % des droits acquis" and is nil "à l'issue d'une période
    de cinq ans à compter du premier versement" (art. L. 224-6): **five years after the
    first *versement* in the plan** — not five years after the projection starts.  So it
    is charged through plan year ``transfer_indemnity_years``, ``plan_year(t) <= 5``:
    plan years 1 to 5, the plan's first 60 months.  That is what :func:`plan_year` is
    for, and the anchor cell shows why it is measured from the first *versement*: it is
    24 months in force, so it is already in its third plan year at ``t = 0`` and the window
    covers only its first three projected plan years, months ``t = 0 … 35``.

    The plan-year test is **exactly** a month test, not an approximation of one, whichever
    month the plan is valued in: ``plan_year(t) <= transfer_indemnity_years`` if and only if
    ``duration_mth(t) < 12 transfer_indemnity_years``, 60 months from the first *versement*
    at the shipped setting.  A plan valued in its 59th month bears it once more, in month 0.

    The separate 15% reduction of euro-denominated transfer values, available where the
    transfer value exceeds the asset share backing it, is **off** in the base run: it is
    a management action conditional on a market state the base scenario does not produce,
    and in a rising-rate scenario it dominates this 1% by an order of magnitude.  0 in a
    month the plan is not on the books.
    """
    if is_active(t) and plan_year(t) <= transfer_indemnity_years:    # noqa: F821
        return transfer_indemnity                                    # noqa: F821
    return 0.0


def pols_if(t):
    """The plans in force at the **start** of month t, before any decrement.

    ``pols_if_at(t, "BEF_DECR")``: the count carried in from ``t - 1`` and the month's new
    business.  It is the weight on month ``t``'s own cash flows — the *versement*, the
    expense, and the exposure every decrement of the month is taken against.  It is the
    library's settled convention: ``pols_if(t)`` is the count the row opens with, so a
    ``result_cf()`` flow divided by that row's ``pols_if`` returns a per-policy amount for
    the same period.

    The technical notes' ``l(t)`` is the count the month **ends** with, which is one step
    further on.  It is :func:`pols_if_at` at ``"AFT_DECR"``; see the Space docstring.
    """
    return pols_if_at(t, "BEF_DECR")


def pols_if_at(t, timing):
    """The plans in force at a point inside month t.

    ``"BEF_NB"``
        the count carried in from month ``t - 1``, before the plans opened in
        month t.  It opens in :func:`t_entry` on :func:`pols_if_init` and is
        one cell a month, where :mod:`~.PER_FR_S` spends four: the survivors
        of month ``t - 1`` take its three decrements in one step, to the same
        last bit (USLIB-SEC-PLAN.md D5).  0 from the horizon on: the last
        month's survivors have settled, :func:`pols_maturity`, and are carried
        nowhere.

    ``"BEF_DECR"``
        the start of the month, before any decrement; :func:`pols_if`.
        This is the weight on the month's *versement* and expense.

    ``"BEF_RELEASE"``
        after mortality, before early releases.

    ``"BEF_TRANSFER"``
        after early releases, before transfers out.

    ``"AFT_DECR"``
        after transfers out: the end-of-month count, which is the technical
        notes' own ``l(t)``.

    The order — death, then early release, then transfer out — is an ordered
    dependent-decrement convention **[std]**, matching the library's house treatment, and
    the whole chain is re-applied **every month** at the converted monthly rates, so that
    twelve months at one plan year's rates leave ``(1-q)(1-w_e)(1-w_r)`` of the count
    exactly.  On a plan valued between two anniversaries the first months take the rates of
    the plan year under way and the rest those of the next, which no annual step can.

    Exposing the steps is what makes the ordering inspectable rather than implied by the
    shape of three multiplications.  The timing strings are the house ``BEF_*`` /
    ``AFT_DECR`` vocabulary of ``savings.CashValue_SE`` and of the other frlib models,
    ``"BEF_NB"`` the one running in force adds; the account-value cells use
    ``"BEF_REBAL"`` / ``"BOM"`` / ``"BEF_CHARGE"`` / ``"EOM"``, which mark points in the
    month's *investment* sequence and not in this chain.  0 at every timing in a month the
    plan is not on the books.
    """
    if timing == "BEF_NB":
        if not is_active(t):
            return 0.0
        if t == t_entry():
            return pols_if_init()
        return ((pols_if_at(t - 1, "BEF_NB") + pols_new_biz(t - 1))
                * (1.0 - mort_rate_mth(t - 1)) * (1.0 - early_release_rate_mth(t - 1))
                * (1.0 - transfer_out_rate_mth(t - 1)))
    if timing == "BEF_DECR":
        return pols_if_at(t, "BEF_NB") + pols_new_biz(t)
    if timing == "BEF_RELEASE":
        return pols_if(t) * (1.0 - mort_rate_mth(t))
    if timing == "BEF_TRANSFER":
        return pols_if_at(t, "BEF_RELEASE") * (1.0 - early_release_rate_mth(t))
    if timing == "AFT_DECR":
        return pols_if_at(t, "BEF_TRANSFER") * (1.0 - transfer_out_rate_mth(t))
    raise ValueError("invalid timing")


def pols_new_biz(t):
    """The plans opened in month t: ``policy_count()`` in the month they are, else 0.

    The month with ``duration_mth(t) == 0``: ``t = 0`` for a plan opened at the valuation
    date, ``t = k`` for one opened ``k`` months later.  They are on the books from the start
    of the month, with the money they bring, pay the year's *versement* then and bear the
    month's decrements.  A plan already in force has none.
    """
    return policy_count() if duration_mth(t) == 0 else 0.0


def pols_death(t):
    """d_death(t): deaths in month t, against the start-of-month in force.

    At the monthly rate :func:`mort_rate_mth`, and the claim is settled at the end of the
    month of death on the balance the plan holds then — which is what the finer grid buys
    over an annual step that could only settle it at the anniversary.
    """
    return pols_if(t) * mort_rate_mth(t)


def pols_release(t):
    """d_release(t): *déblocages anticipés* in month t, from that month's survivors."""
    return pols_if_at(t, "BEF_RELEASE") * early_release_rate_mth(t)


def pols_transfer(t):
    """d_transfer(t): transfers out in month t, after that month's deaths and releases."""
    return pols_if_at(t, "BEF_TRANSFER") * transfer_out_rate_mth(t)


def pols_maturity(t):
    """l(T-1): the survivors settling at the declared horizon; nil in every other month.

    ``pols_if_at(T - 1, "AFT_DECR")`` — the count the final projected month,
    ``t = proj_len() - 1``, **ends** with, after that month's own decrements, not the count
    it opened with.  A real contractual event rather than a modelling truncation: the plan
    reaches its L. 224-1 maturity and the rights are liquidated, so the survivors are paid.

    The settlement is **not spread** over the last plan year: the horizon is a contractual
    date, so the whole of it lands in the horizon-anniversary month **[std]**.
    """
    if t != proj_len() - 1:
        return 0.0
    return pols_if_at(t, "AFT_DECR")


def annuity_factor():
    """a_x: the annuity conversion factor at the horizon **[std]**.

    Read from ``annuity_factor.csv`` at (``sex``, ``retirement_age``), and anchored at
    22.0000 for a male aged 64 — annual in arrears, no reversion.

    **It is an undiscounted expected-instalment count.**  A PER tariff is established
    "d'après un taux d'intérêt technique au plus égal à 0 %", so the factor collapses to
    the tariff table's expected number of instalments and nothing in this model discounts
    it: :func:`rente_gross_pp` is a plain division.  A 2% technical rate would shorten the
    factor by a fifth, from 22.0000 to 17.66, and so inflate the annuity by roughly a
    quarter on the anchor cell — the factor falls 19.7%, the annuity rises 24.6%.

    No sampled insurer publishes an annuity rate card and TGH05 / TGF05 are not shipped,
    so the ladder is a placeholder to be replaced before any quantitative use.

    0 where the table does not rate the plan's declared age, which ``Data`` accepts only of
    a plan paid wholly in capital: it converts nothing, and :func:`rente_gross_pp` asks for
    no factor.  :mod:`~.PER_FR_S` raises the table's ``KeyError`` there.
    """
    return float(data.annuity_factor_table()["annuity_factor"].get(  # noqa: F821
        (sex(), retirement_age()), 0.0))


def capital_leg_pp():
    """The capital settled at the horizon, per surviving policy: ``(1 - theta) A(n-1)``.

    **No exit charge.**  Every sampled contract settles capital at 0%, so this is the
    account value itself and not a surrender value.  ``A(T-1)`` is the account value at
    the end of the last projected **month**, the horizon anniversary — the same number the
    annual-step model settled on, to floating point.
    """
    return (1.0 - annuity_share()) * av_pp(proj_len() - 1)


def capital_instalment_pp():
    """The size of one instalment of the capital leg under a *fractionné* settlement.

    ``capital_leg_pp() / capital_instalments()``.  Published rather than paid: the model
    records the whole capital leg at ``t = proj_len() - 1``, because the option changes
    *when* the leg is paid and not how much, and the technical notes fix the frame at the
    horizon.  The monthly grid does **not** make the *fractionné* schedule expressible,
    because the instalments fall **after** the horizon and the frame ends there — the
    reason for the simplification is now the frame's end rather than the grid's
    coarseness.  See the Space docstring for what it costs.
    """
    return capital_leg_pp() / capital_instalments()


def annuity_cap_pp():
    """The capital converted to a *rente viagère*, per policy: ``theta A(n-1)``."""
    return annuity_share() * av_pp(proj_len() - 1)


def rente_gross_pp():
    """The gross annual annuity instalment: ``annuity_cap / a_x``.

    A plain division, because :func:`annuity_factor` is undiscounted.  Annual in arrears
    is forced by ``annuity_factor.csv``, which holds an undiscounted **count of annual
    instalments** — not by the projection grid, which is monthly: paying quarterly or
    monthly means replacing that table, not changing a step.  The sample does pay
    quarterly or monthly, and the commutation test below is applied on the monthly
    equivalent for exactly that reason.  0 where no share of the plan is converted.
    """
    if annuity_share() == 0.0:
        return 0.0
    return annuity_cap_pp() / annuity_factor()


def rente_net_pp():
    """The annual instalment net of the *frais d'arrérages*: ``rente_gross (1 - c_arr)``.

    1.50% of each gross instalment **[std]**.  Observed *arrérage* charges run from 0% to
    3% across the sample; charged on every instalment for life, the level moves the
    capital at which the commutation test bites.
    """
    return rente_gross_pp() * (1.0 - arrear_charge_rate)             # noqa: F821


def is_commuted():
    """Whether the annuity is commuted to a single capital payment at the horizon.

    The insurer may substitute a capital payment, with the annuitant's agreement, where
    the monthly *quittance d'arrérages* does not exceed €110 including statutory
    increases, **multiplied by the number of months in the payment period**.  The
    threshold is monthly, so an annual frequency tests against €1 320, and testing €110
    against an annual instalment would commute almost nothing.

    The base model commutes deterministically whenever the test passes; a
    ``commutation_agreement_rate`` is the natural refinement **[std]**.  A cell electing
    no annuity has nothing to commute and reads False.
    """
    if annuity_cap_pp() <= 0.0:
        return False
    return bool(rente_net_pp() / payment_mths                        # noqa: F821
                <= commute_threshold_mth)                            # noqa: F821


def commuted_pp():
    """The commutation lump sum, per surviving policy; nil where the annuity is paid.

    ``rente_net a_x``, which is ``annuity_cap (1 - c_arr)`` exactly — commuting at the
    conversion basis returns the converted capital less the *arrérage* charge, and
    nothing else.  :func:`check_commutation_identity` asserts it, because commuting at a
    book value instead manufactures a gain out of nothing.
    """
    if not is_commuted():
        return 0.0
    return rente_net_pp() * annuity_factor()


def annuity_conversion_pp():
    """The capital handed to ``Rente_FR_S``, per surviving policy.

    ``annuity_cap`` where the annuity is paid as a *rente*, nil where it is commuted.
    The annuity's own reserve, its 0.80% p.a. charge, reversion, *annuités garanties* and
    revaluation are specified in ``products/rente_viagere/technical-notes.md``; this
    model hands over an amount and records it.
    """
    if is_commuted():
        return 0.0
    return annuity_cap_pp()


def claim_pp(t, kind):
    """The benefit paid per exiting policy in month t, by kind.

    Every kind is valued on ``av_pp(t)``, the balance at the **end of the month of exit**.
    That is the one thing the finer grid changes rather than merely resolves: an annual
    step could only value a mid-year exit at the year end.  The first three kinds close the
    plan, and the balance they are paid on is net of the year's management charge to date,
    ``f(t)``, which is :func:`mgmt_charge_exit_pp`: nil in the anniversary month, whose
    balance has borne the whole of it.

    ``"DEATH"``
        :func:`death_benefit_pp` — the account value less ``f(t)``, floored
        by the *garantie plancher* while the cover is in force.  Death
        closes the plan.

    ``"EARLY_RELEASE"``
        ``A(t) - f(t)`` — the **whole** account value less that charge, and
        **no charge for leaving**.  There is no surrender charge and no
        market value adjustment on this product, because there is no
        surrender.

    ``"TRANSFER"``
        ``(A(t) - f(t)) (1 - iota(t))`` — the same amount less the 1%
        indemnity while the plan is under five years old, and the same
        amount itself afterwards.  The 1% is of what is transferred [S1]
        [S2], and so falls on the value net of the charge.

    ``"MATURITY"``
        the capital leg plus any commutation lump sum, at
        ``t = proj_len() - 1`` only.  Where the annuity is *not* commuted its
        capital leaves as :func:`annuity_conversion` instead, so the two never
        overlap.
    """
    if kind == "DEATH":
        return death_benefit_pp(t)
    if kind == "EARLY_RELEASE":
        return av_pp(t) - mgmt_charge_exit_pp(t)
    if kind == "TRANSFER":
        return ((av_pp(t) - mgmt_charge_exit_pp(t))
                * (1.0 - transfer_indemnity_rate(t)))
    if kind == "MATURITY":
        if t != proj_len() - 1:
            return 0.0
        return capital_leg_pp() + commuted_pp()
    raise ValueError("invalid kind")


def claims(t, kind=None):
    """Benefit outgo in month t, by kind; the total when kind is omitted.

    Each kind weights :func:`claim_pp` by its own decrement, so a benefit is never
    multiplied by ``pols_if`` twice.  The management charge an exit bears is out of it
    already, :func:`mgmt_charge_exit_pp`, and has no line of its own: the insurer keeps it.
    ``annuity_conversion`` is **not** in here: it is not a benefit paid to the policyholder
    but capital handed to the annuity model, and it carries its own line in
    :func:`result_cf`.
    """
    if kind is None:
        return sum(claims(t, k) for k in
                   ("DEATH", "EARLY_RELEASE", "TRANSFER", "MATURITY"))
    if kind == "DEATH":
        return claim_pp(t, kind) * pols_death(t)
    if kind == "EARLY_RELEASE":
        return claim_pp(t, kind) * pols_release(t)
    if kind == "TRANSFER":
        return claim_pp(t, kind) * pols_transfer(t)
    if kind == "MATURITY":
        return claim_pp(t, kind) * pols_maturity(t)
    raise ValueError("invalid kind")


def annuity_conversion(t):
    """The capital converted to a *rente* and handed to ``Rente_FR_S`` in month t.

    Non-zero at ``t = proj_len() - 1`` only, and only on a cell whose annuity is not
    commuted.  It is an **outgo** of this model: the money leaves the accumulation
    projection, and a reader who nets it out would be double-counting the annuity against
    itself.
    """
    return annuity_conversion_pp() * pols_maturity(t)


def inflation_factor(t):
    """The expense inflation factor in month t: ``(1 + pi)^(t/12)`` at 1.80% **[std]**.

    On the **valuation** clock, for every point alike, so that the maintenance load is in
    the euros of the valuation date (USLIB-SEC-PLAN.md D7): a plan's age has nothing to do
    with what its administration costs.  :mod:`~.PER_FR_S`'s formula, which its frame opens
    at the valuation date too.  Compounded on the monthly grid rather than stepped at
    anniversaries, which is the ``WholeLife_US_S`` convention and the one the notes' expense
    scale now states.  Twelve months of it compound to exactly one year of inflation, and a
    full year of expense accrues about 0.83% above a figure stepped once a year, because the
    average of twelve monthly factors sits above the one at the year's start.
    """
    return (1.0 + inflation_rate) ** (t / 12)                        # noqa: F821


def premiums(t):
    """*Versement* income at the beginning of month t, an inflow.

    Non-zero only in the months that open a plan year, and weighted by the in force at the
    **start** of the month, ``pols_if(t)``: a contribution is paid by a plan that is still
    there to pay it.  The money a new plan is opened with is no *versement* and is not here.
    """
    return premium_pp(t) * pols_if(t)


def expenses(t):
    """E(t): the maintenance expense in month t **[std]**.

    €30 a plan a year, accruing at **one twelfth a month** and inflating at 1.80% on the
    in force at the start of the month.  A plan that runs a full year therefore carries
    very nearly the same charge as it did on the annual grid — but it is now borne by the
    in force of *each month* rather than of the plan-year start, which is what makes a
    decrementing block cost less: the aggregate falls 0.61% on the anchor cell while the
    per-policy total rises 0.82% on the monthly-compounded inflation factor.  Those two
    signs are not in conflict; they are the two halves of the same change.

    The load is in the euros of the valuation date (:func:`inflation_factor`).

    No insurer's unit cost is public; only the charge cap is, and the €20 association fee
    the sample publishes is a one-off at adhesion, nil for an in-force cell and left out of
    a new one, as in :mod:`~.PER_FR_S`.
    """
    return (expense_maint / 12.0                                     # noqa: F821
            * inflation_factor(t) * pols_if(t))


def liability_cf(t):
    """CF(t): the net liability cash flow of month t, **outgo-positive**.

    The technical notes' own orientation, published verbatim: claims, plus the capital
    handed to the annuity model, plus expenses, less *versements*.  :func:`net_cf` is its
    negative.
    """
    return (claims(t) + annuity_conversion(t) + expenses(t) - premiums(t))


def net_cf(t):
    """The net cash flow of month t, **income positive**, per the house convention.

    On the monthly frame only the *versement* months are cash-positive; that a contributing
    plan is cash-positive in every year but the settlement one is read off
    :func:`result_cf_annual`, which is what that frame is for.

    Exactly ``-liability_cf(t)``, so that ``result_cf()["net_cf"]`` can be compared and
    summed across the library without checking which product it came from.
    """
    return -liability_cf(t)


def check_pols_roll_fwd_resid(t):
    """The in-force roll-forward residual in month t; zero everywhere.

    ``l-(t) - d_death(t) - d_release(t) - d_transfer(t) - l(t)``, as :mod:`~.PER_FR_S` has
    it, ``l(t)`` the count the month closes on, ``pols_if_at(t, "AFT_DECR")``; less what
    parts ``l(t)`` from the survivors the horizon settles and the count month ``t + 1``
    opens on, ``pols_if_at(t + 1, "BEF_NB")``, which is taken before that month's new
    business.  The second is taken off the first: added to it, a closing count wrong alone
    would cancel.  Rebuilt from the three decrement flows rather than from the chain of
    survival factors that carries the count, so an exit counted twice — the classic error
    when two decrements are both applied to the start-of-month in force instead of in
    sequence — shows up here, and so does a survivor lost or found between two months.  In
    the last month the survivors settle and nobody is carried on.  It closes **month by
    month**, not merely at anniversaries.
    """
    left = pols_if_at(t, "AFT_DECR")
    return ((pols_if(t) - pols_death(t) - pols_release(t) - pols_transfer(t) - left)
            - (left - pols_maturity(t) - pols_if_at(t + 1, "BEF_NB")))


def check_pols_roll_fwd():
    """True when the in-force roll-forward closes in every projected month, from the whole
    of ``policy_count()`` in the plan's first month on the books.

    A plan opened with nobody has every flow 0 and closes in every month, so the first is
    asked for the count.  :mod:`~.PER_FR_S` meets such a plan in :func:`check_horizon`,
    which asks for a survivor to settle there; this model's does not.

    The tolerance is ``roll_fwd_tol`` of ``policy_count()``, the most plans the point ever
    holds, in force at the valuation date or opened after it, and at the least of one: on
    new business :mod:`~.PER_FR_S`'s ``pols_if_init`` is that count, and this model's is 0.
    It is struck in double, by ``float()`` of ``roll_fwd_tol``: one in single precision,
    times a count past single precision's largest number, would be an infinity.  No residual
    is within an infinite tolerance.  The frame is asked for first, which refuses a
    ``roll_fwd_tol`` that is no tolerance.
    """
    n = proj_len()
    tol = float(roll_fwd_tol) * max(policy_count(), 1.0)             # noqa: F821
    return bool(pols_if(t_entry()) == policy_count()
                and tol <= 1.7976931348623157e308
                and all(abs(check_pols_roll_fwd_resid(t)) <= tol for t in range(n)))


def rounding_pp(t):
    """The rounding a check in euros a plan allows month t.

    1e-12 of the largest amount the month's identities add up, the account before and after
    it, the *garantie plancher* base and the *versement*, and at the least the 1e-8 of
    :mod:`~.PER_FR_S`, which rounding alone exceeds on a plan large enough.  Each
    comparison takes the account first, so that a NaN stays one and fails the check that
    asks.
    """
    largest = max(abs(av_pp(t)), abs(av_pp_at(t, "BEF_REBAL")),
                  abs(death_floor_pp(t)), prem_to_av_pp(t))
    return max(1e-12 * largest, 1e-8)


def check_av_roll_fwd_resid(t):
    """The account value roll-forward residual in month t; zero everywhere.

    ``A(t) - [A-(t) + V_net - arb(t) + inv_income_pp(t) - mgmt_charge_pp(t)]``.

    This is a **conservation** statement, not the recursion restated: the switch does not
    appear in it, because a switch moves money between the two supports rather than into
    or out of the plan, and the only things that cross the boundary are the *versement*
    net of loading, the arbitrage charge, the return credited and the charge levied.  A
    switch that credits the destination without debiting the source, an arbitrage charge
    the two supports do not bear whole between them, or bear twice, or a management charge
    computed on a different balance from the one it is taken off, all break it — and all of
    them leave every printed number looking plausible.

    It closes month by month: the *versement*, the arbitrage charge and the management
    charge are simply zero in the months they do not fall.  And it holds the balance
    :func:`av_euro_pp` and :func:`av_uc_pp` take in one step to the ladder of
    :func:`av_pp_at`, which every term on the other side is read off.
    """
    built = (av_pp_at(t, "BEF_REBAL") + prem_to_av_pp(t)
             - arbitrage_charge_pp(t)
             + inv_income_pp(t) - mgmt_charge_pp(t))
    return av_pp(t) - built


def check_av_roll_fwd():
    """True when the account value roll-forward closes in every projected month, to
    :func:`rounding_pp`.

    No residual is within an infinite tolerance.  The bound that says so is met by the
    tolerance as a double, ``float()`` of it: beside a number in single precision numpy
    casts the bound itself to an infinity, which an infinite one is not past.
    """
    return bool(all(
        abs(check_av_roll_fwd_resid(t)) <= float(rounding_pp(t)) <= 1.7976931348623157e308
        for t in range(proj_len())))


def check_floor_identity_resid(t):
    """The *garantie plancher* identity residual in month t; zero everywhere.

    ``[A(t) - g(t)] - [A-(t) - g-(t)] - [inv_income_pp(t) - arb(t) - mgmt_charge_pp(t)]``:
    the gap between the account value and the guarantee base widens by the return credited
    less the charges taken, and by nothing else, because the *versement* net of loading
    enters both sides.

    It is **zero by construction** given the recursion in :func:`death_floor_pp` — and
    that is the point of writing it out.  What it catches is the *wrong* recursion: a base
    accumulated at gross ``V`` rather than ``V_net``, one that a charge comes off, the
    arbitrage charge or the management charge, and one that a return is added to.  Each of
    those breaks the identity in the first month in which it is wrong.

    It closes month by month on the monthly grid, whenever the charges fall: the base takes
    none, so nothing here holds their timing or their amount.  That what leaves the account
    is the charge published, and no more, is :func:`check_av_roll_fwd`'s to say.
    """
    return ((av_pp(t) - death_floor_pp(t))
            - (av_pp_at(t, "BEF_REBAL") - death_floor_pp_at(t, "BEF_REBAL"))
            - (inv_income_pp(t) - arbitrage_charge_pp(t) - mgmt_charge_pp(t)))


def check_floor_identity():
    """True when the *garantie plancher* identity closes in every projected month, to
    :func:`rounding_pp`.

    From the valuation date on, whatever the opening gap: the return credited before it and
    the charges taken are in the balances and not in the base, which is what the two opening
    amounts say apart.  No residual is within an infinite tolerance, met as a double
    (:func:`check_av_roll_fwd`).
    """
    return bool(all(
        abs(check_floor_identity_resid(t)) <= float(rounding_pp(t)) <= (
            1.7976931348623157e308) for t in range(proj_len())))


def check_euro_share_min_resid(t):
    """The regulatory de-risking minimum residual at the BOM of month t.

    ``av_euro_pp_at(t, "BOM") - a(t) av_pp_at(t, "BOM")``.  In a **rebalancing month** it
    must be at or above :func:`euro_share_min_bound`: the grid is a minimum, and taking
    the arbitrage charge from the source — the UC bucket — is what keeps the
    post-rebalancing share at or just above it.  Taking the charge from the destination
    instead would leave it under, by ``(1 - a) arb``, at every band crossing.

    Note where it is measured, which the monthly grid makes sharper rather than softer.
    The minimum binds at the **rebalancing date**, not continuously; between dates the mix
    drifts with relative performance, and on this grid there are **eleven months** of that
    drift rather than an instant.  In those eleven months the residual is **negative by
    construction** — the UC bucket outgrows the euro one — so this residual is a
    compliance statement only in the months :func:`is_plan_boy` marks, and
    :func:`check_euro_share_min` iterates over exactly those.  The anchor cell is at
    70.00% euro after the rebalancing that opens its last plan year, month 132, and 69.67%
    at the anniversary, month 143.
    """
    return av_euro_pp_at(t, "BOM") - alloc_euro(t) * av_pp_at(t, "BOM")


def euro_share_min_bound(t):
    """The lowest residual the source-charging convention permits in month t.

    Zero on a de-risking switch, where the UC bucket is the source and the euro
    destination receives the switch in full.  Where the units cannot bear the whole charge
    the euro support bears the rest, and is then the whole account.  On a **reverse** switch
    the euro support is itself the source, so the charge comes out of the balance being
    measured and the share lands ``(1 - a) arb`` below the minimum — a gap the technical
    notes leave open, because they ask both for a symmetric formula and for a share at or
    above the line and the two cannot both hold in that direction.  Where the euro support
    cannot bear the whole charge it is left at 0, and is short of the minimum by less than
    that, by ``a`` times what the account then holds.

    Zero in every non-rebalancing month too, where ``switch_pp(t)`` is nil; those months
    are not measured at all.
    """
    if switch_pp(t) >= 0.0:
        return 0.0
    return -(1.0 - alloc_euro(t)) * arbitrage_charge_pp(t)


def check_euro_share_min():
    """True when the post-rebalancing euro share meets the grid minimum at every date.

    Measured in the **rebalancing months only**, ``is_plan_boy(t)``, because that is where
    the minimum binds.  On a monthly grid that restriction is load-bearing rather than
    cosmetic: between rebalancing dates the mix drifts with relative performance and the
    residual is negative by construction in eleven months of twelve — the anchor cell
    drifts from 70.0006% to 69.67% over the twelve months of its last plan year — so a
    check looping over the whole frame fails on every model point while nothing is wrong.
    Re-imposing the target every month would invent a rebalancing frequency the contract
    does not have.

    Measured against :func:`euro_share_min_bound` rather than against zero, so that
    the check states what the source-charging convention actually guarantees in each
    direction.  It still catches the pitfall it exists for: charging the **destination**
    on a de-risking switch puts the residual at ``-(1 - a) arb`` where the bound is zero,
    and fails here at the first band crossing.  Within :func:`rounding_pp`, and within no
    infinite one, met as a double (:func:`check_av_roll_fwd`).  A plan in its last plan year
    with no rebalancing left to come has none to hold: the last was made before the
    valuation date.
    """
    return bool(all(
        check_euro_share_min_resid(t) >= euro_share_min_bound(t) - rounding_pp(t)
        and float(rounding_pp(t)) <= 1.7976931348623157e308
        for t in range(proj_len()) if is_plan_boy(t)))


def check_glide_path_closes():
    """True when the glide path's two shares add to one in every plan year read.

    An input check rather than a model check.  ``alloc_uc`` reads the file's own
    ``uc_share`` column instead of computing ``1 - euro_share``, so a grid whose rows do
    not close would silently invest a fraction of each *versement* nowhere, or twice.

    Read at the rebalancing months, which is where the shares are used and where every
    distinct row of the grid a projection touches is read exactly once; the other eleven
    months of each plan year return the same row.
    """
    return bool(all(abs(alloc_euro(t) + alloc_uc(t) - 1.0) <= 1e-12
                    for t in range(proj_len()) if is_plan_boy(t)))


def check_commutation_identity():
    """True when the commutation returns the converted capital less the charge.

    ``commuted = rente_net a_x = annuity_cap (1 - c_arr)``.  Zero by construction while
    the commutation and the conversion use the same ``a_x`` — which is exactly what it
    is asserting.  Commuting on a *different* basis from the conversion, or at a book
    value, manufactures a gain or a loss out of nothing, and this is the line that would
    catch it.  On a cell that pays the annuity nothing is commuted and the whole of the
    converted capital is handed over; on one that commutes none of it is, which
    :mod:`~.PER_FR_S`'s check does not ask; and on one that converts nothing both are nil.

    To 1e-12 of the amount, and at the least the 1e-8 of :mod:`~.PER_FR_S`.  An infinite
    tolerance, met as a double (:func:`check_av_roll_fwd`), passes nothing, and a NaN
    neither branch.
    """
    if not is_commuted():
        return bool(commuted_pp() == 0.0
                    and annuity_conversion_pp() == annuity_cap_pp())
    target = annuity_cap_pp() * (1.0 - arrear_charge_rate)           # noqa: F821
    tol = max(1e-12 * target, 1e-8)
    return bool(annuity_conversion_pp() == 0.0
                and abs(commuted_pp() - target) <= float(tol) <= 1.7976931348623157e308)


def check_horizon():
    """True when the projection stops at the declared horizon.

    No *versement* arrives after settlement, ``years_to_horizon`` does not go negative and
    nobody is left in force, all probed at ``t = proj_len()``, one month past the frame; and
    the maturity count is nil in every **month** but the last, ``t = proj_len() - 1``, the
    horizon anniversary, where it is every survivor of that month.  A plan run past its own
    horizon keeps compounding a balance that has already been paid out, and every number
    after the horizon then looks like a projection rather than like the error it is.

    Of the survivors, however many: :mod:`~.PER_FR_S` asks for more than none, which a
    mortality of 1 does not leave, and fails there on a projection that stops where it
    should.  A NaN count is no count of survivors, and fails.
    """
    n = proj_len()
    if premium_pp(n) != 0.0 or years_to_horizon(n) != 0 or pols_if(n) != 0.0:
        return False
    if not all(pols_maturity(t) == 0.0 for t in range(n - 1)):
        return False
    return bool(pols_maturity(n - 1) == pols_if_at(n - 1, "AFT_DECR"))


def result_cf():
    """Result table of cash flows, one row per **month** ``t = 0 … proj_len() - 1``.

    Row 0 is the valuation month for every model point, so the frames of a block line up and
    sum row by row, and a plan opened after the valuation date has zeros in every column
    until the month it is opened in, the money it will bring among them.

    ``pols_if`` is the in force at the **start** of the month, which is the weight the
    flows on that same row carry: dividing a flow by the row's ``pols_if`` returns a
    per-policy amount for the same period.  The end-of-month count the technical notes
    call ``l(t)`` is ``pols_if_at(t, "AFT_DECR")``, published in :func:`result_state` as
    ``pols_if_eoy``.

    ``av_pp`` is published beside them because it is what every benefit is measured
    against — but it is a **per policy** state variable, not a cash flow, and it is not
    part of ``net_cf``.  Multiplying it by ``pols_if`` and comparing that to a claims
    column is the mistake this layout is arranged to make visible.

    :func:`result_cf_annual` sums this frame into projection years.  The columns are
    :mod:`~.PER_FR_S`'s.
    """
    ts = list(range(proj_len()))                                     # t = 0 .. T - 1
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "premiums": [premiums(t) for t in ts],
            "claims_death": [claims(t, "DEATH") for t in ts],
            "claims_early_release": [claims(t, "EARLY_RELEASE") for t in ts],
            "claims_transfer": [claims(t, "TRANSFER") for t in ts],
            "claims_maturity": [claims(t, "MATURITY") for t in ts],
            "annuity_conversion": [annuity_conversion(t) for t in ts],
            "expenses": [expenses(t) for t in ts],
            "liability_cf": [liability_cf(t) for t in ts],
            "net_cf": [net_cf(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_cf_annual():
    """:func:`result_cf` summed into **projection years**, indexed by ``t_year``.

    The frame **regrouped, never a second projection**.  ``t_year`` is the 0-based
    projection year, ``t // 12``, counted from the valuation date for every point alike, so
    the rows of a block are the same twelve months each and sum row by row.  On a plan
    valued on its anniversary a projection year is a plan year, and this is
    :mod:`~.PER_FR_S`'s table, to lay beside an annual-step model.  On one valued between
    two anniversaries it holds the end of one plan year and the start of the next, and the
    last row is short, the horizon falling inside it.  It is not the plan's own year either
    way: that label is :func:`plan_year`, ahead by the years the plan has been in force.

    Each column is aggregated the way its own meaning requires:

    * every **cash flow** column is the total of its months;
    * ``pols_if`` is ``.first()``, the count at the **start** of the projection year,
      ``pols_if(12 t_year)``, which is nil in the year a plan is opened in where that is not
      its first month;
    * ``av_pp`` is ``.last()``, the balance at its **end**, ``av_pp(12 t_year + 11)`` or, in
      the last, the balance settled.  Summing a state variable over twelve months would be
      meaningless.

    On a plan valued on its anniversary, of the eleven columns ``pols_if``, ``av_pp``,
    ``premiums``, ``claims_maturity`` and ``annuity_conversion`` are what an annual step
    carries exactly.  The other claims columns and ``expenses`` are not, and are not meant
    to be: claims fall at the end of the month of exit, on the balance held then less the
    year's management charge to date, and the maintenance expense is borne by the in force
    of each month rather than of the plan-year start.  ``liability_cf`` and ``net_cf``
    follow them.  That gap is the point of the finer grid.
    """
    df = result_cf()
    years = pd.Index([t // 12 for t in df.index], name="t_year")     # noqa: F821
    out = df.drop(columns=["pols_if", "av_pp"]).groupby(years).sum()
    out.insert(0, "av_pp", df["av_pp"].groupby(years).last())
    out.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return out


def result_state():
    """The glide path and the two supports, one row per month ``t = 0 … proj_len() - 1``.

    Years to horizon, the target euro share, the *versement* net of loading, the switch,
    the arbitrage charge, the two support balances, the account value, the *garantie
    plancher* base and the in force.  Every column is **per policy** except
    ``pols_if_eoy``.

    Read month by month it shows the shape of the product on the finer grid: six of its ten
    columns move in the month that opens a plan year and nowhere else, the *garantie
    plancher* base among them, and the balances and the count move every month.  Those
    months are the plan's own, wherever on the frame they fall, and every column is 0 before
    the plan is opened.  :func:`result_state_annual` is the plan-year view of the same
    frame, and it is that one that reproduces the technical notes' worked-example table.

    ``pols_if_eoy`` is the notes' ``l(t)``, the count the month **ends** with, and it is
    named so rather than ``pols_if`` so that it cannot be confused with the
    start-of-period exposure :func:`result_cf` publishes under the house name.  The two
    are one period apart: ``result_state()["pols_if_eoy"].loc[t]`` equals
    ``result_cf()["pols_if"].loc[t + 1]``, but in the month before a plan is opened.
    """
    ts = list(range(proj_len()))                                     # t = 0 .. T - 1
    return pd.DataFrame(                                             # noqa: F821
        {
            "years_to_horizon": [years_to_horizon(t) for t in ts],
            "alloc_euro": [alloc_euro(t) for t in ts],
            "prem_to_av_pp": [prem_to_av_pp(t) for t in ts],
            "switch_pp": [switch_pp(t) for t in ts],
            "arbitrage_charge_pp": [arbitrage_charge_pp(t) for t in ts],
            "av_euro_pp": [av_euro_pp(t) for t in ts],
            "av_uc_pp": [av_uc_pp(t) for t in ts],
            "av_pp": [av_pp(t) for t in ts],
            "death_floor_pp": [death_floor_pp(t) for t in ts],
            "pols_if_eoy": [pols_if_at(t, "AFT_DECR") for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


def result_state_annual():
    """The technical notes' worked-example table: :func:`result_state` on the plan year.

    One row per **plan year that starts on the frame**, ``t_year = 0 … proj_years() - 1``,
    with the same ten columns.  It is **not** a sum — a glide-path share and an account
    balance do not add — it is the monthly frame read at the two months of the plan year
    where each of its columns is determined:

    * ``years_to_horizon``, ``alloc_euro``, ``prem_to_av_pp``, ``switch_pp`` and
      ``arbitrage_charge_pp`` at the **rebalancing month**, which is the only month of the
      year in which the last three are non-zero;
    * ``av_euro_pp``, ``av_uc_pp``, ``av_pp``, ``death_floor_pp`` and ``pols_if_eoy`` at
      the **anniversary month**, eleven months on, after the management charge and that
      month's decrements.

    On a plan valued on its anniversary the first is ``t = 0``, and the rows are
    :mod:`~.PER_FR_S`'s ``12 t_year`` and ``12 t_year + 11``, the notes' own table.  On one
    valued between two anniversaries the plan year under way was opened, rebalanced and paid
    into before ``t = 0``: it has no row, and its last months, the charge that closes it
    among them, are in :func:`result_state` alone.  So a plan in its last eleven months has
    a table of no rows.  A plan yet to be opened has none for the months before.  The rows
    are the plan's own years, and those of two points are not the same months.
    """
    years = list(range(proj_years()))
    first = t_entry() + (12 - duration_mth(t_entry()) % 12) % 12
    bom = [first + 12 * y for y in years]            # the rebalancing month
    eom = [first + 12 * y + 11 for y in years]       # the anniversary month
    return pd.DataFrame(                                             # noqa: F821
        {
            "years_to_horizon": [years_to_horizon(t) for t in bom],
            "alloc_euro": [alloc_euro(t) for t in bom],
            "prem_to_av_pp": [prem_to_av_pp(t) for t in bom],
            "switch_pp": [switch_pp(t) for t in bom],
            "arbitrage_charge_pp": [arbitrage_charge_pp(t) for t in bom],
            "av_euro_pp": [av_euro_pp(t) for t in eom],
            "av_uc_pp": [av_uc_pp(t) for t in eom],
            "av_pp": [av_pp(t) for t in eom],
            "death_floor_pp": [death_floor_pp(t) for t in eom],
            "pols_if_eoy": [pols_if_at(t, "AFT_DECR") for t in eom],
        },
        index=pd.Index(years, name="t_year"),                        # noqa: F821
    )


def result_settlement():
    """The settlement at the horizon, as a Series of per-policy amounts.

    The notes' second worked-example table: the balance settled, the capital leg, the
    capital converted, the gross and net *rente*, its monthly equivalent, the commutation
    test and its outcome, and the two mutually exclusive ways the annuity leg leaves —
    ``commuted_pp`` if the test passes and ``annuity_conversion_pp`` if it does not.

    Everything here is read at the **last projected month**, ``t_last = proj_len() - 1``
    — the horizon anniversary.  Every value in it is the annual-step model's, to floating
    point: the settlement is a contractual event on a date the finer grid does not move.
    """
    t_last = proj_len() - 1
    return pd.Series(                                                # noqa: F821
        {
            "av_pp": av_pp(t_last),
            "annuity_factor": annuity_factor(),
            "annuity_share": annuity_share(),
            "capital_leg_pp": capital_leg_pp(),
            "capital_instalment_pp": capital_instalment_pp(),
            "annuity_cap_pp": annuity_cap_pp(),
            "rente_gross_pp": rente_gross_pp(),
            "rente_net_pp": rente_net_pp(),
            "rente_net_mth": rente_net_pp() / payment_mths,          # noqa: F821
            "is_commuted": float(is_commuted()),
            "commuted_pp": commuted_pp(),
            "annuity_conversion_pp": annuity_conversion_pp(),
            "death_floor_pp": death_floor_pp(t_last),
            "pols_if_eoy": pols_if_at(t_last, "AFT_DECR"),
        },
        name="settlement",
    )


def result_pols():
    """Result table of policy counts, and of what an exit is paid, one row per month.

    The same rows as :func:`result_cf`, ``t = 0 … proj_len() - 1``.  First the counts
    :func:`result_cf` weights its rows by, and how they move, as
    ``basiclife.BasicTerm_SE``'s ``result_pols`` sets them out: ``pols_if``, the count of
    month t; ``pols_new_biz``, the part of it opened in month t; the month's deaths, early
    releases and transfers out, in their order; and the survivors the last month settles.
    Row by row, ``pols_if`` at ``t + 1`` is ``pols_if`` less those four, plus the new
    business of month ``t + 1``.  Then, per policy, what each of the three exits is paid at
    the end of the month and the management charge it has borne, which no cash flow shows,
    :func:`mgmt_charge_exit_pp`.  Every column is 0 before the plan is opened.
    """
    ts = list(range(proj_len()))                                     # t = 0 .. T - 1
    return pd.DataFrame(                                             # noqa: F821
        {
            "pols_if": [pols_if(t) for t in ts],
            "pols_new_biz": [pols_new_biz(t) for t in ts],
            "pols_death": [pols_death(t) for t in ts],
            "pols_release": [pols_release(t) for t in ts],
            "pols_transfer": [pols_transfer(t) for t in ts],
            "pols_maturity": [pols_maturity(t) for t in ts],
            "claim_pp_death": [claim_pp(t, "DEATH") for t in ts],
            "claim_pp_early_release": [claim_pp(t, "EARLY_RELEASE") for t in ts],
            "claim_pp_transfer": [claim_pp(t, "TRANSFER") for t in ts],
            "mgmt_charge_exit_pp": [mgmt_charge_exit_pp(t) for t in ts],
        },
        index=pd.Index(ts, name="t"),                                # noqa: F821
    )


# ---------------------------------------------------------------------------
# References

data = ("Interface", ("..", "Data"), "auto")

point_id = 1

issue_age_min = 18

retirement_age_max = 80

proj_len_max = 744

omega_age = 120.0

mort_be_factor = 0.85

load_rate = 0.025

charge_euro = 0.007

charge_uc = 0.007

arb_rate = 0.003

arrear_charge_rate = 0.015

return_euro = 0.0338

return_uc = 0.05

transfer_indemnity = 0.01

transfer_indemnity_years = 5.0

floor_cease_age = 70.0

death_floor_cap = 762245.0

commute_threshold_mth = 110.0

payment_mths = 12.0

expense_maint = 30.0

inflation_rate = 0.018

roll_fwd_tol = 1e-10

pd = ("Module", "pandas")
