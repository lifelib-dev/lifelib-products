"""In-force tests for Cancer_KR_SEC: the splice, future business, counts, regeneration.

``Cancer_KR_SEC`` is ``Cancer_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M11, after Term's M1, Medical's M9 and JPLIB-SEC-PLAN.md's
Cancer), at stage ``"E"``: string timings and kinds, a ``point_id`` parameter and pandas
lookups, as its C step will leave the numbers and change how they are represented.  It runs
on two clocks: ``t`` counts months from the valuation date, the same month for every model
point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in any month, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  A policy in force opens with its state beside its count, each
measured at the valuation instant: the share never diagnosed with an invasive cancer; the
**diagnosed cohorts** of the last five select years, by the months since their diagnosis,
the 일반암 (general, premium waived) and the 특정소액암 (named small-amount, still paying)
lives of each, in the companion ``diag_cohorts_sec.csv``; each diagnosed state's ultimate
bucket; the probability the once-only 유사암 (cancer-like) benefit is unused; the
계약자적립액 (policyholder's account); and on the 10년 갱신형 (ten-year renewable) flag the
repricing its renewals have given.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Cancer_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every golden
of ``test_cancer_kr.py`` holds on this model with no number copied.  The conventions also
hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (KRLIB-SEC-PLAN.md §6.5,
  *Splice months*): the 면책기간 (waiting period) and the first stock, the 감액기간 (reduced
  benefit period) and the anniversary, the thirteen-month delay to the first graduation,
  each select bucket first entered, the cohorts full and the ultimate opened, the
  surrender charge run off, the payment ends, the 갱신 (renewal), the account exhausted,
  and the frame's last two rows.  A graduation at the valuation instant is in the opening
  state, so the graduation flows read 0 at ``t = 0`` on a point in force and are compared
  from ``t = 1`` (§6.5, *Decided* 2); the 유사암 ledger's use is compared by its increments;
  and ``treat_cum_pp``, keyed by the months since a diagnosis, at its own months (*Decided*
  3).  Every assumption that ships off or at zero is on in both models:
  :data:`SPLICED_REFS`.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest cover, where ``Cancer_KR_S``'s buckets ran two;
  and no cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, deaths, lapses and
  the maturity at the 100세 계약해당일, ``result_pols`` is S's report with the new business
  beside it, multiplying ``policy_count`` by 2.5 multiplies every flow and every counted
  cell by 2.5 and moves no value per policy, the account among them, and the checks, whose
  tolerances scale with the policies, close on ten million.
* T5, validation: each malformed row of the table and each malformed cohort is refused as it
  is read, naming its point or its lines, a code, a menu or a state no policy can hold
  among them; each assumption table, malformed or holding a value that is not a number in
  its range, is refused before a value of it is read, naming its lines; the future horizon
  and the state sum's tolerance are References held to their domains; a point past its
  frame, one the contract does not issue, cohorts that do not hold their point's lags, and
  a point under a Reference outside its domain are refused by the frame, each value just
  past a bound, each loading's bound at its edge found float by float; each Reference that
  some point would read as another is refused on every point; the edges of the interface
  are accepted; and so is every state ``Cancer_KR_S`` reaches, on each set of inputs on
  which those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``diag_cohorts_sec.csv`` are what the generator makes of ``Cancer_KR_S`` and its table as
  they stand.
* Then the product's own facts: the two clocks on the shipped points; expense inflation on
  the valuation clock; acquisition and the initial commission on new business alone,
  renewal commission, the 면책기간, the 감액기간 and the premium's end on the policy clock;
  the validity adjustment made on new business alone; the committed rows continuing their S
  points; the state read rather than recomputed, each column by value and in each of its
  readers, from rows read from ``Cancer_KR_S`` under References of their own
  (UKLIB-SEC-PLAN.md K14); the mortality cap binding in both models; each floor written
  value first and each check failing a NaN; the values outside cover; the block; an
  in-force extract; the runner; the docstrings; the shared input tables; and what the
  default grid reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changes anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 400 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The core's rows are taken where the
frames are short, on the oldest point and late in cover, as far as each event allows.  The
other cases, and the rules test's scan of their rows, carry the ``sec_full`` marker and are
skipped, with the reason shown, unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases
of the tests over the committed points and of the Reference tests beyond one a Reference
(``GRIDS``).  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_cancer_kr_sec.py`` runs them alone.

**Memory.**  A point of this model holds about 170 cached values a month, its twelve select
buckets and their graduations among them, and its committed points run 1 to 1,021 months:
swept together they hold 5.2 GiB, past KR6's 4.5.  So no fixture holds the committed model
swept.  One pass, ``committed``, sweeps each committed point once, in table order, under a
lowered recursion limit, records what the tests over the committed points read of it, its
reports among them, and its comparison with S, and releases it before the next; the tests
assert on the record.  The splice's models, the cold chains' and the history's are scoped
to the classes that read them, and each row is released once read (``_release``), as
``run_sec.py --block`` releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest`` reads S under its default name, and reading a model under a name in use
renames the open one.  No test writes inside the library tree: every changed input goes
through ``kr_sec_support.temp_inputs`` into a temporary directory, because a CSV added
beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``kr_registry.point_keys`` and the ItemSpaces from
``kr_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it will, and the string at stage ``"E"``; every comparison with S passes
``kr_sec_support.codes`` and the spec's ``twin_arg_map``, ``None`` at stage ``"E"``.

What jplib's Cancer module holds that this one does not, and why: the 先進医療 and
treatment-month ledgers and their caps, the cycle of repeat payments and its pipeline, and
the selective lapse and the issued cohort's share it reads, none of which ``Cancer_KR_S``
has; and the C step's representation, its compiled tests and C4's, which come with the C
step.  What it holds in their place: the diagnosed cohorts, two columns of 60 lags fixed by
S's formulas, read at twelve different months a bucket; the twelve buckets, each one cell a
month; the floored account; and the bounds on the incidence loading's two paths.
"""
import ast
import dataclasses
import gc
import inspect
import io
import itertools
import math
import os
import re
import shutil
import subprocess
import sys

import modelx as mx
import numpy as np
import pandas as pd
import pytest

import kr_registry
from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep,
    generated_columns, sweep, temp_inputs, twin_mismatches)

SEC, TWIN = "Cancer_KR_SEC", "Cancer_KR_S"
TABLE, COHORTS = "model_point_table_sec.csv", "diag_cohorts_sec.csv"
MORT, INC, SHARE = "mort_table.csv", "incidence_table.csv", "tier_share_table.csv"
TIER, SURV, CARE, LAPSE = ("tier_table.csv", "survival_table.csv", "care_table.csv",
                           "lapse_table.csv")
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, 20년납, every module on (1); its
# female twin (2); the 10년 갱신형 flag, 전기납, no 면책기간 and no 감액기간 (3); female 30 on
# the two-year 감액기간 (4); the youngest issue age, 15, the longest cover (5); the oldest,
# 65, on a 10년납 (6); the diagnosis-only shape, female 55, 전기납 (7); the
# treatment-cost-only shape, no diagnosis module (8); the 표준형 surrender basis, no
# 감액기간 and no premium waiver, female 50 (9); and the 30년납 at the 70% 유사암 ratio on the
# two-year 감액기간 (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# Each S point's frame from issue, Cancer_KR_S's proj_len(), 12 (100 - x) + 1 months, its
# last row the 100세 계약해당일.
FRAME = {1: 721, 2: 721, 3: 721, 4: 841, 5: 1021, 6: 421, 7: 541, 8: 661, 9: 601, 10: 781}

# T2's months (KRLIB-SEC-PLAN.md §6.5, *Splice months*): 1 to 4, inside the 면책기간, cover
# attaching at 3 and the first stock at 4; 11 to 13, the 감액기간's end, the anniversary and
# renewal commission; 15 to 17, the thirteen-month delay, the first graduation, of the
# month-3 cohort, at 16; 23 to 25, the 24-month 감액기간's end; 27 to 29 and 52, buckets 3 and 5
# first entered; 60 to 65, the cohorts full at W + 60, 63, the ultimate opened at 64, and 60
# to 62 on the point without a 면책기간; 83 to 85, the surrender charge run off; 119 to 121, the
# 10년납 end and the first 갱신; 239 to 241, the 20년납 end, premiums stopping, the lapse stepping
# and the 미지급형 value jumping; 359 to 361, the 30년납 end; 446 to 448, the anchor's account
# exhausted at 447; and 599 to 601, the fifth 갱신, the last that leaves the 갱신형 point a frame
# of more than ten years.  Then each point's own: the frame's last two rows, its last
# covered month and the 100세 계약해당일, a frame of two rows and of one.  A month at or past a
# point's frame is left out.  T3's: issued one month on, which puts the policy anniversaries
# a month off the valuation years, and twelve, which puts them back on; and later, more than
# a year after the valuation date and at the horizon itself (USLIB-SEC-PLAN.md §7.1, *Record
# — M14*, *Splice grid*).
SPLICE_MTHS = (1, 2, 3, 4, 11, 12, 13, 15, 16, 17, 23, 24, 25, 27, 28, 29, 52, 60, 61, 62,
               63, 64, 65, 83, 84, 85, 119, 120, 121, 239, 240, 241, 359, 360, 361, 446,
               447, 448, 599, 600, 601)
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((9, 13), (6, 13), (6, 120), (3, 13))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Cancer reads on the valuation clock (D7): S steps it
# on the policy anniversaries from issue and SEC on the valuation date's, so at the shipped
# 2% the maintenance expense of a point opened at d differs between the two by design, and
# at 0 both factors are 1; the inflation test holds the clock on its own.  Every assumption
# that ships off or at zero is on: the validity adjustment, made on new business alone; the
# 갱신형 repricing at 5%, so that a point in force carries the factor its renewals gave;
# the diagnosed lapse loading at 1.5, which reaches the no-waiver point's diagnosed lives;
# and the incidence loading at 1.2, which moves every state the cohorts hold.  The identity
# does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "void_adjust": 1.0, "renew_reprice_rate": 0.05,
                "lapse_canc_factor": 1.5, "inc_be_factor": 1.2}

# The References the K14 row was read from S under (SPEC.derived_refs): the 갱신형 point at
# 245 under a 5% repricing, its two renewals' 1.1025 carried.
K14_REFS = {"renew_reprice_rate": 0.05}
assert list(SPEC.derived_refs.values()) == [K14_REFS]


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones.  T3's cases, as (S point, k).
SPLICES = tuple(("derived", p, d) for p in S_POINTS
                for d in sorted({*SPLICE_MTHS, *(FRAME[p] - e for e in END_MTHS)})
                if 0 < d < FRAME[p])
FUTURES = tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS) + LATE_FUTURES

# The default run's cases (the module docstring), each with what it is there for, on the
# shortest frames each event allows.  The rest of SPLICES and FUTURES run with
# KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 6, 2): "the oldest point inside its 면책기간, cover attaching at t = 1",
    ("derived", 6, 16): "the first graduation at the valuation instant, held in bucket 2",
    ("derived", 6, 64): "the cohorts full and the ultimate opened at the instant",
    ("derived", 6, 120): "the 10년납 end at t = 0, the 미지급형 value jumping",
    ("derived", 3, 599): "the 갱신형 point a month before a 갱신, its repricing carried",
    ("derived", 3, 600): "the 갱신형 point's 갱신 at t = 0, at today's rate",
    ("derived", 1, 447): "the anchor's account exhausted at t = 0",
    ("derived", 9, 239): "the no-waiver 표준형 point's last paying month",
    ("derived", 8, 600): "the point without the diagnosis module",
    ("derived", 7, 540): "the diagnosis-only point's 100세 계약해당일, a one-row frame",
    ("derived", 10, 779): "the 30년납 70% 유사암 point's last covered month",
}
CORE_FUTURES = {
    (6, 1): "issued a month off the valuation anniversaries",
    (6, 12): "issued on them, a year on",
    (6, 13): "more than a year on, no renewal commission before issue",
    (6, 120): "issued at the horizon",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), so that the default run
# stays near KR6's five minutes: the anchor's account exhausted, 447; the oldest point at
# its 10년납 end, 120; the no-waiver 표준형 point at 84, its surrender charge run off; and
# the no-waiver point issued 13 months on; each by what it is, among which every counted
# cell is nonzero (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 1, 447), ("derived", 6, 120), ("derived", 9, 84),
             ("future", 9, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  The graduation flows are 0 at t = 0 on a row in force, their
# cohorts in the opening state, and are compared from t = 1 (_grad_steps); similar_used
# opens at the tier consumed before the valuation date and is compared by its increments
# (_similar_steps); and treat_cum_pp and its check are keyed by the months since a
# diagnosis, a clock no valuation date moves, and are compared at their own months
# (_clockless_steps).  void_prob, the validity adjustment's share voided at issue, is S's
# on new business and 0 on a point in force, made on new business alone by design (§6.5);
# T3 compares it, and the validity adjustment's test holds it in force.  Both tests compare
# result_pols column by column too.
GRADUATIONS = frozenset({"waived_grad", "minor_grad"})
CLOCKLESS = frozenset({"treat_cum_pp", "check_treat_ledger_resid"})
FUTURE_EXEMPT = (TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "similar_used"}
                 | GRADUATIONS | CLOCKLESS)
SPLICE_EXEMPT = FUTURE_EXEMPT | {"void_prob"}

# The cells the shipped expense inflation moves on a row restated in force, and the
# result_cf columns made of them: at the shipped References the only places a committed row
# departs from S, by design (D7).  The factor, the maintenance expense, the expenses and the
# net cash flow; the account, which is charged no expense, and every count are not among
# them (_continues_s).
INFLATION_CELLS = frozenset({"inflation_factor", "maint_expenses", "expenses", "net_cf",
                             "result_cf"})
INFLATED = ("expenses", "net_cf")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                       "check_canc_dur_ledger_resid", "check_similar_ledger_resid",
                       "check_treat_ledger_resid", "check_tier_shares_resid",
                       "check_waiting_period_resid", "check_cv_floor_resid",
                       "check_net_cf_resid", "check_hosp_cap_resid"})

# Each residual's check and the tolerance it holds the residual to, as the check states it,
# by what it scales with: the counts' roll-forwards, roll_fwd_tol times the policies,
# max(policy_count(), 1); the cash-flow statement's, a residual of money, times the sum
# assured too; the surrender value's bounds, money per policy, roll_fwd_tol of the sum
# assured; and the ledgers, the tier shares, the claims inside the 면책기간 and the stay cap,
# roll_fwd_tol, as Cancer_KR_S holds them.  A comparison with S holds each residual to a
# floor of FLOOR_SHARE of that tolerance, ten times inside it, so that the floor compares
# what the check would not (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, refined),
# and the splice's floor test holds it at least ten times above the largest parting the
# grid it runs measures.  On the full grid, 449 rows, the three figures, each at the row
# where the parting is the largest share of its tolerance:
#
#   residual                       tolerance    floor        largest parting
#   check_net_cf_resid             5.0e-3 won   5.0e-4 won   5.8e-11 won, point 6 at 1
#   check_cv_floor_resid           3.0e-3 won   3.0e-4 won   0
#   check_waiting_period_resid     1e-10 won    1e-11 won    0
#   check_pols_roll_fwd_resid      1e-10        1e-11        3.4e-16, point 10 at 13
#   check_cancer_roll_fwd_resid    1e-10        1e-11        6.9e-17, point 1 at 121
#   check_canc_dur_ledger_resid    1e-10        1e-11        3.1e-17, point 6 at 2
#   check_similar_ledger_resid     1e-10        1e-11        6.0e-15, point 5 at 1019
#   the treatment ledger's, the tier shares' and the stay cap's: 1e-10, 1e-11 and 0.
#
# The statement's tolerance is roll_fwd_tol of point 6's sum assured, 50,000,000 won, the
# surrender value's of the anchor's, 30,000,000; every count on the grid is one policy or
# less, so the counts' tolerances are roll_fwd_tol itself.
RESIDUAL_SCALES = {
    "check_pols_roll_fwd_resid": "count", "check_cancer_roll_fwd_resid": "count",
    "check_canc_dur_ledger_resid": "count", "check_net_cf_resid": "money",
    "check_cv_floor_resid": "sum assured", "check_similar_ledger_resid": "one",
    "check_treat_ledger_resid": "one", "check_tier_shares_resid": "one",
    "check_waiting_period_resid": "one", "check_hosp_cap_resid": "one"}
assert set(RESIDUAL_SCALES) == RESIDUALS
FLOOR_SHARE = 0.1

# The decrement rates, none of which a count may evaluate before issue (R1, D4).  Each
# guards itself, answering 0 outside the frame before any table is read, and the guard test
# holds those values (OUTSIDE_COVER); a recursion based at t == 0 rather than at t_entry()
# would still evaluate them before issue, and give the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
                   "inc_rate", "inc_rate_gen_mth", "inc_rate_minor_mth")

# The cells that scale with policy_count.  Every other cell is a value per policy, a share
# per policy counted, a rate, a clock or a flag, and must not move when the count does: the
# account, the surrender value, the 유사암 ledger and its use, the risk premium and every
# *_frac share among them.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_healthy", "pols_waived_dur",
    "pols_minor_dur", "waived_grad", "minor_grad", "pols_waived_exp", "pols_minor_exp",
    "pols_waived", "pols_minor", "pols_cancer", "pols_if", "pols_if_at", "pols_death",
    "pols_lapse", "pols_maturity", "pols_payer", "pols_diag_dur", "diag_gen_h",
    "diag_minor", "diag_first", "diag_gen_m", "diag_gen", "diag_high", "diag_similar",
    "premiums", "claims", "maint_expenses", "expenses", "claim_expenses", "commissions",
    "net_cf", "check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
    "check_canc_dur_ledger_resid", "check_waiting_period_resid", "check_net_cf_resid",
    "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the three
# states, the month's deaths, lapses and maturities, the diagnoses, the 유사암 ledger, S's
# rates and the account; and the outflows the count leaves by.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_healthy", "pols_minor", "pols_waived",
               "pols_death", "pols_lapse", "pols_maturity", "diag_gen", "diag_high",
               "diag_minor", "diag_similar", "similar_avail", "inc_rate", "mort_rate",
               "lapse_rate", "av_pp", "cv_pp", "cv_std_pp", "surr_chg_pp"]
OUTFLOWS = ["pols_death", "pols_lapse", "pols_maturity"]
PER_POLICY = ["similar_avail", "inc_rate", "mort_rate", "lapse_rate", "av_pp", "cv_pp",
              "cv_std_pp", "surr_chg_pp"]

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order, and the seven claims_frac takes.  S's total, claims(t), its kind None, is the same
# cell at stage "E".
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DIAG_GEN", "DIAG_HIGH", "DIAG_MINOR", "DIAG_SIMILAR", "HOSP", "SURGERY", "TREAT",
         "DEATH", "LAPSE", "MATURITY")
FRAC_KINDS = KINDS[:7]

# What each cell holds outside the frame, before issue and from t = proj_len() on, as its
# docstring says: no flow, no count and no rate read at an age or a policy year the policy
# does not have.  The type is part of the value: a count is a float in every branch and a
# flag a bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md
# F3).  The guard test also calls pols_if_at at each timing, and claims at each kind and at
# None, its total, all 0.0.  The survival factors are 1 there, no rate being read.
OUTSIDE_COVER = {
    "is_active": False, "in_force": 0.0, "cover": 0.0, "cover_similar": 0.0,
    "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0, "lapse_rate_mth": 0.0,
    "lapse_rate_canc_mth": 0.0, "inc_rate": 0.0, "inc_rate_gen_mth": 0.0,
    "inc_rate_minor_mth": 0.0, "inc_rate_high_mth": 0.0, "inc_rate_similar_mth": 0.0,
    "minor_share": 0.0, "high_share": 0.0, "similar_share": 0.0, "surv_healthy": 1.0,
    "pols_healthy": 0.0, "pols_healthy_frac": 0.0, "pols_waived": 0.0, "pols_minor": 0.0,
    "pols_if": 0.0, "pols_if_frac": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_maturity": 0.0, "diag_gen": 0.0, "diag_minor": 0.0, "diag_high": 0.0,
    "diag_similar": 0.0, "prem_payable": 0.0, "premiums": 0.0, "surr_chg_pp": 0.0,
    "prem_alloc_pp": 0.0, "risk_prem_pp": 0.0, "maint_expenses": 0.0,
    "claim_expenses": 0.0, "commissions": 0.0, "net_cf": 0.0, "premium_factor": 1.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside the
# frame: the policy year and the attained age the policy does not have there, at which a
# compiled model would read a table by an index past its bounds.  The reads that guard
# themselves are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state's scalars, in the table's order; the companion's columns; and the cells
# running in force adds to Cancer_KR_S's, each of which the symbol map must name.
STATE = ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
         "similar_avail_init", "av_pp_init", "premium_factor_init")
COHORT_COLUMNS = ("pols_waived_init", "pols_minor_init")
FRACS = ("pols_healthy_frac", "pols_waived_dur_frac", "pols_minor_dur_frac",
         "waived_grad_frac", "minor_grad_frac", "pols_waived_frac", "pols_minor_frac",
         "pols_if_frac", "diag_gen_h_frac", "diag_minor_frac", "diag_first_frac",
         "diag_gen_m_frac", "diag_gen_frac", "diag_high_frac", "diag_similar_frac",
         "claims_frac")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "is_active", "pols_new_biz", *STATE, *COHORT_COLUMNS, *FRACS)

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about three dozen cells deep, the account read through the risk premium, the
# care claims and the twelve buckets into the graduations, and passes under this limit.  A
# backward recursion over the frame, through t + 1, opens a chain as long as the frame,
# and every committed frame but three runs 274 months or more.
CALL_DEPTH = 60

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()

# The cells whose t is not a month from the valuation date, each admitted by name by the
# rules test: treat_cum_pp's is the months since a diagnosis at month 0, a function of the
# care table alone, read by check_treat_ledger over range(proj_len()) (§6.5, *Decided* 3).
OWN_CLOCK = frozenset({"treat_cum_pp", "check_treat_ledger_resid"})


# ---------------------------------------------------------------------------
# Helpers

_names = itertools.count(1)


def _name(tag):
    """A model name that no other read in this session uses."""
    return f"{SEC}_{tag}_{next(_names)}"


def _key(model, point_id):
    """The registry's key for the row labelled ``point_id`` (``kr_registry.point_keys``)."""
    return dict(zip(model.Data.model_point_table().index, point_keys(model)))[point_id]


def _point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    return projection(model, _key(model, point_id))


def _label(table, kind, s_point, month):
    """The ``point_id`` of the one ``kind`` row generated from S point ``s_point``.

    ``month`` is the row's ``source_mth``: 0 for a new-business twin, ``d`` for a derived
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so
    the S policy is the twin's.  A row read from S under References of its own, a K14
    row, is not among them: it records them in ``source_refs``, and :func:`_k14_label`
    finds it.
    """
    policy = table.at[s_point, "policy_id"]
    plain = (table["source_refs"].isna() if "source_refs" in table.columns
             else pd.Series(True, index=table.index))
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month) & plain].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _k14_label(table, s_point, month):
    """The ``point_id`` of the row generated from S point ``s_point`` at ``month`` under
    :data:`K14_REFS`, the spec's ``derived_refs``."""
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == "derived")
                      & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)
                      & table["source_refs"].notna()].tolist()
    assert len(hit) == 1, f"K14 rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


def _row(model, kind, s_point, month):
    """The ItemSpace of that row of ``model``'s table (:func:`_label`)."""
    return projection(model, _row_key(model, kind, s_point, month))


def _release(model, key):
    """Drop the ItemSpace at ``key``, the registry's key, and every value it has cached.

    Each row is needed once, so each is released when read, as ``run_sec.py --block``
    releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace is made
    afresh and recomputes.
    """
    del model.Projection[key]


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _committed_cohorts():
    """The committed cohorts as the file holds them, unvalidated, on a default index."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some.

    ``build_sec_table`` reads a ``derived_refs`` row by setting its References on S's
    ``Projection``, which drops every ItemSpace S holds, a swept point among them: a test
    that builds rows of its own builds none of the committed table's K14 row unless it
    asks.
    """
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is
# read, not how a flow is made: the oldest point at its 10년납 end, whose frame reads the
# mortality table from attained age 75, and the no-waiver point issued 13 months on, whose
# duration_mth is below 0 and whose policy years read every table from its issue.  The full
# grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None, cohorts=None):
    """A copy of the product directory whose SEC table is ``table``, its cohorts
    ``cohorts`` where given, other inputs changed by ``edits``, as
    :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORTS] = lambda _: cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None, cohorts=None):
    """Cancer_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other
    inputs changed by ``edits`` and its cohorts ``cohorts`` where given."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits, cohorts)
    return mx.read_model(folder, name=_name("edited"))


def _set(column, points, value):
    """An edit of the table that writes ``value`` into ``column`` at ``points`` alone.

    The column is made ``object`` first, so a text or a number of another type can go in
    beside the numbers it holds: the file then carries what an extract with a bad cell
    would.
    """
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~table.index.isin(points), value)})
    return edit


def _then(*edits):
    """One edit made of ``edits``, applied in turn."""
    def edit(table):
        for each in edits:
            table = each(table)
        return table
    return edit


def _refused(call, message):
    """``call()`` raises ``ValueError`` with ``message``, inside modelx's wrapper.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message in its text, so the text is asserted rather than a modelx class.
    """
    with pytest.raises(Exception) as excinfo:
        call()
    text = str(excinfo.value)
    assert "ValueError" in text and message in text, text


def _raised(err):
    """The line that names an error: modelx's ``FormulaError`` puts it second."""
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}"


