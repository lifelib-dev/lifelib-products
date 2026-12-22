"""mx2cy's sample run for TD_FR_SEC: the calls that type every cell.

mx2cy compiles the model's export, and it types each cell from the values this run passes
it and gets back: a cell it never calls compiles as a Python object, with a dict cache,
and the typing guard fails on it (USLIB-SEC-PLAN.md F3, C3).  So the run calls every
``Projection`` cell at least once, on every point of the committed table.  The three
reports and the four checks reach all but these: ``model_point`` and the nine label
accessors, which only a reader asks for; ``point_id``, which only a refusal names;
``prem_tariff_pp`` and ``ptia_rate_base``, the tariff's cotisation and PTIA rate in a month,
whose policy year's cells the formulas read instead; the count at ``AFT_DECR``, the end of
the month, which no formula reads; and what the selective-lapse loading and the premium
shock read, both off as shipped, the lapse ratio, its value at the anniversary and the
cohort's share in force, ``lapse_cum``, ``lapse_cum_prev_anniv`` and ``cohort_frac``, their
three opening columns and ``prem_pp_prev_init``.  And few points reach these: the
cotisations collected, ``prem_refund_pp``, read inside a waiting period alone, by the three
rows of ``TD_FR_S``'s point 9; and the level cotisation and the two sums of its equivalence,
``prem_level_pp``, ``tariff_prem_pv`` and ``tariff_annuity``, read on the ``constante`` form
alone, the sums by the twin of point 2.  All are called here too, each cell of a month in
every month of the frame and the month after it, but what the loading and the shock read:
that is traced by projecting every point again, on a second instance of the export whose
``sel_lapse_lambda`` and ``shock_lapse_beta`` are set.  A code a cell refuses is not called,
since a raise is not traced.

The run takes the committed points alone, and they leave branches untaken: an accidental
capital that pays, a second rate card and a benefit schedule that steps, which the splice
grid's tables, References and variants take; the caps on the rates and the insured
decrement at 1, which the caps' points reach; and a power or a cash flow past the largest
float and a zero divisor, which the refusals reach.  That is enough to type every cell,
because every branch of a cell returns the one type its other branches return, a count a
float in every branch, ``0.0`` or ``False`` outside cover.  What the compiled model
computes on those branches is not traced but tested: the compile tests run it there and
compare it with modelx, C4 on the splice grid, at the contract's longest covers and where
the caps bind, and the refusal test on the refusals.

Of the label accessors, ``premium_form()``, ``benefit_shape()``, ``sex()`` and ``smoker()``
validate their column, as ``TD_FR_S``'s do, so each returns text or raises, whatever
``Data`` holds, and compiles to ``str``.  The other five return a column that may hold a
number, a key of a file whose keys are numbers among them, and the committed points hold
text in each, so no call here would show mx2cy anything else: ``spec_sec.py`` declares them
Python objects.
"""
import sys

# The export does not raise the recursion limit as modelx does (F7).  The deepest call the
# contract allows, a cold net_cf in the last month of the longest cover, a constante point
# issued at 18 and covered to 75, now or 120 months on, its level struck by equivalence,
# needs a limit of 1,412 in the export, a revisable point's 1,408, and the reports and
# checks below, which run in ascending t, need 55 from a script's top level (measured at
# M2).  So the build itself needs few, and the rest is margin for an edit that calls a cell
# cold.  The limit is four times the first, rounded up to the thousand, 6,000, which a test
# holds to this comment.
sys.setrecursionlimit(6_000)

from TD_FR_SEC_nomx import mx_model  # noqa: E402
from TD_FR_SEC_nomx._mx_model import _c_TD_FR_SEC  # noqa: E402

projection = mx_model.Projection
points = range(len(mx_model.Data.model_point_table()))
for idx in points:
    p = projection[idx]
    p.result_cf()
    p.result_cf_annual()
    p.result_pols()
    p.check_pols_roll_fwd()
    p.check_decrement_closure()
    p.check_ptia_gate()
    p.check_no_cash_value()
    p.model_point(), p.policy_id(), p.premium_form(), p.benefit_shape()
    p.benefit_schedule_id(), p.sex(), p.smoker(), p.premium_rate_id(), p.prem_freq()
    p.issue_date(), p.point_id()
    p.prem_level_pp(), p.tariff_prem_pv(), p.tariff_annuity()
    for t in range(p.proj_len() + 1):
        p.pols_if_at(t, projection.AFT_DECR)
        p.prem_tariff_pp(t)
        p.ptia_rate_base(t)
        p.prem_refund_pp(t)

switched = _c_TD_FR_SEC()
switched.Projection.sel_lapse_lambda = 0.25
switched.Projection.shock_lapse_beta = 1.5
for idx in points:
    switched.Projection[idx].result_cf()
