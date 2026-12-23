"""mx2cy's sample run for WholeLife_KR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the nine checks reach all but these: ``model_point`` and the three label
accessors, ``sex``, ``int_basis`` and ``lapse_basis``, which only a reader asks for;
``point_id``, which only a refusal names; ``disc_factor``, the account's discount factor,
which no formula reads; ``prem_gross_calc_pp``, the premium on the model's own loading
rule, which no formula reads, and through it the 연납순보험료 ``prem_net_level_pp``, the
annuity of the 납입기간, ``annuity_due``, and ``prem_susp_ratio``; ``premium_at_pp``, the
year's premium in force, a reporting figure; ``pols_waived_exp``, the waived strand exposed
to the month's decrements, which ``WholeLife_KR_S``'s chain read and this model's, one cell
a month, forms in place; and the count at ``AFT_DECR``, the end of the month, which only
the 감액 reads, in its month.  Those are called here too, each cell of a month in every
month of the frame and the month after it.  Every other timing and every kind, the total
``ALL`` among them, are reached by the reports and the checks.  A code a cell refuses is
not called, since a raise is not traced.

The run takes the committed points alone, at the shipped References, and they leave
branches untaken: the caps on mortality and on lapse, which the caps' points reach; the
loan past the sum assured from issue and every module on a 전기납 point, which the splice
grid's variants take; and a power past the largest float, which the refusals reach.  That
is enough to type every cell, because every branch of a cell returns the one type its
other branches return, a count a float in every branch, ``0.0`` or ``False`` outside
cover.  What the compiled model computes on those branches is not traced but tested: the
compile tests run it there and compare it with modelx, C4 on the splice grid, at the
contract's longest cover and where the caps bind, and the refusal test on the overflow.

The label accessors, ``sex()``, ``int_basis()`` and ``lapse_basis()``, each validate their
column, as ``WholeLife_KR_S``'s do, so each returns text or raises, whatever ``Data``
holds, and each compiles to ``str``; none needs a trace on anything but text.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows is in the last month of the longest cover, a 전기납 point issued at 15 and
# covered to the terminal age, 115, 1,212 months, now or 120 months on, every module on:
# the decrement sum's running total of exits there, pols_exit_cum, called cold, runs its
# chain one cell a month back to the point's first month and needs a limit of 2,472 in the
# export; the running total of the 부활 2,470; the count at AFT_DECR and the claims' total
# 2,457 and 2,459, the roll-forward's residual in the last month and at proj_len(), which
# C4's full sweep calls, and the cash flow residual 2,455 to 2,457, net_cf 2,453, the
# count's own head 2,449, the paying and the waived strands 2,447, the decrement sum's
# residual 2,441; and on the policy clock, the loan at the last month-end but one 2,451 and
# its roll-forward's residual 2,453, the account and its two residuals 2,439.  Every cell
# the last month or the closing month-end reads that opens a chain was bisected, cold, in a
# process of its own, one at a time (JPLIB-SEC-PLAN.md §4, *Decided at the review of M18*).
# The reports, checks and cells below, which run in ascending t, need 236 from a script's
# top level, the loan twins' draw at policy month 108 reading the account back to issue
# before any column has (measured at M4).  So the build itself needs 236, and the rest is
# margin for an edit that calls a cell cold.  The limit is four times the first, 9,888,
# rounded up to the thousand, 10,000, which a test holds to this comment.
sys.setrecursionlimit(10_000)

from WholeLife_KR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_pols()
    p.result_val()
    p.check_pols_roll_fwd()
    p.check_decrement_sum()
    p.check_pol_val_roll_fwd()
    p.check_pol_val_prosp()
    p.check_surr_chg_cap()
    p.check_cv_cliff()
    p.check_loan_roll_fwd()
    p.check_acq_cost_cap()
    p.check_net_cf()
    p.model_point(), p.sex(), p.int_basis(), p.lapse_basis()
    p.point_id(), p.disc_factor(), p.prem_gross_calc_pp()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.premium_at_pp(t)
        p.pols_waived_exp(t)