def _refused_exactly(call, message):
    """``call()`` raises ``ValueError`` with exactly ``message``, modelx's ``FormulaError``
    unwrapped to the line that names it."""
    with pytest.raises(Exception) as excinfo:
        call()
    assert _raised(excinfo.value) == f"ValueError: {message}", _raised(excinfo.value)


# The cells of Cancer_KR_S that its sweep reaches nowhere, and so that no comparison with S
# would see: S's pols_if_at at BEF_DECR, its pols_if being a sum of its states, and at
# AFT_DECR, which no S formula reads; and prem_int_rate_used, the 예정이율 the account is
# credited at, which no formula reads but the page and the statement name.  Every other S
# cell is cached by S's sweep on every S point, the statement's cells, claims of each kind
# among them (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 5).  policy_id, the
# row's label, is the generator's on a row restated, and T6 holds it.
STATEMENT_CELLS = ("prem_int_rate_used",)


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the counts and
    :data:`STATEMENT_CELLS` more.

    :func:`kr_sec_support.sweep` reaches ``Cancer_KR_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a sum of its states, nor its ``"AFT_DECR"`` count,
    which no S formula reads, nor ``prem_int_rate_used``; a cell S never evaluates is
    compared nowhere.  They are evaluated here, the counts over the frame, so the splice
    and the future comparison see them too.  The timing is passed through :func:`_code`,
    so the same sweep serves an SEC point.
    """
    sweep(proj)
    bef_decr, aft = _code(proj, "BEF_DECR"), _code(proj, "AFT_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.pols_if_at(t, aft)
    for name in STATEMENT_CELLS:
        proj.cells[name]()


def _clock_map(sec_proj, month):
    """The ``arg_map`` a comparison of SEC row ``sec_proj`` with S from S month ``month``
    takes: the graduation flows' keys at the valuation instant skipped on a row in force,
    their cohorts held in the opening state (:func:`_grad_steps`), and every other key as
    the spec's ``twin_arg_map`` maps it, ``None`` at stage ``"E"``."""
    base = SPEC.twin_arg_map
    in_force = sec_proj.duration_mth_init() > 0

    def amap(name, args):
        if name in GRADUATIONS and in_force and args and args[0] == month:
            return None
        return args if base is None else base(name, args)
    return amap


def _mismatches(s_proj, sec_proj, month=0, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    row's :func:`_clock_map`, which carries the spec's ``twin_arg_map``, ``None`` at stage
    ``"E"``.  Every comparison of a row with S goes through here, so each takes the C
    step's codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried
    into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_clock_map(sec_proj, month), t_offset=month, **kwargs)


def _close(a, b, rtol=1e-9):
    """Whether two numbers agree to ``rtol`` relative with no absolute floor, NaNs
    together."""
    return a == b or (a != a and b != b) or abs(a - b) <= rtol * max(abs(a), abs(b))


def _tolerance(proj, name):
    """The tolerance the check of residual ``name`` holds it to on ``proj``
    (:data:`RESIDUAL_SCALES`)."""
    scale = RESIDUAL_SCALES[name]
    tol = proj.roll_fwd_tol
    if scale in ("count", "money"):
        tol = tol * max(proj.policy_count(), 1.0)
    if scale in ("money", "sum assured"):
        tol = tol * max(proj.sum_assured(), 1.0)
    return tol


def _floor(proj, name):
    """The floor a comparison holds residual ``name`` to on ``proj``: :data:`FLOOR_SHARE`
    of its check's tolerance (:func:`_tolerance`)."""
    return FLOOR_SHARE * _tolerance(proj, name)


def _grad_steps(s_proj, sec_proj, month):
    """Where SEC's graduation flows depart from S's from S month ``month`` on.

    A graduation at the valuation instant is in the opening state: S's
    ``pols_*_dur(month, k)`` holds ``*_grad(month, k - 1)`` already, so a row in force
    opens with each such cohort in the bucket it enters, and has none to graduate at
    ``t = 0`` (KRLIB-SEC-PLAN.md §6.5, *Decided* 2).  On a row in force each of
    ``waived_grad`` and ``minor_grad`` must be the float 0.0 at ``t = 0`` in each bucket
    1 to 5; and from ``t = 1``, or from ``t_entry()`` on a row not yet in force, each
    month must be S's at ``t + month``, to 1e-9 relative with no absolute floor, as
    :func:`_compare` holds every other cell.
    """
    found, first = [], sec_proj.t_entry()
    if sec_proj.duration_mth_init() > 0:
        for name in sorted(GRADUATIONS):
            for k in range(1, 6):
                got = sec_proj.cells[name](0, k)
                if got != 0.0 or type(got) is not float:
                    found.append(f"{name}(0, {k}) on a row in force: {got!r}, not 0.0")
        first = 1
    for name in sorted(GRADUATIONS):
        for t in range(first, sec_proj.proj_len()):
            for k in range(1, 6):
                a, b = s_proj.cells[name](t + month, k), sec_proj.cells[name](t, k)
                if not _close(a, b):
                    found.append(f"{name}({t}, {k}): S {a!r}, SEC {b!r}")
    return found[:20]


def _similar_steps(s_proj, sec_proj, month):
    """Where SEC's ``similar_used`` departs from S's, step by step, from S month ``month``
    on.

    S's ledger of the 유사암 tier used opens at 0 at issue; this model's opens at the tier
    consumed before the valuation date, ``1 - similar_avail_init()``, so the two are
    compared by their increments, each month's use, to 1e-9 relative, and the level at
    ``t_entry()`` by the identity with ``similar_avail``, which :func:`_compare` holds.
    """
    found = []
    first = sec_proj.t_entry()
    for t in range(first + 1, sec_proj.proj_len()):
        a = s_proj.similar_used(t + month) - s_proj.similar_used(t + month - 1)
        b = sec_proj.similar_used(t) - sec_proj.similar_used(t - 1)
        if not (_close(a, b) or abs(a - b) <= 1e-15):
            found.append(f"similar_used's step at t = {t}: S {a!r}, SEC {b!r}")
    if first < sec_proj.proj_len():
        level = sec_proj.similar_used(first) + sec_proj.similar_avail(first)
        if abs(level - 1.0) > 1e-12:
            found.append(f"similar_used and similar_avail at t_entry() sum to {level!r}")
    return found[:20]


def _clockless_steps(s_proj, sec_proj, month):
    """Where :data:`CLOCKLESS`'s cells depart from S's at their own months.

    ``treat_cum_pp(t)`` and ``check_treat_ledger_resid(t)`` take the months since a
    diagnosis at month 0, a cohort's own clock, which no valuation date moves
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 3): each is compared at the same ``t`` in both
    models, over the SEC frame's months, exactly.
    """
    found = []
    for t in range(sec_proj.proj_len()):
        for name in sorted(CLOCKLESS):
            a, b = s_proj.cells[name](t), sec_proj.cells[name](t)
            if a != b:
                found.append(f"{name}({t}): S {a!r}, SEC {b!r}")
    return found[:20]


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the diagnosed
    counts of a late bucket fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone:
    their exact value is 0, and the computed one moves by an ulp of what it closes when an
    opening state comes back from the CSV one ulp off, each to its floor, a tenth of the
    tolerance its check holds it to (:func:`_floor`), as KRLIB-SEC-PLAN.md §4's *Decided at
    the review of M15* has it.  Then the
    graduation flows from ``t = 1`` (:func:`_grad_steps`), ``similar_used``'s increments
    (:func:`_similar_steps`) and the cells on a cohort's own clock at their own months
    (:func:`_clockless_steps`).  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month, exempt=exempt | RESIDUALS, atol=0.0)
    for name in sorted(RESIDUALS - exempt - CLOCKLESS):
        found += _mismatches(s_proj, sec_proj, month,
                             exempt=set(s_proj.cells) - {name},
                             atol=_floor(sec_proj, name))
    return (found + _grad_steps(s_proj, sec_proj, month)
            + _similar_steps(s_proj, sec_proj, month)
            + _clockless_steps(s_proj, sec_proj, month))


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 2% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute
    floor but on the residuals.
    """
    keep = [c for c in s_proj.result_cf().columns if c not in INFLATED]
    return _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | INFLATION_CELLS, keep)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if issued later."""
    if kind == "future":
        return f"point{s_point}-k{-month}"
    return f"point{s_point}-" + (f"d{month}" if kind == "derived" else f"{kind}{month}")


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under KRLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Memory: models scoped to the classes that read them
#
# A module's models are scoped to classes, each fixture releasing its points as it closes,
# since pytest holds a fixture's value through its teardown (JPLIB-SEC-PLAN.md §4, *Settled
# by WholeLife's E step*): the splice's two models are read for the class of tests that
# read them (TestTheSplice) and closed as it ends, and S as shipped, swept, for its own
# class (TestBesideS).  The committed model is the module's, read once and never held swept
# (the module docstring's *Memory*): the committed pass sweeps each point and releases it.


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A fixture does this as it closes its model, so that each point's caches are freed as
    the last reference to them goes, though they are frozen (:func:`_freeze`) and though
    pytest still holds the model while the fixture's teardown runs: closing alone leaves
    them for a collection that the freeze defers to the module's end.  The keys are the
    ItemSpaces' own, not the table's, so that a model whose ``Data`` refused its table is
    released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's
    S once more for each point it sweeps (:func:`_swept`), so that the collections after it
    no longer scan the objects a swept model holds.  The collection first means no garbage
    is frozen with them.  :func:`_collector` undoes the freezes as the module ends; a
    fixture that closes its models before then releases their points first
    (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its fixtures made (:func:`_freeze`).

    Set up before every other fixture of the module, it is torn down after them all, once
    every model the module read is closed, and then returns what was frozen to the
    collector and collects it, so that nothing frozen here outlives the module.
    """
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_model():
    """Cancer_KR_SEC read in place, as committed, and never held swept.

    The committed pass (:func:`committed`) sweeps its points one at a time, and every
    other test that reads a point releases it once read, so that the model holds one point
    at a time (the module docstring's *Memory*).
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory, as shipped, with the References set.
    SEC runs on the same assumption tables, and on a model point table and cohorts of its
    own, built by the generator from the registered spec with its rows replaced by the
    cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: Cancer's one valuation-clock input is expense inflation, a
    Reference.  Each S point is swept by the first case that compares a row of it
    (:func:`_swept`), and stays swept, frozen out of the collector; each SEC row is
    projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN))
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = _spec(derived, _selected(FUTURES, CORE_FUTURES))
    table, companions = build_sec_table(spec, s)
    sec = mx.read_model(_sec_inputs(root / "sec", table, cohorts=companions[COHORTS]),
                        name=_name("sec_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
    try:
        _freeze()
        yield s, sec
    finally:
        for model in (sec, s):
            _release_all(model)
            model.close()


@pytest.fixture(scope="class")
def splice_records():
    """What each splice row was found to do once compared, by case (:func:`_settle`)."""
    return {}


# The splice's S points swept so far, as (model name, S point) (_swept).
_SWEPT = set()


def _swept(model, s_point):
    """The ItemSpace of S point ``s_point`` in ``model``, the splice's S, swept.

    The first case to ask for a point sweeps it (:func:`_sweep_s`), and the heap is then
    frozen out of the collector (:func:`_freeze`), so that the point stays swept for every
    case after it and the collections its rows trigger do not scan it.  A case asks before
    it projects its SEC row, so no row is frozen with the point.
    """
    proj = projection(model, _key(model, s_point))
    if (model.name, s_point) not in _SWEPT:
        _sweep_s(proj)
        _SWEPT.add((model.name, s_point))
        _freeze()
    return proj


# ---------------------------------------------------------------------------
# The splice's records
#
# Each T2 and T3 case compares its row with S, then records what the rules test and the
# core grid's reach need of the row, and releases it (_settle).  So each of the two tests
# reads the records, and computes any case no earlier test has recorded, which keeps it
# whole when run alone.


def _cached_args(cells):
    """The argument tuple of every key ``cells`` has cached (kr_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`), and C4's also, every timing and every
    kind at every month (``SPEC.c4_also``): no report of a row need read every state, and a
    base at ``t == 0`` would hide in a cell the reports leave unread (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...], "ahead": [...],
    "raised": [...]}``: every cached call with a negative argument; every precedent keyed
    by a month before ``t_entry()`` of a call keyed by a month at or after it; every
    precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising.  A
    precedent is a call's as modelx's dependency graph records it.  :data:`OWN_CLOCK`'s
    cells, whose ``t`` is the months since a diagnosis, are no month from the valuation
    date, and are admitted by name: neither their arguments nor their precedents are read.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    try:
        SPEC.c4_also(proj)
    except Exception as err:                    # reported, so the scan goes on
        raised.append(f"c4_also: {_raised(err)}")
    entry = proj.t_entry()
    negative, early, ahead = [], [], []
    for name, cells in proj.cells.items():
        if name in OWN_CLOCK:
            continue
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t = args[t_pos]
            for node in cells.preds(*args):
                if node.obj.name in OWN_CLOCK:
                    continue
                params = getattr(node.obj, "parameters", None) or ()
                u = node.args[params.index("t")] if "t" in params else None
                if not _month(u):
                    continue
                if u < entry <= t:
                    early.append(f"{name}{args} -> {node.obj.name}{node.args}")
                if u <= t + 1 or (name, node.obj.name) in LOOK_AHEAD:
                    continue
                ahead.append(f"{name}{args} -> {node.obj.name}{node.args}")
    return {"negative": negative, "early": early, "ahead": ahead, "raised": raised}


def _wait(x):
    """The point's 면책기간, ``W``, the shorter of its own and the 일반암 tier's."""
    return x.tier_wait_months("general")


def _floor_binds(x, t):
    """Whether the account's floor binds in month ``t``: its value before the floor,
    S's own expression, below 0."""
    if t <= x.t_entry():
        return False
    before = ((x.av_pp(t - 1) + x.prem_alloc_pp(t - 1) - x.risk_prem_pp(t - 1))
              * (1.0 + x.prem_int_rate) ** (1.0 / 12.0))
    return before < 0.0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use: a
# point inside its 면책기간 and one without one, inside its 감액기간, the cohorts sparse and
# full, the ultimate opened, a cohort graduated at the instant, the repricing carried, a
# 갱신 and the 납입완료 at t = 0, the account exhausted at t = 0, the 유사암 tier partly used,
# and the 100세 계약해당일 alone.  In the frame, every branch and both sides of each min and
# max the full grid reaches: cover attaching and the 감액기간 ending inside the frame, a
# graduation from the cohorts held, from the frame's own diagnoses and into the ultimate,
# the account's floor binding and slack, the surrender charge running off and run off,
# premiums payable and stopped, the lapse past the payment term, the 미지급형's nil value
# and its value after paying, the 표준형's, a 갱신 and renewal commission's start in the
# frame, the validity adjustment, diagnosed lapses and the maturity.
AT_VALUATION = {
    "inside the 면책기간": lambda x: 0 < x.duration_mth_init() < _wait(x),
    "no 면책기간": lambda x: x.duration_mth_init() > 0 and _wait(x) == 0,
    "inside the 감액기간": lambda x: 0 < x.duration_mth_init() < x.reduction_months(),
    "the cohorts sparse": lambda x: 0 < x.duration_mth_init() - _wait(x) < 60,
    "the cohorts full": lambda x: x.duration_mth_init() - _wait(x) >= 60,
    "the ultimate opened": lambda x: (
        x.duration_mth_init() > 0 and x.pols_waived_ult_init() > 0.0),
    "a cohort graduated at the instant": lambda x: (
        x.duration_mth_init() > 0 and x.pols_waived_init(13) > 0.0),
    "the repricing carried": lambda x: x.premium_factor_init() > 1.0,
    "a 갱신 at t = 0": lambda x: (
        x.chassis() == "gaengsin" and x.duration_mth_init() > 0
        and x.duration_mth_init() % 120 == 0),
    "the 납입완료 at t = 0": lambda x: (
        x.pay_term() > 0 and x.duration_mth_init() == x.pay_months()),
    "the account exhausted at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.av_pp_init() == 0.0),
    "the 유사암 tier partly used": lambda x: x.similar_avail_init() < 1.0,
    "the 100세 계약해당일 alone": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "cover attaching in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == _wait(x) > 0),
    "the 감액기간 ending in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.reduction_months() > 0),
    "a graduation from the cohorts held": lambda x, t: (
        x.duration_mth_init() > 0 and 1 <= t <= 12
        and any(x.waived_grad_frac(t, k) > 0.0 for k in range(1, 6))),
    "a graduation from the frame's own diagnoses": lambda x, t: (
        t - 13 >= x.t_entry() and x.waived_grad_frac(t, 1) > 0.0),
    "a graduation into the ultimate": lambda x, t: x.waived_grad_frac(t, 5) > 0.0,
    "the account's floor binding": lambda x, t: _floor_binds(x, t),
    "the account above its floor": lambda x, t: x.av_pp(t) > 0.0,
    "the surrender charge running off": lambda x, t: x.surr_chg_pp(t) > 0.0,
    "the surrender charge run off": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) >= x.surr_chg_months()),
    "premiums payable": lambda x, t: x.prem_payable(t) == 1.0,
    "premiums stopped in cover": lambda x, t: (
        x.in_force(t) == 1.0 and x.prem_payable(t) == 0.0),
    "the lapse past the payment term": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > max(x.pay_months() // 12, 2)),
    "the 미지급형's nil value while paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.pay_term() > 0
        and x.duration_mth(t) < x.pay_months() and x.cv_std_pp(t) > 0.0),
    "the 미지급형's value after paying": lambda x, t: (
        x.cv_form() == "mijigeup" and x.pay_term() > 0 and x.cv_pp(t) > 0.0),
    "the 표준형's value": lambda x, t: x.cv_form() == "pyojun" and x.cv_pp(t) > 0.0,
    "a 갱신 in the frame": lambda x, t: (
        x.chassis() == "gaengsin" and t > x.t_entry() and x.is_active(t)
        and x.duration_mth(t) % 120 == 0),
    "renewal commission starting in the frame": lambda x, t: (
        t > x.t_entry() and x.duration_mth(t) == x.comm_renewal_start),
    "the validity adjustment": lambda x, t: x.void_prob() > 0.0,
    "diagnosed lapses": lambda x, t: x.lapse_rate_canc_mth(t) > 0.0,
    "the maturity": lambda x, t: x.pols_maturity(t) > 0.0,
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


def _partings(s_proj, sec_proj, month):
    """``{residual: (parting, tolerance)}``: the largest absolute parting of each residual
    of :data:`RESIDUALS` between S point ``s_proj`` and SEC row ``sec_proj``, at every
    argument S cached inside the row's frame, on SEC's clock, or at the same month for
    those on a cohort's own clock (:data:`CLOCKLESS`); and the tolerance the row's check
    holds the residual to (:func:`_tolerance`)."""
    found = {}
    end = sec_proj.proj_len()
    for name in sorted(RESIDUALS):
        shift = 0 if name in CLOCKLESS else month
        parting = 0.0
        for (t_s,) in _cached_args(s_proj.cells[name]):
            t = t_s - shift
            if 0 <= t < end:
                parting = max(parting, abs(s_proj.cells[name](t_s)
                                           - sec_proj.cells[name](t)))
        found[name] = (parting, _tolerance(sec_proj, name))
    return found


def _settle(records, case, model, key, s_proj=None):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, the splice's SEC model, and ``s_proj`` the S point it was compared with.  A
    T2 or T3 case calls this once it has compared the row, whatever the comparison found,
    so the row is released either way.  The record is :func:`_rule_breaches`'s, with the
    row's :func:`_branches` and its residuals' :func:`_partings` from S, and a row that
    raises is recorded as raising, which the rules test reports.
    """
    try:
        proj = projection(model, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["partings"] = (_partings(s_proj, proj, case[2]) if s_proj is not None
                              else {})
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [],
                  "branches": set(), "partings": {}, "failed": _raised(err)}
    finally:
        _release(model, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        s, sec = spliced
        _settle(records, case, sec, _row_key(sec, *case), _swept(s, case[1]))
    return records[case]


# ---------------------------------------------------------------------------
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first 66, through which the 면책기간 ends, the cohorts fill and the ultimate opens and
    ``Data``'s rules for each hold; each anniversary and the months either side of it; and
    the last 13 months of the frame.  With ``KRLIB_SEC_FULL=1``, every month.  Each after
    the twin's month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 67), *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s, points=None):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``,
    or on ``points``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        if points is not None and point_id not in points:
            continue
        end = projection(s, key).proj_len()
        found += [(point_id, d) for d in _every_state_months(end)]
    return found


def _refused_in_force(folder, refs):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``, read with
    ``refs`` set first: ``Data``'s refusal, or each row's ``proj_len()``'s, each by the line
    that names it.  Each row is released once asked (:func:`_release`)."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        try:
            model.Data.model_point_table()
            model.Data.diag_cohorts()
        except Exception as err:                # reported, with the rows' states
            return [f"Data: {_raised(err)}"]
        refused = []
        for key in point_keys(model):
            try:
                projection(model, key).proj_len()
            except Exception as err:            # reported, so every row is asked
                refused.append(_raised(err))
            _release(model, key)
        return refused
    finally:
        _release_all(model)
        model.close()


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing, ``claims`` at each
    kind of :data:`KINDS` and at none, its total, and ``claims_frac`` at each of its kinds,
    in every month before issue and at ``t = proj_len()``, the first month after the frame,
    which the count's look-ahead reads, against :data:`OUTSIDE_COVER`, the counts all 0.0;
    the buckets and the graduations at each bucket, 0.0.  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside the frame on the way.  A cell
    that raises is reported as a fault too, so the scan goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return None
        if want is not None and (got != want or type(got) is not type(want)):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
        return got

    end = p.proj_len()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t,), 0.0)]
        calls += [("claims_frac", (t, _code(p, kind)), 0.0) for kind in FRAC_KINDS]
        for k in range(1, 7):
            calls += [(name, (t, k), 0.0) for name in (
                "pols_waived_dur", "pols_minor_dur", "pols_waived_dur_frac",
                "pols_minor_dur_frac", "mort_rate_waived_mth", "mort_rate_minor_mth")]
            calls += [(name, (t, k), 1.0) for name in ("surv_waived", "surv_minor")]
        for k in range(1, 6):
            calls += [(name, (t, k), 0.0) for name in (
                "waived_grad", "minor_grad", "waived_grad_frac", "minor_grad_frac")]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside the frame: {read}")
    return faults


# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed as it ends (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, every state S reaches, the guards on its future rows, the block and
    the core's reach."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC
        row did not carry, or carried from the wrong instant, would make SEC part from S
        here, and nowhere else, because on a point issued at ``t = 0`` the two clocks
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a) and a recursion that opens at
        the wrong month.  The frame comparisons read SEC row ``t`` against S row ``t + d``
        in every column of ``result_cf`` and every column of ``result_pols`` both reports
        hold, failing frames that end apart.  The cell comparison then evaluates every cell
        of S's but :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame
        from month ``d`` on, moved onto SEC's clock: the counts at every timing, the twelve
        buckets, their exposures, the diagnoses, the 유사암 ledger, the account and the
        surrender value among them.  Each compares to 1e-9 relative with no absolute floor,
        but the residuals, which keep the floor of 1e-9, and the graduation flows, compared
        from ``t = 1``, 0 at ``t = 0`` on a row in force, their cohorts in the opening
        state; ``similar_used`` by its increments; and ``treat_cum_pp`` at its own months
        (:func:`_compare`).  An S cell this model lacked would fail it.

        The months straddle each event the cohorts carry: a cohort held at each lag
        graduates out of its bucket on a month of its own, and the companion read a month
        early or late, or a bucket's twelve vintages read as one, parts from S in the first
        year.  The row is then recorded for the rules test and released (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key, s_proj)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(self, spliced,
                                                                 splice_records, s_point,
                                                                 k):
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the 100세 계약해당일, in
        ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later, the validity adjustment of the splice's References among them.
        Each compares as the splice compares (:func:`_compare`).  Before issue every column
        of ``result_cf`` and ``result_pols`` is an exact zero, and the policies arrive in
        month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A recursion based at
        ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside the frame, and this is the only test that sees it.  The
        pre-issue rows are asserted present before they are asserted zero, in both reports:
        a frame that opened at issue would have none, and its zeros would hold of nothing.
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, "future", s_point, -k)
        sec_proj = projection(sec, key)
        try:
            df, pols = sec_proj.result_cf(), sec_proj.result_pols()
            assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
            for report, frame in (("result_cf", df), ("result_pols", pols)):
                assert list(frame.index[:k]) == list(range(k)), report
                assert (frame.loc[:k - 1] == 0.0).all().all(), report
            assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
            early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                                  if args[0] < k)
                     for name in DECREMENT_RATES}
            assert not any(early.values()), f"rates evaluated before issue: {early}"
        finally:
            del sec_proj
            _settle(splice_records, ("future", s_point, -k), sec, key, s_proj)

    def test_each_residual_floor_is_inside_its_check_and_above_its_partings(
            self, spliced, splice_records):
        """Each residual's floor in the comparisons with S is ten times inside its check's
        tolerance and at least ten times above the largest parting the grid measures
        (KRLIB-SEC-PLAN.md §4, *Decided at the review of M15*, refined).

        A floor looser than the check's tolerance compares nothing the check's bool does
        not, and one tighter than the parting the two models' roundings leave fails rows
        that continue S.  So on every row this run compares, the core by default and the
        full grid under ``KRLIB_SEC_FULL=1``, each residual's largest parting from S is
        recorded with the tolerance its check holds it to (:func:`_partings`), and the
        floor, :data:`FLOOR_SHARE` of that tolerance (:func:`_floor`), is held to at least
        ten times the parting, for the row where the parting is the largest share of its
        tolerance.  The three figures, the tolerance, the floor and the largest parting,
        are printed, a line a residual, which ``pytest -rP`` shows; the module's
        :data:`RESIDUAL_SCALES` states the full grid's.
        """
        worst = {}
        for case in sorted(_selected(GRID, CORE_GRID)):
            record = _record_of(spliced, splice_records, case)
            for name, (parting, tol) in record["partings"].items():
                if name not in worst or parting * worst[name][1] > worst[name][0] * tol:
                    worst[name] = (parting, tol, case)
        assert set(worst) == RESIDUALS, sorted(RESIDUALS - set(worst))
        for name, (parting, tol, case) in sorted(worst.items()):
            floor = FLOOR_SHARE * tol
            print(f"{name}: tolerance {float(tol):.3e}, floor {float(floor):.3e}, largest "
                  f"parting {float(parting):.3e} at {_case_id(*case)}")
            assert floor * 10.0 <= tol * (1.0 + 1e-12), (name, floor, tol)
            assert parting * 10.0 <= floor, (name, _case_id(*case), parting, floor)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names and points issued
        later, and on each the reports, the checks, the full sweep and C4's also are run
        first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, and a graduation's look-back, 13 months to
          bucket 1's entry and 12 to a later bucket's, goes negative in the first year of a
          point in force, where the cohorts held are its own.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised.

        :data:`OWN_CLOCK`'s cells, ``treat_cum_pp`` and its check's residual, take the
        months since a diagnosis, not a month from the valuation date, and are admitted by
        name (KRLIB-SEC-PLAN.md §6.5, *Decided* 3).  Each row was scanned by the T2 or T3
        case that compared it (:func:`_settle`), and a row no case has scanned is scanned
        here.  The core case covers the core's rows, the full case every other row of the
        full grid, with ``KRLIB_SEC_FULL=1``.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        found = {what: [] for what in ("negative", "early", "ahead", "raised")}
        failed = []
        for case in cases:
            record, where = _record_of(spliced, splice_records, case), _case_id(*case)
            for what, lines in found.items():
                lines += [f"{where}: {line}" for line in record[what]]
            if record["failed"]:
                failed.append(f"{where}: {record['failed']}")
        assert cases, f"the {grid} grid has no rows"
        assert not failed, f"rows that raised: {failed[:10]}"
        said = {"raised": "calls the full sweep found raising",
                "negative": "called before the valuation date",
                "early": "read before issue from the books",
                "ahead": "read beyond t + 1"}
        for what, lines in found.items():
            assert not lines, f"{said[what]}: {lines[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Cancer_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator, its cohorts with
        it, at the edges of its windows, or with ``KRLIB_SEC_FULL=1`` at every month of its
        frame (:func:`_every_state_months`), into one table beside the twins: ``Data``
        reads it and its cohorts, and no row's ``proj_len()`` refuses it
        (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The inputs move the states S
        reaches: the incidence loading moves the healthy share, the cohorts, the ultimates,
        the 유사암 tier and the account; the 예정이율 the account; the diagnosed lapse
        loading the no-waiver point's states; the repricing the factor; and a mortality
        factor that takes the cap to 1 at 99 leaves rows that hold no life at all, split as
        at issue.  So the test runs on each set of inputs on which those states differ
        (precised at M9):

        * the splice's, its points under :data:`SPLICED_REFS` (``spliced``), by default;
        * and with ``KRLIB_SEC_FULL=1``: S as shipped; S under :data:`MOVED_REFS`, its
          incidence loaded by 1.3, its 예정이율 4% and its diagnosed lapse tripled; and S
          under :data:`CAPPED_REFS`, its mortality 3.5 times the table, on the male points,
          the cap binding at 99 and the frame's last rows holding no life.

        ``Cancer_KR_SEC`` refuses no state ``Cancer_KR_S`` reaches on these inputs, so none
        is set aside.
        """
        sets = {"spliced": (spliced[0], SPLICED_REFS, None)}
        if SEC_FULL:
            sets["shipped"] = (None, {}, None)
            sets["moved"] = (None, MOVED_REFS, None)
            sets["capped"] = (None, CAPPED_REFS, CAPPED_POINTS)
        found, states = {}, {}
        for tag, (s, refs, points) in sets.items():
            own = s is None
            if own:
                s = mx.read_model(model_path(TWIN), name=_name(f"every_{tag}"))
                for ref, value in refs.items():
                    setattr(s.Projection, ref, value)
            try:
                reached = _states(s, points)
                table, companions = build_sec_table(_spec(reached), s)
                assert len(table) == len(s.Data.model_point_table()) + len(reached)
                folder = _sec_inputs(tmp_path / tag, table, cohorts=companions[COHORTS])
                states[tag] = table.set_index(["source_policy_id", "source_mth"])
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            finally:
                if own:
                    _release_all(s)
                    s.close()
        assert not found, found
        if SEC_FULL:
            both = states["shipped"].index.intersection(states["moved"].index)
            apart = [c for c in ("pols_healthy_init", "pols_waived_ult_init",
                                 "similar_avail_init", "av_pp_init")
                     if not (states["shipped"].loc[both, c]
                             == states["moved"].loc[both, c]).all()]
            assert len(apart) == 4, apart
            empty = states["capped"]
            assert (empty["policy_count"] == 0.0).any(), "no row holds no life"

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the committed points and the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside the frame each cell holds :data:`OUTSIDE_COVER`'s value, and reads no
        rate.

        On every committed point, in every month before issue and in the first month after
        the frame, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts, the buckets and the graduations are 0, the
        survival factors 1.  So afterwards none of :data:`IN_COVER_ONLY` may hold a value
        from outside the frame: ``is_active``'s docstring promises that outside it no count
        evaluates a rate, and no table is read at an attained age or a policy year the
        policy does not have.  The committed table's one point issued after the valuation
        date is the no-waiver point 13 months on, so the same scan runs on the splice's
        future rows, the core's or, with ``KRLIB_SEC_FULL=1``, all of them.  Each row is
        made afresh first and released after.

        Several of these guards change no number the frame shows: once the counts are zero
        outside the frame, every cash flow is too, and an unguarded value multiplies a
        zero count.  They are held here because they are what the docstrings promise a
        caller, and because the C step needs them: a table read at an age or a policy year
        the policy does not have would wrap round in a compiled model rather than fail
        (USLIB-SEC-PLAN.md F4, R1).
        """
        faults = []
        model = mx.read_model(model_path(SEC), name=_name("cover"))
        try:
            table = model.Data.model_point_table()
            for key, point_id in zip(point_keys(model), table.index):
                faults += _outside_cover_faults(projection(model, key), f"point {point_id}")
                _release(model, key)
        finally:
            _release_all(model)
            model.close()
        sec = spliced[1]
        futures = _selected(FUTURES, CORE_FUTURES)
        for s_point, k in futures:
            key = _row_key(sec, "future", s_point, -k)
            if key in sec.Projection.itemspaces:
                _release(sec, key)
            try:
                faults += _outside_cover_faults(projection(sec, key),
                                                _case_id("future", s_point, -k))
            finally:
                _release(sec, key)
        assert futures and not faults, (
            f"{len(faults)} faults outside the frame, first:\n  "
            + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 6's twin, the point restated at month 120 and the point issued 12 months
        on, summed as ``run_sec.py --block`` sums them, are indexed 0..432 and equal S's
        frame added to itself moved 120 months earlier and 12 months later.  A model whose
        frames sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 6, 120), ("future", 6, -12))
        keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
        assert len(keys) == 2, "the block's rows are the core's"
        twin = _row_key(sec, "twin", 6, 0)
        try:
            frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
        finally:
            for key in (twin, *keys):
                _release(sec, key)
        block = pd.concat(frames).groupby(level="t").sum()
        sdf = _swept(s, 6).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 120).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(433))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table,
        each property below holds of some core case: both sexes; the two envelope ages'
        neighbours, the oldest point and the youngest's frame; each payment term, 면책기간,
        감액기간, chassis, waiver trigger and surrender form; each module on and off; the
        pre-2022 유사암 ratio; and each kind of valuation month: inside the 면책기간, an
        anniversary, the month before one and the months between, the frame's last covered
        month and its 100세 계약해당일 alone.  And of some core future case: issued off the
        valuation anniversaries and on them, more than a year on, and the horizon itself.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the cohorts sparse and full and a cohort graduating at the instant, the
        repricing carried, a 갱신 and the 납입완료 at ``t = 0``, the account exhausted at
        ``t = 0``; and every branch and both sides of every ``min`` and ``max`` the full
        grid
        reaches: cover attaching and the 감액기간 ending in the frame, a graduation from the
        cohorts held, from the frame's own diagnoses and into the ultimate, the account's
        floor binding and slack, the surrender charge running off and run off, the
        surrender value's three forms, a 갱신 and renewal commission's start in the frame,
        the validity adjustment, diagnosed lapses and the maturity.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table()

        def at(p, column):
            return s_table.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "issue age 65": lambda k, p, d: at(p, "issue_age") == 65,
            **{f"pay_term_y {v}": (lambda k, p, d, v=v: at(p, "pay_term_y") == v)
               for v in (0, 10, 20, 30)},
            **{f"wait_months {v}": (lambda k, p, d, v=v: at(p, "wait_months") == v)
               for v in (0, 3)},
            **{f"reduction_months {v}":
               (lambda k, p, d, v=v: at(p, "reduction_months") == v)
               for v in (0, 12, 24)},
            **{f"{c} {v}": (lambda k, p, d, c=c, v=v: at(p, c) == v)
               for c, vs in (("chassis", ("bi_gaengsin", "gaengsin")),
                             ("waiver_trigger", ("cancer_diag", "none")),
                             ("cv_form", ("mijigeup", "pyojun")))
               for v in vs},
            **{f"{m} {v}": (lambda k, p, d, m=m, v=v: at(p, m) == v)
               for m in ("diag_module", "hosp_module", "surg_module", "treat_module")
               for v in (0, 1)},
            "the 70% 유사암 ratio": lambda k, p, d: at(p, "similar_ratio") == 0.7,
            "inside the 면책기간": lambda k, p, d: d < at(p, "wait_months"),
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the last covered month": lambda k, p, d: d == FRAME[p] - 2,
            "at the 100세 계약해당일 alone": lambda k, p, d: d == FRAME[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(spliced, splice_records, case)["branches"]
        missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
        assert not missing, f"no core row reaches: {missing}"
        if SEC_FULL:
            beyond = set()
            for case in GRID:
                if case not in CORE_GRID:
                    beyond |= _record_of(spliced, splice_records, case)["branches"]
            assert beyond <= reached, (
                f"the full grid alone reaches: {sorted(beyond - reached)}")


# The every-state test's other sets of inputs, on the full grid (its docstring): the
# incidence loaded by 1.3, the 예정이율 at 4% and the diagnosed lapse tripled, on which the
# healthy share, the cohorts, the ultimates, the 유사암 tier and the account each reach
# states the shipped References do not; and the mortality factor at 3.5, which takes the cap
# to 1 at attained age 99 on the male points, where every life dies in the month, and leaves
# the frame's last rows holding none.
MOVED_REFS = {"inc_be_factor": 1.3, "prem_int_rate": 0.04, "lapse_canc_factor": 3.0}
CAPPED_REFS = {"mort_be_factor": 3.5}
CAPPED_POINTS = (1, 3, 5, 6, 8, 10)


def _cohorts_for(table):
    """The committed cohorts of the points ``table`` holds, those of every other point
    dropped, so that a table of the test's own making reads with the cohorts its rows
    have."""
    cohorts = _committed_cohorts()
    return cohorts[cohorts["point_id"].isin(table.index)].reset_index(drop=True)


# ---------------------------------------------------------------------------
# D5's chains, called cold at the contract's longest cover
#
# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates,
# a graduation's look-back and Data's first reads of its tables.  KRLIB-SEC-PLAN.md §6.5
# measured T + 10 on its prototype's composite design and T + 12 on the no-waiver one, and
# M11 measured on a model just read, at the contract's longest cover, issued at 15 and run
# to the 100세 계약해당일, a frame of 1,021 months, and 120 months on: a cold net_cf in the
# last month runs 12 cells beyond its chain on both designs, each head below it fewer.
# Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of
# two cells a month, as Cancer_KR_S's buckets ran through their exposures, runs a frame's
# length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing or bucket it takes, or None).  The
# count's head; the never-diagnosed share; the ultimate buckets of both diagnosed states,
# which read every graduation below them; the 유사암 ledger's use, through the ledger; the
# account; and net_cf over them all.  Each runs back to t_entry().
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_healthy_frac", None),
               ("pols_waived_dur_frac", 6), ("pols_minor_dur_frac", 6),
               ("similar_used", None), ("av_pp", None))

# The rows the default run calls cold, of the four the full grid does (_longest_rows): the
# composite design issued now and the no-waiver design 120 months on.
COLD_CORE = ("composite now", "no-waiver later")


def _chain_args(p, cell, timing):
    """The arguments the chain head ``cell`` is called at on ``p``: the last month of the
    frame, with the timing or the bucket where it takes one."""
    last = p.proj_len() - 1
    if timing is None:
        return (last,)
    return (last, _code(p, timing) if isinstance(timing, str) else timing)


def _cold_depth(proj, cell, args):
    """How many cells deep ``cell(*args)`` runs on ``proj``, by modelx's stack trace."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    level = deepest = 0
    for event, *_ in trace:
        level += 1 if event == "ENTER" else -1
        deepest = max(deepest, level)
    return deepest


def _longest_rows():
    """The contract's longest cover, every module on, issued now and 120 months on, on the
    composite design and the no-waiver one, and each row's frame and ``t_entry()``.

    S point 5's twin, issued at 15, the youngest age the contract issues, which holds every
    module, its premium waived on a 일반암, and the same point on the no-waiver 표준형
    design, whose diagnosed lives keep paying and lapsing, each issued now and 120 months
    on, the shipped ``future_horizon_mth``: frames of 1,021 and 1,141 months, the longest
    ``proj_len()`` admits, whose chains stop at ``t_entry()``.  Returns ``(rows,
    frames)``, ``frames`` as ``(name, label, months, t_entry)``.
    """
    committed = _committed()
    youngest = _label(committed, "twin", 5, 0)
    top = committed.index.max()
    labels = [youngest, top + 1, top + 2, top + 3]
    rows = committed.loc[[youngest] * 4].set_axis(labels).rename_axis("point_id")
    rows = _then(_set("duration_mth", [top + 1, top + 3], -120),
                 _set("waiver_trigger", [top + 2, top + 3], "none"),
                 _set("cv_form", [top + 2, top + 3], "pyojun"),
                 _set("policy_id", [top + 1, top + 2, top + 3], "KR-CA-COLD"))(rows)
    frames = (("composite now", youngest, 1021, 0),
              ("composite later", top + 1, 1141, 120),
              ("no-waiver now", top + 2, 1021, 0),
              ("no-waiver later", top + 3, 1141, 120))
    return rows, frames


@pytest.fixture(scope="class")
def cold_folder(tmp_path_factory):
    """The inputs of :func:`_longest_rows`'s rows, in a folder of their own."""
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows,
                         cohorts=_cohorts_for(rows))
    return folder, frames


