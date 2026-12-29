# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the French assurance temporaire décès.

:mod:`~.TD_FR_SEC` projects the policy :mod:`~.TD_FR_S` projects — a French standalone
term death cover, *capital décès* on death from any cause, with *perte totale et
irréversible d'autonomie* (PTIA) accelerating the same capital, and **no tail state of any
kind**: cover ceases at the *échéance* following ``cover_end_age``, nothing is payable
there, and there is no maturity value, no renewal option and no conversion — from a
**valuation date** rather than from issue. A model point may be a policy already in force
at that date, in any month of its policy year, one issued at it, or one to be issued in the
ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart of
``products/temporaire_deces/technical-notes.md``, and
``products/temporaire_deces/model-sec.md`` explains what running in force changes.

Two things make this the French model rather than a translated UK one, in force as at issue.

**The cotisation rises with attained age.** The default premium form is
``revisable``: the cotisation is recomputed at *every* annual renewal from the tariff
rate at the new *différence de millésime* age. So a policy valued between two renewals
always has one cotisation, the year under way's, that was struck before the valuation date
and that no assumption of today decides; it is a column of the model point, and the renewals
from the valuation date on are struck at today's card. The level alternative, ``constante``,
is carried as a model point column, derived by actuarial equivalence at issue and held from
there.

**There is no cash value anywhere.** Art. L. 132-23 of the Code des assurances forbids
both *rachat* and *réduction* on a temporaire décès, so the model has no account value,
no surrender cells and no paid-up state, a policy in force brings no balance with it, and
``claims_lapse(t)`` is structurally zero at every ``t``.

**PTIA is an acceleration, not an addition.** A life that leaves through the PTIA
decrement is gone from ``pols_if`` and can never generate a death claim; the two rates
are *dependent* rates in one two-decrement table and are therefore additive. PTIA cover
also stops earlier than death cover, at ``ptia_end_age``, as a hard gate on the attained
age rather than a taper, so a policy in force needs no state to say whether it has.
``check_decrement_closure()`` and ``check_ptia_gate()`` assert both, on every model point.

**Spaces.** The model contains two:

:mod:`~.TD_FR_SEC.Data`
    Reads the five assumption CSVs it shares with :mod:`~.TD_FR_S` and its own model point
    table, and holds their filename References. It takes no parameters, so each file is
    read **once per model**. It checks each table before a value of it is read, and hands
    the projection what the files hold as numpy vectors and arrays of numbers, one element
    per model point or per key.

:mod:`~.TD_FR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in the
    ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace
    projecting the table's first row, model point 1, and its ``point_id()`` is that label.
    It reaches the inputs through its ``data`` Reference, which resolves to the single
    :mod:`~.TD_FR_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized,
every ``Projection[N]`` is a separate ItemSpace with its own cells cache; readers
placed there would re-read every file for every policy. In ``Data`` they are evaluated
once, however many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run
time rather than stored inside the model. The model folder itself holds no data, so
the model and its inputs must travel together.

**Compiled.** The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cells, and ``spec_sec.py``, the length of each cells' cache.
``Projection``'s cells read every model point attribute a projection cells uses as a C
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers; a
timing or a kind is an int code; a text column is decoded into the number a formula branches
on or reads a table by; and every cells but the three reports, ``model_point`` and nine
label accessors returns a C ``bint``, ``long long`` or ``double``, the four checks among
them, cached as a single value or in a C array sized from the contract. modelx reads and
runs the same formulas, and computes the same numbers.
``products/temporaire_deces/model-sec.md`` says how to compile and run it, and what the
compiled model does not do as modelx does. First among these, it clears no cache when a
Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on two clocks. ``t`` counts months from the valuation
date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month
for every model point, however old the policy, and the frame runs
``t = 0, 1, ..., proj_len() - 1``, where ``proj_len()`` counts the months from the valuation
date to the end of cover. ``duration_mth(t)`` counts the months the policy has been in
force, ``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and
the contract runs on it. A monthly grid is not a monthly product: everything *contractual*
here is annual — the one-year risk renewed by *tacite reconduction* and repriced at each
renewal, the benefit schedule, the art. L. 132-7 suicide year, the first-year commission
rate, the ``constante`` equivalence — and the model keeps all of it on the policy
anniversary, whichever ``t`` it falls on: ``duration(t) = duration_mth(t) // 12`` is the
completed policy years, ``policy_year(t) = duration(t) + 1`` the contractual 1-based label,
and the attained age ``issue_age() + duration(t)``. Expense inflation alone runs on ``t``,
stepping on each anniversary of the valuation date, so the maintenance charge is in the
euros of that date; acquisition is charged per policy issued, in the issue month,
uninflated. On a point issued at ``t = 0`` the two clocks coincide, and the model computes
what :mod:`~.TD_FR_S` computes, except that ``pols_if_init()`` is the count already in force
at the valuation date, 0 for such a point, whose policies enter as new business at
``t = 0``.

