# mx2cy's spec for Euro_FR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; FRLIB-SEC-PLAN.md 6.5).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), whose balances and count the last month's
# roll-forwards read and C4's full sweep evaluates every monthly cell at; plus one because
# the index starts at 0.  No size has headroom past that: each is held to its derivation by
# a test.  mx2cy keys a size by a cell's parameter names, so every cell taking t alone
# shares one, and every cell taking y another.  The contract is one Reference:
# Projection.proj_len refuses a frame longer than proj_years_max, 40 financial years, 480
# months.  The frame runs from the valuation date for every point, whether it is in force
# then or issued later, so future_horizon_mth, how much later, bounds no cache; nor does
# issue_age_min, an age being an index of Data's arrays and not of a cache.  A longer
# proj_years_max needs t and y recomputed here and the model rebuilt.
#
# t, months from the valuation date: the longest frame, t = 0 .. 479, and 480 in the month
# after it.  Asked at 480, the account's residual, check_av_roll_fwd_resid(480), and the
# count's, check_pols_roll_fwd_resid(480), read the balance and the count of the month after
# it, av_pp(481) and pols_if_at(481, BEF_NB), 0 past the frame, and so does the charge on an
# exit, fee_exit_pp(480), on the garantie nette.  No cell reads past 481: 482, which is
# 12 * proj_years_max + 2.
# timing, beside t in pols_if_at, av_pp_at and av_at: BEF_NB = 0 to AFT_INT = 7, the codes
# of the count and of the account in one family, 8.
# kind, beside t in claim_pp and claims: DEATH = 0 to ALL = 2, the codes, 3, and 8 to share
# the timings' width.  The 2-D caches of one outer size share one inner width, as they must:
# Cython's unpickle code converts them with one function, and two widths are refused by gcc
# 14 and would write past the narrower array (USLIB-SEC-PLAN.md 7.2, Record -- M15;
# UKLIB-SEC-PLAN.md 6.3, Record -- M8).
# y, a financial year counted from the valuation date, 0 .. 39 in the longest frame, and 40,
# the year the month after it opens, at which the PPB, its ledger and the clock's residual
# are read for the last year's close, and which a monthly cell asked at t = 480 reads its
# year's amount in, nil: 41, which is proj_years_max + 1.  A cell of a year reads no later
# one in a year the contract is not on the books.
# k, a month of the financial year, alone in prem_wt_mth: 0 .. 11, 12.
# a, the age of a PPB vintage in financial years, alone in ppb_vintage_pp_init: 1 .. 8, and
# 9, one past the eldest a contract can bring, so that the first age past them meets the
# cell's refusal compiled as in modelx, where a shorter cache would refuse it by an
# IndexError that names nothing: 10.
# a, beside y in ppb_vintage_pp and ppb_vintage_release_pp: 1 .. 9, the ninth the age the
# clock's residual reads: 10, under y's 41.
#
# The return type given is one label's, object.  policy_id() returns the text of a column
# that may hold a number, str(...) of it, and refuses nothing.  mx2cy types a cell from what
# the sample's calls return, text on every point, which would compile it to str
# (USLIB-SEC-PLAN.md 6.2, precised at M26); so it is declared object, as every reporting
# cell that refuses nothing compiles.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 482, ("t", "timing"): (482, 8), ("t", "kind"): (482, 8),
        "y": 41, "k": 12, "a": 10, ("y", "a"): (41, 10)},
    "cells": {"policy_id": {"return_type": "object"}}}}}