# The builtins that make text of what they are given, and the methods that make text of
# what they are called on, or join or format it (_text_faults), as uklib's have them
# (UKLIB-SEC-PLAN.md, M10).
TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})


def _is_text(node):
    """Whether ``node`` is text by its form: a string constant, an f-string, a call of
    :data:`TEXT_CALLS` or :data:`TEXT_METHODS`, or a ``+`` or ``%`` with text either
    side."""
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str)
    if isinstance(node, ast.JoinedStr):
        return True
    if isinstance(node, ast.Call):
        func = node.func
        return ((isinstance(func, ast.Name) and func.id in TEXT_CALLS)
                or (isinstance(func, ast.Attribute) and func.attr in TEXT_METHODS))
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod)):
        return _is_text(node.left) or _is_text(node.right)
    return False


def _text_faults(cells):
    """Each place ``cells``' formula formats text, or raises other than a constant, as
    ``(line, what)``.

    Every ``raise`` must call one exception on one string constant, ``raise
    ValueError("invalid timing")``, nothing else: a message built anywhere, at the raise
    or into a local before it, is code in the cell's frame.  And nothing else in the
    formula may format text: no f-string, no call of :data:`TEXT_CALLS` or
    :data:`TEXT_METHODS` and no name of the first, and no ``+`` or ``%`` with text either
    side (:func:`_is_text`).  A ``%`` or ``+`` on numbers formats none.  This is the half
    of uklib's form (UKLIB-SEC-PLAN.md, M10) that stage ``"E"`` can hold, as jplib's Term
    held it from its M1's rework: this model's timings and kinds are strings, which its
    chain cells compare, so the other half, which refuses every other string constant,
    waits for the C step, which makes them int codes (JPLIB-SEC-PLAN.md §4, *Settled by
    Term's E step*).
    """
    func = ast.parse(cells.formula.source).body[0]
    body = func.body
    doc = (body[0].value if body and isinstance(body[0], ast.Expr)
           and isinstance(body[0].value, ast.Constant)
           and isinstance(body[0].value.value, str)
           else None)
    raised, faults = set(), []
    for node in ast.walk(func):
        if isinstance(node, ast.Raise):
            exc = node.exc
            if (isinstance(exc, ast.Call) and not exc.keywords and len(exc.args) == 1
                    and isinstance(exc.args[0], ast.Constant)
                    and isinstance(exc.args[0].value, str)):
                raised.add(exc.args[0])
            else:
                faults.append((node.lineno, "raises other than one string constant"))
    for node in ast.walk(func):
        if node is doc or node in raised:
            continue
        if isinstance(node, ast.JoinedStr):
            faults.append((node.lineno, "an f-string"))
        elif isinstance(node, ast.Name) and node.id in TEXT_CALLS:
            faults.append((node.lineno, f"{node.id}, which makes text"))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in TEXT_METHODS):
            faults.append((node.lineno, f".{node.func.attr}(), which makes text"))
        elif (isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod))
                and (_is_text(node.left) or _is_text(node.right))):
            faults.append((node.lineno, "a + or % on text"))
    return sorted(set(faults))


def _deepest_stack(proj, cell, args):
    """``(deepest, held)``: the cells on modelx's stack where ``cell(*args)`` on ``proj``
    runs deepest, from the call down, each by name; and every cell some stack of the call
    held twice or more, a cell a chain recurses through, whichever path is the deepest."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest, counts, held = [], [], {}, set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            stack.append(name)
            counts[name] = counts.get(name, 0) + 1
            if counts[name] > 1:
                held.add(name)
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            counts[stack.pop()] -= 1
    return deepest, held


# The cells the chains recurse through, one a chain: the never-diagnosed share, the twelve
# buckets' two cells, the 유사암 ledger and its use, and the account.  Each must be among
# those the chain-refusal test checks.
CHAIN_CELLS = frozenset({"pols_healthy_frac", "pols_waived_dur_frac", "pols_minor_dur_frac",
                         "similar_avail", "similar_used", "av_pp"})


class TestTheColdChains:
    """D5's chains, called cold, each head on a model read for it: their depth, and what
    the cells they recurse through hold."""

    # modelx warns as its stack trace starts and stops, which is all the test does with it.
    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_folder, grid):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, no more
        (D5).

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the
        stack on every platform (F7); ``Cancer_KR_S``'s buckets run two cells a month,
        through their exposures, its cold ``net_cf`` ``2T + 10`` deep, 2,050 at the
        longest cover (KRLIB-SEC-PLAN.md §6.5, *Measurements*).  On a model just read,
        nothing is cached, so modelx's stack trace counts how deep a call runs, against one
        cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of the frame, each on a read of its own, at
        the contract's longest cover, issued at 15 and run to the 100세 계약해당일, issued now
        and 120 months on, on the composite design and the no-waiver one, every module on
        (:func:`_longest_rows`), each row's frame asserted first, as uslib's §7.5 *Record —
        M5* and uklib's M1 ask.  The default run takes :data:`COLD_CORE`'s two rows, the
        full grid the other two.
        """
        folder, frames = cold_folder
        found = []
        for name, label, months, entry in frames:
            if (name in COLD_CORE) != (grid == "core"):
                continue
            for cell, timing in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("cold"))
                try:
                    p = _point(fresh, label)
                    assert p.proj_len() == months and p.t_entry() == entry, label
                    assert p.age(p.proj_len() - 1) == 100, label
                    args = _chain_args(p, cell, timing)
                    depth, chain = _cold_depth(p, cell, args), args[0] - entry
                    if not chain <= depth <= chain + CHAIN_OVERHEAD:
                        found.append(f"{name}: {cell}{args} cold runs {depth} cells deep, "
                                     f"where one cell a month back to t_entry(), {entry}, "
                                     f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
                    del p
                finally:
                    _release_all(fresh)
                    fresh.close()
        assert not found, found

    # modelx warns as its stack trace starts and stops, which is all the test does with it.
    @pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, cold_folder):
        """No cell a cold call's deepest path holds more than once formats text
        (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §0 and UKLIB-SEC-PLAN.md's M10).

        A compiled cell's C frame holds the code that formats each of its messages, whether
        a run reaches it or not, and a chain holds a frame of each cell it recurses through
        at each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB
        of C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So
        every refusal of this model whose message is formatted sits in a cell no chain
        recurses through: ``proj_len()``, which every report reads first, and
        ``mort_rate``, which names an age below the table, held once at a chain's foot.  On
        a model just read, at the contract's longest cover, issued now on the composite
        design (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the
        last month, under modelx's stack trace, and the cells on each stack it builds are
        counted.  A cell some stack holds twice or more is one a chain recurses through;
        none of them may format text anywhere in its formula, at a raise, in an error
        branch or into a local, nor raise other than one exception on one string constant
        (:func:`_text_faults`): the frame holds a message's code whether or not its branch
        runs.  :data:`CHAIN_CELLS` must be among the cells checked, or the test would check
        less than it says.
        """
        folder, frames = cold_folder
        found, checked = [], set()
        for name, label, months, entry in frames:
            if name != "composite now":
                continue
            for cell, timing in CHAIN_HEADS:
                fresh = mx.read_model(folder, name=_name("deepest"))
                try:
                    p = _point(fresh, label)
                    args = _chain_args(p, cell, timing)
                    stack, held = _deepest_stack(p, cell, args)
                    assert len(stack) > args[0] - entry, (label, cell, len(stack))
                    checked |= held
                    for n in sorted(held):
                        faults = _text_faults(p.cells[n])
                        if faults:
                            found.append(f"{cell}{args}: {n}, held twice or more on a "
                                         f"path of the call, formats text: {faults}")
                    del p
                finally:
                    _release_all(fresh)
                    fresh.close()
        assert CHAIN_CELLS <= checked, sorted(checked)
        assert not found, found


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11 to 18, the
# anchor cell at 2, 12, 16, 63, 64, 240, 447 and 720; 19, the female anchor at 64; 20, the
# 갱신형 point at 120; 21, female 30 at 24; 22, the youngest at 1020; 23, the oldest at
# 120; 24, the diagnosis-only point at 540; 25, the point without the diagnosis module at
# 64; 26 and 27, the no-waiver 표준형 point at 84 and 240; 28, the 30년납 point at 360;
# 29, the no-waiver point issued 13 months on; and the K14 row, 30, the 갱신형 point at 245
# under a 5% repricing.  A {file} in a message is the table's filename: every case is read
# by one model, from a file of its own (the malformed fixture).


def _drop(column):
    if column == "point_id":
        return lambda table: table.reset_index(drop=True)
    return lambda table: table.drop(columns=column)


def _count(points):
    return (f"{{file}}: policy_count must be a number, zero or more; it is not at point_id "
            f"{points}")


def _whole(column, points):
    return f"{{file}}: {column} must be a whole number; it is not at point_id {points}"


def _below(column, points):
    return f"{{file}}: {column} must be below 2**53 in size; it is not at point_id {points}"


def _flag(column, points):
    return f"{{file}}: {column} must be 0 or 1; it is not at point_id {points}"


def _code_set(column, codes, points):
    return (f"{{file}}: {column} must be {' or '.join(codes)}; it is not at point_id "
            f"{points}")


def _menu(column, what, points):
    return (f"{{file}}: {column} must be {what}, the contract's menu; it is not at "
            f"point_id "
            f"{points}")


