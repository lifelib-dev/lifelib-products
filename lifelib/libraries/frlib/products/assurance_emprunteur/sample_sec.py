"""mx2cy's sample run for ADE_FR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the five checks reach all but these: ``model_point`` and the five label
accessors, which only a reader asks for; ``point_id``, which only a refusal names;
``franchise_days`` and ``income_loss_ratio``, which the formulas read through
``franchise_factor`` and ``indemnity_ratio`` instead; ``loan_annuity``, which a loan at a
rate near 0 alone reads, and no committed loan is one; ``loan_interest_total``, a reader's
figure; the annuity of a claim, ``itt_surv``, ``itt_annuity_months`` and
``itt_benefit_per_inception``, and the present values with their discount factor,
``disc_factor``, ``pv_premiums``, ``pv_claims``, ``pv_expenses`` and ``pv_outgo``, two
companions no report reads.  Nor do they reach three keys: the count at ``BEF_DECR`` and
``AFT_DECR``, which no formula reads, and the claims after the transfer, ``pols_itt_dur``,
at any duration but the cap's.  And few points reach two: ``crd_rate``, read by the six
points whose premium is struck on the balance, and ``premium_rate_annual``, by the others.
All are called here too, each cell of a month in every month of the frame and the month
after it.  A code a cell refuses is not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: a loan at a rate near 0; a *résiliation* driven by a dearer premium, and
at its bound; the caps on the PTIA, inception and IPT mortality rates; an age below the
first its table rates or past the last; and a power or a cash flow past the largest float,
which the refusals reach.  That is enough to type every cell, because every branch of a
cell returns the one type its other branches return, a count or an amount a float in every
branch, ``0.0``, ``0`` or ``False`` off the books.  What the compiled model computes on
those branches is not traced but tested: the compile tests run it there and compare it with
modelx, C4 on the splice grid, at the longest loan and the oldest ages, on a loan either
side of the rate below which it is summed and where each cap binds, and the refusal test on
the refusals.

Of the label accessors, ``sex()``, ``premium_basis()``, ``indemnity_basis()`` and
``ipt_benefit_basis()`` validate their column, as ``ADE_FR_S``'s do, so each returns text or
raises, whatever ``Data`` holds, and compiles to ``str``.  ``policy_id()`` returns a column
that may hold a number, and ``spec_sec.py`` declares it a Python object, as every reporting
cell that refuses nothing compiles.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest loan, 35 years covered
# from age 35, its IPT paid as a capital, drawn now or 120 months on, needs a limit of 881
# in the export, 878 where the IPT is a state, and the reports and checks below, which run
# in ascending t, need 35 from a script's top level (measured at M4).  So the build itself
# needs few, and the rest is margin for an edit that calls a cell cold.  The limit is four
# times the first, rounded up to the thousand, 4,000, which a test holds to this comment.
sys.setrecursionlimit(4_000)

from ADE_FR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
TIMINGS = (projection.BEF_NB, projection.BEF_DECR, projection.AFT_DECR)
KINDS = (projection.DEATH, projection.PTIA, projection.ITT, projection.IPT,
         projection.LAPSE, projection.MATURITY, projection.ALL)
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_states()
    p.result_pols()
    p.check_crd()
    p.check_states()
    p.check_pols_roll_fwd()
    p.check_benefit_split()
    p.check_cover_end()
    p.model_point(), p.policy_id(), p.sex(), p.premium_basis(), p.indemnity_basis()
    p.ipt_benefit_basis(), p.point_id()
    p.franchise_days(), p.income_loss_ratio(), p.premium_rate_annual()
    p.loan_annuity(p.loan_term_months()), p.loan_interest_total()
    p.itt_benefit_per_inception()
    p.pv_premiums(), p.pv_outgo()
    for kind in KINDS:
        p.pv_claims(kind)
    for t in range(p.proj_len() + 1):
        for timing in TIMINGS:
            p.pols_if_at(t, timing)
        p.crd_rate(t)
        for z in range(1, p.itt_max_months() + 1):
            p.pols_itt_dur(t, z)