The cotisation instalment, maintenance expense and commission fall at the beginning of the
month; death and PTIA claims and their claim expense at the end of the month of claim;
lapses at the end, on the survivors of both insured decrements. ``mort_rate(t)``,
``ptia_rate(t)`` and ``lapse_rate(t)`` are the **annual** rates of the policy year
containing month ``t`` — the vectors the technical notes tabulate — and
``mort_rate_mth(t)``, ``ptia_rate_mth(t)`` and ``lapse_rate_mth(t)`` are the monthly rates
actually applied, at ``1 - (1 - r)^(1/12)``, the death and PTIA rates converted as their sum
and split back in their own proportion, so that the in-force at every policy anniversary is
what an annual-step model would carry.

**In force.** A point in force carries, beside its count, what :mod:`~.TD_FR_S` carries into
the month it is valued at, measured at the valuation instant, before month 0's own event:
the share of the issued cohort that has lapsed, then and, looking back, at the anniversary
that opened its policy year, and the share still in force; the re-ratings given since issue
that the file of the rate card does not hold; the annual cotisation of the policy year under
way, and, mid-year, of the year before it; the cotisations collected since issue, which a
death inside the *délai d'attente* returns; and on the ``constante`` form the level
cotisation struck at issue. Each is history, which no assumption changed at the valuation
date reaches back to, where :mod:`~.TD_FR_S` rebuilds it from issue at the assumptions of
today. An anniversary at the valuation date is month 0's own event, repriced on today's
card.

**What is sourced and what is not.** The contractual mechanics are sourced: the
attained-age revision rule and the published rate grid, PTIA as an acceleration whose
payment ends the contract, PTIA cessation before death cessation, premium cessation on
death and on PTIA, the first-year suicide void, the absence of any surrender or
reduced-paid-up value, the product's limits on entry and cover ages, and the fractionation
loadings with their *frais d'échéance*. Every behavioural and experience assumption is a
standardization: no French insurer publishes a mortality table, a PTIA incidence rate, an
expense loading, a commission scale or a lapse rate for this product, and the homologated
TH 00-02 / TF 00-02 tables are annexed to an *arrêté* and are cited by name rather than
redistributed here. **This model is a mechanics demonstration, not a pricing or reserving
result.** Replace the decrement and expense tables with company data before drawing any
conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.TD_FR_S` and its
model point table, and the tests regenerate it and compare, so no row is typed by hand.
Points 1 to 12 are the twins of :mod:`~.TD_FR_S`'s twelve points, issued at the valuation
date; model point 1 is the anchor cell of the worked example in the technical notes. Points
13 to 18 are S points restated in force, each opened with the state S carries into its
month: the anchor cell mid-year at 54 and in its last covered month, the ``constante`` point
on its fifth anniversary, the monthly payer mid-year at 30, the *délai d'attente* point six
months into its window, and the quarterly payer at 90, its PTIA cover already closed. Point
19 is the *délai d'attente* point issued 13 months after the valuation date. Points 20 and
21 are restated from S run under a tariff drift of 2 %, so that a card already re-rated is
among the rows.

**Verification.** On the twelve twins issued at the valuation date every cells this model
shares with :mod:`~.TD_FR_S` agrees with it at every argument the S model evaluates in its
sweep, ``pols_if_init``, ``model_point`` and ``result_pols``, which gains a column,
excepted, so the worked example ``tests/test_temporaire_deces_fr.py`` asserts holds here
too, with no number restated. ``tests/test_temporaire_deces_fr_sec.py`` splices: an S point
restated in force at month ``d`` continues the S projection from ``d`` on, cells by cells,
at months about the instalments, the renewals, the step of the card at age 60, the PTIA
gate, the lapse ratio's crossing and the final year, with every switch that ships off
switched on. A point issued ``k`` months late is the S projection ``k`` months on. And the
product written out month by month, in the tests alone, agrees with the model on points in
force when each assumption in turn, and all of them at once, changes at the valuation date.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/temporaire_deces/TD_FR_SEC")
    >>> model.Projection[12].result_cf()      # model point 13: the anchor cell in force
    >>> model.Projection[12].result_pols()    # 54 months
"""

from modelx.serialize.jsonvalues import *

_name = "TD_FR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
