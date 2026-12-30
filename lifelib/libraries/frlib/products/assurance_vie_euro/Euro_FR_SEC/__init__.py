# modelx: pseudo-python
# This file is part of a modelx model.
# It can be imported as a Python module, but functions defined herein
# are model formulas and may not be executable as standard Python.

"""In-force reference liability cash flow model for the French euro fund (fonds en euros).

:mod:`~.Euro_FR_SEC` projects the contract :mod:`~.Euro_FR_S` projects — the euro support
of a `contrat d'assurance vie`, the standardized composite specified in
``product-spec.md``, not any single insurer's fund — together with the two state
variables that make the product what it is, the `épargne acquise` and the `provision
pour participation aux bénéfices` (PPB), from a **valuation date** and with the state a
contract brings to it. A model point may be a contract already in force at that date, in
any month of its policy year, one issued at it, or one to be issued on a 1 January of the
ten years after it, as in lifelib's ``basiclife/BasicTerm_SE``, which extends
``basiclife/BasicTerm_S`` the same way. Its formulas are the executable counterpart of
``products/assurance_vie_euro/technical-notes.md``, and
``products/assurance_vie_euro/model-sec.md`` explains what running in force changes.

**The rate is an allocation, not an assumption.** That sentence is the model. Every
year the insurer builds the `compte de participation aux résultats` that art. A132-11
of the Code des assurances prescribes — 85% of the `compte financier`, plus the
`compte technique` less the greater of 10% of it and 4.5% of premiums — and the whole
of that balance must reach policyholders. What the insurer chooses is only *when*: what
it does not credit this year is carried to the PPB, and what it carried in an earlier
year it may credit now. The credited rate `taux servi` is therefore the statutory floor
moved up or down by the PPB lever, floored again by the rate the contract guarantees, and
never by an assumption typed into a table.

**The eight-year clock is a deadline, not an average.** A dotation carried to the PPB in
financial year ``v`` must be applied to mathematical provisions or paid to policyholders
within the eight financial years that follow. The model therefore carries a **per-vintage
ledger**, ``ppb_vintage_pp(y, a)`` on the financial-year clock, the vintage ``a`` years old
at the start of year ``y``, released oldest-first, so that the clock is a real date on a
real balance. So a contract in force brings its PPB **vintage by vintage**, each with the
years it has already run: *ppb_vintages_sec.csv* holds the open ones by age, 1 to 8, the
eldest due out within the year. The balance alone would not say when it has to be paid.

**The `effet cliquet` is asserted, not assumed.** Credited `participation aux bénéfices`
is definitively acquired and cannot be called back, so ``check_cliquet()`` asserts that
no year credits a negative PB and that the cumulative-PB ledger never falls. What the
ratchet does *not* say is that the account never falls: a `rachat partiel` takes it down,
and under the `garantie nette` so does the `frais de gestion sur encours` of a nil-PB year,
in which the `taux servi`, being net of it, is negative. Under the `garantie brute` the
account stands still in such a year and the insurer pays the charge.

**An emptied account is credited nothing.** A programmed `rachat partiel` the account cannot
bear takes it to 0, or to a rounding of either sign, while the contract's share of the PPB
still falls due. This model credits nothing to a base at or below ``depletion_threshold``,
half a cent, and the release stays with the fund, where :mod:`~.Euro_FR_S` lets the sign of
the rounding decide: the one place the two models credit differently.

**Spaces.** The model contains two:

:mod:`~.Euro_FR_SEC.Data`
    Reads the two tables it shares with :mod:`~.Euro_FR_S`, mortality and lapse, and its
    own model point table, PPB vintages and scenario paths, and holds their filename
    References. It takes no parameters, so each file is read **once per model**. It checks
    each table before a value of it is read, and hands the projection what the files hold as
    numpy vectors and arrays of numbers, one element per model point or per key.

:mod:`~.Euro_FR_SEC.Projection`
    The by-policy projection, parameterized by ``idx``, the position of a model point in the
    ``Data`` vectors, as ``basiclife.BasicTerm_SC`` is: ``Projection[0]`` is an ItemSpace
    projecting the table's first row, model point 1, the notes' worked example, and its
    ``point_id()`` is that label. It reaches the inputs through its ``data`` Reference,
    which resolves to the single :mod:`~.Euro_FR_SEC.Data` Space.

The split matters for more than tidiness. Because ``Projection`` is parameterized,
every ``Projection[N]`` is a separate ItemSpace with its own cells cache; readers placed
there would re-read every file for every policy. In ``Data`` they are evaluated once,
however many policies are projected.

Input data is **external**: CSVs in the model folder's parent directory, read at run
time rather than stored inside the model. The model folder itself holds no data, so
the model and its inputs must travel together.

**Compiled.** The model compiles under modelx-cython into C-typed code, as
``basiclife/BasicTerm_SC`` does, from the two inputs beside it: ``sample_sec.py``, the run
that types each cells, and ``spec_sec.py``, the length of each cells' cache.
``Projection``'s cells read every model point attribute a projection cells uses as a C
number from a ``Data`` vector at ``idx``, and every table as an array indexed by integers; a
timing or a kind is an int code; a text column is decoded into the number a formula branches
on or reads a table by; the vintages of the PPB are named by their age; and every cells but
the four reports, ``model_point`` and four label accessors returns a C ``bint``,
``long long`` or ``double``, the eight checks among them, cached as a single value or in a C
array sized from the frame. modelx reads and runs the same formulas, and computes the same
numbers. ``products/assurance_vie_euro/model-sec.md`` says how to compile and run it, and
what the compiled model does not do as modelx does. First among these, it clears no cache
when a Reference is set, so every Reference is set on a model just imported.

**Projection basis.** Monthly steps on three clocks. ``t`` counts months from the
valuation date, 0-based, as ``basiclife/BasicTerm_SE`` counts them: month ``t`` runs from
time ``t / 12`` to ``(t + 1) / 12``, and the frame is ``t = 0 … proj_len() − 1`` with
``proj_len() = 12 * proj_years = 480`` months, the same for every model point.
``y = proj_year(t) = t // 12`` is the **financial year**, and the crediting machinery runs
on it whole: the `participation aux bénéfices` is fixed for the closing financial year and
credited at 31 December value date, the art. A132-16 PPB clock counts financial years, and
the `frais de gestion` and the `prélèvements sociaux` land with the interest they are
struck on, so the whole of the year's revalorisation, charge and levy arrives in month 11
of a year, ``is_anniv(t)``, and eleven months of twelve carry none of it. The valuation
date is therefore a 31 December close, for every contract. ``duration_mth(t)`` counts the
months the contract has been in force, ``duration_mth_init() + t`` from the model point's
``duration_mth`` at ``t = 0``, and the policy anniversary falls wherever that puts it:
``duration(t) = duration_mth(t) // 12`` is the completed policy years, the attained age —
age last birthday — is ``issue_age + duration(t)``, and the contractual policy year, the
lapse table's key, the 1-based label ``duration(t) + 1``. In :mod:`~.Euro_FR_S` the
anniversary is the 31 December, and the last two clocks are one.

`Versements` and `rachats partiels` fall at the beginning of the month, the insurer's
expense accrues through it, and deaths and `rachats totaux` act at its end, deaths first.
The crediting base ``pm_avg_pp(y)`` is built from the twelve monthly movements at the
mid-month weight ``(11.5 − k)/12``, the twelve weighted twelfths of which sum to exactly
one half — so the notes' ``AV + 0.5 P − 0.5 W`` is derived here rather than asserted.
Decrements follow the library's two-speed convention: ``mort_rate(t)`` and
``lapse_rate(t)`` are the **annual** rates in force in month ``t``, and
``mort_rate_mth(t)`` and ``lapse_rate_mth(t)`` are the monthly rates actually applied,
``1 − (1 − r)^(1/12)``. The mortality rate and the base surrender rate step at the policy
anniversary, the dynamic surrender term, struck on the `taux servi`, on 1 January. A
mid-year `dénouement` is paid the account value **without** the year's `taux servi`, the
contractual floor rate `pro rata temporis` at the nil TMG every model point carries, and on
the `garantie nette` less the `frais de gestion` run up since 1 January.
``result_cf_annual()`` sums the frame into financial years.

**In force.** A contract in force carries, beside its count, what :mod:`~.Euro_FR_S`
carries into the year it is valued at, measured after the 31 December's revalorisation and
the levy on it and before month 0's own `versement`: the account; the PPB, vintage by
vintage; the contractual capital floor, the `versements` less what has left it since issue;
and two ledgers, the levies withheld and the `participation aux bénéfices` credited to
date. Each is history, which no assumption changed at the valuation date reaches back to,
and four of them :mod:`~.Euro_FR_S` can only restart: the floor at the account, the ledgers
at 0 and the vintages as equal shares of the balance. A contract issued later is issued on
a 1 January, since the crediting base takes the balance its financial year opens on.

**`Prélèvements sociaux` are inside the account and outside ``net_cf``.** The 17.2% levy
is withheld as the interest is credited, every year, because the rights are expressed in
euros — this is the euro fund's signature mechanic and the commonest foreign-model
error. It sits inside the account roll-forward, because it is money that genuinely
leaves the contract; it sits outside ``net_cf``, because it is a policyholder tax the
insurer remits to the State rather than a benefit or an insurer expense. It has its own
``soc_levy`` column so a fund-level asset projection can add it back in one step.

**What is sourced and what is not.** The mechanics are sourced: the A132-11 split and
which limb attaches to which account, the A132-12 minimum benefit, the eight-year PPB
release horizon, the `effet cliquet`, the `garantie nette` capital floor and its
measurement before levies, the death benefit being the account value and nothing more,
the absence of a surrender charge, the management charge falling on a contract that closes
during the year, and the annual timing of the social levies. Every
*rate* is a standardization: no insurer publishes its dotation or release policy, no
French euro-fund lapse experience is public, no contract in the source set publishes a
TMG, and the statutory mortality tables are cited but not redistributable — the shipped
table is an INSEE-shaped proxy. **This model is a mechanics demonstration, not a pricing
or reserving result.**

**Model points.** ``model_point_table_sec.csv`` is generated from :mod:`~.Euro_FR_S` and
its model point table, with the vintages and the scenario paths its rows need, and the
tests regenerate the three and compare, so no row is typed by hand. Points 1 to 11 are the
twins of :mod:`~.Euro_FR_S`'s eleven points, ten of them in force five or twelve years with
the equal vintages :mod:`~.Euro_FR_S` gives them, and point 9 issued at the valuation date;
model point 1 is the anchor cell of the worked example in the technical notes. Points 12 to
19 are S points restated in force, each opened with the state S carries into its year: the
anchor cell three, five and eight years on, its PPB draining and then exhausted; the
four-vintage point in the year its first vintage falls due; the low path as its PPB runs
out; the high path, where all eight vintages are dotations of the projection's own; the
new-business point a year old; and the `garantie brute` drawdown, whose floor passes below
0 inside the frame. Points 20 and 21 are the new-business point issued 12 and 24 months
after the valuation date.

**Verification.** On the twin issued at the valuation date every cells this model shares
with :mod:`~.Euro_FR_S` agrees with it at every argument the S model evaluates in its
sweep, ``pols_if_init`` and ``model_point`` excepted, and on the ten in force every cells
but those and the ones that say how old the contract and its vintages are, so the worked
example ``tests/test_assurance_vie_euro_fr.py`` asserts holds here too, with no number
restated. ``tests/test_assurance_vie_euro_fr_sec.py`` splices: an S point restated in force
at year ``d`` continues the S projection from ``d`` on, cells by cells, at the years its
vintages fall due, its PPB runs out, its withdrawals start and its surrender rate steps, up
to the close that finds its account empty where one does. A contract valued 1, 6 or 11
months into its policy year is credited what S credits it, and decrements on S's rates of
the policy year each month falls in. A point issued ``k`` months late is the S projection
``k`` months on, past such a close too: both are compared with ``depletion_threshold`` at 0,
:mod:`~.Euro_FR_S`'s own rule for an emptied account. And the product written out month by
month, in the tests alone, agrees with the model on points in force when each assumption in
turn, and all of them at once, changes at the valuation date.

Example:

    >>> import modelx as mx
    >>> model = mx.read_model("products/assurance_vie_euro/Euro_FR_SEC")
    >>> model.Projection[12].result_cf()      # model point 13: the anchor cell in force
    >>> model.Projection[12].result_pb()      # ten years
"""

from modelx.serialize.jsonvalues import *

_name = "Euro_FR_SEC"

_allow_none = False

_spaces = [
    "Data",
    "Projection"
]
