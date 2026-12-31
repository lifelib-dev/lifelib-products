# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the French PER individuel assurantiel.

:mod:`~.PER_FR_SEC` projects the plan :mod:`~.PER_FR_S` projects — the composite *plan
d'épargne retraite* of ``products/per_assurance/technical-notes.md``, a *fonds en euros*
support and a *unités de compte* bucket run on the *gestion pilotée par horizon* glide path
to a declared retirement age, with a *garantie plancher* death floor and a settlement split
between *capital* and *rente viagère* — from a **valuation date** in any month. A model
point may be a plan already in force at that date, wherever in its plan year, one opened at
it, or one to be opened in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way.
``products/per_assurance/model-sec.md`` explains what running in force changes.

**Accumulation with a two-way exit.** That sentence is the product. The plan is
**blocked** until the L. 224-1 maturity, so there is no surrender right and no
``lapse_rate`` anywhere in this model. What leaves the book instead are two distinct
statutory exits, and they are not the same thing: a *déblocage anticipé* under one of the
seven L. 224-4 cases, which pays the **whole** account value and bears no charge of its
own, and a **transfer out** to another PER, which pays a transfer value net of a 1%
indemnity for the first five years from the first *versement*. Either of them, and a death,
also bears the year's management charge to date where it closes the plan before the
anniversary the charge falls on. Modelling either exit as a lapse, or both with one
decrement, attaches the wrong payment formula to half the exits.

**Spaces.** The model contains two:

:mod:`~.PER_FR_SEC.Data`
    Reads the four assumption CSVs it shares with :mod:`~.PER_FR_S` and its own model point
    table, and holds their filename References. It takes no parameters, so each file is read
    **once per model**. It checks each table before a value of it is read.

