# mx2cy's spec for ADE_FR_SEC: the length of each C-array cache in Projection, by the
# cells' parameters (USLIB-SEC-PLAN.md F4, section 6.1 step 6; FRLIB-SEC-PLAN.md 6.2).  A
# compiled cache raises IndexError for an argument outside [0, size), so each size covers
# the largest argument any cell is called with on a point the contract allows, in its frame
# and in the month after it, t = proj_len(), whose count the last month's roll-forward reads
# and C4's full sweep evaluates every monthly cell at; plus one because the index starts at
# 0.  No size but the claims' has headroom past that: each is held to its derivation by a
# test.  mx2cy keys a size by a cell's parameter names, so every cell taking t alone shares
# one.  The contract is two References of Projection's and one of Data's.
# Projection.proj_len refuses a loan of more than loan_term_max, 420 months, and a claim
# paid for more than itt_max_days_max, 1,095 days; and Data refuses a contract issued more
# than future_horizon_mth, 120 months, after the valuation date.  A change to any of the
# three needs its sizes recomputed here and the model rebuilt.  The ages and the policy
# years bound no cache: each indexes Data's arrays, not a cache.
#
# t, months from the valuation date.  The longest frame is the longest loan, 420 months,
# drawn 120 months after the valuation date: 540 months, t = 0 .. 539, and 540 in the month
# after it; and the roll-forward's residual there, check_pols_roll_fwd_resid(540), reads the
# count carried into 541, pols_if_at(541, BEF_NB): 542, which is loan_term_max +
# future_horizon_mth + 2.
# timing, beside t in pols_if_at: BEF_NB = 0 to AFT_DECR = 2, the codes, 3, and 7 to share
# the kinds' width (below).  So the timings 3 to 6, inside the width, are codes pols_if_at
# refuses, in either engine, and one from 7 raises IndexError, compiled alone.
# kind, beside t in claims, and alone in pv_claims: DEATH = 0 to ALL = 6, the codes, 7.
# k, the loan's time point, alone in crd: 0, the capital borrowed, to 420, the last
# instalment of the longest loan: 421, which is loan_term_max + 1.  crd(duration_mth(t) + 1)
# is read in a month on the books alone, whose instalment is at most the last.
# n, a number of instalments, alone in loan_annuity: 1 to 420, the whole of the longest
# loan: 421, which is loan_term_max + 1.
# z, a claim duration, alone in the cells of one claim duration, itt_recovery_rate and its
# like, itt_surv and pols_itt_dur_init: 1 to 36, itt_max_days_max in whole months, and 0,
# where itt_surv opens: 37.
# (t, z), the claims by month and duration, pols_itt_dur and pols_itt_dur_raw: z's 37 wide,
# and t's months and one more, 543, which is loan_term_max + future_horizon_mth + 3, so that
# their outer size is no other 2-D cache's, which is what lets their inner width be 37 where
# the codes' is 7.  No formula reads a claim past t = proj_len(), 540 at the most, whose
# claims the last month closes on; but a size of 541, all a projection needs, would leave
# pols_itt_cap(541), inside t's cache, reading past theirs, and with it every cell that
# stands on the claims assessed, net_cf on an IPT paid as a capital among them.  Cython's
# unpickle code reads each 2-D cache back through a C-array temporary, and shares one
# temporary among the caches of one outer size and one element type, whatever their widths;
# at 542 the claims' converter would be handed a double[542][7], which gcc and clang refuse
# under -Werror=incompatible-pointer-types, as build_sec_cy.py builds on Linux and macOS,
# and which MSVC only warns of, and then writes 542 x 37 doubles into it as a point is
# unpickled (UKLIB-SEC-PLAN.md 6.3, Record -- M8; USLIB-SEC-PLAN.md 7.2, Record -- M15).
# One width for all four, 37, would do as well, at some 390 KB more a point.  Held by a test
# of these sizes and one of the generated C's temporaries.
#
# The return type given is one label's, object.  policy_id() returns a column that may hold
# a number, whatever it holds, and refuses nothing.  mx2cy types a cell from what the
# sample's calls return, text on every point, which would compile it to str
# (USLIB-SEC-PLAN.md 6.2, precised at M26); so it is declared object, as every reporting
# cell that refuses nothing compiles.
{"spaces": {"Projection": {
    "cells_param_size": {
        "t": 542, ("t", "timing"): (542, 7), ("t", "kind"): (542, 7),
        "kind": 7, "k": 421, "n": 421, "z": 37, ("t", "z"): (543, 37)},
    "cells": {"policy_id": {"return_type": "object"}}}}}
