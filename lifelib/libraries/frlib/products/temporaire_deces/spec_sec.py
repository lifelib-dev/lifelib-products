# mx2cy's spec for TD_FR_SEC: the length of each C-array cache in Projection, by the cells'
# parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; FRLIB-SEC-PLAN.md 6.1).  A compiled
# cache raises IndexError for an argument outside [0, size), so each size covers the
# largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), which the last covered month's roll-forward
# reads and C4's full sweep evaluates every monthly cell at; plus one because the index
# starts at 0.  No size has headroom past that: each is held to its derivation by a test.
# mx2cy keys a size by a cell's parameter names, so every cell taking t alone shares one,
# and every cell taking y another.  The contract is two References and one of Data's.
# Projection.proj_len refuses an issue age below issue_age_min, 18, and a cover past
# attained age cover_end_age_max, 75, and Data refuses a point issued more than
# future_horizon_mth, 120 months, after the valuation date.  So the longest cover from
# issue is cover_end_age_max - issue_age_min = 57 policy years, 684 months, and no point a
# report projects outruns these sizes; a change to one of the three needs them recomputed
# here and the model rebuilt.  issue_age_max, 65, bounds no cache.
#
# t, months from the valuation date.  The longest frame is the longest cover, 684 months,
# issued future_horizon_mth, 120 months, after the valuation date: 804 months, t = 0 ..
# 803, and 804 in the month after it, which the last covered month's two residuals,
# check_pols_roll_fwd_resid(803) and check_decrement_closure_resid(803), read the count
# carried into, pols_if_at(804, BEF_NB).  No cell reads past it: outside cover the
# residuals are 0 before they read the month after their own.  805, which is
# 12 * (cover_end_age_max - issue_age_min) + future_horizon_mth + 1.  A longer
# future_horizon_mth needs t raised to
# 12 * (cover_end_age_max - issue_age_min) + the horizon + 1.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 3, the codes, 4.
# kind, beside t in claims: DEATH = 0 to ALL = 3, the codes, 4.  The two 2-D caches of t
# share one inner width, as they must: Cython's unpickle code converts the 2-D caches of
# one outer size with one function, and two widths are refused by gcc 14 and would write
# past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15; UKLIB-SEC-PLAN.md 6.3,
# Record -- M8).
# y, a policy year counted from 0 at issue, alone in the seven cells of a policy year,
# prem_rate_py, prem_tariff_pp_py, prem_pp_py, mort_rate_base_py, ptia_rate_base_py,
# disc_factor and pols_tariff: the year of a covered month, duration(t), the year before it
# that the premium shock compares, from the second on, and the years the level cotisation's
# equivalence sums over, range(proj_len_y()).  0 .. 56 on the longest cover: 57, which is
# cover_end_age_max - issue_age_min.
#
# The return types given are the five labels', object.  policy_id(), issue_date() and the
# three keys return their column as read, and refuse no number of their own accord: a file
# whose keys are numbers is read as numbers, and Data accepts it.  mx2cy types a cell from
# what the sample's calls return, text alone on the committed points, which would compile
# each to str, and raise TypeError on a number (USLIB-SEC-PLAN.md 6.2, precised at M26).
# So each is declared object, as every reporting cell that refuses nothing compiles.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 805, ("t", "timing"): (805, 4), ("t", "kind"): (805, 4), "y": 57},
    "cells": {
        "policy_id": {"return_type": "object"},
        "benefit_schedule_id": {"return_type": "object"},
        "premium_rate_id": {"return_type": "object"},
        "prem_freq": {"return_type": "object"},
        "issue_date": {"return_type": "object"}}}}}
