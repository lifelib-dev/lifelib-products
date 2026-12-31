# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for French assurance emprunteur (ADE).

:mod:`~.ADE_FR_SEC` projects the contract :mod:`~.ADE_FR_S` projects — *assurance des
emprunteurs*, the death, PTIA, ITT and IPT cover a French borrower buys alongside a
mortgage, for **one insured head on one fixed-rate amortising loan** — from a **valuation
date** rather than from adhesion. A model point may be a contract already in force at that
date, in any month of its policy year and with the claims it has in payment, one issued at
it, or one to be issued in the ten years after it, as in lifelib's
``basiclife/BasicTerm_SE``, which extends ``basiclife/BasicTerm_S`` the same way. Its
formulas are the executable counterpart of
``products/assurance_emprunteur/technical-notes.md``, and
``products/assurance_emprunteur/model-sec.md`` explains what running in force changes.

**This is the most intricate model in the library**, and the reason is that four separate
mechanisms have to run at once, in force as at adhesion.

The **loan** is deterministic and the model computes it. Nothing is read from an
*échéancier*: given ``capital_initial``, ``loan_rate_annual`` and ``loan_term_months``, the
terms the loan was granted on, :func:`~.ADE_FR_SEC.Projection.echeance` is the level
instalment and :func:`~.ADE_FR_SEC.Projection.crd` the *capital restant dû* after each. So a
contract in force brings no balance with it: what is owed at the valuation date is the
loan's own closed form at the instalments paid by then.
:func:`~.ADE_FR_SEC.Projection.check_crd` asserts the amortisation closes both ways, the
annuity form against the roll-forward ``crd(k) = crd(k-1) (1 + i) - ech``, and
``crd(T) = 0`` at the final instalment. ``crd`` is the only thing linking the loan to the
insurance: the death and PTIA benefits of month ``t`` are the balance at the end of that
month, ``crd(duration_mth(t) + 1) x quotite``.

The **state space is four-state** — healthy, ITT (*incapacité temporaire totale*), IPT
(*invalidité permanente et totale*) and dead — which is the ``income_protection`` /
``IP_UK_SEC`` three-state chassis with a fourth state and a duration-triggered forced
transition. The in-claim population is **two-dimensional**: ITT termination rates depend
on how long the claim has run, so the model carries ``l_itt(t, z)`` cohort by cohort, and
at the 1 095-day cap the surviving cohort is **assessed** rather than advanced — 35 % of
it passes to IPT and the rest returns to healthy. So a contract in force brings its ITT
claims **claim duration by claim duration**: their total alone would not say how many
recover, nor when the cap assesses them.

The **guarantees end at different ages.** Décès runs to 85, PTIA and ITT/IPT to 70 in the
base cell, and the loan over 240 months — so a cover can stop while the loan, and the
premium, run on. At the first month where the ITT/IPT cover has ceased, any claim in
payment is **moved** into healthy rather than deleted: those lives are alive, still death
covered, and still paying. Where that anniversary is the valuation date the claims are still
held, and the move is month 0's first event. The premium is *nivelé* and does not fall.

*Résiliation* — the loi Lemoine substitution decrement — is a **real lapse** out of
healthy, low in year 1 and three times higher from year 2, and it pays nothing: this
product has no surrender value and no maturity benefit. The year is the contract's own, so a
contract in force lapses at the rate of the policy year it has reached.

**Spaces.** The model contains two:

:mod:`~.ADE_FR_SEC.Data`
    Reads the six assumption CSVs it shares with :mod:`~.ADE_FR_S`, its own model point
    table and the claims in ITT payment of the points in force, and holds their filename
    References. It takes no parameters, so each file is read **once per model**. It checks
    each table before a value of it is read, and hands the projection what the files hold as
    numpy vectors and arrays of numbers, one element per model point or per key.

:mod:`~.ADE_FR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in the
    ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace
    projecting the table's first row, model point 1, and its ``point_id()`` is that label.
    It reaches the inputs through its ``data`` Reference, which resolves to the single
    :mod:`~.ADE_FR_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized, every
``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed there
would re-read every file for every policy. In ``Data`` they are evaluated once, however
many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run time
rather than stored inside the model. The model folder itself holds no data, so the model
and its inputs must travel together.

**Compiled.** The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cells, and ``spec_sec.py``, the length of each cells' cache.
``Projection``'s cells read every model point attribute a projection cells uses as a C
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers; a
timing or a kind is an int code; a text column is decoded into the number a formula branches
on or reads a table by; a claim in ITT payment is a cells of a month and a claim duration,
``pols_itt_dur(t, z)``, where :mod:`~.ADE_FR_S` keeps a list a month; and every cells but
the three reports, ``model_point`` and five label accessors returns a C ``bint``,
``long long`` or ``double``, the five checks among them, cached as a single value or in a C
array sized from the contract. modelx reads and runs the same formulas, and computes the
same numbers. ``products/assurance_emprunteur/model-sec.md`` says how to compile and run it,
and what the compiled model does not do as modelx does. First among these, it clears no
cache when a Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps, matching the monthly *échéance* that the incapacity
benefit replaces, on three clocks. ``t`` counts months from the valuation date, 0-based, as
``basiclife/BasicTerm_SE`` counts them: ``t = 0`` is the valuation month for every model
point, however old the contract, and the frame is ``t = 0, 1, ..., proj_len() - 1``, where
``proj_len()`` counts the months from the valuation date to the loan's last instalment.
``duration_mth(t)`` counts the months the contract has been in force,
``duration_mth_init() + t`` from the model point's ``duration_mth`` at ``t = 0``, and the
contract runs on it: the completed policy years ``duration(t) = duration_mth(t) // 12``, the
contractual 1-based label ``policy_year(t) = duration(t) + 1`` that keys the lapse table,
and the attained age ``age_at_entry() + duration(t)``, on which the rates, the CRD premium's
tariff and the three cover ends are read. ``z``, the claim duration, is the third, and the
ITT exits read it and nothing else. The loan keeps a time point of its own, the instalments
paid since adhesion, ``crd(0) = capital_initial``: month ``t`` opens on
``crd(duration_mth(t))`` and closes on ``crd(duration_mth(t) + 1)``.