def _unit(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _above_0(column, points):
    return f"{{file}}: {column} must be a number above 0; it is not at point_id {points}"


def _issued(column, value, points):
    return (f"{{file}}: {column} must be {value} on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


def _ultimate(column, points):
    return (f"{{file}}: {column} must be 0 before duration_mth reaches the 면책기간 plus 61 "
            f"months, when the first cohort leaves its fifth select year; it is not at "
            f"point_id {points}")


NAN = float("nan")
EXPIRY = "100, the 100세 계약해당일"
PAY = "0 (전기납), 10, 20 or 30 years"
WAIT = "0 or 3 months"
REDUCTION = "0, 12 or 24 months"
FACTOR_ONE = ("{file}: premium_factor_init must be 1 unless the chassis is gaengsin; it is "
              "not at point_id {points}")
HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [29]")

MALFORMED = [
    ("no point_id column", _drop("point_id"), "{file} has no point_id column"),
    ("no policy_count column", _drop("policy_count"), "{file} has no policy_count column"),
    ("no duration_mth column", _drop("duration_mth"), "{file} has no duration_mth column"),
    *[(f"no {c} column", _drop(c), f"{{file}} has no {c} column")
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init", "av_pp_init", "premium_factor_init", "policy_id",
                "issue_age", "pay_term_y", "wait_months", "diag_module", "cv_form")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[16]]]),
     "{file}: point_id [16] appears more than once"),
    ("a negative count", _set("policy_count", [16], -0.1), _count([16])),
    ("a count one float below 0", _set("policy_count", [17], math.nextafter(0.0, -1.0)),
     _count([17])),
    ("a blank count", _set("policy_count", [17], NAN), _count([17])),
    ("two bad counts", _set("policy_count", [16, 18], -1.0), _count([16, 18])),
    ("a text count", _set("policy_count", [19], "abc"), _count([19])),
    ("an infinite count", _set("policy_count", [19], float("inf")), _count([19])),
    ("a fractional duration", _set("duration_mth", [16], 240.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [16]"),
    ("a blank duration", _set("duration_mth", [29], NAN),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [29]"),
    ("a duration at 2**53", _set("duration_mth", [16], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [16]"),
    ("a policy issued 121 months on", _set("duration_mth", [29], -121), HORIZON_121),
    *[(f"{m} at {name}", _set(m, [p], value), _flag(m, [p]))
      for m, p in (("hosp_module", 16), ("surg_module", 20), ("treat_module", 23),
                   ("diag_module", 1))
      for name, value in (("0.5", 0.5), ("2", 2), ("a blank", NAN), ("a text", "on"))],
    ("a blank policy_id", _set("policy_id", [16], NAN),
     "{file}: policy_id must be text; it is not at point_id [16]"),
    ("an unknown sex", _set("sex", [16], "X"), _code_set("sex", ("M", "F"), [16])),
    ("a blank sex", _set("sex", [2], NAN), _code_set("sex", ("M", "F"), [2])),
    ("an unknown chassis", _set("chassis", [20], "renewable"),
     _code_set("chassis", ("bi_gaengsin", "gaengsin"), [20])),
    ("the disability waiver trigger", _set("waiver_trigger", [16], "disability"),
     _code_set("waiver_trigger", ("cancer_diag", "none"), [16])),
    ("an unknown surrender form", _set("cv_form", [26], "standard"),
     _code_set("cv_form", ("mijigeup", "pyojun"), [26])),
    ("an issue age of 40.5", _set("issue_age", [16], 40.5), _whole("issue_age", [16])),
    ("a blank issue age", _set("issue_age", [1], NAN), _whole("issue_age", [1])),
    ("a text issue age", _set("issue_age", [1], "forty"), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [1], float("inf")),
     _whole("issue_age", [1])),
    ("an issue age at 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("an expiry of 100.5", _set("expiry_age", [16], 100.5), _whole("expiry_age", [16])),
    ("an expiry at 2**53", _set("expiry_age", [16], 2.0 ** 53),
     _below("expiry_age", [16])),
    ("a payment term of 20.5", _set("pay_term_y", [16], 20.5), _whole("pay_term_y", [16])),
    ("a payment term at 2**53", _set("pay_term_y", [16], 2.0 ** 53),
     _below("pay_term_y", [16])),
    ("a wait of 2.5 months", _set("wait_months", [11], 2.5), _whole("wait_months", [11])),
    ("a wait at 2**53", _set("wait_months", [11], 2.0 ** 53), _below("wait_months", [11])),
    ("a 감액기간 of 12.5 months", _set("reduction_months", [12], 12.5),
     _whole("reduction_months", [12])),
    ("a 감액기간 at 2**53", _set("reduction_months", [12], 2.0 ** 53),
     _below("reduction_months", [12])),
    ("an expiry at 90", _set("expiry_age", [1], 90), _menu("expiry_age", EXPIRY, [1])),
    ("an expiry at 110", _set("expiry_age", [16], 110),
     _menu("expiry_age", EXPIRY, [16])),
    ("a 15-year payment term", _set("pay_term_y", [16], 15),
     _menu("pay_term_y", PAY, [16])),
    ("a negative payment term", _set("pay_term_y", [1], -5), _menu("pay_term_y", PAY, [1])),
    ("a one-year payment term", _set("pay_term_y", [1], 1), _menu("pay_term_y", PAY, [1])),
    ("a 90-year payment term", _set("pay_term_y", [1], 90), _menu("pay_term_y", PAY, [1])),
    ("a one-month wait", _set("wait_months", [16], 1), _menu("wait_months", WAIT, [16])),
    ("a six-month 감액기간", _set("reduction_months", [16], 6),
     _menu("reduction_months", REDUCTION, [16])),
    ("a sum assured of 0", _set("sum_assured", [16], 0.0), _above_0("sum_assured", [16])),
    ("a negative sum assured", _set("sum_assured", [1], -1.0),
     _above_0("sum_assured", [1])),
    ("a blank sum assured", _set("sum_assured", [1], NAN), _above_0("sum_assured", [1])),
    ("a premium of 0", _set("premium", [16], 0.0), _above_0("premium", [16])),
    ("an infinite premium", _set("premium", [16], float("inf")), _above_0("premium", [16])),
    ("a 유사암 ratio one float below 0",
     _set("similar_ratio", [16], math.nextafter(0.0, -1.0)),
     _unit("similar_ratio", [16])),
    ("a 유사암 ratio one float past 1", _set("similar_ratio", [16], math.nextafter(1.0, 2.0)),
     _unit("similar_ratio", [16])),
    ("a blank 유사암 ratio", _set("similar_ratio", [16], NAN),
     _unit("similar_ratio", [16])),
    *[(f"{c} one float past 1", _set(c, [16], math.nextafter(1.0, 2.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init")],
    *[(f"{c} one float below 0", _set(c, [16], math.nextafter(0.0, -1.0)), _unit(c, [16]))
      for c in ("pols_healthy_init", "pols_waived_ult_init", "pols_minor_ult_init",
                "similar_avail_init")],
    ("a blank healthy share", _set("pols_healthy_init", [16], NAN),
     _unit("pols_healthy_init", [16])),
    ("an account one float below 0", _set("av_pp_init", [16], math.nextafter(0.0, -1.0)),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("an infinite account", _set("av_pp_init", [16], float("inf")),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("a blank account", _set("av_pp_init", [16], NAN),
     "{file}: av_pp_init must be a number, zero or more; it is not at point_id [16]"),
    ("a repricing factor of 0", _set("premium_factor_init", [30], 0.0),
     _above_0("premium_factor_init", [30])),
    ("a blank repricing factor", _set("premium_factor_init", [30], NAN),
     _above_0("premium_factor_init", [30])),
    ("a twin partly diagnosed", _set("pols_healthy_init", [1], 0.99),
     _issued("pols_healthy_init", 1, [1])),
    ("a twin with an ultimate", _set("pols_waived_ult_init", [2], 0.01),
     _issued("pols_waived_ult_init", 0, [2])),
    ("a future point with an ultimate", _set("pols_minor_ult_init", [29], 0.01),
     _issued("pols_minor_ult_init", 0, [29])),
    ("a twin with the 유사암 tier used", _set("similar_avail_init", [3], 0.99),
     _issued("similar_avail_init", 1, [3])),
    ("a twin with an account", _set("av_pp_init", [4], 1.0), _issued("av_pp_init", 0, [4])),
    ("a future point repriced", _set("premium_factor_init", [29], 1.05),
     _issued("premium_factor_init", 1, [29])),
    ("a 비갱신형 point repriced", _set("premium_factor_init", [16], 1.05),
     FACTOR_ONE.replace("{points}", "[16]")),
    # S never uses the 유사암 tier on a point without the diagnosis module, which pays it.
    ("the 유사암 tier used without the diagnosis module",
     _set("similar_avail_init", [25], math.nextafter(1.0, 0.0)),
     "{file}: similar_avail_init must be 1 where diag_module is 0, the 유사암 benefit never "
     "paid without the module; it is not at point_id [25]"),
    ("an ultimate at W + 60", _set("pols_waived_ult_init", [14], 1e-9),
     _ultimate("pols_waived_ult_init", [14])),
    ("a 특정소액암 ultimate at W + 60", _set("pols_minor_ult_init", [14], 1e-9),
     _ultimate("pols_minor_ult_init", [14])),
    ("an ultimate on the 갱신형 point at 60",
     _then(_set("duration_mth", [20], 60), _set("pols_waived_ult_init", [20], 1e-9)),
     _ultimate("pols_waived_ult_init", [20])),
    # Each row below breaks two rules and is named by the first, one in each stretch of the
    # list (JPLIB-SEC-PLAN.md §4, *Decided at the review of M17*).
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [16], -1.0), _set("duration_mth", [17], 0.5)),
     _count([16])),
    ("a flag of 2 and an unknown sex (rules 6, 7)",
     _then(_set("diag_module", [16], 2), _set("sex", [17], "X")),
     _flag("diag_module", [16])),
    ("an unknown code and an issue age of 40.5 (rules 7, 8)",
     _then(_set("cv_form", [16], "x"), _set("issue_age", [17], 40.5)),
     _code_set("cv_form", ("mijigeup", "pyojun"), [16])),
    ("a wait of 2.5 and an expiry at 90 (rules 8, 9)",
     _then(_set("wait_months", [16], 2.5), _set("expiry_age", [17], 90)),
     _whole("wait_months", [16])),
    ("a 15-year term and a premium of 0 (rules 9, 10)",
     _then(_set("pay_term_y", [16], 15), _set("premium", [17], 0.0)),
     _menu("pay_term_y", PAY, [16])),
    ("a premium of 0 and a healthy share past 1 (rules 10, 11)",
     _then(_set("premium", [16], 0.0), _set("pols_healthy_init", [17], 1.1)),
     _above_0("premium", [16])),
    ("a healthy share past 1 and a twin's account (rules 11, 12)",
     _then(_set("pols_healthy_init", [16], 1.1), _set("av_pp_init", [1], 1.0)),
     _unit("pols_healthy_init", [16])),
    ("a twin's account and a 비갱신형 point repriced (rules 12, 13)",
     _then(_set("av_pp_init", [1], 1.0), _set("premium_factor_init", [16], 1.05)),
     _issued("av_pp_init", 0, [1])),
    ("a 비갱신형 point repriced and the 유사암 tier used without the module (rule 13)",
     _then(_set("premium_factor_init", [16], 1.05),
           _set("similar_avail_init", [25], 0.5)),
     FACTOR_ONE.replace("{points}", "[16]")),
    ("a 비갱신형 point repriced and an early ultimate (rules 13, 14)",
     _then(_set("premium_factor_init", [16], 1.05),
           _set("pols_waived_ult_init", [14], 1e-9)),
     FACTOR_ONE.replace("{points}", "[16]")),
]


def _cohort_set(column, lines, value):
    """An edit of the cohorts that writes ``value`` into ``column`` on ``lines``, the
    file's lines, the header line 1."""
    def edit(cohorts):
        cells = cohorts[column].astype(object)
        at = cohorts.index.isin([line - 2 for line in lines])
        return cohorts.assign(**{column: cells.where(~at, value)})
    return edit


def _lines_of(point, lags):
    """The committed cohorts' lines, the header line 1, of ``point``'s ``lags``."""
    cohorts = _committed_cohorts()
    at = cohorts.index[(cohorts["point_id"] == point) & cohorts["lag"].isin(lags)]
    return (at + 2).tolist()


# The cohorts' faults, each read with the committed table, as (case, the edit of the
# cohorts, the message after the file's name).  The committed cohorts hold point 12's lags
# 1 to 9 on lines 2 to 10, then point 13's 1 to 13, point 14's 1 to 60 and so on.
COHORTS_MALFORMED = [
    ("no lag column", lambda c: c.drop(columns="lag"), "{file} has no lag column"),
    ("no pols_minor_init column", lambda c: c.drop(columns="pols_minor_init"),
     "{file} has no pols_minor_init column"),
    ("a fractional lag", _cohort_set("lag", [2], 1.5),
     "{file}: lag must be a whole number; it is not on line [2]"),
    ("a blank point_id", _cohort_set("point_id", [3], NAN),
     "{file}: point_id must be a whole number; it is not on line [3]"),
    ("a lag at 2**53", _cohort_set("lag", [2], 2.0 ** 53),
     "{file}: lag must be below 2**53 in size; it is not on line [2]"),
    ("a point the table lacks", _cohort_set("point_id", [2], 99),
     "{file}: point_id [99] on line [2] is no point of model_point_table_sec.csv"),
    ("a lag twice", _cohort_set("lag", [3], 1),
     "{file}: each point_id and lag must have one row; point_id 12 lag 1 is on line "
     "[2, 3]"),
    ("a lag of 0", _cohort_set("lag", [2], 0),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
    ("a lag past the 면책기간", _cohort_set("lag", [10], 10),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [10]"),
    ("a lag of 61", lambda c: _cohort_set("lag", _lines_of(14, [60]), 61)(c),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line " + str(_lines_of(14, [60]))),
    ("a cohort on a twin", _cohort_set("point_id", [2], 1),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
    ("a share one float below 0",
     _cohort_set("pols_waived_init", [2], math.nextafter(0.0, -1.0)),
     "{file}: pols_waived_init must be a number from 0 to 1; it is not on line [2]"),
    ("a share one float past 1",
     _cohort_set("pols_minor_init", [2], math.nextafter(1.0, 2.0)),
     "{file}: pols_minor_init must be a number from 0 to 1; it is not on line [2]"),
    ("a blank share", _cohort_set("pols_minor_init", [4], NAN),
     "{file}: pols_minor_init must be a number from 0 to 1; it is not on line [4]"),
    ("a text share", _cohort_set("pols_waived_init", [4], "some"),
     "{file}: pols_waived_init must be a number from 0 to 1; it is not on line [4]"),
    ("the states off 1 by twice the tolerance",
     lambda c: c.assign(pols_waived_init=c["pols_waived_init"].where(
         c.index != 1, c["pols_waived_init"] + 2e-10)),
     "{file}: pols_healthy_init, the point's pols_waived_init and pols_minor_init and the "
     "two ultimates must sum to 1 within 1e-10; they do not at point_id [12]"),
    # Rules held in their order, each case breaking two and named by the first.
    ("a fractional lag and a lag twice (rules 2, 4)",
     _then(_cohort_set("lag", [2], 1.5), _cohort_set("lag", [4], 2)),
     "{file}: lag must be a whole number; it is not on line [2]"),
    ("a lag of 0 and a share past 1 (rules 5, 6)",
     _then(_cohort_set("lag", [2], 0), _cohort_set("pols_minor_init", [3], 1.1)),
     "{file}: lag must be from 1 to its point's min(60, duration_mth - W), W the "
     "면책기간; it is not on line [2]"),
]


# Point labels as an extract would give them, no row's position plus one, so that a
# refusal naming a row by its position names another (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*): the committed points relabelled 130 down to 101.
EXTRACT_LABELS = tuple(range(130, 100, -1))


def _relabel(table):
    """``table``, the committed one or an edit of it, relabelled as an extract is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    return table.rename(index=relabel), relabel


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED` and every cohorts file of
    :data:`COHORTS_MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file``, or ``Data.diag_cohorts_file``, at its own
    file, which clears the table, and reads it afresh.  Each table is edited by its
    committed labels and then relabelled as an extract is, :data:`EXTRACT_LABELS`, no row's
    position plus one, so that a refusal naming a row by its position names another
    (:func:`_relabelled`); the cohorts, each a file of the model point table's kind, keep
    the committed labels, read with the committed table.  Returns ``(model, {case:
    filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:03d}_sec.csv"
        table = edit(_committed())
        if table.index.name == "point_id":
            table = _relabel(table)[0]
        temp_inputs(root, model_path(SEC), model_points=table,
                    model_point_file=files[case])
    for number, (case, edit, _) in enumerate(COHORTS_MALFORMED):
        files[case] = f"cohorts_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed_cohorts()),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


class TestMalformed:
    """T5's malformed tables and cohorts, on the one model the class's fixture reads."""

    @pytest.mark.parametrize("case, edit, message", MALFORMED,
                             ids=[c[0] for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                   edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them.  The last cases hold the
        rules' order, each breaking two rules and named by the first.
        """
        model, files = malformed
        model.Data.diag_cohorts_file = COHORTS
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))

    @pytest.mark.parametrize("case, edit, message", COHORTS_MALFORMED,
                             ids=[c[0] for c in COHORTS_MALFORMED])
    def test_malformed_cohorts_are_refused_naming_their_lines(self, malformed, case, edit,
                                                              message):
        """``Data.diag_cohorts()`` refuses the cohorts, naming the lines or the points.

        Each file is the committed cohorts with one fault, read with the committed table:
        a column missing; a key that is not whole or not below ``2**53``; a point the table
        lacks; a lag held twice; a lag outside 1 to its point's ``min(60, duration_mth -
        W)``, a cohort on a point not in force among them; a share outside 0 to 1; and the
        states off 1 by twice ``state_sum_tol``.  The last cases hold the rules' order.
        """
        model, files = malformed
        model.Data.model_point_file = TABLE
        model.Data.diag_cohorts_file = files[case]
        _refused(model.Data.diag_cohorts, message.format(file=files[case]))


def test_the_state_sum_tolerance_is_a_finite_reference(tmp_path):
    """``Data.state_sum_tol`` is refused unless a finite number (T5; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    It holds a point's states to a sum of 1, the healthy share, its cohorts and the two
    ultimates: at infinity no sum could fail the rule, and at NaN or minus infinity every
    sum would, each then named as off 1.  So each value not finite is refused by name,
    before the sums are compared, by the cell that reads it, and every point reads it
    alike.  The tolerance is pinned from both sides as well: states off 1 by twice it are
    refused (:data:`COHORTS_MALFORMED`), and off by half of it read (the edges test).
    Restored, the cohorts read again.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("tolerance"))
    try:
        assert model.Data.state_sum_tol == 1e-10
        for value in (math.nan, math.inf, -math.inf):
            model.Data.state_sum_tol = value
            _refused(model.Data.diag_cohorts,
                     f"state_sum_tol must be a finite number, not {float(value)}")
        model.Data.state_sum_tol = 1e-10
        assert len(model.Data.diag_cohorts()) == len(_committed_cohorts())
    finally:
        _release_all(model)
        model.close()


# Each horizon the horizon test sets, as (horizon, what modelx does, the future points it
# refuses): None, the committed table read; or the refusal's kind, "later" the future
# points issued past it, "no future" every future point at 0, and "negative", "not finite"
# and "not whole" the horizon itself.  The committed future point is issued 13 months on,
# point 29.
HORIZONS = [(120, None, []), (13, None, []), (12, "later", [29]), (0, "no future", [29]),
            (-1, "negative", []), (12.0, "later", [29]), (-1.0, "negative", []),
            *[(value, "not finite", []) for value in (math.nan, math.inf, -math.inf)],
            *[(value, "not whole", []) for value in (12.5, -0.5)]]


def _horizon_refusal(horizon, kind, points):
    """What ``Data`` says of ``horizon``, a refusal of ``kind`` naming ``points``
    (:data:`HORIZONS`)."""
    if kind == "later":
        return (f"{TABLE}: duration_mth must be -{int(horizon)} or more, a policy issued "
                f"at most {int(horizon)} months after the valuation date; it is not at "
                f"point_id {points}")
    if kind == "no future":
        return (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                f"business; it is not at point_id {points}")
    if kind == "negative":
        return f"future_horizon_mth must be 0 months or more, not {int(horizon)}"
    if kind == "not finite":
        return (f"future_horizon_mth must be a finite number of months, not "
                f"{float(horizon)}")
    return f"future_horizon_mth must be a whole number of months, not {float(horizon)}"


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, and is refused at 12, by name.  At 0 the model takes no future
    new business, D4's fallback for a product that cannot support it, and the message says
    so.  A negative horizon is itself refused, and so is one that is not a finite number, at
    NaN or plus infinity admitting any issue date and at minus infinity raising
    ``OverflowError`` from the message's ``int()``, as jplib's W1 probe found
    (JPLIB-SEC-PLAN.md §4): refused by name, printed as ``float()`` prints it.  And one
    that is not a whole number of months is refused by name, printed as a float, before its
    sign is read: 12.5, which a compiled model would hold as 12, and -0.5, which it would
    hold as 0 (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).  Setting the
    Reference clears the table, so each value is read afresh.
    """
    committed = _committed()
    assert [_label(committed, "future", 9, -13)] == [29]
    model = mx.read_model(_sec_inputs(tmp_path, committed), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind, points in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(committed), horizon
                continue
            _refused(model.Data.model_point_table, _horizon_refusal(horizon, kind, points))
    finally:
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=900)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame has ended has none, and ``proj_len()`` refuses it by name.

    The anchor cell at its 100세 계약해당일, the frame's last row, is moved on to
    ``duration_mth`` 721, the month after it.  That is a rule of the product, not of the
    table: it needs the frame the point's own columns and the References give, read where
    the frame is defined, so the table reads, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing but its header before.  The point's cohorts read as they
    are, its 60 lags still ``min(60, duration_mth - W)``.
    """
    moved = _label(_committed(), "derived", 1, 720)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 721))
    message = (f"point_id {moved}: duration_mth 721 is at or past the end of the frame, "
               f"policy month 721")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        assert len(model.Data.diag_cohorts()) == len(_committed_cohorts())
        _refused_exactly(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0
    assert done.stdout.decode(errors="replace").splitlines()[1:] == []
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue refused by proj_len() as a point past its frame is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an issue age as
# Cancer_KR_S does, but whole, so each reads.  product-spec.md writes issue ages from 15 to
# 65 and cover to the 100세 계약해당일 [std] (3) (5), and the compiled caches will be sized
# from them; each bound is refused just outside it here, and accepted at it in the edges
# test.  And each bound, moved past a committed twin, refuses it, which at the shipped
# bound projects its frame: the Reference is what refuses it.  Point 5 is the youngest,
# issued at 15; point 6 the oldest, 65; point 1 the anchor at 40.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _expiry(point, age, bound):
    return (f"point_id {point}: the expiry age, {age}, is above expiry_age_max, {bound}: a "
            f"frame would outrun the contract's longest cover")


NOT_ISSUED = [
    ("an issue age of 14", _set("issue_age", [5], 14), {}, 5, _age_bounds(5, 14, 15, 65),
     None),
    ("an issue age of 66", _set("issue_age", [6], 66), {}, 6, _age_bounds(6, 66, 15, 65),
     None),
    ("an issue age below a bound raised to 16", None, {"issue_age_min": 16}, 5,
     _age_bounds(5, 15, 16, 65), 1021),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 6,
     _age_bounds(6, 65, 15, 64), 421),
    ("an expiry past a bound lowered to 99", None, {"expiry_age_max": 99}, 1,
     _expiry(1, 100, 99), 721),
    ("an expiry at the issue age", _set("issue_age", [1], 100), {"issue_age_max": 100}, 1,
     "point_id 1: the expiry age, 100, is at or below the issue age, 100, which leaves no "
     "cover", None),
    # Each bound written as a float too, which a message prints as an int either way: a
    # refusal printing a bound as set would print 16.0 here, and 16 above.
    ("an issue age below a bound raised to 16, written as a float", None,
     {"issue_age_min": 16.0}, 5, _age_bounds(5, 15, 16, 65), 1021),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 6, _age_bounds(6, 65, 15, 64), 421),
    ("an expiry past a bound lowered to 99, written as a float", None,
     {"expiry_age_max": 99.0}, 1, _expiry(1, 100, 99), 721),
    ("a bound of half a year", None, {"issue_age_min": 15.5}, 1,
     "point_id 1: issue_age_min must be a whole number of years, not 15.5", 721),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.5).

    ``Cancer_KR_S`` enforces the issue age, 15 to 65, in its own words, and nothing else:
    an expiry of 110 projects on tables clamped at 100, an expiry at the issue age a
    one-row frame charging the outset strain, and one before it an empty frame, each with
    its checks True (KRLIB-SEC-PLAN.md §6.5, *Caches and bounds*).  The compiled model's
    caches will be sized from the contract: a frame of at most 1,021 months from issue at
    15.  So the frame refuses such a point, naming it, as it refuses a point past its
    frame, and every report with it (:data:`NOT_ISSUED`): each value just past a bound, and
    each bound moved past a committed twin, which projects at the shipped bound, on a model
    read afresh.  A bound off by one, or a refusal lost, lets a point through.  The table
    reads either way.  Each message is asserted whole, so that a bound printed as set,
    ``16.0`` where the message ends ``16``, fails, as a substring would not
    (JPLIB-SEC-PLAN.md §4).  Every Reference is set on a model just read, before its
    projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert _point(shipped, point).proj_len() == frame
        finally:
            _release_all(shipped)
            shipped.close()


def test_a_mortality_table_short_of_the_contract_s_ages_is_refused(tmp_path):
    """The mortality table is held to every age of the contract, 15 to 100 for each sex
    (KRLIB-SEC-PLAN.md §6.5, *Decided* 8).

    ``Cancer_KR_S`` reads the rate at ``min(age, the table's last age)``, so a table cut at
    90 reads q(90) at ages 91 to 100 without a word, and one starting at 20 raises
    ``KeyError`` at 19 on a point issued below it.  This model's ``Data`` checks the table's
    ages, each sex from the first to the last, and ``proj_len()`` refuses, on every point
    whatever its ages, a table that does not hold every age from ``issue_age_min`` to
    ``expiry_age_max``, naming both ends; ``mort_rate``'s own refusal of an age below the
    table, asked directly at a month the frame would read, names the point and the age.
    """
    def cut(low, high):
        return lambda m: m[(m["age"] >= low) & (m["age"] <= high)]

    for low, high in ((15, 90), (20, 100)):
        model = _read_edited(tmp_path / f"m{low}_{high}", lambda t: t,
                             {MORT: cut(low, high)})
        try:
            for point in (1, 6, 16):
                _refused_exactly(
                    _point(model, point).result_cf,
                    f"point_id {point}: mort_table.csv holds ages {low} to {high}, where a "
                    f"frame of the contract reads every age from issue_age_min, 15, to "
                    f"expiry_age_max, 100")
            if low == 20:
                _refused_exactly(
                    lambda: _point(model, 5).mort_rate(0),
                    "point_id 5: mort_table.csv has no rate at attained age 15")
        finally:
            _release_all(model)
            model.close()


def _without(point, lags):
    """``(table edit, cohorts)``: the committed cohorts without ``point``'s ``lags``, and
    an edit of the table that moves their shares into the point's healthy share, so that
    its states still sum to 1 and ``Data`` reads both."""
    cohorts = _committed_cohorts()
    gone = (cohorts["point_id"] == point) & cohorts["lag"].isin(lags)
    moved = float((cohorts.loc[gone, "pols_waived_init"]
                   + cohorts.loc[gone, "pols_minor_init"]).sum())
    healthy = float(_committed().at[point, "pols_healthy_init"]) + moved
    return (_set("pols_healthy_init", [point], healthy),
            cohorts[~gone].reset_index(drop=True))


def test_cohorts_that_do_not_hold_their_point_s_lags_are_refused_by_proj_len(tmp_path):
    """A point in force must hold each of its lags once, 1 to ``min(60, duration_mth -
    W)``, and ``proj_len()`` refuses one that does not, naming it (D8, R7).

    ``Data`` refuses a lag outside that range or held twice, and states that do not sum to
    1 (:data:`COHORTS_MALFORMED`), so the count of the lags a point holds is the one thing
    left to hold: the anchor at 12 without its lag 9, the oldest, or its lag 5, one inside
    the range, and the anchor at 64 without any cohort, each lag's shares moved into the
    healthy share so that the states still sum to 1 (:func:`_without`).  Each reads, and
    the frame refuses it, by the whole message.  The lag the accessor reads,
    ``pols_waived_init(lag)``, asks ``proj_len()`` first, so a reader's own refusal is
    held by asking the reader (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).
    """
    at_12 = _label(_committed(), "derived", 1, 12)
    at_64 = _label(_committed(), "derived", 1, 64)
    cases = ((at_12, (9,), 8, 12, 9), (at_12, (5,), 8, 12, 9),
             (at_64, tuple(range(1, 61)), 0, 64, 60))
    for number, (point, lags, held, months, most) in enumerate(cases):
        edit, cohorts = _without(point, lags)
        model = _read_edited(tmp_path / str(number), edit, cohorts=cohorts)
        message = (f"point_id {point}: diag_cohorts_sec.csv holds {held} lags, where a "
                   f"point in force {months} months holds one for each of its lags 1 to "
                   f"{most}, min(60, duration_mth - W), W = 3")
        try:
            assert len(model.Data.diag_cohorts()) == len(cohorts)
            _refused_exactly(_point(model, point).result_cf, message)
            _refused_exactly(lambda: _point(model, point).pols_waived_init(1), message)
        finally:
            _release_all(model)
            model.close()


# Each Reference the frame holds to a domain, at the edges of it, as (case, the Reference,
# its value, the points that read it, what the model does, and the refusal after the
# point's label, or None): "accepted", every such point projected and the twin of the S
# point that reads it S's in every cell; "refused", proj_len() refusing the Reference on
# every such point.  Cancer_KR_S takes each without a word: a negative mortality or
# incidence factor, a negative amount, a zero sa_ref (ZeroDivisionError), an interest rate
# below -1 (a complex account), loadings past 1 (a negative allocation), a surrender charge
# period of 0 (ZeroDivisionError), a void switch read as on at 0.5, a cv_floor_ratio or
# cv_post_pay_ratio that fails check_cv_floor, a stay cap below the longest stay that fails
# check_hosp_cap, and on the readers, a negative diagnosed lapse loading or a renewal period
# of 0 (ZeroDivisionError) (§6.5, *S's own defects met*; *Decided* 4 and 5).  A value
# written as an int, which a compiled model will hold as a float, is refused in the same
# words.  NaN and the infinities are refused on every point, whether it reads the
# Reference or not (NONFINITE_DOMAINS).  The readers: "all" every point; "nowaiver" the
# points whose waiver does not fire on diagnosis, the only ones to read the diagnosed lapse
# loading; "gaengsin" the 갱신형 points, the only ones to reprice.
def _from_0(ref, value):
    return f"{ref} must be a finite number, 0 or more, not {float(value)}"


def _zero_or_more(ref, readers="all"):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _from_0(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


def _acq_edge(maint=0.05):
    """The largest acquisition loading the frame accepts beside ``maint``, the shipped
    maintenance loading, found float by float in the bound's own sum, ``acq + maint <=
    1.0``: 0.9500000000000001, the float above 0.95, since the sum rounds to 1."""
    acq = 1.0 - maint
    while not acq + maint <= 1.0:
        acq = math.nextafter(acq, 0.0)
    while math.nextafter(acq, 2.0) + maint <= 1.0:
        acq = math.nextafter(acq, 2.0)
    return acq


ACQ_EDGE = _acq_edge()

DOMAINS = [
    ("mort_be_factor at 0", "mort_be_factor", 0.0, "all", "accepted", None),
    ("mort_be_factor at the float below 0", "mort_be_factor", math.nextafter(0.0, -1.0),
     "all", "refused", "mort_be_factor must be NaN or a finite number, 0 or more, not "
     f"{math.nextafter(0.0, -1.0)}"),
    *_zero_or_more("inc_be_factor"), *_zero_or_more("hosp_daily_base"),
    *_zero_or_more("surg_open_base"), *_zero_or_more("surg_closed_base"),
    *_zero_or_more("treat_base"), *_zero_or_more("prem_load_maint"),
    *_zero_or_more("surr_chg_coef"), *_zero_or_more("surr_chg_cap_months"),
    *_zero_or_more("notional_sa_ratio"), *_zero_or_more("lapse_canc_factor", "nowaiver"),
    *[(f"void_adjust at {case}", "void_adjust", value, "all", outcome,
       None if outcome == "accepted"
       else f"void_adjust must be 0 or 1, not {float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 1", 1, "accepted"),
                                   ("0.5", 0.5, "refused"), ("the int 2", 2, "refused"))],
    *[(f"sa_ref at {case}", "sa_ref", value, "all", outcome,
       None if outcome == "accepted"
       else f"sa_ref must be a finite number above 0, not {float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("0", 0.0, "refused"),
                                   ("the int -1", -1, "refused"))],
    *[(f"hosp_day_cap_days at {case}", "hosp_day_cap_days", value, "all", outcome,
       None if outcome == "accepted" else message)
      for case, value, outcome, message in (
          ("15, the longest stay", 15.0, "accepted", None),
          ("the int 15", 15, "accepted", None),
          ("14", 14.0, "refused",
           "hosp_day_cap_days, 14.0, is below care_table.csv's longest mean stay, 15.0 "
           "days, where check_hosp_cap would fail"),
          ("14.5", 14.5, "refused",
           "hosp_day_cap_days must be a whole number of days, not 14.5"))],
    *[(f"prem_int_rate at {case}", "prem_int_rate", value, "all", outcome,
       None if outcome == "accepted"
       else f"prem_int_rate must be a finite number above -1, not {float(value)}")
      for case, value, outcome in (
          ("the float above -1", math.nextafter(-1.0, 0.0), "accepted"),
          ("0", 0.0, "accepted"), ("-1", -1.0, "refused"), ("the int -2", -2, "refused"))],
    ("prem_load_acq at the float below 0", "prem_load_acq", math.nextafter(0.0, -1.0),
     "all", "refused", _from_0("prem_load_acq", math.nextafter(0.0, -1.0))),
    ("prem_load_acq at its edge, the loadings at 1", "prem_load_acq", ACQ_EDGE, "all",
     "accepted", None),
    ("prem_load_acq one float past its edge", "prem_load_acq",
     math.nextafter(ACQ_EDGE, 2.0), "all", "refused",
     f"prem_load_acq, {math.nextafter(ACQ_EDGE, 2.0)}, and prem_load_maint, 0.05, together "
     f"pass 1, where the premium allocated to the account would be negative"),
    *[(f"surr_chg_period_y at {case}", "surr_chg_period_y", value, "all", outcome,
       None if outcome == "accepted"
       else f"surr_chg_period_y must be a whole number of years, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 7", 7, "accepted"),
                                   ("0", 0.0, "refused"), ("6.5", 6.5, "refused"))],
    *[(f"cv_floor_ratio at {case}", "cv_floor_ratio", value, "all", outcome,
       None if outcome == "accepted"
       else f"cv_floor_ratio must be 0, the 미지급형's nil value during the 납입기간, where "
            f"check_cv_floor would fail, not {float(value)}")
      for case, value, outcome in (("-0.0", -0.0, "accepted"),
                                   ("the float above 0", 5e-324, "refused"),
                                   ("0.5", 0.5, "refused"))],
    *[(f"cv_post_pay_ratio at {case}", "cv_post_pay_ratio", value, "all", outcome,
       None if outcome == "accepted"
       else f"cv_post_pay_ratio must be a number from 0 to 1, where check_cv_floor would "
            f"fail outside it, not {float(value)}")
      for case, value, outcome in (("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
                                   ("the float above 1", math.nextafter(1.0, 2.0),
                                    "refused"),
                                   ("the float below 0", math.nextafter(0.0, -1.0),
                                    "refused"))],
    *[(f"comm_renewal_start at {case}", "comm_renewal_start", value, "all", outcome,
       None if outcome == "accepted"
       else f"comm_renewal_start must be a whole number of months, 0 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("0", 0.0, "accepted"), ("11.5", 11.5, "refused"),
                                   ("the int -1", -1, "refused"))],
    *[(f"renew_reprice_rate at {case}", "renew_reprice_rate", value, "gaengsin", outcome,
       None if outcome == "accepted"
       else f"renew_reprice_rate must be a finite number above -1, not {float(value)}")
      for case, value, outcome in (
          ("the float above -1", math.nextafter(-1.0, 0.0), "accepted"),
          ("-1", -1.0, "refused"), ("the int -2", -2, "refused"))],
    *[(f"renewal_months at {case}", "renewal_months", value, "gaengsin", outcome,
       None if outcome == "accepted"
       else f"renewal_months must be a whole number of months, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("0", 0.0, "refused"),
                                   ("60.5", 60.5, "refused"), ("the int 0", 0, "refused"))],
]

# The twin of an S point that reads each kind of Reference, which an accepted value
# compares with S: the oldest point, the shortest frame, the no-waiver point and the 갱신형
# point.
DOMAIN_TWIN = {"all": 6, "nowaiver": 9, "gaengsin": 3}

# The accepted cases whose twin the default run compares with S, the first of each kind of
# reader: a twin's comparison costs most, and the frame's acceptance, asked of every point
# that reads the value, costs little.  The full grid compares every accepted case's twin
# (KR6).
DOMAINS_COMPARED = frozenset({"mort_be_factor at 0", "lapse_canc_factor at 0",
                              "renew_reprice_rate at the float above -1"})


def _readers(table, readers):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`DOMAINS`)."""
    if readers == "all":
        return list(table.index)
    if readers == "nowaiver":
        return [label for label in table.index
                if table.at[label, "waiver_trigger"] != "cancer_diag"]
    return [label for label in table.index if table.at[label, "chassis"] == "gaengsin"]


@pytest.mark.parametrize("case, ref, value, readers, outcome, message", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.5, T5).

    This model keeps S's formulas, and its frame refuses such a value on every point that
    reads it, naming the point and the Reference, the message whole; the float next outside
    an edge is refused, and so is a value written as an int, which the message prints as
    the float a compiled model holds (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C
    step*); NaN and the infinities are refused on every point (:data:`NONFINITE_DOMAINS`).
    Inside it the frame refuses no such point, and the twin of S's point that reads it is
    S's in every cell.  A point that does not read the Reference takes whatever finite
    number it is.  The value is set in both models as each is read, before either computes
    anything, the form that runs compiled unchanged (K7).  Every case runs by default; the
    twin's comparison with S runs by default on :data:`DOMAINS_COMPARED`, one case for
    each kind of reader, and on every accepted case with the full grid.
    """
    sec = mx.read_model(model_path(SEC), name=_name("domain"))
    s = mx.read_model(model_path(TWIN), name=_name("domain_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        reads = _readers(table, readers)
        others = [label for label in table.index if label not in reads]
        assert reads and (others or readers == "all")
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: {message}")
                _release(sec, _key(sec, label))
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
                _release(sec, _key(sec, label))
        if outcome == "accepted" and (SEC_FULL or case in DOMAINS_COMPARED):
            s_proj = _point(s, DOMAIN_TWIN[readers])
            _sweep_s(s_proj)
            twin = _label(table, "twin", DOMAIN_TWIN[readers], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
            del s_proj
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


def test_a_gaengsin_point_repriced_before_its_first_renewal_is_refused(tmp_path):
    """A 갱신형 point not past its first 갱신 carries a repricing factor of 1, and the frame
    refuses any other, naming the point (KRLIB-SEC-PLAN.md §6.5; §6.4's review: a state
    ``Data`` accepts on a point ``Cancer_KR_S`` never brings to it).

    ``Cancer_KR_S``'s factor is ``(1 + rho)^n``, ``n`` the 갱신 made, so a point valued at or
    before its first, policy month 120, holds 1, whatever the repricing rate; the 갱신 at
    the valuation instant is month 0's, made at today's rate.  The 갱신형 row at 120 with a
    factor one float above 1 is refused by ``proj_len()``, the message whole; the same row a
    month later, past its first 갱신, reads any factor, and projects.  ``Data`` reads both,
    since ``renewal_months`` is the frame's Reference.
    """
    at_120 = _label(_committed(), "derived", 3, 120)
    above = math.nextafter(1.0, 2.0)
    model = _read_edited(tmp_path / "at", _set("premium_factor_init", [at_120], above))
    try:
        _refused_exactly(_point(model, at_120).result_cf,
                         f"point_id {at_120}: premium_factor_init, {above!r}, must be 1 "
                         f"before the first 갱신, at policy month 120: no renewal has "
                         f"repriced the premium")
    finally:
        _release_all(model)
        model.close()
    model = _read_edited(tmp_path / "after", _then(
        _set("premium_factor_init", [at_120], 1.05), _set("duration_mth", [at_120], 121)))
    try:
        p = _point(model, at_120)
        assert (p.proj_len(), p.premium_factor(0)) == (600, 1.05)
        del p
    finally:
        _release_all(model)
        model.close()


# proj_len()'s refusals in the order it makes them, each as (case, the References that
# break it, the point it is asked of, the message after the point's label).  A pair of
# consecutive refusals broken together must give the first's message, so that the order
# the docstring states is the order the frame keeps (§6.4's review: proj_len()'s order of
# refusals held by no test).  The References each refusal reads are disjoint from its
# neighbour's, but the stay cap's two, whose second is the cap below the longest stay, and
# the loadings' sum, which follows its two parts.  The no-waiver block is asked of the
# no-waiver point, the 갱신형 block of the 갱신형 point, and the rest of the anchor.
_NW = _label(_committed(), "twin", 9, 0)
_GS = _label(_committed(), "twin", 3, 0)
ORDER = [
    ("issue_age_min not whole", {"issue_age_min": 15.5}, 1,
     "issue_age_min must be a whole number of years, not 15.5"),
    ("issue_age_max not whole", {"issue_age_max": 64.5}, 1,
     "issue_age_max must be a whole number of years, not 64.5"),
    ("expiry_age_max not whole", {"expiry_age_max": 99.5}, 1,
     "expiry_age_max must be a whole number of years, not 99.5"),
    ("roll_fwd_tol not finite", {"roll_fwd_tol": math.nan}, 1,
     "roll_fwd_tol must be a finite number, not nan"),
    ("mort_be_factor infinite", {"mort_be_factor": math.inf}, 1,
     "mort_be_factor must be NaN or a finite number, 0 or more, not inf"),
    ("inc_be_factor below 0", {"inc_be_factor": -1.0}, 1,
     "inc_be_factor must be a finite number, 0 or more, not -1.0"),
    ("void_adjust at 0.5", {"void_adjust": 0.5}, 1, "void_adjust must be 0 or 1, not 0.5"),
    ("lapse_canc_factor not finite", {"lapse_canc_factor": math.nan}, 1,
     "lapse_canc_factor must be a finite number, not nan"),
    ("renew_reprice_rate not finite", {"renew_reprice_rate": math.nan}, 1,
     "renew_reprice_rate must be a finite number, not nan"),
    ("renewal_months not finite", {"renewal_months": math.nan}, 1,
     "renewal_months must be a finite number, not nan"),
    ("sa_ref at 0", {"sa_ref": 0.0}, 1, "sa_ref must be a finite number above 0, not 0.0"),
    *[(f"{ref} below 0", {ref: -1.0}, 1, _from_0(ref, -1.0))
      for ref in ("hosp_daily_base", "surg_open_base", "surg_closed_base", "treat_base")],
    ("hosp_day_cap_days not whole", {"hosp_day_cap_days": 14.5}, 1,
     "hosp_day_cap_days must be a whole number of days, not 14.5"),
    ("hosp_day_cap_days below the longest stay", {"hosp_day_cap_days": 14.0}, 1,
     "hosp_day_cap_days, 14.0, is below care_table.csv's longest mean stay, 15.0 days, "
     "where check_hosp_cap would fail"),
    ("prem_int_rate at -1", {"prem_int_rate": -1.0}, 1,
     "prem_int_rate must be a finite number above -1, not -1.0"),
    ("prem_load_acq below 0", {"prem_load_acq": -1.0}, 1, _from_0("prem_load_acq", -1.0)),
    ("prem_load_maint below 0", {"prem_load_maint": -1.0}, 1,
     _from_0("prem_load_maint", -1.0)),
    ("the loadings past 1", {"prem_load_acq": 0.96}, 1,
     "prem_load_acq, 0.96, and prem_load_maint, 0.05, together pass 1, where the premium "
     "allocated to the account would be negative"),
    ("surr_chg_period_y at 0", {"surr_chg_period_y": 0.0}, 1,
     "surr_chg_period_y must be a whole number of years, 1 or more, not 0.0"),
    *[(f"{ref} below 0", {ref: -1.0}, 1, _from_0(ref, -1.0))
      for ref in ("surr_chg_coef", "surr_chg_cap_months", "notional_sa_ratio")],
    ("cv_floor_ratio at 0.5", {"cv_floor_ratio": 0.5}, 1,
     "cv_floor_ratio must be 0, the 미지급형's nil value during the 납입기간, where "
     "check_cv_floor would fail, not 0.5"),
    ("cv_post_pay_ratio past 1", {"cv_post_pay_ratio": 1.5}, 1,
     "cv_post_pay_ratio must be a number from 0 to 1, where check_cv_floor would fail "
     "outside it, not 1.5"),
    ("comm_renewal_start below 0", {"comm_renewal_start": -1.0}, 1,
     "comm_renewal_start must be a whole number of months, 0 or more, not -1.0"),
    ("the issue age above its bound", {"issue_age_max": 39}, 1,
     "the issue age, 40, is outside issue_age_min to issue_age_max, 15 to 39"),
    ("the expiry above its bound", {"expiry_age_max": 99}, 1,
     "the expiry age, 100, is above expiry_age_max, 99: a frame would outrun the "
     "contract's longest cover"),
    ("lapse_canc_factor below 0, no waiver", {"lapse_canc_factor": -1.0}, _NW,
     "lapse_canc_factor must be a finite number, 0 or more, not -1.0"),
    ("renew_reprice_rate at -1, 갱신형", {"renew_reprice_rate": -1.0}, _GS,
     "renew_reprice_rate must be a finite number above -1, not -1.0"),
    ("renewal_months at 0, 갱신형", {"renewal_months": 0.0}, _GS,
     "renewal_months must be a whole number of months, 1 or more, not 0.0"),
]

# The pairs of consecutive refusals that can be broken together: neither the stay cap's two
# nor the loadings' sum beside its parts, which read the same References, and each pair on
# one point, the first refusal's.
ORDER_PAIRS = [(a, b) for a, b in zip(ORDER, ORDER[1:])
               if not set(a[1]) & set(b[1]) and (a[2] == b[2] or b[2] == 1 or a[2] == 1)]


@pytest.mark.parametrize("first, second", ORDER_PAIRS,
                         ids=[f"{a[0]} before {b[0]}" for a, b in ORDER_PAIRS])
def test_proj_len_refuses_in_the_order_it_states(first, second):
    """``proj_len()``'s refusals come in the order its docstring states, each pair of
    consecutive ones broken together giving the first's message, whole (§6.4's review).

    A refusal moved later would let the one after it speak first: so each pair of
    :data:`ORDER`'s neighbours is broken at once, on the point that reads the first, and
    its message is the first's.  The References are set on a model read for the test, and
    restored after it.
    """
    case, refs, point, message = first
    model = mx.read_model(model_path(SEC), name=_name("order"))
    try:
        for ref, value in {**second[1], **refs}.items():
            setattr(model.Projection, ref, value)
        label = point if point != 1 or second[2] == 1 else second[2]
        _refused_exactly(_point(model, label).result_cf, f"point_id {label}: {message}")
    finally:
        _release_all(model)
        model.close()


def _worst(rate):
    """The largest month's rate a loading gives, and where: ``(worst, (sex, age))``, over
    ``rate``'s ``{(sex, age): rate}``, the first such where two are equal, as the frame
    scans them."""
    worst, at = 0.0, None
    for key, value in rate.items():
        if value > worst:
            worst, at = value, key
    return worst, at


def _edge(holds, start):
    """The largest float at which ``holds`` is true, found a float at a time from
    ``start``: the bound's own arithmetic, in its own order, decides it."""
    f = start
    while not holds(f):
        f = math.nextafter(f, 0.0)
    while holds(math.nextafter(f, math.inf)):
        f = math.nextafter(f, math.inf)
    return f


def test_each_loading_is_bounded_at_its_edge_found_float_by_float(tmp_path):
    """Each loading the frame bounds is accepted at its edge and refused one float past
    it, the edge found float by float in the bound's own arithmetic (§6.5, *Decided* 4;
    KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3).

    The incidence loading may not take a month's invasive incidence, ``(r f) / 12``, past
    1 at any sex and age of the contract, 15 to 100, where the never-diagnosed lives would
    go below 0, nor a month's 유사암 incidence, ``(r f) z / 12``, where the 유사암 ledger
    would; and the diagnosed lapse loading may not take the lapse table's largest monthly
    rate past 1 on a point whose waiver does not fire on diagnosis.  At the shipped tables
    the invasive path binds first, so the 유사암 path is held on a share table whose male
    share at 80, which every older age reads, is 2.0.  At each edge the anchor, or the
    no-waiver point, has its frame; one float past, ``proj_len()`` refuses it, the message
    whole, naming the largest rate and where.
    """
    model = mx.read_model(model_path(SEC), name=_name("loading"))
    try:
        rows = model.Data.incidence_by_age()
        inside = [(key, r, z) for key, r, z in zip(rows.index, rows["inc_rate"],
                                                    rows["similar_share"])
                  if 15 <= key[1] <= 100]

        def invasive(f):
            return {key: r * f / 12.0 for key, r, _ in inside}

        f = _edge(lambda f: _worst(invasive(f))[0] <= 1.0,
                  12.0 / max(r for _, r, _ in inside))
        model.Projection.inc_be_factor = f
        assert _point(model, 1).proj_len() == 721
        past = math.nextafter(f, math.inf)
        model.Projection.inc_be_factor = past
        worst, (s, a) = _worst(invasive(past))
        _refused_exactly(_point(model, 1).result_cf,
                         f"point_id 1: inc_be_factor, {past}, takes a month's invasive "
                         f"incidence to {worst!r} at sex {s}, age {a}, past 1, where the "
                         f"never-diagnosed lives would go below 0")
        model.Projection.inc_be_factor = 1.0
        nowaiver = _label(_committed(), "twin", 9, 0)
        lapse = model.Data.lapse_rate_max()

        def monthly(f):
            return (1.0 - (1.0 - lapse) ** (1.0 / 12.0)) * f

        f = _edge(lambda f: monthly(f) <= 1.0, 1.0 / (1.0 - (1.0 - lapse) ** (1.0 / 12.0)))
        model.Projection.lapse_canc_factor = f
        assert _point(model, nowaiver).proj_len() == 601
        past = math.nextafter(f, math.inf)
        model.Projection.lapse_canc_factor = past
        _refused_exactly(
            _point(model, nowaiver).result_cf,
            f"point_id {nowaiver}: lapse_canc_factor, {past}, takes the lapse table's "
            f"largest monthly rate to {monthly(past)!r}, past 1, where the diagnosed lives "
            f"would go below 0")
        assert _point(model, 1).proj_len() == 721
    finally:
        _release_all(model)
        model.close()
    shares = {SHARE: _written("similar_share", 2.0, _sex_age("M", 80))}
    model = _read_edited(tmp_path, lambda t: t, edits=shares)
    try:
        rows = model.Data.incidence_by_age()
        inside = [(key, r, z) for key, r, z in zip(rows.index, rows["inc_rate"],
                                                    rows["similar_share"])
                  if 15 <= key[1] <= 100]

        def similar(f):
            return {key: r * f * z / 12.0 for key, r, z in inside}

        f = _edge(lambda f: _worst(similar(f))[0] <= 1.0,
                  12.0 / max(r * z for _, r, z in inside))
        assert _worst({key: r * f / 12.0 for key, r, _ in inside})[0] <= 1.0
        model.Projection.inc_be_factor = f
        assert _point(model, 1).proj_len() == 721
        past = math.nextafter(f, math.inf)
        model.Projection.inc_be_factor = past
        worst, (s, a) = _worst(similar(past))
        _refused_exactly(_point(model, 1).result_cf,
                         f"point_id 1: inc_be_factor, {past}, takes a month's 유사암 "
                         f"incidence to {worst!r} at sex {s}, age {a}, past 1, where the "
                         f"유사암 ledger would go below 0")
    finally:
        _release_all(model)
        model.close()


# The References refused by name on every point, first in the frame, at each value read as
# another, a check vacuous at, or a refusal unformable at (JPLIB-SEC-PLAN.md §4, *Decided at
# the reviews of M10, M4 and Term's pool*, *of M5* and *of M7*; KRLIB-SEC-PLAN.md §4,
# *Settled by Term's E step*), as (case, the Reference, the value, the message after the
# point's label).  A contract bound, which only refusals read, not finite, at NaN bounding
# nothing and at an infinity bounding nothing or its refusal's int() raising OverflowError;
# the tolerance not finite, at infinity passing every check and at NaN or minus infinity
# failing each; mortality's factor at an infinity, which the cap would read as certain
# death, its NaN held as the cap's and the NaN tests' route; and every other Reference the
# projection reads but the expenses, the two commission rates and the inflation, not finite,
# on every point, its range refused on the points that read it (DOMAINS): a NaN diagnosed
# lapse loading or repricing on the points that never read it among them.  Data's horizon
# and tolerance not finite are Data's, in their own tests.
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
_WHOLE_YEARS = ("issue_age_min", "issue_age_max", "expiry_age_max")
_NONFINITE_MESSAGES = {
    **{ref: f"{ref} must be a whole number of years, not {{}}" for ref in _WHOLE_YEARS},
    "roll_fwd_tol": "roll_fwd_tol must be a finite number, not {}",
    "inc_be_factor": "inc_be_factor must be a finite number, 0 or more, not {}",
    "void_adjust": "void_adjust must be 0 or 1, not {}",
    "lapse_canc_factor": "lapse_canc_factor must be a finite number, not {}",
    "renew_reprice_rate": "renew_reprice_rate must be a finite number, not {}",
    "renewal_months": "renewal_months must be a finite number, not {}",
    "sa_ref": "sa_ref must be a finite number above 0, not {}",
    **{ref: f"{ref} must be a finite number, 0 or more, not {{}}"
       for ref in ("hosp_daily_base", "surg_open_base", "surg_closed_base", "treat_base",
                   "prem_load_acq", "prem_load_maint", "surr_chg_coef",
                   "surr_chg_cap_months", "notional_sa_ratio")},
    "hosp_day_cap_days": "hosp_day_cap_days must be a whole number of days, not {}",
    "prem_int_rate": "prem_int_rate must be a finite number above -1, not {}",
    "surr_chg_period_y": "surr_chg_period_y must be a whole number of years, 1 or more, "
                         "not {}",
    "cv_floor_ratio": "cv_floor_ratio must be 0, the 미지급형's nil value during the "
                      "납입기간, where check_cv_floor would fail, not {}",
    "cv_post_pay_ratio": "cv_post_pay_ratio must be a number from 0 to 1, where "
                         "check_cv_floor would fail outside it, not {}",
    "comm_renewal_start": "comm_renewal_start must be a whole number of months, 0 or "
                          "more, not {}",
}
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, message.format(float(value)))
      for ref, message in _NONFINITE_MESSAGES.items() for name, value in _VALUES],
    *[(f"mort_be_factor at {name}", "mort_be_factor", value,
       f"mort_be_factor must be NaN or a finite number, 0 or more, not {float(value)}")
      for name, value in _VALUES[1:]],
    *[(f"{ref} at {half}", ref, half,
       f"{ref} must be a whole number of years, not {half}")
      for ref, half in zip(_WHOLE_YEARS, (15.5, 64.5, 99.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at two values, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing; the tolerance
# at infinity, the value at which it would be vacuous, and at NaN, at which a check that
# read a residual before proj_len() would answer False rather than refuse; mortality's
# factor at infinity; and
# the rest at NaN, which only the points reading them would otherwise refuse, and at
# infinity, which a range's bound alone, ``x >= 0`` or ``x > -1``, admits, so that a
# refusal that dropped its finiteness, refusing NaN by the bound, fails by default.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity",
    "expiry_age_max at minus infinity", "roll_fwd_tol at infinity", "roll_fwd_tol at NaN",
    "mort_be_factor at infinity",
    *[f"{ref} at {name}" for ref in _NONFINITE_MESSAGES
      if ref not in (*_WHOLE_YEARS, "roll_fwd_tol") for name in ("NaN", "infinity")],
    "issue_age_min at 15.5"})

# The checks, each reading proj_len() first.
CHECK_CELLS = ("check_pols_roll_fwd", "check_cancer_roll_fwd", "check_canc_dur_ledger",
               "check_similar_ledger", "check_treat_ledger", "check_tier_shares",
               "check_waiting_period", "check_cv_floor", "check_net_cf", "check_hosp_cap")


def _extract():
    """The committed table relabelled as an extract is, :data:`EXTRACT_LABELS`, and its
    cohorts with it: ``(table, cohorts)``."""
    table, relabel = _relabel(_committed())
    cohorts = _committed_cohorts()
    return table, cohorts.assign(point_id=cohorts["point_id"].map(relabel))


@pytest.mark.parametrize(
    "case, ref, value, message",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_reference_not_finite_is_refused_on_every_point(tmp_path, case, ref, value,
                                                         message):
    """A value of a Reference that some point would read as another, a check would pass
    every residual at, or a refusal could not be formed at, is refused by name on every
    point, before anything else the frame refuses (T5; JPLIB-SEC-PLAN.md §4).

    On a model read for the value, on the extract labelled otherwise than by position
    (:func:`_extract`), every point's report is refused, naming the point by its label and
    the Reference, its value printed as ``float()`` prints it, by the whole message
    (:data:`NONFINITE_DOMAINS`), whether the point reads the Reference or not: the points
    whose waiver fires on diagnosis the diagnosed lapse loading, the 비갱신형 points the
    repricing.  Under the tolerance each of the ten checks of every point is refused with
    the same message, each reading ``proj_len()`` first, so that no check answers on a
    point whose reports are refused.  By default each Reference at NaN and at infinity, or
    a bound at one value (:data:`NONFINITE_CORE`), and every value with the full grid.
    """
    table, cohorts = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, table, cohorts=cohorts),
                          name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(table.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECK_CELLS if ref == "roll_fwd_tol" else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
            del p
    finally:
        _release_all(model)
        model.close()


# The values of the References every point reads that no point refuses, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): NaN and
# the infinities of the four expenses, the two commission rates and the inflation
# (JPLIB-SEC-PLAN.md §4).  Each fails check_net_cf on every committed point it reaches: a
# NaN or an infinity times a count, a premium or a factor, or an infinity less itself, is
# NaN in the statement's residual, and the expenses and commissions are read on every
# point, a point in force reading the acquisition expense and the initial commission
# times a new business of 0.  The inflation alone leaves the one-row frames as they are,
# the 100세 계약해당일 alone, whose factor is its power 0, 1, and whose maintenance expense
# is nil there.  No cap, floor or switch reads any of them as another value.  The default
# run asks each Reference at NaN on the oldest point at its 10년납 end and the one-row
# frames, and the full grid every value on the core's points and the one-row frames (KR6).
_HELD = ("expense_acq", "expense_maint", "expense_claim_diag", "expense_claim_hosp",
         "comm_init_rate", "comm_renewal_rate", "inflation_rate")
ONE_ROW = tuple(_label(_committed(), "derived", p, d)
                for p, d in ((1, 720), (5, 1020), (7, 540)))
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, ONE_ROW if ref == "inflation_rate" else ())
    for ref in _HELD for name, value in _VALUES]


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0]) for c in HELD_NONFINITE if c[0].endswith(" NaN")]
    + [pytest.param(*c, id=f"{c[0]}, full", marks=FULL_ONLY) for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged, request):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
    Term's pool*).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On a model read for the case, the value is set; on each point
    ``check_net_cf`` is the bool False, or else every check is True and ``result_cf`` and
    ``result_pols`` are the shipped model's, bit for bit, on the points the case names and
    no other.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here.  By default each Reference at NaN on the
    oldest point at its 10년납 end and the one-row frames, and on the full grid every value
    on :data:`CORE_POINTS` and the one-row frames, each case a sweep of five points, where
    every committed point would cost the full grid an hour; each point is released once
    read.
    """
    full = request.node.callspec.id.endswith(", full")
    points = sorted({*CORE_POINTS, *ONE_ROW} if full else {KEYED_POINTS[0], *ONE_ROW})
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        setattr(model.Projection, ref, value)
        left = []
        for label in points:
            p = _point(model, label)
            if p.check_net_cf() is False:
                pass
            else:
                assert all(p.cells[c]() is True for c in CHECK_CELLS), (case, label)
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                del q
                _release(sec_model, _key(sec_model, label))
                left.append(label)
            del p
            _release(model, _key(model, label))
        assert left == [label for label in points if label in unchanged], (case, left)
    finally:
        _release_all(model)
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here the anchor's one-row frame at its
    100세 계약해당일; ``240.0`` is a whole number of months, read back as the int the policy
    clock counts in; a policy issued 120 months after the valuation date, the shipped
    ``future_horizon_mth``, is the last one the table admits.  A row valued in its first
    month, 1, inside the 면책기간, holds no cohort, ``min(60, 1 - W)`` below 1.  Each
    range's edge is read too, as one float past it is refused (:data:`MALFORMED`;
    JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*): states off 1 by half their
    tolerance; a 유사암 benefit all used, ``similar_avail_init`` 0, and one unused on a
    point in force, 1; an account of 0 on a point in force paying premiums, and a 갱신형
    repricing of 1e-300, a premium of its own still a normal float, on the 갱신형 row
    past its second 갱신; 유사암 ratios of 0
    and 1; and a premium and a sum assured each one float above 0, the bound ``Data``
    refuses at 0.  Each such point projects, every number finite and every check True.  The
    contract's bounds at their edges, issue ages of 15 and 65 and the 100세 계약해당일, are
    the committed twins 5 and 6, which the committed pass projects.
    """
    committed = _committed()
    zero = _label(committed, "derived", 1, 720)
    at_240 = _label(committed, "derived", 1, 240)
    future = _label(committed, "future", 9, -13)
    first = _label(committed, "derived", 1, 2)
    late = _label(committed, "derived", 1, 447)
    renewing = _k14_label(committed, 3, 245)
    healthy = float(committed.at[at_240, "pols_healthy_init"])
    edges = {
        at_240: _then(_set("pols_healthy_init", [at_240], healthy + 5e-11),
                      _set("similar_avail_init", [at_240], 0.0)),
        late: _set("similar_avail_init", [late], 1.0),
        renewing: _then(_set("premium_factor_init", [renewing], 1e-300),
                        _set("av_pp_init", [renewing], 0.0)),
        1: _set("similar_ratio", [1], 0.0),
        2: _set("similar_ratio", [2], 1.0),
        7: _set("premium", [7], math.nextafter(0.0, 1.0)),
        8: _set("sum_assured", [8], math.nextafter(0.0, 1.0)),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _set("policy_count", [zero], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        return _set("duration_mth", [first], 1.0)(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, zero).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, at_240)
        assert p.duration_mth(0) == 240 and type(p.duration_mth(0)) is int
        assert p.similar_avail(0) == 0.0 and p.diag_similar(0) == 0.0
        q = _point(model, future)
        assert (q.t_entry(), q.proj_len(), q.pols_new_biz(120)) == (120, 721, 1.0)
        one = _point(model, first)
        assert (one.duration_mth_init(), one.proj_len()) == (1, 720)
        assert model.Data.diag_cohorts_count()[first] == 0
        assert _point(model, late).similar_avail(0) == 1.0
        r = _point(model, renewing)
        assert r.premium_factor(0) == 1e-300 and r.av_pp(0) == 0.0
        for label in (*edges, zero, future, first):
            x = _point(model, label)
            assert np.isfinite(x.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if x.cells[c]() is not True]
            assert not failed, (label, failed)
            del x
            _release(model, _key(model, label))
        del p, q, one, r
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the anchor, which reads every table.  The lines are the shipped files': mort_table.csv
# holds M at ages 15 to 100 on lines 2 to 87, then F on lines 88 to 173, so age a of M is
# on line a - 13 and of F on line a + 73; incidence_table.csv M at ages 0 to 100 by tens on
# lines 2 to 12 and F on 13 to 23; tier_share_table.csv M at 20, 40, 60 and 80 on lines 2
# to 5 and F on 6 to 9; tier_table.csv high, general, minor and similar on lines 2 to 5;
# survival_table.csv M general years 1 to 6 on lines 2 to 7, F general 8 to 13, M minor 14
# to 19 and F minor 20 to 25; care_table.csv years 1 to 6 on lines 2 to 7; and
# lapse_table.csv first_year, at_completion and post_payment on lines 2 to 4.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        return table.assign(**{column: cells.where(~where(table), value)})
    return edit


def _key_is(column, value):
    """The rows whose ``column`` is ``value``."""
    return lambda t: t[column] == value


def _sex_age(sex, age):
    """The row of ``sex`` at ``age``."""
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _dropped(where):
    """An edit that drops the rows ``where`` picks."""
    return lambda t: t[~where(t)].reset_index(drop=True)


NAN = float("nan")
MORT_AGES = (f"{MORT}: the ages of each sex must run from 15 to 100, the table's first and "
             f"last, one row an age, none below 0; ")

UNREADABLE = [
    ("a mortality age not whole", MORT, _written("age", 40.5, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [27]"),
    ("a mortality age of 2**53", MORT, _written("age", 2.0 ** 53, _sex_age("M", 40)),
     "mort_age_first", f"{MORT}: age must be below 2**53 in size; it is not on line [27]"),
    ("a mortality sex code", MORT, _written("sex", "X", _sex_age("F", 40)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [113]"),
    ("a mortality age twice", MORT, _written("age", 40, _sex_age("M", 41)),
     "mort_age_first",
     MORT_AGES + "sex M, age 40 repeats on lines [27, 28]; no line holds sex M, age 41"),
    # A rate the table lacks raises an unnamed KeyError in Cancer_KR_S where a frame reads
    # it, and nowhere else.
    ("a mortality age missing", MORT, _dropped(_sex_age("F", 50)), "mort_age_first",
     MORT_AGES + "no line holds sex F, age 50"),
    ("a negative mortality age", MORT, _written("age", -1, _sex_age("M", 15)),
     "mort_age_first",
     MORT_AGES + "age -1, below 0, is on lines [2]; no line holds sex M, age 15"),
    # A rate past 1 gives Cancer_KR_S a complex monthly rate.
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [27]"),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _sex_age("F", 99)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [172]"),
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _sex_age("M", 60)),
     "mort_age_first",
     f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line [47]"),
    ("an incidence sex code", INC, _written("sex", "X", _sex_age("M", 40)),
     "incidence_grid", f"{INC}: sex must be M or F; it is not on line [6]"),
    ("an incidence sex missing", INC, _dropped(_key_is("sex", "F")), "incidence_grid",
     f"{INC}: each sex must hold an age; no line holds sex F"),
    ("an incidence age not whole", INC, _written("age", 40.5, _sex_age("M", 40)),
     "incidence_grid", f"{INC}: age must be a whole number; it is not on line [6]"),
    ("a negative incidence age", INC, _written("age", -10, _sex_age("F", 0)),
     "incidence_grid",
     f"{INC}: age must be 0 or more, below 2**53 in size; it is not on line [13]"),
    ("an incidence age twice", INC, _written("age", 40, _sex_age("M", 50)),
     "incidence_grid",
     f"{INC}: each sex and age must have one row; sex M age 40 is on line [6, 7]"),
    # A rate of 0 leaves the interpolation's weights at 0/0 nowhere, but no rate is 0 on
    # the published grid, and the incidence loading's bound reads rates above 0.
    ("an incidence rate of 0", INC, _written("inc_rate", 0.0, _sex_age("M", 40)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [6]"),
    ("an infinite incidence rate", INC, _written("inc_rate", math.inf, _sex_age("F", 90)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [22]"),
    ("a blank incidence rate", INC, _written("inc_rate", NAN, _sex_age("M", 100)),
     "incidence_grid",
     f"{INC}: inc_rate must be a finite number above 0; it is not on line [12]"),
    ("a share age twice", SHARE, _written("age", 40, _sex_age("M", 60)),
     "tier_share_grid",
     f"{SHARE}: each sex and age must have one row; sex M age 40 is on line [3, 4]"),
    ("a minor share one float past 1", SHARE,
     _written("minor_share", math.nextafter(1.0, 2.0), _sex_age("M", 40)),
     "tier_share_grid",
     f"{SHARE}: minor_share must be a number from 0 to 1; it is not on line [3]"),
    ("a high share one float below 0", SHARE,
     _written("high_share", math.nextafter(0.0, -1.0), _sex_age("F", 60)),
     "tier_share_grid",
     f"{SHARE}: high_share must be a number from 0 to 1; it is not on line [8]"),
    ("an infinite similar share", SHARE,
     _written("similar_share", math.inf, _sex_age("F", 20)), "tier_share_grid",
     f"{SHARE}: similar_share must be a finite number, zero or more; it is not on line "
     f"[6]"),
    # A 고액암 share past the 일반암 tier's makes the 고액암 rate pass the 일반암 rate, which
    # check_tier_shares fails in Cancer_KR_S after the whole projection.
    ("a high share past 1 - minor_share", SHARE,
     _written("high_share", math.nextafter(1.0 - 0.18, 2.0), _sex_age("M", 40)),
     "tier_share_grid",
     f"{SHARE}: high_share must be at most 1 - minor_share, the 고액암 tier a subset of the "
     f"일반암 tier; it is not on line [3]"),
    ("a tier misnamed", TIER, _written("tier", "small", _key_is("tier", "minor")),
     "tier_ladder",
     f"{TIER}: the tiers must be high, general, minor and similar, one line each; lines "
     f"[4] name no tier; tier minor is on 0 lines"),
    ("a tier twice", TIER, _written("tier", "general", _key_is("tier", "similar")),
     "tier_ladder",
     f"{TIER}: the tiers must be high, general, minor and similar, one line each; tier "
     f"general is on 2 lines, [3, 5]; tier similar is on 0 lines"),
    ("a benefit ratio one float below 0", TIER,
     _written("benefit_ratio", math.nextafter(0.0, -1.0), _key_is("tier", "minor")),
     "tier_ladder",
     f"{TIER}: benefit_ratio must be a finite number, zero or more; it is not on line [4]"),
    ("a wait not whole", TIER, _written("wait_months", 2.5, _key_is("tier", "general")),
     "tier_ladder",
     f"{TIER}: wait_months must be a whole number, zero or more, below 2**53 in size; it "
     f"is not on line [3]"),
    ("a survival sex code", SURV, _written("sex", "X", lambda t: t.index == 0),
     "excess_hazards", f"{SURV}: sex must be M or F; it is not on line [2]"),
    ("a survival tier code", SURV, _written("tier", "high", lambda t: t.index == 12),
     "excess_hazards", f"{SURV}: tier must be general or minor; it is not on line [14]"),
    ("a survival year of 7", SURV, _written("dur_year", 7, lambda t: t.index == 5),
     "excess_hazards",
     f"{SURV}: dur_year must be a whole number from 1 to 6; it is not on line [7]"),
    ("a survival year twice", SURV, _written("dur_year", 1, lambda t: t.index == 1),
     "excess_hazards",
     f"{SURV}: each sex, tier and dur_year 1 to 6 must be on one line; sex M, tier "
     f"general, dur_year 1 is on 2 lines, [2, 3]; sex M, tier general, dur_year 2 is on 0 "
     f"lines"),
    ("an excess hazard one float below 0", SURV,
     _written("excess_hazard", math.nextafter(0.0, -1.0), lambda t: t.index == 18),
     "excess_hazards",
     f"{SURV}: excess_hazard must be a finite number, zero or more; it is not on line "
     f"[20]"),
    ("a care year missing", CARE, _dropped(_key_is("dur_year", 4)), "care_rows",
     f"{CARE}: dur_year must be 1 to 6, one line each; dur_year 4 is on 0 lines"),
    ("a care year of 7", CARE, _written("dur_year", 7, _key_is("dur_year", 6)),
     "care_rows",
     f"{CARE}: dur_year must be 1 to 6, one line each; lines [7] hold no dur_year 1 to 6; "
     f"dur_year 6 is on 0 lines"),
    ("an admission rate one float below 0", CARE,
     _written("hosp_adm_yr", math.nextafter(0.0, -1.0), _key_is("dur_year", 2)),
     "care_rows",
     f"{CARE}: hosp_adm_yr must be a finite number, zero or more; it is not on line [3]"),
    ("a blank stay", CARE, _written("hosp_days_adm", NAN, _key_is("dur_year", 1)),
     "care_rows",
     f"{CARE}: hosp_days_adm must be a finite number, zero or more; it is not on line "
     f"[2]"),
    # A treatment hazard in the ultimate pays the once-only benefit past its cap, which
    # check_treat_ledger fails in Cancer_KR_S after the whole projection.
    ("an ultimate treatment hazard one float above 0", CARE,
     _written("treat_hazard_yr", math.nextafter(0.0, 1.0), _key_is("dur_year", 6)),
     "care_rows",
     f"{CARE}: the ultimate's treat_hazard_yr, dur_year 6, must be 0, the once-only "
     f"treatment benefit's cap; it is not on line [7]"),
    ("a lapse segment misnamed", LAPSE,
     _written("segment", "post", _key_is("segment", "post_payment")), "lapse_rate_first",
     f"{LAPSE}: the segments must be first_year, at_completion and post_payment, one line "
     f"each; lines [4] name no segment; segment post_payment is on 0 lines"),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("segment", "at_completion")),
     "lapse_rate_first",
     f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [3]"),
    # The log-linear curve divides by the first year's rate: ZeroDivisionError in S.
    ("a first-year lapse rate of 0", LAPSE,
     _written("lapse_rate", 0.0, _key_is("segment", "first_year")), "lapse_rate_first",
     f"{LAPSE}: first_year's lapse_rate must be above 0, the log-linear curve's base, "
     f"which it divides by; it is not on line [2]"),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§6.5, T5).

    ``Cancer_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past
    1 as a complex count; a 고액암 share past the 일반암 tier's, or a treatment hazard in
    the ultimate, with a check failing only after the whole projection; a first-year lapse
    rate of 0 as ``ZeroDivisionError``; and a key that is not whole, missing or repeated,
    as a ``KeyError`` only where a projection reaches it, or as a wrong row.  Here the cell
    the projection asks first refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), the message whole, and so does a projection of the anchor, which
    reads every table: the tier table's refusal comes as the model point table is read,
    which holds the ultimates to the 면책기간 the tier table gives.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused_exactly(model.Data.cells[cell], message)
        _refused_exactly(lambda: _point(model, 1).result_cf(), message)
    finally:
        _release_all(model)
        model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it): each refused one float past the edge (UNREADABLE).  The male rate at 40,
# the anchor's at issue, at 0 and at 1, where every policy in force dies in the year; the
# incidence rate one float above 0; the 고액암 share at 1 - minor_share, every 일반암
# diagnosis a 고액암 one, and the shares at 0; an excess hazard of 0; a benefit ratio of 0;
# a stay of 0 and an admission rate of 0; and the lapse rates at 1 and at 0, where
# post_payment is 0 and first_year 1.  The anchor and its row in force at 240 project on
# each, every number finite and every check closing.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _sex_age("M", 40)),
     "mort_age_first"),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _sex_age("M", 40)),
     "mort_age_first"),
    ("an incidence rate one float above 0", INC,
     _written("inc_rate", math.nextafter(0.0, 1.0), _sex_age("M", 40)), "incidence_grid"),
    ("a high share at 1 - minor_share", SHARE,
     _written("high_share", 1.0 - 0.18, _sex_age("M", 40)), "tier_share_grid"),
    ("shares of 0", SHARE, _then(_written("minor_share", 0.0, _sex_age("M", 40)),
                                 _written("similar_share", 0.0, _sex_age("M", 40))),
     "tier_share_grid"),
    ("an excess hazard of 0", SURV, _written("excess_hazard", 0.0, lambda t: t.index == 0),
     "excess_hazards"),
    ("a benefit ratio of 0", TIER, _written("benefit_ratio", 0.0, _key_is("tier", "minor")),
     "tier_ladder"),
    ("a stay of 0", CARE, _then(_written("hosp_days_adm", 0.0, _key_is("dur_year", 2)),
                                _written("hosp_adm_yr", 0.0, _key_is("dur_year", 3))),
     "care_rows"),
    ("lapse rates of 1 and 0", LAPSE,
     _then(_written("lapse_rate", 1.0, _key_is("segment", "first_year")),
           _written("lapse_rate", 0.0, _key_is("segment", "post_payment"))),
     "lapse_rate_first"),
]


@pytest.mark.parametrize("case, file, edit, cell", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_value_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell):
    """A value at the edge of its range is read, and a point projects on it (§4, *Settled
    by Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's value, and the
    anchor and its row in force at 240 project on it, every number finite and every check
    closing.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        for label in (1, _label(_committed(), "derived", 1, 240)):
            p = _point(model, label)
            assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all(), label
            failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
            assert not failed, (label, failed)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()


def test_a_key_written_as_a_float_reads_as_cancer_kr_s_reads_it(sec_model, tmp_path):
    """A table's key written as a float, ``40.0`` for 40, reads as the whole number it is.

    ``Cancer_KR_S`` looks an age up in a float index as it would in an int one, and the
    checks of ``Data`` read a key by its value, so a table an extract writes with float
    keys, every age, policy year of a select bucket and ``dur_year``, reads as the shipped
    one: on the points the default run compares, :data:`KEYED_POINTS`, the oldest point at
    its 10년납 end, whose frame reads the tables from attained age 75, and the no-waiver
    point issued 13 months on, both reports are the shipped model's, bit for bit.
    """
    def floated(column):
        return lambda t: t.assign(**{column: t[column].astype(float)})

    edits = {MORT: floated("age"), INC: floated("age"), SHARE: floated("age"),
             SURV: floated("dur_year"), CARE: floated("dur_year")}
    model = _read_edited(tmp_path, lambda t: t, edits=edits)
    try:
        assert model.Data.mort_table().index.get_level_values("age").dtype == float
        for label in KEYED_POINTS:
            p, q = _point(model, label), _point(sec_model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                        atol=0) == [], (label, report)
            del p, q
            _release(model, _key(model, label))
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The bounds written value first, and the checks that NaN fails


def _nan_allocation_at_the_first_month(t):
    """``prem_alloc_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    load = prem_load_acq + prem_load_maint                           # noqa: F821
    return (premium_mth_pp() * premium_factor(t) * (1.0 - load)      # noqa: F821
            * prem_payable(t) * in_force(t))                         # noqa: F821


def _nan_charge_at_the_first_month(t):
    """``surr_chg_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if not is_active(t):                                             # noqa: F821
        return 0.0
    n = surr_chg_months()                                            # noqa: F821
    return surr_chg_cap_pp() * max(1.0 - duration_mth(t) / n, 0.0)  # noqa: F821


def _nan_treatment_in_the_last_month(t):
    """``treat_cum_pp``'s own formula, but NaN in the frame's last month: a recursion, so
    that no other month it holds reads the NaN."""
    if t == proj_len() - 1:                                          # noqa: F821
        return float("nan")
    if t <= 0:
        return 0.0
    k = min(6, (t - 1) // 12 + 1)
    rate = float(data.care_rows().loc[k, "treat_hazard_yr"]) / 12.0  # noqa: F821
    return treat_cum_pp(t - 1) + rate * treat_avail(k)               # noqa: F821


def _nan_high_rate_at_the_first_month(t):
    """``inc_rate_high_mth``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return inc_rate(t) * high_share(t) / 12.0                        # noqa: F821


def _nan_similar_rate_at_the_first_month(t):
    """``inc_rate_similar_mth``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return inc_rate(t) * similar_share(t) / 12.0                     # noqa: F821


def _nan_cash_value_at_the_first_month(t):
    """``cv_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    if cv_form() == "pyojun":                                        # noqa: F821
        return cv_std_pp(t)                                          # noqa: F821
    if pay_term() == 0:                                              # noqa: F821
        return 0.0
    if duration_mth(t) < pay_months():                               # noqa: F821
        return cv_floor_ratio * cv_std_pp(t)                         # noqa: F821
    return cv_post_pay_ratio * cv_std_pp(t)                          # noqa: F821


def _nan_standard_value_at_the_first_month(t):
    """``cv_std_pp``'s own formula, but NaN at ``t = 0``."""
    if t == 0:
        return float("nan")
    return max(av_pp(t) - surr_chg_pp(t), 0.0)                       # noqa: F821


# Each bound written value first that a NaN can reach, as (case, the cell made NaN, its
# formula, which is the cell's own but NaN at one month, the month, the References set, the
# calls whose value must then be NaN, the check that must fail): the account's floor,
# max(V, 0.0), reached by a NaN allocation, and the 표준형 value's, max(av - charge, 0.0),
# by a NaN charge, each failing check_cv_floor; the cap on mortality, min(f q, 1.0),
# reached by the NaN factor the frame holds, failing check_net_cf; and the checks' own
# floors: the treatment ledger's max(cum - 1, 0.0), the tier shares' max(i_h - i_g, 0.0)
# and min(i_z, 0.0), and the cash value's min(CV, 0.0) and max(CV - CV_std, 0.0).
# Cancer_KR_S writes the account's floor and the 표준형 value's as max(0.0, V), which reads
# a NaN as 0 and passes every check.  On numbers the two orders agree bit for bit, which T1
# and T2 assert.  A recursion's NaN is put in the frame's last month, which no other month
# reads.
FLOORS = [
    ("the account", "prem_alloc_pp", _nan_allocation_at_the_first_month, 0, {},
     (("av_pp", 1), ("cv_std_pp", 1), ("cv_pp", 1)), "check_cv_floor"),
    ("the 표준형 value under a NaN charge", "surr_chg_pp", _nan_charge_at_the_first_month, 0,
     {}, (("cv_std_pp", 0), ("cv_pp", 0)), "check_cv_floor"),
    ("the mortality cap", None, None, None, {"mort_be_factor": math.nan},
     (("mort_rate", 0), ("net_cf", 0)), "check_net_cf"),
    ("the treatment ledger", "treat_cum_pp", _nan_treatment_in_the_last_month, "last", {},
     (), "check_treat_ledger"),
    ("the 고액암 subset", "inc_rate_high_mth", _nan_high_rate_at_the_first_month, 0, {},
     (("check_tier_shares_resid", 0),), "check_tier_shares"),
    ("the 유사암 rate", "inc_rate_similar_mth", _nan_similar_rate_at_the_first_month, 0, {},
     (("check_tier_shares_resid", 0),), "check_tier_shares"),
    ("the cash value", "cv_pp", _nan_cash_value_at_the_first_month, 0, {},
     (("check_cv_floor_resid", 0),), "check_cv_floor"),
    ("the 표준형 bound", "cv_std_pp", _nan_standard_value_at_the_first_month, 0, {},
     (("check_cv_floor_resid", 0),), "check_cv_floor"),
]


@pytest.mark.parametrize("case, cell, formula, at, refs, calls, check", FLOORS,
                         ids=[c[0] for c in FLOORS])
def test_a_nan_that_reaches_a_bound_written_value_first_stays_nan(case, cell, formula, at,
                                                                   refs, calls, check):
    """Each ``max`` and ``min`` that a NaN can reach is written value first, so that the
    NaN stays NaN and a check fails, and that alone (JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*; KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 2).

    Python's ``max(0.0, nan)`` is 0.0 and ``max(nan, 0.0)`` NaN: a bound written bound
    first reads a NaN as the bound, and every check passes on numbers no input gave.  On
    the oldest point at its 10년납 end, whose account is positive and whose surrender charge
    has run off, the check is True on the shipped model; on a model read for the case,
    the cell of :data:`FLOORS` takes its own formula but NaN at one month, and every other
    month of the frame is asserted the shipped value, bit for bit and in type, so that the
    check's False is the NaN's alone; or the Reference is set to the NaN the frame holds.
    Each call named is then NaN, and the check is the bool False.
    """
    model = mx.read_model(model_path(SEC), name=_name("floor"))
    try:
        p = _point(model, KEYED_POINTS[0])
        assert p.cells[check]() is True
        months = range(p.proj_len())
        shipped = {t: p.cells[cell](t) for t in months} if cell else {}
        nan_at = (p.proj_len() - 1) if at == "last" else at
        del p
        _release_all(model)
        if cell:
            model.Projection.cells[cell].formula = formula
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, KEYED_POINTS[0])
        for t, want in shipped.items():
            got = p.cells[cell](t)
            if t == nan_at:
                assert math.isnan(got), (cell, t, got)
            else:
                assert got == want and type(got) is type(want), (cell, t, got, want)
        for name, t in calls:
            assert math.isnan(p.cells[name](t)), (name, t)
        assert p.cells[check]() is False
        del p
    finally:
        _release_all(model)
        model.close()


def _nan_on_the_books(t):
    """A residual NaN in the first month on the books, ``t_entry()``, and 0 in every
    other."""
    return float("nan") if t == t_entry() else 0.0               # noqa: F821


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month and 0 in every other."""
    return float("nan") if t == proj_len() - 1 else 0.0          # noqa: F821


def _nan_in_the_last_month_but_one(t):
    """A residual NaN in the frame's last month but one and 0 in every other."""
    return float("nan") if t == proj_len() - 2 else 0.0          # noqa: F821


def _check_months(p, check):
    """The months ``check`` reads its residual at on ``p``, as its formula ranges them:
    every month of the frame, but ``check_cancer_roll_fwd``'s, every month but the last,
    whose roll-forward leaves the frame, and ``check_similar_ledger``'s, every month a
    policy is in force, as ``Cancer_KR_S``'s read them."""
    if check == "check_cancer_roll_fwd":
        return list(range(p.proj_len() - 1))
    if check == "check_similar_ledger":
        return [t for t in range(p.proj_len()) if p.pols_if(t) > 0.0]
    return list(range(p.proj_len()))


# The checks and their residuals.
CHECKS = [(check, f"{check}_resid") for check in CHECK_CELLS]


@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(committed, check, resid):
    """Each check returns False where its residual is NaN in one month of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4).

    A check is ``abs(resid) <= tolerance`` over its months (:func:`_check_months`), which
    no NaN passes; but no input the frame accepts gives most residuals a NaN, so each
    residual's formula is replaced, on a model read for the test, by one that is NaN in
    one month and 0 in every other: the first month on the books, then the last month of
    the check's range.  On every committed point whose range holds a month the residual is
    NaN in that month and no other of the range, and the check is the bool False each time,
    where the committed pass found it True with its own formula; the one-row frames hold
    no month of ``check_cancer_roll_fwd``'s range, which is then True.  A check that asked
    whether any residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and
    a loop that stopped a month short, or started one late, would pass the month it skips.
    """
    last = (_nan_in_the_last_month_but_one if check == "check_cancer_roll_fwd"
            else _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (_nan_on_the_books, last):
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p = projection(model, key)
                months = _check_months(p, check)
                assert committed[key]["checks"][check] is True, key
                if not months:
                    assert p.proj_len() == 1 and p.cells[check]() is True, key
                else:
                    month = p.t_entry() if formula is _nan_on_the_books else months[-1]
                    where = (key, formula.__name__, month)
                    assert month in months, where
                    assert math.isnan(p.cells[resid](month)), where
                    assert sum(math.isnan(p.cells[resid](t)) for t in months) == 1, where
                    assert p.cells[check]() is False, where
                del p
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The committed pass
#
# The committed model swept whole would hold 5.2 GiB (the module docstring's *Memory*), so
# one pass sweeps each committed point once, cold, and keeps what the tests over the
# committed points read: its checks, its two reports, where its count fails to roll
# forward, and, on the rows the run compares, where it departs from its S point.  The
# tests assert on the record.


class _Pass(dict):
    """The committed pass's record: ``{point_id: entry}``, with ``cold``, what the first
    calls on the model just read met."""
    cold = None


def _s_point(table, label):
    """The point_id of S's point that committed row ``label`` was generated from."""
    policy = table.at[label, "source_policy_id"]
    (s_point,) = table.index[(table["row_kind"] == "twin")
                             & (table["policy_id"] == policy)].tolist()
    return s_point


def _roll_faults(p):
    """Where SEC point ``p``'s count fails to roll forward, a line a fault (T4).

    At every ``t`` of the frame the count weighting month ``t``, ``pols_if_at(t,
    "BEF_DECR")``, less the count carried into ``t + 1``, ``pols_if_at(t + 1, "BEF_NB")``,
    is the month's deaths, lapses and maturities, to 1e-12 of the larger of the count and
    1; and the count carried is exactly the end-of-month count, ``pols_if_at(t,
    "AFT_DECR")``.  The count carried into ``t = proj_len()`` is 0.0, the survivors of the
    last month having matured; and ``result_pols()`` sets the same movement out row by row,
    in :data:`RESULT_POLS`'s columns, row 0 opening from ``pols_if_init()``.
    """
    found = []
    bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
    tol = 1e-12 * max(p.policy_count(), 1.0)
    end = p.proj_len()
    for t in range(end):
        out = p.pols_death(t) + p.pols_lapse(t) + p.pols_maturity(t)
        moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
        if not abs(moved - out) <= tol:
            found.append(f"t = {t}: {moved!r} left, the outflows {out!r}")
        if p.pols_if_at(t, aft) != p.pols_if_at(t + 1, bef_nb):
            found.append(f"t = {t}: AFT_DECR is not the count carried")
    if not p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end):
        found.append(f"the count carried into t = {end} is not 0.0")
    if not p.pols_if_at(end - 1, aft) == 0.0 < p.pols_maturity(end - 1):
        found.append("the last month's survivors do not mature")
    pols = p.result_pols()
    if list(pols.columns) != RESULT_POLS or list(pols.index) != list(range(end)):
        found.append(f"result_pols is {list(pols.columns)} over {len(pols)} rows")
    else:
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        if not ((pols["pols_if"] - expected).abs() <= tol).all():
            found.append("result_pols does not roll forward")
    return found[:20]


def _compared(table, label):
    """Whether the pass compares committed row ``label`` with its S point: the core's rows
    by default, and every row but the one read under References of its own with the full
    grid."""
    if label in CORE_POINTS:
        return True
    return SEC_FULL and pd.isna(table.at[label, "source_refs"])


@pytest.fixture(scope="module")
def committed(sec_model):
    """Each committed point swept once, cold, and released; what the tests read of it.

    First ``duration_mth(500)`` is asked of the anchor's twin on the model just read, and
    the keys it leaves in ``duration_mth`` kept (D3).  Then every committed point is swept
    (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks) under a
    recursion limit lowered to :data:`CALL_DEPTH`, whatever that raises kept rather than
    raised (R2); the counts at every timing are evaluated over the frame, its roll-forward
    is read (:func:`_roll_faults`), and on the rows :func:`_compared` names, the point is
    compared with its S point from its month on (:func:`_continues_s`), S's point swept
    once for all its rows and released after them.  The points are taken grouped by S
    point, each released once read.  Returns a :class:`_Pass`.
    """
    model = sec_model
    table = model.Data.model_point_table()
    record = _Pass()
    first = _row(model, "twin", 1, 0)
    record.cold = {"duration_mth(500)": first.duration_mth(500),
                   "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    del first
    _release(model, _row_key(model, "twin", 1, 0))
    s = mx.read_model(model_path(TWIN), name=_name("pass_s"))
    order = sorted(table.index, key=lambda label: (_s_point(table, label), label))
    held = None
    limit = mx.get_recursion()
    try:
        for label in order:
            key = _key(model, label)
            p = projection(model, key)
            entry = {"checks": None}
            mx.set_recursion(CALL_DEPTH)
            try:
                entry["checks"] = {name: value for name, value in sweep(p).items()
                                   if name.startswith("check_")}
            except Exception as err:            # kept, so every point is swept
                record.cold["deep"].append(f"point {label}: the sweep raised "
                                           f"{_raised(err)}")
            finally:
                mx.set_recursion(limit)
            _sweep_s(p)
            entry["frames"] = {name: p.cells[name]() for name in ("result_cf",
                                                                  "result_pols")}
            entry["roll"] = _roll_faults(p)
            entry["vs_s"] = None
            if _compared(table, label):
                s_point = _s_point(table, label)
                if held != s_point:
                    if held is not None:
                        _release(s, _key(s, held))
                    _sweep_s(_point(s, s_point))
                    held = s_point
                s_proj = _point(s, s_point)
                month = int(table.at[label, "source_mth"])
                entry["vs_s"] = _continues_s(s_proj, p, month)
                if month == 0:
                    entry["s_pols"] = s_proj.result_pols()
                del s_proj
            record[label] = entry
            del p
            _release(model, key)
            gc.collect()
    finally:
        _release_all(s)
        s.close()
    return record


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(committed):
    """D3 and R2's recursions, on the committed model as the pass first swept it, cold.

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate it
      at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow.  A backward recursion over the frame, through ``t + 1``, opens a chain
      as long as the frame, which a compiled model would run on the C stack (F7), and fails
      here.
    """
    assert committed.cold["duration_mth(500)"] == 500
    assert committed.cold["keys"] == [500]
    assert not committed.cold["deep"], (f"under a recursion limit of {CALL_DEPTH}: "
                                        f"{committed.cold['deep']}")
    assert set(committed) == set(_committed().index)


def test_the_count_rolls_forward_through_new_business_and_decrements(committed):
    """The count leaves month t by its deaths, lapses and maturities, on every committed
    point, and every check closes (T4).

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t`` less the count carried into ``t + 1`` is the month's three outflows, the count
    carried is exactly the end-of-month count, and nothing is carried past the 100세
    계약해당일, where every survivor matures (:func:`_roll_faults`); ``result_pols`` sets
    the movement out row by row.  And each of the ten checks is the bool True.
    """
    for label, entry in committed.items():
        assert entry["roll"] == [], (label, entry["roll"])
        assert entry["checks"] is not None, label
        failed = [c for c in CHECK_CELLS if entry["checks"][c] is not True]
        assert not failed, (label, failed)


def test_result_pols_is_s_report_with_the_new_business_beside_it(committed):
    """``result_pols`` is ``Cancer_KR_S``'s report with ``pols_new_biz`` beside the count.

    On the twins the pass compares, S's report is SEC's without its ``pols_new_biz``
    column, bit for bit, and the new business is the count at ``t = 0`` and 0.0 after it:
    the twin is issued at the valuation date.  The full grid compares every twin.
    """
    table = _committed()
    twins = [label for label, entry in committed.items() if "s_pols" in entry]
    assert twins or not SEC_FULL
    for label in twins:
        mine = committed[label]["frames"]["result_pols"]
        theirs = committed[label]["s_pols"]
        assert list(mine.columns) == RESULT_POLS
        assert frame_mismatches(theirs, mine.drop(columns="pols_new_biz"), rtol=0,
                                atol=0) == [], label
        assert mine["pols_new_biz"].tolist() == (
            [float(table.at[label, "policy_count"])] + [0.0] * (len(mine) - 1)), label


@pytest.mark.parametrize("grid", GRIDS)
def test_the_committed_rows_continue_their_s_points(committed, grid):
    """Every committed row continues its S point from its month on, in every cell but the
    expense inflation, which runs on the valuation clock by design (D7).

    The splice's comparison at the shipped References (:func:`_continues_s`): each row the
    generator restated in force, or issued later, is S's projection from its month on, to
    1e-9 relative with no absolute floor but on the residuals.  The default run compares
    :data:`CORE_POINTS`; the full grid every row but the one read under References of its
    own, which the history tests hold.
    """
    table = _committed()
    rows = [label for label in table.index if _on_grid(grid, label)
            and (grid == "core" or pd.isna(table.at[label, "source_refs"]))]
    for label in rows:
        assert committed[label]["vs_s"] == [], (label, committed[label]["vs_s"])


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value: net_cf, premiums less outgo.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                     grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per policy (T4).

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    are each read at the shipped References.  On every point ``result_cf`` and the counts
    of ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps.  ``result_pols``'s values per policy, :data:`PER_POLICY`, are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument the sweep
    of the committed table's point cached, :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its
    largest magnitude on the point: the count at each timing and the claims of each kind
    among them, and the residuals to their floor, a tenth of the scaled point's check
    tolerance (:func:`_floor`).  And every cell
    outside :data:`COUNTED`, every ``*_frac`` share, the account, the surrender value, the
    유사암 ledger, the risk premium, every rate, both clocks and the flags, agrees bit for
    bit at every argument that sweep cached.  The sweep is the reports' and the checks',
    then every cell of a month at every month of the frame
    (``kr_sec_support.full_sweep``), and the buckets and graduations at each bucket, so
    that a count no report reads, the month's diagnoses from each state and the
    graduations among them, is compared too.  So
    a flow that dropped the count, or read it as whole policies, fails, and so does a share
    or a value per policy that read the count.  The default run takes :data:`CORE_POINTS`,
    on which each counted cell but the residuals is nonzero somewhere, and the full grid
    the other committed points.
    """
    table = _committed()
    scaled = mx.read_model(_sec_inputs(tmp_path, table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for label in table.index:
            if not _on_grid(grid, label):
                continue
            one, many = _point(sec_model, label), _point(scaled, label)
            sweep(one)
            _sweep_s(one)
            full_sweep(one)
            for t in range(one.proj_len()):
                for k in range(1, 7):
                    one.pols_waived_dur(t, k)
                    one.pols_minor_dur(t, k)
                    if k < 6:
                        one.waived_grad(t, k)
                        one.minor_grad(t, k)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_POLICY]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (label, report, list(bad[bad].index))
                rates = [c for c in b.columns if c in PER_POLICY]
                assert d[rates].equals(b[rates]), (label, report)
            for name in counted:
                floor = _floor(many, name) if name in RESIDUALS else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        label, name, args, got, want)
                    if want != 0.0 and name not in RESIDUALS:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == [], label
            del one, many
            _release(sec_model, _key(sec_model, label))
            _release(scaled, _key(scaled, label))
    finally:
        _release_all(scaled)
        scaled.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks scale their tolerances with the policies, and close at 1e7 (T4).

    A residual is rounding on that many lives, so each check whose residual carries a
    count holds it to ``roll_fwd_tol`` times ``max(policy_count(), 1)``, and
    ``check_net_cf`` to ``roll_fwd_tol`` times ``max(sum_assured(), 1)`` times it, where
    ``Cancer_KR_S``'s tolerances are absolute (§6.5, *Decided* 6): at the counts the other
    tests use, one policy or less, the two are one.  So every committed point is projected
    from a copy where each counts ten million policies: every check closes on each, and on
    some point the largest roll-forward residual exceeds its unscaled tolerance, so the
    scaling is what closes it.  The default run takes :data:`CORE_POINTS`, and the full
    grid the other committed points.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    past = set()
    try:
        for label in table.index:
            if not _on_grid(grid, label):
                continue
            p = _point(model, label)
            assert p.policy_count() == 1e7
            for check in CHECK_CELLS:
                assert p.cells[check]() is True, (label, check)
            frame = range(p.proj_len())
            resid = ("check_pols_roll_fwd_resid", "check_cancer_roll_fwd_resid",
                     "check_canc_dur_ledger_resid")
            if max(abs(p.cells[r](t)) for r in resid for t in frame) > p.roll_fwd_tol:
                past.add(label)
            del p
            _release(model, _key(model, label))
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On each kind of committed row: the anchor's twin, issued at ``t = 0``; the anchor in
    force 240 months; and the no-waiver point issued 13 months on.  ``duration_mth(t)`` is
    ``duration_mth_init() + t``, an int; ``t_entry()`` is 0 on a point in force or issued
    now and ``-duration_mth_init()`` on one issued later; the frame runs from the valuation
    date to the 100세 계약해당일, ``end_mth() - duration_mth_init()`` months; and the
    policy year and the attained 만나이 read the policy clock, the age stepping on the
    policy's own anniversaries, which on the point in force fall on the valuation date's.
    """
    table = sec_model.Data.model_point_table()
    for kind, s_point, month, entry, frame in (("twin", 1, 0, 0, 721),
                                               ("derived", 1, 240, 0, 481),
                                               ("future", 9, -13, 13, 614)):
        label = _label(table, kind, s_point, month)
        p = _point(sec_model, label)
        d0 = p.duration_mth_init()
        assert d0 == month and type(d0) is int
        assert [p.duration_mth(t) for t in (0, 1, 12)] == [d0, d0 + 1, d0 + 12]
        assert (p.t_entry(), p.proj_len()) == (entry, frame)
        assert p.end_mth() == 12 * (p.expiry_age() - p.issue_age()) + 1
        assert p.proj_len() == p.end_mth() - d0
        t = max(entry, 0)
        assert p.policy_year(t) == p.duration_mth(t) // 12 + 1
        assert p.age(t) == p.issue_age() + p.duration_mth(t) // 12
        del p
        _release(sec_model, _key(sec_model, label))


def test_expense_inflation_runs_on_the_valuation_clock(sec_model):
    """The maintenance expense inflates from the valuation date, every point alike (D7).

    ``inflation_factor(t)`` is ``(1 + 0.02)^(t // 12)`` on every point, whatever its
    duration: on the anchor in force 240 months as on its twin, so that a block's
    maintenance charge is in valuation-date won, the rate times that factor times the count
    in force.  ``Cancer_KR_S`` inflates from issue, so its factor at its month 240 + t is
    ``1.02^((240 + t) // 12)``, and the committed rows depart from S there alone, by design
    (:data:`INFLATION_CELLS`).
    """
    table = sec_model.Data.model_point_table()
    twin, late = (_point(sec_model, _label(table, *row))
                  for row in (("twin", 1, 0), ("derived", 1, 240)))
    for t in (0, 11, 12, 13, 120):
        want = 1.02 ** (t // 12)
        assert twin.inflation_factor(t) == want == late.inflation_factor(t), t
        assert late.maint_expenses(t) == (late.expense_maint * want * late.pols_if(t)
                                          * late.in_force(t)), t
    del twin, late
    _release_all(sec_model)


def test_acquisition_and_the_initial_commission_are_paid_on_new_business_alone(sec_model):
    """The acquisition expense and the initial commission are paid on the policies issued
    in the month, ``pols_new_biz(t)``, and never on a point already in force (D4).

    On the anchor's twin both fall at ``t = 0``, the issue month, as S pays them; on the
    no-waiver point issued 13 months on at ``t = 13`` and nowhere before; and on every
    point in force they are 0 in every month, ``pols_new_biz`` being 0 there: its
    commission is the renewal commission alone, which starts at policy month 12 on the
    policy clock, ``comm_renewal_start``, so the anchor in force at 2 months pays none
    until ``t = 10``, and the point issued later pays none until its own policy month 12,
    ``t = 25``.
    """
    table = sec_model.Data.model_point_table()
    twin, early, future = (_point(sec_model, _label(table, *row)) for row in
                           (("twin", 1, 0), ("derived", 1, 2), ("future", 9, -13)))
    acq, init = twin.expense_acq, twin.comm_init_rate
    p0 = twin.premium_mth_pp()
    assert twin.pols_new_biz(0) == 1.0 and twin.expenses(0) == pytest.approx(
        twin.maint_expenses(0) + acq, rel=1e-15)
    assert twin.commissions(0) == init * 12.0 * p0
    assert future.pols_new_biz(13) == 1.0 and future.expenses(12) == 0.0
    assert future.commissions(13) == pytest.approx(
        init * 12.0 * future.premium_mth_pp(), rel=1e-15)
    assert [future.commissions(t) for t in (24, 25)][0] == 0.0
    assert future.commissions(25) == pytest.approx(
        future.comm_renewal_rate * future.premiums(25), rel=1e-15)
    for t in range(0, 14):
        assert early.pols_new_biz(t) == 0.0
        assert early.expenses(t) == early.maint_expenses(t), t
        assert early.commissions(t) == (early.comm_renewal_rate * early.premiums(t)
                                        if t >= 10 else 0.0), t
    del twin, early, future
    _release_all(sec_model)


def test_the_contract_s_months_run_on_the_policy_clock(sec_model):
    """The 면책기간, the 감액기간 and the premium's end read the policy clock (D3).

    The anchor in force 2 months is inside its 90-day 면책기간 until policy month 3, so its
    cover attaches at ``t = 1``; inside its one-year 감액기간 until policy month 12, so its
    general diagnosis benefit is halved until ``t = 10``; and its 20년납 premium stops at
    policy month 240, ``t = 238``.  The oldest point at its 10년납 end, 120, pays no premium
    from ``t = 0``.
    """
    table = sec_model.Data.model_point_table()
    early = _point(sec_model, _label(table, "derived", 1, 2))
    assert [early.cover(t) for t in (0, 1)] == [0.0, 1.0]
    assert [early.reduction_factor(t) for t in (9, 10)] == [0.5, 1.0]
    assert [early.prem_payable(t) for t in (237, 238)] == [1.0, 0.0]
    ended = _point(sec_model, _label(table, "derived", 6, 120))
    assert ended.prem_payable(0) == 0.0 and ended.premiums(0) == 0.0
    del early, ended
    _release_all(sec_model)


def test_the_validity_adjustment_is_made_on_new_business_alone(tmp_path):
    """The validity adjustment voids the policies diagnosed in the 면책기간 at issue, on
    new business alone (§6.5).

    With ``void_adjust`` on, a point issued at ``t = 0`` or later opens its healthy share
    at ``1 - void_prob()``, ``void_prob()`` the chance of a diagnosis inside the 면책기간
    at the issue age's incidence, as ``Cancer_KR_S`` opens it; ``BEF_NB`` is the count less
    the new business left after the voids.  A point in force at the valuation date passed
    its 면책기간 long ago or carries its own state, so ``void_prob()`` is 0 there and its
    opening state is the table's, exactly.  ``Cancer_KR_S``'s twin agrees at ``t = 0``.
    """
    model = mx.read_model(model_path(SEC), name=_name("void"))
    s = mx.read_model(model_path(TWIN), name=_name("void_s"))
    try:
        model.Projection.void_adjust = 1.0
        s.Projection.void_adjust = 1.0
        table = model.Data.model_point_table()
        twin = _point(model, _label(table, "twin", 1, 0))
        future = _point(model, _label(table, "future", 9, -13))
        late = _point(model, _label(table, "derived", 1, 240))
        assert 0.0 < twin.void_prob() < 0.01
        assert twin.pols_healthy_frac(0) == 1.0 - twin.void_prob()
        assert twin.pols_if(0) == pytest.approx(_point(s, 1).pols_if(0), rel=1e-15)
        assert future.pols_healthy_frac(13) == 1.0 - future.void_prob()
        assert future.pols_if_at(13, _code(future, "BEF_NB")) == pytest.approx(
            0.0, abs=1e-15)
        assert late.void_prob() == 0.0
        assert late.pols_healthy_frac(0) == late.pols_healthy_init()
        del twin, future, late
    finally:
        for each in (s, model):
            _release_all(each)
            each.close()


def test_the_mortality_cap_binds_alike_in_both_models(tmp_path):
    """Under a mortality loading of 3.5 the cap at 1 binds late in cover, in both models
    alike, written with the bound second (§6.5, KRLIB-SEC-PLAN.md §4).

    ``min(f q, 1.0)``: at 3.5 the male rate passes 1 at attained age 99, so on the oldest
    point's twin the cap binds in the frame's last thirteen months, every life dying in
    its month there.  Both models cap alike: the twin is ``Cancer_KR_S``'s on both reports,
    bit for bit, and every check closes.
    """
    sec = mx.read_model(model_path(SEC), name=_name("cap"))
    s = mx.read_model(model_path(TWIN), name=_name("cap_s"))
    try:
        sec.Projection.mort_be_factor = 3.5
        s.Projection.mort_be_factor = 3.5
        p, q = _point(sec, _label(sec.Data.model_point_table(), "twin", 6, 0)), _point(s, 6)
        capped = [t for t in range(p.proj_len()) if p.mort_rate(t) == 1.0]
        assert capped == [t for t in range(q.proj_len()) if q.mort_rate(t) == 1.0]
        assert p.age(capped[0]) == 99 and len(capped) == 13
        for report in ("result_cf", "result_pols"):
            assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                    atol=0) == [], report
        assert all(p.cells[c]() is True for c in CHECK_CELLS)
        del p, q
    finally:
        for each in (s, sec):
            _release_all(each)
            each.close()


# ---------------------------------------------------------------------------
# K14: the state read, not recomputed
#
# Each opening-state column is history: set at the valuation date by everything the
# policy met before it, at the References then in force.  A model that recomputed a column
# from today's References would pass the splice, since S and the splice recompute alike.
# So rows are read from S under References of their own and projected at the shipped
# References (UKLIB-SEC-PLAN.md K14): the anchor at 64, the ultimate just opened, and at
# 240, under a 30% incidence loading, which moves the healthy share, the cohorts, the
# ultimates and the 유사암 ledger; the anchor at 240 and the no-waiver point at 240 under
# a 4% crediting rate, which moves the account, and the no-waiver point's under a
# diagnosed lapse loading of 3 too, which moves its cohorts; and the committed row of the
# 갱신형 point at 245, read under a 5% repricing, carrying its two renewals' 1.1025.
HISTORY_REFS = {(1, 64): {"inc_be_factor": 1.3},
                (1, 240): {"inc_be_factor": 1.3, "prem_int_rate": 0.04},
                (9, 240): {"prem_int_rate": 0.04, "lapse_canc_factor": 3.0}}


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """The K14 rows of :data:`HISTORY_REFS`, read from S under their References, and the
    committed model's rows at the same months; the model reading them at the shipped
    References.  Returns ``(model, {(s_point, month): (row, committed row)})``."""
    root = tmp_path_factory.mktemp("history")
    s = mx.read_model(model_path(TWIN), name=_name("history_s"))
    try:
        table, companions = build_sec_table(_spec(derived_refs=HISTORY_REFS), s)
    finally:
        _release_all(s)
        s.close()
    built = table.set_index("point_id") if "point_id" in table.columns else table
    labels = {}
    for (s_point, month) in HISTORY_REFS:
        labels[(s_point, month)] = _k14_label(built, s_point, month)
    folder = _sec_inputs(root, built, cohorts=companions[COHORTS])
    model = mx.read_model(folder, name=_name("history"))
    try:
        yield model, labels
    finally:
        _release_all(model)
        model.close()


class TestHistory:
    def test_each_column_is_read_by_value_and_in_each_of_its_readers(self, history,
                                                                      sec_model):
        """Each opening-state column is read as the row holds it, and each reader reads
        it, at the shipped References (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.5).

        On each row of :data:`HISTORY_REFS`, projected at the shipped References: the
        healthy share at ``t = 0`` is ``pols_healthy_init``, and the healthy count is the
        count times it; each select bucket at ``t = 0`` is its twelve cohorts summed in
        lag order, and the sixth each state's ultimate; the 유사암 tier unused is
        ``similar_avail_init`` and the tier used its complement; the account is
        ``av_pp_init``, and the 표준형 surrender value reads it; and the premium factor is
        ``premium_factor_init``.  Each reader of a column is held at the months it reads
        it (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 1): the first diagnoses
        from the healthy share, the 유사암 diagnoses from the tier unused, the death claim
        from the account, and each cohort's graduation, in each of the twelve months its
        bucket's cohorts leave it, from the companion's lag.  Each column differs from what
        the same S point carries at the same month under the shipped References, the
        committed row's, so a model that recomputed it would fail.  The 갱신형 row at 245,
        committed, carries 1.1025 into every month to the frame's end, its next 갱신 at
        policy month 360 repricing it at the shipped 0%, and both cells that read it, the
        premium and the allocation to the account, read it in every month of the frame.
        """
        model, labels = history
        shipped = sec_model.Data.model_point_table()
        moved = {(1, 64): ("pols_healthy_init", "pols_waived_ult_init",
                           "similar_avail_init"),
                 (1, 240): ("pols_healthy_init", "pols_minor_ult_init",
                            "similar_avail_init", "av_pp_init"),
                 (9, 240): ("av_pp_init", "pols_waived_ult_init")}
        for (s_point, month), label in labels.items():
            p = _point(model, label)
            base = _point(sec_model, _label(shipped, "derived", s_point, month))
            for column in moved[(s_point, month)]:
                assert p.cells[column]() != base.cells[column](), (label, column)
            assert p.pols_healthy_frac(0) == p.pols_healthy_init()
            assert p.pols_healthy(0) == p.policy_count() * p.pols_healthy_init()
            for k in range(1, 6):
                for cell, column in (("pols_waived_dur_frac", "pols_waived_init"),
                                     ("pols_minor_dur_frac", "pols_minor_init")):
                    total = 0.0
                    for lag in range(12 * k - 11, 12 * k + 1):
                        total += p.cells[column](lag)
                    assert p.cells[cell](0, k) == total, (label, cell, k)
            assert p.pols_waived_dur_frac(0, 6) == p.pols_waived_ult_init()
            assert p.pols_minor_dur_frac(0, 6) == p.pols_minor_ult_init()
            assert p.similar_avail(0) == p.similar_avail_init()
            assert p.similar_used(0) == 1.0 - p.similar_avail_init()
            assert p.av_pp(0) == p.av_pp_init()
            assert p.cv_std_pp(0) == max(p.av_pp_init() - p.surr_chg_pp(0), 0.0)
            assert p.claims(0, "DEATH") == p.av_pp_init() * p.pols_death(0)
            assert p.premium_factor(0) == p.premium_factor_init() == 1.0
            # Each reader of the shares at the months it reads them: the first diagnoses
            # from the healthy share, the 유사암 diagnoses from the tier unused, and each
            # cohort's graduation in the month it leaves its bucket, from the companion.
            assert p.diag_gen_h_frac(0) == (p.pols_healthy_init() * p.inc_rate_gen_mth(0)
                                             * p.cover(0))
            assert p.diag_similar_frac(0) == (
                p.pols_if_frac(0) * p.similar_avail_init() * p.inc_rate_similar_mth(0)
                * p.cover_similar(0) * p.diag_module())
            for k in range(1, 6):
                for grad, cohort, surv in (("waived_grad_frac", "pols_waived_init",
                                            "surv_waived"),
                                           ("minor_grad_frac", "pols_minor_init",
                                            "surv_minor")):
                    for t in range(1, 13):
                        held = p.cells[cohort](12 * k + 1 - t)
                        factor = 1.0
                        for u in range(0, t):
                            factor = factor * p.cells[surv](u, k)
                        want = 0.0 if held == 0.0 else held * factor
                        assert p.cells[grad](t, k) == want, (label, grad, t, k)
            assert all(p.cells[c]() is True for c in CHECK_CELLS), label
            del p, base
            _release(model, _key(model, label))
        renewing = _point(sec_model, _k14_label(shipped, 3, 245))
        factor = renewing.premium_factor_init()
        assert factor == pytest.approx(1.1025, rel=1e-12)
        load = renewing.prem_load_acq + renewing.prem_load_maint
        pay = renewing.premium_mth_pp()
        for t in range(renewing.proj_len()):
            assert renewing.premium_factor(t) == factor, t
            assert renewing.premiums(t) == (pay * factor * renewing.pols_payer(t)
                                            * renewing.prem_payable(t)
                                            * renewing.in_force(t)), t
            assert renewing.prem_alloc_pp(t) == (pay * factor * (1.0 - load)
                                                 * renewing.prem_payable(t)
                                                 * renewing.in_force(t)), t
        assert renewing.premiums(0) > 0.0
        del renewing
        _release_all(sec_model)


# Each menu of the contract and each code, every member of which a committed point holds,
# so that the committed pass projects it, every check True (KRLIB-SEC-PLAN.md §6.10,
# *Review and rework*, finding 3: a menu member no test accepts).
MENUS = {"expiry_age": (100,), "pay_term_y": (0, 10, 20, 30), "wait_months": (0, 3),
         "reduction_months": (0, 12, 24), "sex": ("M", "F"),
         "chassis": ("bi_gaengsin", "gaengsin"), "waiver_trigger": ("cancer_diag", "none"),
         "cv_form": ("mijigeup", "pyojun"),
         **{m: (0, 1) for m in ("hosp_module", "surg_module", "treat_module",
                                "diag_module")}}


def test_every_menu_member_is_a_committed_point_that_projects(committed):
    """Each member of each menu and code the contract offers is a committed point's, and
    projects with every check True, so that ``Data``'s menus refuse no member the contract
    sells (KRLIB-SEC-PLAN.md §6.10, *Review and rework*, finding 3).

    ``MALFORMED`` refuses a value one past each menu; this holds every value on it: the
    expiry at the 100세 계약해당일, the four payment terms, both 면책기간, the three
    감액기간, both sexes, both chassis, both waiver triggers, both surrender forms and each
    module on and off, each on a point the committed pass swept.
    """
    table = _committed()
    for column, members in MENUS.items():
        assert set(table[column]) == set(members), column
        for member in members:
            held = table.index[table[column] == member].tolist()
            assert held, (column, member)
            for label in held:
                checks = committed[label]["checks"]
                assert checks and all(v is True for v in checks.values()), (column, label)


# ---------------------------------------------------------------------------
# The extract, the page, the runner and the docstrings


def _plain_extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`; its cohorts relabelled."""
    table, cohorts = _extract()
    return table.drop(columns=list(generated_columns(SPEC))), cohorts


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path,
                                                                 grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, its cohorts' with it, every point
    projects what the committed table projects, in ``result_cf`` and ``result_pols``, to
    1e-12: by default the core's points, and every point on the full grid.  On every
    shipped row in force ``source_mth`` equals ``duration_mth``, so a formula that read the
    one for the other would pass every test that leaves ``duration_mth`` as generated.
    """
    extract, cohorts = _plain_extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    model = mx.read_model(_sec_inputs(tmp_path, extract, cohorts=cohorts),
                          name=_name("extract"))
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    try:
        table = model.Data.model_point_table()
        assert list(table.index) == list(EXTRACT_LABELS)
        for label in _committed().index:
            if not _on_grid(grid, label):
                continue
            mine, base = _point(model, relabel[label]), _point(sec_model, label)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (label, report)
            del mine, base
            _release(model, _key(model, relabel[label]))
            _release(sec_model, _key(sec_model, label))
    finally:
        _release_all(model)
        model.close()


def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path):
    """``Data`` accepts a table without the columns nothing reads, and the page names them
    (JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's first part*).

    The table's ``note``, and the four columns that record where the generator took each
    shipped row from, are read by no cell and no check: an extract without them reads and
    projects, and ``model-sec.md`` names each.  ``run_sec.py`` reads ``policy_id`` and the
    generator's columns where the table carries them.
    """
    unread = ("note", *generated_columns(SPEC))
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    for column in unread:
        assert f"`{column}`" in page, column
    table = _committed().drop(columns=list(unread))
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("unread"))
    try:
        assert not set(unread) & set(model.Data.model_point_table().columns)
        assert len(_point(model, CORE_POINTS[1]).result_cf()) == 301
    finally:
        _release_all(model)
        model.close()


HEADER = ("Cancer_KR_SEC - am boheom (cancer insurance), KRW, monthly grid, man nai, t = 0 "
          "the valuation date")
ANCHOR = ("M40 (man nai), bi-gaengsin (non-renewable), to man nai 100, 20-year pay, "
          "mijigeuphyeong (no surrender value while paying), sum insured 30,000,000 KRW, "
          "premium waived on ilban-am, modules: diagnosis, hospital, surgery, treatment")


def test_run_sec_prints_a_point_and_the_block(sec_model, committed):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "am boheom", its tiers "ilban-am", "teukjeong soaek-am" and "yusa-am", the
    account "gyeyakja jeoklipaek", the age basis "man nai", amounts in KRW, as ``run.py``
    prints ``Cancer_KR_S``.  The numbers are the model's.  The anchor cell, the runner's
    default, with its lines at the valuation date, each asserted whole, and its first
    twelve rows of cash flows and counts; the anchor in force 240 months, with its opening
    state; and the point issued 13 months on.  And the block: a line for each of the 30
    points, in table order, its first twelve rows, which must be the committed points'
    frames summed row by row, as the committed pass recorded them, and those frames summed
    into projection years, each year's count the one in force in its first month.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER, f"model point 1: KR-CA-0001 (S's KR-CA-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 721 months from the valuation date (t = 0..720); the frame ends at the "
        "100-se gyeyak haedangil, policy month 720"]
    frames = committed[1]["frames"]
    assert frames["result_cf"].head(12).round(2).to_string() in out
    assert frames["result_pols"].head(12).round(6).to_string() in out
    table = sec_model.Data.model_point_table()
    late = _label(table, "derived", 1, 240)
    p = _point(sec_model, late)
    lines = _run_sec(runner, str(late)).splitlines()
    assert lines[:4] == [
        HEADER, f"model point {late}: KR-CA-0001-M240 (S's KR-CA-0001 at its month 240) - "
                f"{ANCHOR}",
        f"at the valuation date: in force 240 months: policy year 21, man nai 60, "
        f"{p.pols_if(0):.6f} in force",
        "proj_len = 481 months from the valuation date (t = 0..480); the frame ends at the "
        "100-se gyeyak haedangil, policy month 720"]
    assert lines[4].startswith(
        f"opening state: never diagnosed {p.pols_healthy_init():.6f}")
    del p
    _release_all(sec_model)
    future = _label(table, "future", 9, -13)
    assert _run_sec(runner, str(future)).splitlines()[2] == (
        "at the valuation date: to be issued at t = 13, 13 months after the valuation date")
    out = _run_sec(runner, "--block")
    assert out.splitlines()[:2] == [HEADER,
                                    "model points, t = 0 the valuation date for each:"]
    assert len([line for line in out.splitlines() if "; proj_len " in line]) == len(table)
    block = pd.concat([committed[label]["frames"]["result_cf"]
                       for label in table.index]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", block["pols_if"].groupby(years).first())
    assert annual.head(12).round(2).to_string() in out


# run_sec.py run as though it sat at /m/products/cancer, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/cancer/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library, and at
    stage ``"E"`` inside one, saying the model has no ``sample_sec.py``.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changes nothing in it.  A
    product directory taken out of its library has no tool above it: beside a copy of the
    model and its inputs, and in a ``products/`` folder whose parent carries no tool, each
    exits nonzero having printed nothing, and says why.  In its library at stage ``"E"``
    the tool stops, the model having no ``sample_sec.py`` until its C step brings one.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    copy = _sec_inputs(tmp_path / "copy", _committed()).parent / "run_sec.py"
    shutil.copy(runner, copy)
    shallow = tmp_path / "shallow.py"
    shallow.write_text(SHALLOW_RUN, encoding="utf-8")
    for args in ((copy, "1", "--cython"), (shallow, runner)):
        done = _run_sec(*args, check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert "is in no library that carries one, so it cannot build" in stderr, stderr
    sample = model_path(SEC).parent / "sample_sec.py"
    if not sample.is_file():
        done = _run_sec(runner, "1", "--cython", check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert f"no sample {sample}" in stderr, stderr
        assert "the build failed; build_sec_cy.py printed why" in stderr, stderr


def _docs(model):
    """``(where, docstring)`` for the model, each Space and each cells, blanks as ``""``."""
    yield "model", model.doc or ""
    for space in model.spaces.values():
        yield space.name, space.doc or ""
        for cells in space.cells.values():
            yield f"{space.name}.{cells.name}", cells.doc or ""


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans.  A name is an identifier
    outside the parentheses of the column, ``pols_waived_dur`` of ``pols_waived_dur(t, k)``.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)", "", line[start:end])
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns,
    which docutils rejects, dropping the whole table from the page."""
    lines, found, i = doc.splitlines(), [], 0
    while i < len(lines):
        if not _RULE.match(lines[i]):
            i += 1
            continue
        spans = [m.span() for m in re.finditer("=+", lines[i])]
        gaps = set()
        for (_, end), (start, _) in zip(spans, spans[1:]):
            gaps.update(range(end, start))
        i += 1
        while i < len(lines) and lines[i].strip():
            taken = {j for j, ch in enumerate(lines[i]) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only Cancer_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the issue month; its frame read from issue; and its buckets' two cells a month
# through their exposures.
STALE = re.compile(r"~\.Cancer_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the (?:first policy|issue) month"
                   r"|``t`` is the policy month"
                   r"|policy month t\b|``t == 0``|``t // 12 \+ 1``")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read.  Each
    docstring, dedented as autodoc dedents it and its Sphinx roles read as plain
    interpreted text, is parsed here, and any warning or error is a fault.  docutils comes
    with the docs build, so the test is skipped where it is absent, and fails there under
    ``KRLIB_REQUIRE_DOCUTILS=1``.
    """
    core = pytest.importorskip("docutils.core")
    faults = []
    for where, doc in _docs(sec_model):
        stream = io.StringIO()
        core.publish_doctree(re.sub(r":[a-z]+:`", "`", inspect.cleandoc(doc)),
                             settings_overrides={"report_level": 2, "halt_level": 5,
                                                 "warning_stream": stream})
        faults += [f"{where}: {line}" for line in stream.getvalue().splitlines()
                   if re.search(r"\((WARNING|ERROR|SEVERE)/", line)]
    assert not faults, f"{len(faults)} docutils messages, first:\n  " + "\n  ".join(
        faults[:10])


def test_the_docstrings_describe_the_valuation_clock(sec_model):
    """The docstrings say what this model is, and none says what only Cancer_KR_S is.

    Whitespace is collapsed first, so that a phrase split across a line break still
    matches.  The Projection docstring names the valuation date, BasicTerm_SE, the policy
    clock, the SEC table and its companion, and the 계약해당일.  The symbol map in it maps
    every cell running in force adds, which are exactly the cells ``Cancer_KR_S`` lacks,
    and names nothing the model lacks.  No row of a simple table in any docstring puts text
    between two of its columns.  And no docstring says what :data:`STALE` matches.
    """
    s = mx.read_model(model_path(TWIN), name=_name("doc_s"))
    try:
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS,
                       "계약해당일"):
            assert phrase in flat["Projection"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s.Projection.cells))
        mapped = _mapped_cells(sec_model.Projection.doc)
        missing = [cells for cells in NEW_CELLS if cells not in mapped]
        assert not missing, f"the symbol map does not map {missing}"
        known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
        unknown = sorted(mapped - known)
        assert not unknown, f"the symbol map names what the model lacks: {unknown}"
        overruns = {where: rows for where, rows in ((where, _table_overruns(doc))
                                                    for where, doc in _docs(sec_model))
                    if rows}
        assert not overruns, f"table rows that run into a column gap: {overruns}"
        stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
        assert not stale, f"docstrings that describe Cancer_KR_S: {stale}"
    finally:
        s.close()


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's
    with ``model_point_file`` changed, to ``model_point_table_sec.csv``, and the
    companion's added, ``diag_cohorts_sec.csv``: an edit to a table reaches both models,
    and the two can never drift apart.
    """
    s = mx.read_model(model_path(TWIN), name=_name("tables_s"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE, "diag_cohorts_file": COHORTS}
    finally:
        s.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """``model_point_table_sec.csv`` and ``diag_cohorts_sec.csv`` are what Cancer_KR_S and
    its table generate today (T6).

    Every row and column of both, the text cells and the opening state included, the K14
    row read under its References: ``kr_sec_support.check_generated`` rebuilds them from S
    as it stands, writes them as the generator writes them, and compares the text, so that
    a change to S or to its table that the committed inputs do not follow fails here, and
    ``python tools/gen_sec_points.py Cancer_KR_SEC --check`` says the same from the command
    line.  It reads S afresh, and runs alone.
    """
    assert check_generated(SEC) == []


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


class _Recorded:
    """A model whose points are the committed pass's frames, for
    ``kr_sec_support.fingerprint_mismatches``: its ``Data`` gives the committed table, and
    each point's ``cells`` its two recorded reports."""

    def __init__(self, record):
        table = _committed()
        self.name = SEC
        self.Data = type("Data", (), {"model_point_table": staticmethod(lambda: table)})
        self.record = record


def test_the_phase_1_fingerprint_is_reproduced(committed, monkeypatch):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2), so before it changes anything the model as M11 commits it is
    frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of ``result_cf()``
    and ``result_pols()``, its sum, its largest absolute value and its values at five fixed
    months.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  The comparison reads the committed pass's frames
    (:class:`_Recorded`), so that no point is projected twice and none held swept;
    ``python tools/gen_sec_fingerprint.py Cancer_KR_SEC --check`` runs the same comparison
    on the model itself.  Until the freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Cancer_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Cancer_KR_SEC in a commit of its own")
    recorded = _Recorded(committed)

    def keys(model):
        return list(_committed().index)

    def proj(model, key):
        frames = model.record[key]["frames"]
        return type("Point", (), {"cells": {name: (lambda f=frame: f)
                                            for name, frame in frames.items()}})
    monkeypatch.setattr(kr_registry, "point_keys", keys)
    monkeypatch.setattr(kr_registry, "projection", proj)
    assert fingerprint_mismatches(FINGERPRINT, recorded) == []


# Cancer_KR_SEC's fingerprint, frozen from the model as M11 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Cancer_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Cancer_KR_SEC