:mod:`~.PER_FR_SEC.Projection`
    The by-policy projection, parameterized by ``point_id``: ``Projection[1]`` is an
    ItemSpace projecting model point 1. It reaches the input tables through its ``data``
    Reference, which resolves to the single :mod:`~.PER_FR_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy. In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together.

**The glide path is an input table, not a formula.** ``allocation_grid.csv`` is keyed by
(*allocation_profile*, *years_to_horizon*) and gives the target euro share, so the four
regulatory profiles, and any insurer ladder finer than the four regulatory bands, are a
table edit rather than a code change. That is the product's dominant financial lever and
it is the one thing a reader of this model will want to change first.

**Projection basis.** Monthly steps, on two clocks. ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the plan, and the frame is ``t = 0, 1, …, proj_len() -
1``, where ``proj_len() = 12 x (retirement_age - age_at_entry) - duration_mth_init()``
counts the months to the plan anniversary at which the holder reaches the declared age.
``duration_mth(t)`` counts the plan's own months, since the first *versement*:
``duration_mth_init() + t``, from the model point's ``duration_mth`` at ``t = 0``.
Everything contractual about the plan is annual and runs on that second clock:
``duration(t) = duration_mth(t) // 12`` are the completed *ancienneté* years, ``plan_year(t)
= duration(t) + 1`` the 1-based label the *ancienneté* schedules are written in, ``age(t) =
age_at_entry() + duration(t)`` the attained age, which steps at the plan anniversary, and
``years_to_horizon(t) = retirement_age() - age(t)`` the key into the glide path.

The annual events land whole on their own month of the plan year, and there are two such
months rather than one. In the month that **opens** a plan year, ``duration_mth(t) % 12 ==
0``, the *versement* arrives and the balance is rebalanced to the glide-path target. In the
month that **closes** it, ``duration_mth(t) % 12 == 11``, the management charge is taken on
the post-crediting balance — and at ``t = proj_len() - 1``, the horizon anniversary, the
survivors settle. Every month in between, investment return is credited to both supports
and the decrements death, early release and transfer out fall at the end, in that order. On
``t`` run only the credit, a flat annual rate earned a month at a time, the inflation of the
maintenance expense, which is in the euros of the valuation date, and the projection years
``result_cf_annual()`` sums the frame by.

Decrements and returns follow suit in two speeds. ``mort_rate(t)``,
``early_release_rate(t)`` and ``transfer_out_rate(t)`` are the **annual** rates of the
plan year containing month ``t`` — the vectors the technical notes tabulate — and
``mort_rate_mth(t)``, ``early_release_rate_mth(t)`` and ``transfer_out_rate_mth(t)`` are
the monthly rates actually applied, ``1 - (1 - q)^(1/12)``; the two credited returns take
the same treatment in interest form, ``(1 + r)^(1/12) - 1``. The management charge is the
documented exception: it is **not** spread, being a contractual event on a date, and falls
whole in the plan's anniversary month. A plan that closes before that month bears its part
of it as it leaves, the plan months gone by over twelve.

On a plan opened at ``t = 0`` the two clocks coincide, and the model computes what
:mod:`~.PER_FR_S` computes, except that ``pols_if_init()`` is the count already in force at
the valuation date, 0 for such a plan, which enters as new business at ``t = 0``. On one
valued on a plan anniversary, which :mod:`~.PER_FR_S` projects too, they turn together, and
every number is again :mod:`~.PER_FR_S`'s.

**In force.** A plan in force carries, beside its count, the three amounts
:mod:`~.PER_FR_S` carries into the month it is valued at: the balances of the two supports
and the *garantie plancher* base, measured at the valuation instant, before month 0's own
rebalancing and *versement* and after the charge of a plan year that closed the month
before. They are history: the base is every *versement* net of the loading it bore less
every benefit paid since, which no Reference of today gives back. On a plan not yet in force
the same three are the money it is opened with, a transfer from another plan, which is no
*versement*.

**What is sourced and what is not.** The mechanics are sourced: the *blocage* and the
seven early-release cases, the 1%/five-year transfer indemnity, the 0% maximum technical
rate, the regulatory de-risking grid, the *garantie plancher* at *versements* net of their
loading, the management charge falling on a plan that closes during the year, death closing
the plan, the exit menu and the compartment-3 annuity-only rule, the €110 monthly
commutation threshold, and the least age a plan is opened at. Every **rate** is a
standardization: the charge levels are contractual *maxima* rather than levels, no insurer
publishes an annuity rate card, TH 00-02 / TF 00-02 and TGH05 / TGF05 are cited but not
shipped, and no public French experience exists for PER early-release, transfer or
annuitisation behaviour. **This model is a mechanics demonstration, not a pricing or
reserving result.**

**Where the annuity goes.** A liquidating plan that does not commute hands
``annuity_conversion`` to ``Rente_FR_S``, and the annuity's own reserve, its 0.80% p.a.
charge, reversion, *annuités garanties* and revaluation are specified in
``products/rente_viagere/technical-notes.md``. This model commutes to a stated amount and
records what it hands over; it does not re-implement the payout chassis.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.PER_FR_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 12 are the twins of :mod:`~.PER_FR_S`'s twelve points: nine in force, one to
twelve whole years, model point 1 the anchor cell of the worked example in the technical
notes, and points 3, 11 and 12 opened at the valuation date on money transferred in. Points
13 to 24 are S points restated in force, each opened with the state S carries into its
month and each between two plan anniversaries: the anchor cell in the last month before its
euro share steps from 20% to 50%, and a month after that step; the compartment-3 plan on
two supports; a plan five months old; one in the last month of its transfer indemnity, and
past it; one whose annuity is not commuted, in its last band; one in its last plan year,
with no rebalancing to come; the plan that runs to 70 in the last month of its *garantie
plancher*, and past it; the plan whose floor bites; and the plan without a floor or a
*versement*. Point 25 is model point 3 opened 15 months after the valuation date.

**Verification.** On the twelve twins every cells this model shares with :mod:`~.PER_FR_S`
agrees with it bit for bit, at every argument the S model evaluates in its sweep, but
``model_point``, ``pols_if_init`` and the plan months, so the worked example
``tests/test_per_assurance_fr.py`` asserts holds here too, with no number restated. A twin
cannot tell one clock from the other, since S's points are whole years old, so
``tests/test_per_assurance_fr_sec.py`` splices: an S point restated in force at month ``d``
continues the S projection from ``d`` on, cells by cells, in the months about each plan
anniversary, each step of the glide path, the end of the transfer indemnity, the cessation
of the floor and the horizon, and in the full grid at every month. A plan opened ``k``
months late is the S projection ``k`` months on. And the product written out month by
month, in the tests alone, agrees with the model on plans in force when each assumption in
turn, and all of them at once, changes at the valuation date.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/per_assurance/PER_FR_SEC")
    >>> model.Projection[13].result_cf()      # the anchor cell in its 108th month
    >>> model.Projection[13].result_pols()
"""

from modelx.serialize.jsonvalues import *

_name = "PER_FR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