Premiums fall at the beginning of the month and are paid by lives in healthy only —
premiums are waived in claim. The instalment, the transitions and all benefit fall at the
end of the month, and a claim incepting at end of month ``t`` is first paid at end of month
``t + 1``. All cover and any claim in payment terminate at the loan's contractual expiry
with no value. Expense inflation alone runs on ``t``, stepping on each anniversary of the
valuation date, so the expense loads are in the euros of that date. On a point issued at
``t = 0`` the clocks coincide, and the model computes what :mod:`~.ADE_FR_S` computes,
except that ``pols_if_init()`` is the count already in force at the valuation date, 0 for
such a point, whose policies enter as new business at ``t = 0``.

**In force.** A point in force carries, beside its count, what :mod:`~.ADE_FR_S` carries
into the month it is valued at, measured at the valuation instant, before month 0's own
events: the share of the count in health; the share in ITT payment at each claim duration,
up to the 36 months of the cap, in a companion file of its own; and the share in IPT
payment. They are history, which no assumption changed at the valuation date reaches back
to, where :mod:`~.ADE_FR_S` rebuilds them from adhesion at the assumptions of today. Nothing
else is: the loan and the level premium are closed forms of the terms fixed at adhesion, and
the CRD premium is struck at each anniversary on a scale the model never revises **[std]**.

**What is sourced and what is not.** The contractual mechanics are sourced: the two
premium bases, the two indemnity bases, the *franchise* menu, the 1 095-day ITT cap, the
66 % *barème croisé* IPT threshold, the cover-end ages, waiver of premium in claim, the
level *nivelé* premium, cancellation *à tout moment*, expiry without value, and the limits
on the entry age and the loan's term. **Every rate is a standardization.** No French
decrement, incidence or termination table for this product was retrieved — insurer rate
cards are proprietary and the homologated TH 00-02 / TF 00-02 tables are cited by name but
are not redistributable — so the mortality, PTIA, ITT inception, ITT termination, IPT
mortality, *résiliation* and CRD premium tables shipped here are **[std]** proxies built
from INSEE-shaped population data and carry no authority. **This model is a mechanics
demonstration, not a pricing or reserving result.** Replace the basis with licensed tables
before drawing any conclusion from the output.

**Model points.** ``model_point_table_sec.csv`` and ``inforce_cohorts_sec.csv`` are
generated from :mod:`~.ADE_FR_S` and its model point table, and the tests regenerate the two
and compare, so no row is typed by hand. Points 1 to 12 are the twins of
:mod:`~.ADE_FR_S`'s twelve points: ten issued at the valuation date, model point 1 the
anchor cell of the worked example in the technical notes; and points 9 and 10, a claim in
ITT and one in IPT, whose clocks :mod:`~.ADE_FR_S` starts at the valuation date and which
are here 24 and 12 months in force, on the loan they adhered with. Points 13 to 21 are S
points restated in force, each opened with the state S carries into its month: the anchor
cell mid-year at 18 and on its fifth anniversary; the CRD premium mid-year at 30; the
``crd`` IPT basis at 42, with claims in ITT payment; the ITT claim with two months left to
its cap, and the IPT claim a year on; the point whose ITT/IPT cover ends at 65, on that very
anniversary and 6 months past it; and the *indemnitaire* point at 45. Point 22 is that point
issued 13 months after the valuation date.

**Verification.** On the ten twins issued at the valuation date every cells this model
shares with :mod:`~.ADE_FR_S` agrees with it at every argument the S model evaluates in its
sweep, ``pols_if_init`` and ``model_point`` excepted, so the worked example
``tests/test_assurance_emprunteur_fr.py`` asserts holds here too, with no number restated.
On the two in claim every cells but those and the ones that say when the contract and its
loan began agrees too, once the lapse table is flat, since the recovered lives lapse at the
policy year they have reached. ``tests/test_assurance_emprunteur_fr_sec.py`` splices: an S
point restated in force at month ``d`` continues the S projection from ``d`` on, cells by
cells, at months about the first claims, the anniversaries, the claim years, the cap, the
ends of the covers and the loan's last instalments. A point issued ``k`` months late is the
S projection ``k`` months on. And the product written out month by month, in the tests
alone, agrees with the model on points in force when each assumption in turn, and all of
them at once, changes at the valuation date.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/assurance_emprunteur/ADE_FR_SEC")
    >>> model.Projection[12].result_cf()      # model point 13: the anchor cell in force
    >>> model.Projection[12].result_pols()    # 18 months
"""

from modelx.serialize.jsonvalues import *

_name = "ADE_FR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
