"""mx2cy's sample run for Euro_FR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The four
reports and the eight checks reach all but these: ``model_point`` and the four label
accessors, which only a reader asks for; ``point_id``, which only a refusal names;
``avance_on``, which no formula asks, ``Data`` refusing a point that elects one;
``ppb_vintage_first``, the year of the oldest vintage, where the ledger is named by age;
the account's ladder within a month, ``av_pp_at``, and the fund's, ``av_at``, at all four of
their timings, since the account takes the month's movements in one step; and
``check_ppb_roll_fwd_resid``, whose check asserts its two terms apart.  Nor do they reach
two keys: the count at ``AFT_DECR``, the end of the month, and the claims at ``ALL``, the
two kinds' total, which the refusal of a cash flow that is no number alone reads.  And few
points reach these: the balance and the number of the equal vintages a PPB is attributed in
at issue, ``ppb_pp_init`` and ``ppb_vintages_init``, read by the three points not yet in
force alone.  All are called here too, each cell of a month in every month of the frame and
the month after it.  A code a cell refuses is not called, since a raise is not traced.

And two of ``Data``'s readers no cell reaches: ``mort_table`` and ``lapse_table``, which
hand a reader the tables their arrays are filled from.  They are called here once each, so
that every cell of ``Data`` is traced as well.

The run takes the committed points alone, and they leave branches untaken: a withdrawal the
balance caps, an account it empties, a guaranteed rate the insurer tops up and a charge the
account bears, which the splice grid's variants take; the caps on the two rates and on the
age, and a path read past its last year, which the splice's References and tables take; and
a power or a cash flow past the largest float, which the refusals reach.  That is enough to
type every cell, because every branch of a cell returns the one type its other branches
return, an amount a float in every branch, ``0.0`` off the books.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it there and
compare it with modelx, C4 on the splice grid, on contracts valued inside a policy year, at
the longest frame and the oldest ages and where the bounds bind, and the refusal test on the
refusals.

Of the label accessors, ``sex()`` and ``guarantee_form()`` validate their column, as
``Euro_FR_S``'s do, and ``scenario_id()`` is one of the paths' names, which are text, so
each returns text or raises, whatever ``Data`` holds, and compiles to ``str``.
``policy_id()`` returns the text of a column that may hold a number, and ``spec_sec.py``
declares it a Python object, as every reporting cell that refuses nothing compiles.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# caches hold, a cold net_cf in the month after the frame, t = 480, on a contract in force
# at the valuation date, needs a limit of 1,018 in the export, one in the frame's last month
# 1,000, and the reports and checks below, which run in ascending t, need 54 from a script's
# top level (measured at M12).  So the build itself needs few, and the rest is margin for an
# edit that calls a cell cold.  The limit is four times the first, rounded up to the
# thousand, 5,000, which a test holds to this comment.
sys.setrecursionlimit(5_000)

from Euro_FR_SEC_nomx import mx_model  # noqa: E402

projection = mx_model.Projection
TIMINGS = (projection.BEF_NB, projection.BEF_DECR, projection.BEF_LAPSE,
           projection.AFT_DECR)
ACCOUNT = (projection.BEF_PREM, projection.AFT_PREM, projection.AFT_WD, projection.AFT_INT)
mx_model.Data.mort_table(), mx_model.Data.lapse_table()
for idx in range(len(mx_model.Data.model_point_table())):
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_pb()
    p.result_pols()
    p.check_av_roll_fwd()
    p.check_ppb_roll_fwd()
    p.check_ppb_clock()
    p.check_pols_roll_fwd()
    p.check_decrements_compound()
    p.check_pb_allocation()
    p.check_cliquet()
    p.check_guar_floor()
    p.model_point(), p.policy_id(), p.sex(), p.guarantee_form(), p.scenario_id()
    p.point_id(), p.avance_on(), p.ppb_vintage_first()
    p.ppb_pp_init(), p.ppb_vintages_init()
    for t in range(p.proj_len() + 1):
        for timing in TIMINGS:
            p.pols_if_at(t, timing)
        for timing in ACCOUNT:
            p.av_pp_at(t, timing)
            p.av_at(t, timing)
        p.claims(t, projection.ALL)
    for y in range(p.proj_len() // 12 + 1):
        p.check_ppb_roll_fwd_resid(y)
