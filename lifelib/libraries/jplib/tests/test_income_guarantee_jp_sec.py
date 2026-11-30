"""In-force tests for IncomeTerm_JP_SEC: the splice, future business, counts, regeneration.

``IncomeTerm_JP_SEC`` is ``IncomeTerm_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M15, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1).  It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, at any month of its term or of the run-off of its claims past the expiry
date, one issued at it, or one to be issued after it, as in ``basiclife/BasicTerm_SE``.  A
policy in force opens with three columns of state beside its count in cover: the streams
in payment that end at the expiry date, history, the share whose premium is waived and the
share of the issued cohort in cover; with the streams the guarantee carries past expiry in
a companion, ``annuities_guar_sec.csv``; and, on a reinstatement point, with the lapses of
its last ``reinst_lag_m`` months, yet to return, in another, ``reinst_pipeline_sec.csv``,
each measured at the valuation instant.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``IncomeTerm_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_income_guarantee_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.2): the
  first month, the half-yearly premium and a full pipeline, the anniversary and the annual
  premium, the last lapse row, the last claim whose stream ends at expiry, the first past
  it and the companion's first row, the living-needs cap ceasing to bind, the final-year
  bar, maturity, the run-off past expiry and a one-row frame.  The one switch that ships
  off is on, and seven variants of S's points, in a copy of S's table, add living needs on
  the anchor cell, the waiver and 復活 on an annual payer, the waiver on the five-year
  guarantee, 復活 on the anchor cell, living needs and the waiver where the guarantee is
  the term, both settlement modules together, and a guarantee longer than the term.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest cover; and no cell a chain recurses through
  formats a refusal.
* T4, the count algebra: the count rolls forward through new business, decrements,
  reinstatements and expiries, ``result_pols`` is S's report with the new business beside
  it, multiplying ``policy_count`` and the streams in payment by 2.5 with the switch that
  ships off switched on multiplies every flow and every counted cell by 2.5 and moves no
  per-policy value, and the checks, whose tolerances scale with the count on the books,
  close on ten million policies.
* T5, validation: each malformed row of the table or of either companion is refused as it
  is read, naming its point or its line, a guarantee off the contract's menu and a
  年金月額 off its steps among them; each assumption table, malformed or holding a value
  that is not a number in its range, is refused before a value of it is read, naming its
  lines, and a read beyond the mortality table is refused naming the point; the future
  horizon is a Reference that bounds future business; a point past its frame, one in cover
  past expiry, one the contract does not issue, one whose pipeline is not exactly its lags,
  and a point under a module rate or a lag outside its domain are refused by the frame,
  each value just past a bound; the edges of the interface and of each bound are
  accepted; and so is every state ``IncomeTerm_JP_S`` reaches, on each set of inputs on
  which those states differ, but the rounding below 0 its ledger runs on with both
  settlement modules on, which is refused by name.
* T6, regeneration: the committed ``model_point_table_sec.csv``,
  ``annuities_guar_sec.csv`` and ``reinst_pipeline_sec.csv`` are what the generator makes
  of ``IncomeTerm_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the streams in payment read rather than recomputed, a
  commutation elected after them leaving them in payment, and each stream past expiry
  keeping its key at every valuation date (UKLIB-SEC-PLAN.md K14); the run-off past
  expiry; the pipeline measured at the valuation instant, a reinstatement rate changed at
  the valuation date applying to every lapse still to return; the waived share read; the
  cohort's share carried from the issued cohort; expense inflation on the valuation clock;
  acquisition and the initial commission on new business, renewal commission on the policy
  clock; the half-yearly premium on the issue clock; the zero discount; the cap on
  mortality and a NaN that reaches a bound; the values outside cover; the block; an
  in-force extract; the runner; the docstrings; the shared input tables; and what the
  default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes from the C step on, asks the count at
  every timing and the claims at every kind in every month, which the full sweep leaves
  partly unasked (UKLIB-SEC-PLAN.md, M15).
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changes anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, about 280 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  They are never dropped: one leg of the CI matrix sets
it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_income_guarantee_jp_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.income_guarantee`` reads S under its default name, and reading a model under a
name in use renames the open one.  No test writes inside the library tree: every changed
input goes through ``jp_sec_support.temp_inputs`` into a temporary directory, because a
CSV added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``jp_registry.point_keys`` and the ItemSpaces from
``jp_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it will, and the string at stage ``"E"``; every comparison with S passes
``jp_sec_support.codes``, ``{}`` at stage ``"E"``, and the spec's ``twin_arg_map``.
"""
import ast
import dataclasses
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

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import _income_c4_also

SEC, TWIN = "IncomeTerm_JP_SEC", "IncomeTerm_JP_S"
TABLE = "model_point_table_sec.csv"
STREAMS, PIPELINE = "annuities_guar_sec.csv", "reinst_pipeline_sec.csv"
MORT, LAPSE, CLASS = "mort_table.csv", "lapse_table.csv", "rate_class_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the anchor cell, male 30 to 65, the two-year guarantee (1);
# the same cell female (2); 45 to 65 paying annually (3); 30 to 60 commuting every claim
# (4); female 40 to 60 with living needs (5); 35 to 65 on the five-year guarantee paying
# half-yearly (6); 50 to 60 with the waiver (7); 70 to 75 with 復活, its five-year guarantee
# the whole term (8); and female 35 to 65, a smoker (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.2): 1; 5 to 7, the half-yearly premium on point 6, and
# on point 8 the first reinstatement and a full pipeline; 11 to 13, the anniversary,
# renewal commission's start and the annual premium on point 3; 47 to 49, the last row of
# the lapse table; 207 to 209, where the living-needs cap stops binding on the anchor
# cell's shape.  Then each point's own: N - G to N - G + 2, the last claim whose stream
# ends at the expiry date, the first whose stream runs past it, and the companion's first
# row; N - 13 to N - 11, either side of the final-year bar; N - 1, the last covered month,
# its survivors maturing; N and N + 1, the run-off alone, the companion at its widest; and
# N + G - 2, a one-row frame.  A month at or past a point's frame is left out.  T3's:
# issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; and later, more than a year after the
# valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 5, 6, 7, 11, 12, 13, 47, 48, 49, 207, 208, 209)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((7, 13), (8, 25))

# Seven more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.2):
#
# 10, S point 1 with living needs: the cap binds from issue and stops at 208;
# 11, S point 3, an annual payer, with the waiver and 復活: a modal premium waived;
# 12, S point 6, the five-year guarantee paying half-yearly, with the waiver;
# 13, S point 1 with 復活: the pipeline on the two-year guarantee;
# 14, S point 8, whose guarantee is its term, with living needs and the waiver;
# 15, S point 4 with living needs beside its commutation: three kinds of claim in a month,
#   and S's ledger rounding of either sign about 0, so that its months are those at which
#   every stream it restates is 0 or more: 1, 24 and 100; N - G to N - G + 2, 336 to 338;
#   and 370 and 382 in the run-off.  From 339 to 369 a stream opened below 0 is in payment,
#   a state Data refuses by name (the every-state test), which leaves the final-year bar
#   and the expiry date to variant 10 and the S points;
# 16, S point 8 to 71, a term of 12 months under the five-year guarantee: every claim's
#   stream runs past expiry, so no stream ends at it.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    10: (1, {"policy_id": "IG-JP-9010", "living_needs": True}),
    11: (3, {"policy_id": "IG-JP-9011", "wop": True, "reinstatement": True}),
    12: (6, {"policy_id": "IG-JP-9012", "wop": True}),
    13: (1, {"policy_id": "IG-JP-9013", "reinstatement": True}),
    14: (8, {"policy_id": "IG-JP-9014", "living_needs": True, "wop": True}),
    15: (4, {"policy_id": "IG-JP-9015", "living_needs": True}),
    16: (8, {"policy_id": "IG-JP-9016", "expiry_age": 71}),
}
VARIANT_MTHS = {10: (1, 12, 207, 208, 209, 407, 408, 409, 419, 420),
                11: (5, 6, 7, 12, 13, 48, 239, 240),
                12: (6, 300, 301, 302, 359, 360),
                13: (5, 6, 7, 47, 48, 397, 398, 419, 420),
                14: (1, 2, 47, 48, 49, 59, 60),
                15: (1, 24, 100, 336, 337, 338, 370, 382),
                16: (1, 5, 6, 7, 11, 12, 13, 47, 70)}


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


def _s_table_with_variants():
    """S's committed table with the :data:`VARIANTS` appended, under their own point_ids."""
    table = _s_table()
    rows = []
    for point_id, (base, changes) in VARIANTS.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _shape(row):
    """``(N, G)``, the term and the guarantee in months, of an S row, on its columns."""
    return 12 * (int(row["expiry_age"]) - int(row["issue_age"])), int(row["guar_m"])


SHAPE = {p: _shape(row) for p, row in _s_table_with_variants().iterrows()}
FRAME = {p: n + g - 1 for p, (n, g) in SHAPE.items()}


def _own_mths(p):
    """The months of :data:`SPLICE_MTHS`' second sentence on S point ``p``."""
    n, g = SHAPE[p]
    return (n - g, n - g + 1, n - g + 2, n - 13, n - 12, n - 11, n - 1, n, n + 1, n + g - 2)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own, then each variant at its months.  T3's cases, as (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *_own_mths(p)}) if 0 < d < FRAME[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor cell in its second month: one month's claims carried",
    ("derived", 1, 12): "the first anniversary: renewal commission, lapse year 2",
    ("derived", 1, 48): "the last row of the lapse table",
    ("derived", 1, 396): "N - G: the last claim whose stream ends at expiry",
    ("derived", 1, 397): "N - G + 1: month 0's claim is the first past expiry",
    ("derived", 1, 398): "N - G + 2: the companion's first row",
    ("derived", 1, 419): "the last covered month: maturity at t = 0",
    ("derived", 1, 420): "at the expiry date: no policy in cover, the companion widest",
    ("derived", 1, 442): "the last month of the frame: a one-row frame",
    ("derived", 2, 409): "female, the month after the final-year bar starts",
    ("derived", 3, 12): "an annual payer on its anniversary: a premium at t = 0",
    ("derived", 3, 13): "an annual payer between premiums",
    ("derived", 4, 48): "the commutation point: no stream opened",
    ("derived", 5, 227): "living needs in the month before the bar",
    ("derived", 5, 228): "living needs in the bar's first month",
    ("derived", 6, 6): "a half-yearly premium at t = 0 on the five-year guarantee",
    ("derived", 6, 302): "the five-year guarantee's first stream past expiry carried",
    ("derived", 6, 361): "the five-year guarantee's run-off",
    ("derived", 7, 49): "the waiver point, a share waived",
    ("derived", 7, 119): "the waiver point in its last covered month",
    ("derived", 8, 2): "the guarantee the term: a stream past expiry from d = 2",
    ("derived", 8, 6): "the pipeline full, its oldest lapses returning at t = 0",
    ("derived", 8, 60): "the guarantee the term, at the expiry date",
    ("derived", 9, 208): "a female smoker mid-term",
    ("derived", 10, 1): "living needs, the cap binding at t = 0",
    ("derived", 10, 208): "living needs, the cap ceasing to bind",
    ("derived", 11, 13): "the waiver and 復活 on an annual payer",
    ("derived", 12, 302): "the waiver on the five-year guarantee, past N - G",
    ("derived", 13, 5): "復活 on the anchor cell, the pipeline partly filled",
    ("derived", 14, 48): "living needs and the waiver where the guarantee is the term",
    ("derived", 15, 100): "both settlement modules: three kinds of claim",
    ("derived", 16, 5): "the guarantee longer than the term",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (3, 1): "an annual payer",
    (6, 12): "the five-year guarantee, half-yearly",
    (7, 13): "the waiver point, more than a year on",
    (8, 25): "the guarantee the term, with 復活, more than two years on",
    (15, 1): "both settlement modules",
    (16, 1): "the guarantee longer than the term",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input IncomeTerm reads on the valuation clock (D7): S
# inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses of
# a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# The clock itself is then asserted on its own, at the shipped rate.  There is no scenario
# table and no mortality improvement, so no input table moves with d.  The rest is the one
# switch that ships off, the selective-lapsation loading, without which the cohort's share
# in cover reaches no number.  The modules are columns, which the variants switch on.  The
# identity does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "sel_lapse_lambda": 0.25}

# The splice's switch, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The cells a row in force compares otherwise (_compare): the instalments to date restart
# at the valuation date, so annuities_cum is compared with S's annuities_if summed from the
# restated month; and the streams whose last instalment fell in month -1 are not carried,
# so annuities_ended is compared from the row's month 1 (JPLIB-SEC-PLAN.md §6.2).
RESTARTED = frozenset({"annuities_cum"})
ENDED = "annuities_ended"

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_annuity_ledger_resid",
                       "check_annuity_total_resid", "check_pay_count_resid",
                       "check_expired_cover_resid", "check_class_factor_norm_resid",
                       "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate",
                   "lapse_rate_mth", "sel_lapse_factor")

# The cells that scale with the count on the books, the policies and the streams in
# payment.  Every other cell is a per-policy amount, a rate, a share, a clock or a flag,
# and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_maturity", "pols_reinst", "pols_payer",
    "pols_living_needs", "pols_commute", "annuities_open", "annuities_ended",
    "annuities_if", "annuities_cum", "annuities_if_init", "annuities_expiry_init",
    "annuities_guar_init", "premiums", "claims", "claim_expenses", "annuity_expenses",
    "expenses", "commissions", "net_cf", "check_pols_roll_fwd_resid",
    "check_annuity_ledger_resid", "check_annuity_total_resid", "check_expired_cover_resid",
    "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses and expiries in processing order, its reinstatements and payers, the
# streams opened, ended and in payment, then S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_maturity",
               "pols_reinst", "pols_payer", "annuities_open", "annuities_ended",
               "annuities_if", "mort_rate", "mort_rate_mth", "lapse_rate",
               "lapse_rate_mth"]
OUTFLOWS = RESULT_POLS[2:5]
RATES = RESULT_POLS[10:]

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("ANNUITY", "COMMUTATION", "LIVING_NEEDS", "LAPSE")

# What each cell holds outside the frame, before issue and from t = proj_len() on, as its
# docstring says: no flow, no rate read at an age or a policy year the policy does not
# have, no stream, no waiver, no reinstatement.  The type is part of the value.  A count is
# a float in every branch and a flag a bool, because the C step types a cell by the values
# it returns (USLIB-SEC-PLAN.md F3).  The guard test also calls pols_if_at at each timing
# and claims at each kind and at None, all 0.0; and annuities_cum, the instalments to date,
# is 0 before issue and the frame's total from proj_len() on, which it asserts on its own.
OUTSIDE_FRAME = {
    "is_active": False, "in_frame": False, "mort_rate_base": 0.0, "mort_rate": 0.0,
    "lapse_rate": 0.0, "pols_if": 0.0, "cohort_frac": 0.0, "cohort_reinst_frac": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_maturity": 0.0, "pols_reinst": 0.0,
    "wop_waived_frac": 0.0, "pols_payer": 0.0, "commute_pp": 0.0, "ln_benefit_pp": 0.0,
    "pols_living_needs": 0.0, "pols_commute": 0.0, "annuities_open": 0.0,
    "annuities_ended": 0.0, "annuities_if": 0.0, "prem_due_pp": 0.0, "premiums": 0.0,
    "claim_expenses": 0.0, "annuity_expenses": 0.0, "expenses": 0.0, "net_cf": 0.0}

# What each cell of the policies in cover holds inside the frame past the expiry date,
# where only the streams in payment remain: no count, no rate, no premium, no expense and
# no commission, and the policy flags false.  The streams, the lump sum a claim would take
# and the waived share run on, as IncomeTerm_JP_S's do over its frame.
PAST_COVER = {
    "is_active": False, "in_frame": True, "mort_rate_base": 0.0, "mort_rate": 0.0,
    "lapse_rate": 0.0, "pols_if": 0.0, "cohort_frac": 0.0, "cohort_reinst_frac": 0.0,
    "pols_death": 0.0, "pols_lapse": 0.0, "pols_maturity": 0.0, "pols_reinst": 0.0,
    "pols_payer": 0.0, "ln_benefit_pp": 0.0, "pols_living_needs": 0.0,
    "pols_commute": 0.0, "annuities_open": 0.0, "prem_due_pp": 0.0, "premiums": 0.0,
    "claim_expenses": 0.0, "expenses": 0.0, "commissions": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have in cover there.  The reads that guard themselves are held by their values in
# OUTSIDE_FRAME and PAST_COVER instead.
IN_COVER_ONLY = ("policy_year", "age", "mort_rate_mth", "sel_lapse_factor",
                 "lapse_rate_mth")

# The opening state, in the table's order, and the cells running in force adds to
# IncomeTerm_JP_S's, each of which the symbol map must name.
STATE = ("annuities_expiry_init", "wop_waived_frac_init", "cohort_frac_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "is_active",
             "in_frame", "end_mth", "pols_new_biz", *STATE, "annuities_guar_init",
             "annuities_guar_first", "annuities_guar_last", "annuities_if_init",
             "reinst_pipeline_init", "cohort_frac", "cohort_reinst_frac")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs about a dozen cells deep, and passes under this limit.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and the shortest
# committed frame longer than a month is 23.
CALL_DEPTH = 40

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()


# ---------------------------------------------------------------------------
# Helpers

_names = itertools.count(1)


def _name(tag):
    """A model name that no other read in this session uses."""
    return f"{SEC}_{tag}_{next(_names)}"


def _key(model, point_id):
    """The registry's key for the row labelled ``point_id`` (``jp_registry.point_keys``)."""
    return dict(zip(model.Data.model_point_table().index, point_keys(model)))[point_id]


def _point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    return projection(model, _key(model, point_id))


def _label(table, kind, s_point, month):
    """The ``point_id`` of the one ``kind`` row generated from S point ``s_point``.

    ``month`` is the row's ``source_mth``: 0 for a new-business twin, ``d`` for a derived
    row, ``-k`` for a future one.  The twins keep S's ``point_id`` and ``policy_id``, so
    the S policy is the twin's.
    """
    policy = table.at[s_point, "policy_id"]
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


def _row(model, kind, s_point, month):
    """The ItemSpace of that row of ``model``'s table (:func:`_label`)."""
    return projection(model, _row_key(model, kind, s_point, month))


def _release(model, key):
    """Drop the ItemSpace at ``key``, the registry's key, and every value it has cached.

    Each splice row is needed once, so each is released when read, as ``run_sec.py
    --block`` releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace
    is made afresh and recomputes.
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


def _committed_streams():
    """The committed streams past expiry as the file holds them, on a default index."""
    return pd.read_csv(model_path(SEC).parent / STREAMS)


def _committed_pipeline():
    """The committed 復活 pipeline as the file holds it, on a default index."""
    return pd.read_csv(model_path(SEC).parent / PIPELINE)


def _sec_inputs(tmp_path, table, streams=None, pipeline=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, whose companions are
    ``streams`` and ``pipeline`` (the committed ones where ``None``), other inputs changed
    by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if streams is not None:
        edits[STREAMS] = streams
    if pipeline is not None:
        edits[PIPELINE] = pipeline
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, streams_edit=None, pipeline_edit=None, edits=None):
    """IncomeTerm_JP_SEC read from a copy whose SEC table is ``edit(_committed())``, whose
    streams are ``streams_edit(_committed_streams())`` and whose pipeline is
    ``pipeline_edit(_committed_pipeline())``."""
    streams = None if streams_edit is None else streams_edit(_committed_streams())
    pipeline = None if pipeline_edit is None else pipeline_edit(_committed_pipeline())
    folder = _sec_inputs(tmp_path, edit(_committed()), streams, pipeline, edits)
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


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and one cell more.

    :func:`jp_sec_support.sweep` reaches ``IncomeTerm_JP_S``'s ``pols_if_at(t,
    "BEF_DECR")`` nowhere, since no formula of S's reads it (JPLIB-SEC-PLAN.md §6.2); a cell
    S never evaluates is compared nowhere.  It is evaluated here over the frame, so the
    splice and the future comparison see it too.
    """
    sweep(proj)
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, "BEF_DECR")


def _mismatches(s_proj, sec_proj, *, arg_map=None, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    spec's ``twin_arg_map``, ``None`` at stage ``"E"``, after ``arg_map`` where a caller
    skips a key.  Every comparison of a row with S goes through here, so each takes the C
    step's codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried
    into Phase 1*).
    """
    spec_map = SPEC.twin_arg_map

    def mapped(name, args):
        if arg_map is not None:
            args = arg_map(name, args)
            if args is None:
                return None
        return args if spec_map is None else spec_map(name, args)

    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj), arg_map=mapped,
                           **kwargs)


def _from_row_1(month):
    """The ``arg_map`` that skips S's ``annuities_ended`` at a row's own month, the SEC
    row's ``t = 0``, on a row in force: the streams whose last instalment fell in month -1
    are not carried, so SEC's is 0 there by design, where S's counts them
    (JPLIB-SEC-PLAN.md §6.2).  Every other key passes as it is."""
    def mapped(name, args):
        if name == ENDED and month > 0 and args[0] == month:
            return None
        return args
    return mapped


def _restarted_mismatches(s_proj, sec_proj, month):
    """Where a row in force's instalments to date depart from S's, which restart there.

    SEC's ``annuities_cum(t)`` counts the instalments from the valuation date, S's from
    issue, so SEC's is S's ``annuities_if`` summed from S month ``month``, in S's order, a
    running sum as SEC's is, to 1e-9 relative with no absolute floor, at every month of the
    SEC frame.
    """
    found, total = [], 0.0
    for t in range(sec_proj.proj_len()):
        total = total + s_proj.annuities_if(month + t)
        got = sec_proj.annuities_cum(t)
        if not abs(got - total) <= 1e-9 * abs(total):
            found.append(f"annuities_cum({t}) [S from {month}]: S {total!r}, SEC {got!r}")
    return found[:10]


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the streams late in
    the run-off fall below 1e-4.  Then the cells of :data:`RESIDUALS` alone, at the floor of
    1e-9: their exact value is 0, and the computed one moves by an ulp of what it closes
    when an opening state comes back from the CSV one ulp off.

    On a row in force, two cells compare otherwise, by design (JPLIB-SEC-PLAN.md §6.2):
    ``annuities_ended`` from the row's month 1, in ``result_pols`` as cell by cell, since
    the streams whose last instalment fell in month -1 are not carried (:func:`_from_row_1`);
    and ``annuities_cum``, which restarts at the valuation date, against S's
    ``annuities_if`` summed from the row's month (:func:`_restarted_mismatches`).  Returns
    the mismatch lines, empty when the row is S's.
    """
    found = []
    restart = month > 0
    found += [f"result_cf: {line}" for line in frame_mismatches(
        s_proj.result_cf(), sec_proj.result_cf(), t_offset=month, columns=columns,
        atol=0.0)]
    s_pols, sec_pols = s_proj.result_pols(), sec_proj.result_pols()
    whole = [c for c in s_pols.columns if c in sec_pols.columns
             and not (restart and c == ENDED)]
    found += [f"result_pols: {line}" for line in frame_mismatches(
        s_pols, sec_pols, t_offset=month, columns=whole, atol=0.0)]
    if restart and len(sec_pols) > 1:
        found += [f"result_pols: {line}" for line in frame_mismatches(
            s_pols.loc[month + 1:], sec_pols.loc[1:], t_offset=month, columns=[ENDED],
            atol=0.0)]
    skip = exempt | (RESTARTED if restart else frozenset())
    arg_map = _from_row_1(month)
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=skip | RESIDUALS,
                         arg_map=arg_map, atol=0.0)
    found += _mismatches(s_proj, sec_proj, t_offset=month,
                         exempt=skip | (set(s_proj.cells) - RESIDUALS), arg_map=arg_map)
    if restart and "annuities_cum" not in exempt:
        found += _restarted_mismatches(s_proj, sec_proj, month)
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf`` and ``result_pols``, then cell by cell over
    every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs
    from issue in S and from the valuation date here (D7), so :data:`INFLATED`'s two
    columns, and :data:`INFLATION_CELLS`, differ by design and are left out; the inflation
    test holds them.  Every other column and cell must agree, to 1e-9 relative, with no
    absolute floor but on the residuals.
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
    """The cases this run makes rows for: the core, or every one under JPLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


@pytest.fixture(scope="module")
def sec_read():
    """IncomeTerm_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(400)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(400)": first.duration_mth(400),
              "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    labels = model.Data.model_point_table().index
    limit = mx.get_recursion()
    mx.set_recursion(CALL_DEPTH)
    try:
        for key, point_id in zip(point_keys(model), labels):
            try:
                sweep(projection(model, key))
            except Exception as err:            # kept, so every point is swept
                record["deep"].append(f"point {point_id}: the sweep raised {_raised(err)}")
    finally:
        mx.set_recursion(limit)
    yield model, record
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """IncomeTerm_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """IncomeTerm_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    yield model
    model.close()


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table and two companions
    of its own, built by the generator from the registered spec with its rows replaced by
    the cases this run selects, the core or the full grid (:func:`_selected`), out of this S
    model, so each row opens with the state of the very run it is compared with.  No input
    table moves with ``d``: IncomeTerm's one valuation-clock input is the ``inflation_rate``
    Reference.  Every S point is then swept (:func:`_sweep_s`), and stays swept; each SEC
    row is projected by the case that compares it and released once compared
    (:func:`_settle`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = dataclasses.replace(SPEC, derived=tuple(derived),
                               future=tuple(_selected(FUTURES, CORE_FUTURES)))
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {STREAMS, PIPELINE}
    sec_folder = _sec_inputs(root / "sec", table, companions[STREAMS],
                             companions[PIPELINE])
    sec = mx.read_model(sec_folder, name=_name("sec_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(sec.Projection, ref, value)
    for key in point_keys(s):
        _sweep_s(projection(s, key))
    yield s, sec
    sec.close()
    s.close()


@pytest.fixture(scope="module")
def splice_records():
    """What each splice row was found to do once compared, by case (:func:`_settle`)."""
    return {}


# ---------------------------------------------------------------------------
# The splice's records
#
# Each T2 and T3 case compares its row with S, then records what the rules test and the
# core grid's reach need of the row, and releases it (_settle).  So each of the two tests
# reads the records, and computes any case no earlier test has recorded, which keeps it
# whole when run alone.


def _cached_args(cells):
    """The argument tuple of every key ``cells`` has cached (jp_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`jp_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`jp_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument; every
    precedent keyed by a month before ``t_entry()`` of a call keyed by a month at or after
    it; every precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising.  A
    precedent is a call's as modelx's dependency graph records it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    entry = proj.t_entry()
    negative, early, ahead = [], [], []
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t = args[t_pos]
            for node in cells.preds(*args):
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


def _excess(x, t):
    """The selective-lapse loading's argument in month ``t``, ``1 - l/l_ref``."""
    return 1.0 - x.cohort_frac(t) / x.sel_lapse_ref


def _held_past_expiry(x):
    """Whether row ``x`` carries a stream the guarantee runs past the expiry date."""
    return x.annuities_guar_last() >= x.annuities_guar_first()


def _lag_month(x, t):
    """The month on the valuation clock whose lapses return at the start of month ``t``,
    ``t - reinst_lag_m``."""
    return t - int(x.reinst_lag_m)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use,
# streams carried to expiry and past it, a share waived, the cohort's share below 1, the
# pipeline partly and wholly filled and a lapse of it returning at t = 0, and a point
# whose policies are all out of cover, holding streams alone.  Later in the frame, every
# branch and both sides of each min and max the full grid reaches: the lapse table's last
# year, the selective-lapse argument's max, a stream ending at expiry carried in and one
# opened since, a stream past expiry ending out of the companion and one opened since, a
# reinstatement out of the pipeline and out of the frame, the living-needs cap binding and
# not, the final-year bar, a commutation, maturity, the run-off, each payment mode's months
# between premiums and a waiver entrant.
AT_VALUATION = {
    "streams carried to expiry": lambda x: x.annuities_expiry_init() > 0.0,
    "streams carried past expiry": lambda x: (
        _held_past_expiry(x) and x.annuities_if_init() > x.annuities_expiry_init()),
    "a share waived at t = 0": lambda x: x.wop_waived_frac_init() > 0.0,
    "the cohort's share below 1": lambda x: 0.0 < x.cohort_frac_init() < 1.0,
    "the pipeline partly filled": lambda x: (
        x.reinstatement() and 0 < x.duration_mth_init() < x.reinst_lag_m),
    "the pipeline full": lambda x: (
        x.reinstatement() and x.duration_mth_init() >= x.reinst_lag_m
        and x.duration_mth_init() < x.term_m()),
    "a lapse returning at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.pols_reinst(0) > 0.0),
    "streams alone, no policy in cover": lambda x: (
        x.policy_count() == 0.0 and x.annuities_if_init() > 0.0),
    "the loading's argument past 0 at t = 0": lambda x: (
        x.is_active(0) and _excess(x, 0) > 0.0),
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: (
        x.is_active(t) and x.policy_year(t) <= x.data.lapse_last_year()),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "the loading's argument at 0": lambda x, t: x.is_active(t) and _excess(x, t) <= 0.0,
    "the loading's argument past 0": lambda x, t: x.is_active(t) and _excess(x, t) > 0.0,
    "streams ending at expiry, carried in": lambda x, t: (
        x.duration_mth(t) == x.term_m() and x.annuities_expiry_init() > 0.0),
    "streams ending at expiry, opened since": lambda x, t: (
        x.duration_mth(t) == x.term_m()
        and x.annuities_ended(t) > x.annuities_expiry_init()),
    "a stream past expiry ending, carried in": lambda x, t: (
        x.duration_mth(t) > x.term_m() and t - x.guar_m() < x.t_entry()
        and x.annuities_ended(t) > 0.0),
    "a stream past expiry ending, opened since": lambda x, t: (
        x.duration_mth(t) > x.term_m() and t - x.guar_m() >= x.t_entry()
        and x.annuities_ended(t) > 0.0),
    "a reinstatement out of the pipeline": lambda x, t: (
        x.pols_reinst(t) > 0.0 and _lag_month(x, t) < x.t_entry()),
    "a reinstatement out of the frame": lambda x, t: (
        x.pols_reinst(t) > 0.0 and _lag_month(x, t) >= x.t_entry()),
    "the living-needs cap binding": lambda x, t: (
        x.living_needs() and x.ln_benefit_pp(t) == x.ln_cap),
    "the living-needs cap not binding": lambda x, t: (
        x.living_needs() and 0.0 < x.ln_benefit_pp(t) < x.ln_cap),
    "the living-needs bar": lambda x, t: (
        x.living_needs() and x.is_active(t) and x.ln_benefit_pp(t) == 0.0),
    "a commutation": lambda x, t: x.pols_commute(t) > 0.0,
    "three kinds of claim": lambda x, t: (
        x.claims(t, "COMMUTATION") > 0.0 and x.claims(t, "LIVING_NEEDS") > 0.0),
    "maturity": lambda x, t: x.pols_maturity(t) > 0.0,
    "the run-off": lambda x, t: (
        not x.is_active(t) and x.in_frame(t) and x.annuities_if(t) > 0.0),
    "between half-yearly premiums": lambda x, t: (
        x.prem_mode_months() == 6 and x.is_active(t) and x.prem_due_pp(t) == 0.0),
    "between annual premiums": lambda x, t: (
        x.prem_mode_months() == 12 and x.is_active(t) and x.prem_due_pp(t) == 0.0),
    "an annual premium due": lambda x, t: (
        x.prem_mode_months() == 12 and x.prem_due_pp(t) > 0.0),
    "a waiver entrant": lambda x, t: x.wop() and x.wop_waived_frac(t) > 0.0,
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


def _settle(records, case, model, key):
    """Record what the rules and the core grid's reach need of a row, and release it.

    ``case`` is the row's (row_kind, S point, source_mth) and ``key`` its registry key in
    ``model``, the splice's SEC model.  A T2 or T3 case calls this once it has compared
    the row, whatever the comparison found, so the row is released either way.  The record
    is :func:`_rule_breaches`'s, with the row's :func:`_branches`, and a row that raises is
    recorded as raising, which the rules test reports.
    """
    try:
        proj = projection(model, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [],
                  "branches": set(), "failed": _raised(err)}
    finally:
        _release(model, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        sec = spliced[1]
        _settle(records, case, sec, _row_key(sec, *case))
    return records[case]


# ---------------------------------------------------------------------------
# T2 -- the splice


@pytest.mark.parametrize(
    "kind, s_point, month",
    [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
def test_an_in_force_point_continues_its_s_projection(spliced, splice_records, kind,
                                                      s_point, month):
    """Opened with S's state at month d, the point is S from d on, in every cell of S's.

    This is the test that says the opening state is complete: a state column the SEC row
    did not carry, or carried from the wrong instant, would make SEC part from S here, and
    nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and the
    opening state is the issue value.  For the same reason it is the test that catches a
    policy month passed as ``t`` (R1a) and a look-back that stops at the wrong month.  The
    frame comparisons read SEC row ``t`` against S row ``t + d`` in every column of
    ``result_cf`` and every column of ``result_pols`` both reports hold, and fail frames
    that end apart.  The cell comparison then evaluates every cell of S's but
    :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
    on, moved onto SEC's clock: the counts at every timing, the streams opened, ended and in
    payment, the lump sums, the waived share, the loading and the reinstatements among
    them.  Each compares to 1e-9 relative with no absolute floor, but the residuals, which
    keep the floor of 1e-9, and the two cells a row in force compares by design otherwise,
    the streams ended at its first month and the instalments to date (:func:`_compare`).
    An S cell this model lacked would fail it.

    The months past ``N - G + 1`` are the ones that see the streams past expiry read at the
    wrong key, and the first ``reinst_lag_m`` months of a reinstatement point the ones that
    see the pipeline read at the wrong lag.  The row is then recorded for the rules test and
    released (:func:`_settle`).
    """
    s, sec = spliced
    key = _row_key(sec, kind, s_point, month)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
    try:
        assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
    finally:
        _settle(splice_records, (kind, s_point, month), sec, key)


# ---------------------------------------------------------------------------
# T3 -- future new business


@pytest.mark.parametrize(
    "s_point, k",
    [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
     for case in FUTURES])
def test_future_new_business_is_the_s_projection_k_months_on(spliced, splice_records,
                                                             s_point, k):
    """Issued k months after the valuation date, the point is S's projection k months on.

    SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of the frame, in
    ``result_cf`` and in every column of ``result_pols`` S's has, and every cell of S's but
    :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame, moved
    ``k`` later.  Each compares as the splice compares, with no absolute floor but on the
    residuals (:func:`_compare`).  Before issue every column of ``result_cf`` and
    ``result_pols`` is an exact zero, and the policies arrive in month ``k`` as new
    business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, and
    before the comparison, which asks SEC at S's own months before issue where S reads
    them, as on a guarantee longer than the term, no decrement rate or read keyed by an
    attained age or a policy year has been evaluated at a month before issue.  A count recursion based at ``t == 0`` rather than at
    ``t_entry()``, or a decrement count that evaluates its rate before asking whether the
    month is in cover, still gives the right numbers.  This is the only test that sees the
    first, and the guard test sees the second too.  The pre-issue rows are asserted present
    before they are asserted zero, in both reports: a frame that opened at issue would have
    none, and its zeros would hold of nothing.
    """
    s, sec = spliced
    key = _row_key(sec, "future", s_point, -k)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
    try:
        df, pols = sec_proj.result_cf(), sec_proj.result_pols()
        early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                              if args[0] < k)
                 for name in DECREMENT_RATES}
        assert _compare(s_proj, sec_proj, -k, FUTURE_EXEMPT) == []
        for report, frame in (("result_cf", df), ("result_pols", pols)):
            assert list(frame.index[:k]) == list(range(k)), report
            assert (frame.loc[:k - 1] == 0.0).all().all(), report
        assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
        assert not any(early.values()), f"rates evaluated before issue: {early}"
    finally:
        _settle(splice_records, ("future", s_point, -k), sec, key)


# ---------------------------------------------------------------------------
# D11's R1 and R2, and D3's closed-form clock


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(spliced,
                                                                        splice_records,
                                                                        grid):
    """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

    Each is a rule of how the model computes, not of what, so no number shows a breach,
    and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
    The splice's rows are points in force at every month T2 names, the variants among them,
    and points issued later, and on each the reports, the checks and the full sweep are run
    first (:func:`_rule_breaches`):

    * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and
      a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy
      month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on
      a point in force past it, and so does a stream past expiry or a lapse of the
      pipeline read without its companion's branch.
    * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
      ``t_entry()`` on read a month before it.  On a point issued later a recursion based
      at ``t == 0`` reads the pre-issue zeros, so no number shows it and no argument goes
      negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
      model admits none (:data:`LOOK_AHEAD`).
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The new-business
    twins in the splice's table are no case's, and are left out: on them the clocks
    coincide, and T1 compares them with S cell by cell.
    """
    cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
    negative, early, ahead, raised, failed = [], [], [], [], []
    for case in cases:
        record, where = _record_of(spliced, splice_records, case), _case_id(*case)
        negative += [f"{where}: {call}" for call in record["negative"]]
        early += [f"{where}: {read}" for read in record["early"]]
        ahead += [f"{where}: {read}" for read in record["ahead"]]
        raised += [f"{where}: {call}" for call in record["raised"]]
        if record["failed"]:
            failed.append(f"{where}: {record['failed']}")
    assert cases, f"the {grid} grid has no rows"
    assert not failed, f"rows that raised: {failed[:10]}"
    assert not raised, f"calls the full sweep found raising: {raised[:10]}"
    assert not negative, f"called before the valuation date: {negative[:10]}"
    assert not early, f"read before issue from the books: {early[:10]}"
    assert not ahead, f"read beyond t + 1: {ahead[:10]}"


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(400)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 401 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow.  A backward recursion over the frame, through ``t + 1``, keeps every
      step within the look-ahead but opens a chain as long as the frame, which a compiled
      model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(400)"] == 400
    assert record["keys"] == [400]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates and
# Data's first reads of its tables.  Measured at M15 on a model just read, at the
# contract's longest cover with every module but commutation and the loading on, issued now
# and 120 months on: a cold net_cf runs 12 cells beyond its chain in the last month of the
# frame and 10 in the last month of cover; the count's head 5, the cohort's share 5, the
# waived share 3, the ledger 9 and the instalments to date 10.  Term's 16, as for uslib's
# and uklib's Term (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's
# length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len() and Data): issued at
# issue_age_min, 20, to the latest expiry, expiry_age_max, 90, under the five-year
# guarantee: 840 months of cover and 59 of run-off, a frame of 899 months.
YOUNGEST, OLDEST, LONGEST_GUAR = 20, 90, 60

# Each chain of the model and the cell that heads it, called cold, each on a read of its
# own: (cell, the timing it takes, or None, and where: the last month of "cover" or of the
# "frame").  The count and the cohort's share in cover, which the loading reads and whose
# own chain runs beside the count's, end with cover; the waived share, the streams in
# payment and the instalments to date run to the end of the frame; and net_cf over them, at
# both.  With every module on, every chain runs its length.
CHAIN_HEADS = (("net_cf", None, "frame"), ("net_cf", None, "cover"),
               ("pols_if_at", "BEF_NB", "cover"), ("cohort_frac", None, "cover"),
               ("wop_waived_frac", None, "frame"), ("annuities_if", None, "frame"),
               ("annuities_cum", None, "frame"))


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
    """The contract's longest cover, every module but commutation on, no stream and no
    pipeline carried, and each row's frame, ``t_entry()`` and last covered month.

    S point 1's twin made a point from 20 to 90 under the five-year guarantee, with living
    needs, the waiver and 復活 switched on, issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 899 and 1,019 months, whose chains stop at
    ``t_entry()``.  Commutation is left off, since a commuting point opens no stream and
    its ledger would run no chain.  The shipped tables serve: the mortality table runs from
    20 to 89.  Returns ``(rows, streams, pipeline, frames)``, each frame ``(label, months,
    entry, last month of cover)``.
    """
    committed = _committed()
    first = _label(committed, "twin", 1, 0)
    top = committed.index.max()
    rows = committed.loc[[first, first]].assign(
        issue_age=YOUNGEST, expiry_age=OLDEST, guar_m=LONGEST_GUAR, annuity_mth=100000,
        living_needs=True, wop=True, reinstatement=True,
    ).set_axis([first, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    streams = _committed_streams().iloc[0:0]
    pipeline = _committed_pipeline().iloc[0:0]
    frames = ((first, 899, 0, 839), (top + 1, 1019, 120, 959))
    return rows, streams, pipeline, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``IncomeTerm_JP_S``'s count chain runs three cells a month, its
    cold ``net_cf`` in the last month of cover 2,524 deep at the longest cover
    (JPLIB-SEC-PLAN.md §6.2).  On a model just read, nothing is cached, so modelx's stack
    trace counts how deep a call runs, against one cell a month back to ``t_entry()`` and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month of cover or
    of the frame, each on a read of its own, with :data:`SWITCHED_ON` set, at the contract's
    longest cover, 70 years from issue age 20 under the five-year guarantee, issued now and
    120 months on, every module but commutation on (:func:`_longest_rows`), each row's
    frame asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.
    """
    rows, streams, pipeline, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, streams, pipeline)
    found = []
    for label, months, entry, cover in frames:
        for cell, timing, where in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                for ref, value in SWITCHED_ON.items():
                    setattr(fresh.Projection, ref, value)
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                assert p.term_m() - 1 - p.duration_mth_init() == cover, label
                last = cover if where == "cover" else months - 1
                args = (last,) if timing is None else (last, _code(p, timing))
                depth, chain = _cold_depth(p, cell, args), last - p.t_entry()
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a month back to t_entry() "
                                 f"{p.t_entry()} is {chain} and {CHAIN_OVERHEAD} more are "
                                 f"allowed")
            finally:
                fresh.close()
    assert not found, found


# The builtins that make text of what they are given, and the methods that make text of
# what they are called on, or join or format it (_text_faults), as uklib's have them
# (UKLIB-SEC-PLAN.md, M10).
TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})


def _is_text(node):
    """Whether ``node`` is text by its form: a string constant, an f-string, a call of
    :data:`TEXT_CALLS` or :data:`TEXT_METHODS`, or a ``+`` or ``%`` with text either side."""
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
    formula may format text, the docstring and those constants apart: no f-string, no call
    of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and no name of the first, and no ``+``
    or ``%`` with text either side (:func:`_is_text`).  A ``%`` or ``+`` on numbers,
    ``duration_mth(t) % 12``, formats none.  uklib's form also refuses every other string
    constant.  At stage E this model's timings and kinds are strings, ``"BEF_NB"`` and
    ``"ANNUITY"``, which its chain cells compare, so that half waits for the C step, which
    makes them int codes.
    """
    func = ast.parse(cells.formula.source).body[0]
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
        if node in raised:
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
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest = [], []
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            stack.append(re.search(r"\.(\w+)\(", text).group(1))
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            stack.pop()
    return deepest


# The cells the five chains recurse through, one a chain: the count, the cohort's share,
# the waived share, the streams in payment and the instalments to date.  Each must be
# among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "cohort_frac", "wop_waived_frac", "annuities_if",
                         "annuities_cum"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell a cold call's deepest path holds more than once formats a refusal
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, ``mort_rate_base``, which
    names an age outside the table, and the companions' readers, each held once at a
    chain's foot.  On a model just read, at the contract's longest cover, issued now
    (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold, under modelx's
    stack trace, with :data:`SWITCHED_ON` set, and the cells on the stack at its deepest
    point are counted.  A cell held there twice or more is one a chain recurses through;
    none of them may raise other than one exception on one string constant, nor format text
    anywhere in its formula (:func:`_text_faults`): the frame holds a message's code
    whether or not its branch runs.  :data:`CHAIN_CELLS` must be among the cells checked,
    or the test would check less than it says.
    """
    rows, streams, pipeline, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, streams, pipeline)
    found, checked = [], set()
    for label, months, entry, cover in frames:
        if entry != 0:
            continue
        for cell, timing, where in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                for ref, value in SWITCHED_ON.items():
                    setattr(fresh.Projection, ref, value)
                p = _point(fresh, label)
                last = cover if where == "cover" else months - 1
                args = (last,) if timing is None else (last, _code(p, timing))
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > last, (label, cell, len(stack))
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"formats text: {faults}")
            finally:
                fresh.close()
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_decrements_and_reinstatements(
        sec_model):
    """The count leaves month t by its deaths, lapses and expiries, and gains the next
    month's reinstatements; the streams gain the month's claims and lose those ended.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the three outflows of month ``t`` less the
    reinstatements that return at the start of ``t + 1``, to 1e-12.  And the count carried
    into the next month is exactly the end-of-month count, ``pols_if_at(t, "AFT_DECR")``,
    plus those reinstatements, one sum in one order, in cover; at and past expiry it is 0.
    The streams in payment move by the month's claims less those ended,
    ``annuities_if(t) = annuities_if(t - 1) - annuities_ended(t) + annuities_open(t)``,
    opening at ``t_entry()`` from :func:`annuities_if_init`.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the reinstatements and the new business of ``t + 1``, and
    row 0 opens from ``pols_if_init()`` and month 0's reinstatements.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = p.pols_death(t) + p.pols_lapse(t) + p.pols_maturity(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out - p.pols_reinst(t + 1), abs=1e-12), (
                point_id, t)
            if p.is_active(t + 1):
                assert p.pols_if_at(t, aft) + p.pols_reinst(t + 1) == p.pols_if_at(
                    t + 1, bef_nb), (point_id, t)
            else:
                assert p.pols_if_at(t + 1, bef_nb) == 0.0, (point_id, t)
            before = p.annuities_if_init() if t == p.t_entry() else p.annuities_if(t - 1)
            if t >= p.t_entry():
                assert p.annuities_if(t) == (before - p.annuities_ended(t)
                                             + p.annuities_open(t)), (point_id, t)
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        reinst = pols["pols_reinst"].shift(-1).fillna(0.0)
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1) + reinst).shift(1)
        expected = (carried.fillna(p.pols_if_init() + p.pols_reinst(0))
                    + pols["pols_new_biz"])
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


def test_result_pols_is_s_report_with_the_new_business_beside_it(sec_model, s_model):
    """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

    T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
    exempt), so it is compared here, on every twin, issued at the valuation date.  Every
    column S's report has agrees, to 1e-9 with no absolute floor, frames ending together,
    and ``pols_new_biz`` holds the count in the issue month and 0 in every other.  The
    counts and rates carry no inflation, so the shipped assumptions serve.
    """
    table = sec_model.Data.model_point_table()
    twins = table.index[table["row_kind"] == "twin"].tolist()
    assert twins == sorted(s_model.Data.model_point_table().index)
    for point_id in twins:
        p = _point(sec_model, point_id)
        mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
        assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                      *theirs.columns[1:]], point_id
        assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
        assert list(mine["pols_new_biz"]) == [
            p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id


# What T4 multiplies the count on the books by: not a whole number, because a count of
# policies need not be one, so that a flow which read the count as whole policies would
# not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the claims overtake the premiums; and the
# streams opened and the count of claims commuted, each a difference of the month's claims
# and the shares settled otherwise, a rounding about 0 on the point that settles every claim
# both ways.
CANCELLING = frozenset({"net_cf", "annuities_open", "pols_commute"})


def _scaled(table, streams):
    """The table and the streams with the count on the books, ``policy_count`` and the
    streams in payment, multiplied by :data:`COUNT_FACTOR`; the pipeline, per policy in
    force, and the shares are left as they are."""
    return (table.assign(policy_count=COUNT_FACTOR * table["policy_count"],
                         annuities_expiry_init=COUNT_FACTOR
                         * table["annuities_expiry_init"]),
            streams.assign(annuities_guar_init=COUNT_FACTOR
                           * streams["annuities_guar_init"]))


def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path):
    """The count on the books is a weight: 2.5 times the policies and the streams, 2.5
    times every flow, the same per policy.

    The committed table, and a copy with every count of policies and of streams in payment
    multiplied by :data:`COUNT_FACTOR`, its column and its companion's, are each read with
    :data:`SWITCHED_ON` set before either computes anything: the switch that ships off, so
    that the selective-lapse loading reads the cohort's share.  On every point
    ``result_cf`` and the counts of ``result_pols`` are 2.5 times the committed table's,
    element by element, to 1e-12 relative: a scaled count is a computed float, which may
    come back from the CSV within two ulps (``jp_sec_support``'s module docstring).
    ``result_pols``'s rates are the committed table's exactly.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed table's point cached,
    :data:`CANCELLING`'s to 1e-12 of their largest magnitude on the point: the count at
    each timing, the streams opened and ended, and the claims of each kind, which no report
    shows, among them, and the residuals, a rounding about 0 on that many policies, to the
    residuals' floor of 1e-9.  And every cell outside :data:`COUNTED` (the waived share, the
    cohort's share and its reinstatements, the pipeline, the lump sums per claim, the
    loading and every rate, both clocks, the flags) agrees bit for bit at every argument
    that sweep cached.  So a flow that dropped the count, or read it as whole policies,
    which a table of counts of 1 hides from every comparison with S and a count doubled
    hides here, fails, and so does a cohort's share taken as the count over the point's
    count, or a stream held as a share of the count.  Each counted cell but the residuals is
    nonzero on some point.
    """
    table, streams = _committed(), _committed_streams()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    many_table, many_streams = _scaled(table, streams)
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", many_table, many_streams),
                           name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for model in (base, scaled):
            for ref, value in SWITCHED_ON.items():
                setattr(model.Projection, ref, value)
        for key, scaled_key in zip(point_keys(base), point_keys(scaled)):
            one, many = projection(base, key), projection(scaled, scaled_key)
            sweep(one)
            _sweep_s(one)
            for report in reports:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in RATES]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = [c for c in b.columns if c in RATES]
                assert d[rates].equals(b[rates]), (key, report)
            residuals = {c for c in RESIDUALS if c in COUNTED}
            for name in counted:
                floor = 1e-9 if name in residuals else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        key, name, args, got, want)
                    if want != 0.0 and name not in residuals:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        scaled.close()
        base.close()
    want = set(counted) - RESIDUALS
    assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# What the checks' test multiplies the count on the books by: ten million, as uklib's WOL
# takes it (UKLIB-SEC-PLAN.md §6.4, *Record — M5*).  Measured at M15, at a million the
# streams in payment's ledger residual reaches 6.6e-11 at most, inside its unscaled 1e-10,
# so that a tolerance left unscaled there would still pass; at ten million it reaches
# 3.5e-10, the roll-forward 1.9e-9, the instalments to date 6.0e-8 and the cash flow
# statement 1.2e-4, each past its unscaled tolerance.
TEN_MILLION = 1e7


def test_the_checks_close_on_ten_million_policies(tmp_path):
    """The count checks scale their tolerances with the count on the books, and close at
    ten million policies issued.

    A residual is rounding on that many policies and streams, so
    ``check_pols_roll_fwd``, ``check_annuity_ledger``, ``check_annuity_total`` and
    ``check_expired_cover`` hold theirs to ``roll_fwd_tol``, 1e-10, times ``max(policy_count()
    + annuities_if_init(), 1)``, and ``check_net_cf`` to ``cash_tol``, 1e-6, times the same,
    where ``IncomeTerm_JP_S``'s tolerances are absolute: at the counts the other tests use,
    one policy or less, the two are one.  So every committed point is projected from a copy
    whose counts of policies and of streams are multiplied by :data:`TEN_MILLION`: every
    check closes on each, and on some point the largest residual of each of the four that
    round exceeds its unscaled tolerance, so the scaling is what closes it
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).  The expired-cover residual is exactly
    0, nothing being charged past expiry, and the guarantee arithmetic and the class
    factors' norm are per contract, and keep ``IncomeTerm_JP_S``'s tolerances.
    """
    table, streams = _committed(), _committed_streams()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(
        policy_count=TEN_MILLION * table["policy_count"],
        annuities_expiry_init=TEN_MILLION * table["annuities_expiry_init"]),
        streams.assign(annuities_guar_init=TEN_MILLION * streams["annuities_guar_init"])),
        name=_name("ten_million"))
    unscaled = {"check_pols_roll_fwd_resid": 1e-10, "check_annuity_ledger_resid": 1e-10,
                "check_annuity_total_resid": 1e-10, "check_net_cf_resid": 1e-6}
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            p = projection(model, key)
            for check in ("check_pols_roll_fwd", "check_annuity_ledger",
                          "check_annuity_total", "check_pay_count", "check_expired_cover",
                          "check_class_factor_norm", "check_net_cf"):
                assert getattr(p, check)() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol:
                    past.add(check)
            _release(model, key)
    finally:
        model.close()
    assert past == set(unscaled), past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 9 the twins of S's points; 10, the anchor cell
# at 130; 11, at 398, its first stream past expiry; 12, at 419, its last covered month; 13,
# at 420, the expiry date; 14, at 442, the last month of its frame; 15, the reinstatement
# point at 7, its pipeline full; 16, the same past expiry, at 61; 17, the waiver point at
# 64; 18, the five-year guarantee at 302; 19, the living-needs point at 228; 20, the
# commutation point at 100; 21, the waiver point issued 13 months on.  A {file} in a
# message is the table's filename: every case is read by one model, from a file of its own
# (the malformed fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _streams_where(column, points):
    return (f"{{file}}: {column} must be 0 on a policy not yet in force, duration_mth 0 or "
            f"less; it is not at point_id {points}")


MALFORMED = [
    ("a negative count", _set("policy_count", [10], -0.1),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10]"),
    ("a blank count", _set("policy_count", [11], float("nan")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [11]"),
    ("two bad counts", _set("policy_count", [10, 12], -1.0),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [10, 12]"),
    ("a text count", _set("policy_count", [13], "abc"),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("an infinite count", _set("policy_count", [13], float("inf")),
     "{file}: policy_count must be a number, zero or more; it is not at point_id [13]"),
    ("a fractional duration", _set("duration_mth", [10], 130.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [10]"),
    ("a blank duration", _set("duration_mth", [21], float("nan")),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [21]"),
    ("a text duration", _set("duration_mth", [12], "x419"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [12]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [10, 12]"),
    ("issued beyond the horizon", _set("duration_mth", [21], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [21]"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "guar_m", "premium_monthly",
                     "reinstatement")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="IG-JP-9099")]),
     "{file}: point_id [10] appears more than once"),
    # IncomeTerm_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "0" among it, as True too: a blank commutation commutes every claim.
    ("a blank flag", _set("commutation", [3], float("nan")),
     "{file}: commutation must be 0 or 1; it is not at point_id [3]"),
    ("a flag written yes", _set("living_needs", [2], "yes"),
     "{file}: living_needs must be 0 or 1; it is not at point_id [2]"),
    ("a flag of 2", _set("reinstatement", [1], 2),
     "{file}: reinstatement must be 0 or 1; it is not at point_id [1]"),
    ("a flag of 0.5", _set("wop", [7], 0.5),
     "{file}: wop must be 0 or 1; it is not at point_id [7]"),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    ("an unknown premium mode", _set("premium_mode", [4], "quarterly"),
     "{file}: premium_mode must be monthly or semiannual or annual; it is not at point_id "
     "[4]"),
    ("an unknown rate class", _set("rate_class", [5], "preferred"),
     "{file}: rate_class must be nonsmoker_preferred or nonsmoker_standard or "
     "smoker_preferred or smoker_standard; it is not at point_id [5]"),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     "{file}: issue_age must be a finite number; it is not at point_id [1]"),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     "{file}: issue_age must be a finite number; it is not at point_id [2]"),
    ("a text issue age", _set("issue_age", [3], "x45"),
     "{file}: issue_age must be a finite number; it is not at point_id [3]"),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     "{file}: issue_age must be below 2**53 in size; it is not at point_id [1]"),
    ("a blank expiry age", _set("expiry_age", [3], float("nan")),
     "{file}: expiry_age must be a whole number, the attained age the term runs to; it is "
     "not at point_id [3]"),
    ("an expiry age of 65.5", _set("expiry_age", [1], 65.5),
     "{file}: expiry_age must be a whole number, the attained age the term runs to; it is "
     "not at point_id [1]"),
    ("an expiry age of 2**53", _set("expiry_age", [2], 2.0 ** 53),
     "{file}: expiry_age must be below 2**53 in size; it is not at point_id [2]"),
    # The contract writes a guarantee of two years or five alone (product-spec.md), a menu
    # Data holds as it holds a code, where IncomeTerm_JP_S read 24.5 as 24.
    *[(f"a guarantee of {value}", _set("guar_m", [1], value),
       "{file}: guar_m must be 24 or 60, the contract's minimum payment guarantee in "
       "months; it is not at point_id [1]")
      for value in (36, 24.5, 0, float("nan"))],
    # ¥50,000 and up in ¥10,000 steps, which IncomeTerm_JP_S checked after rounding.
    *[(f"an income of {value}", _set("annuity_mth", [2], value),
       "{file}: annuity_mth must be a whole number of 10,000 yen steps from 50,000; it is "
       "not at point_id [2]")
      for value in (40000, 155000, 150000.4, float("nan"), float("inf"), -150000)],
    *[(f"a premium of {value}", _set("premium_monthly", [3], value),
       "{file}: premium_monthly must be a whole number of yen above 0; it is not at "
       "point_id [3]")
      for value in (0, -2865, 2865.5, float("nan"), float("inf"), "2865 yen")],
    ("an expiry at the issue age", _set("expiry_age", [3], 45),
     "{file}: expiry_age must be above issue_age; it is not at point_id [3]"),
    ("an expiry below the issue age", _set("expiry_age", [7], 49),
     "{file}: expiry_age must be above issue_age; it is not at point_id [7]"),
    ("an expiry at the whole issue age", _then(_set("issue_age", [1], 64.9),
                                               _set("expiry_age", [1], 64)),
     "{file}: expiry_age must be above issue_age; it is not at point_id [1]"),
    ("a negative waived share", _set("wop_waived_frac_init", [17], -0.1),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[17]"),
    ("a waived share past 1", _set("wop_waived_frac_init", [17], 1.5),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[17]"),
    ("a text waived share", _set("wop_waived_frac_init", [17], "x"),
     "{file}: wop_waived_frac_init must be a number from 0 to 1; it is not at point_id "
     "[17]"),
    ("a negative cohort's share", _set("cohort_frac_init", [10], -0.1),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [10]"),
    ("a cohort's share past 1", _set("cohort_frac_init", [15], 1.01),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [15]"),
    ("a blank cohort's share", _set("cohort_frac_init", [16], float("nan")),
     "{file}: cohort_frac_init must be a number from 0 to 1; it is not at point_id [16]"),
    ("negative streams", _set("annuities_expiry_init", [10], -1e-6),
     "{file}: annuities_expiry_init must be a number, zero or more; it is not at point_id "
     "[10]"),
    ("blank streams", _set("annuities_expiry_init", [11], float("nan")),
     "{file}: annuities_expiry_init must be a number, zero or more; it is not at point_id "
     "[11]"),
    ("infinite streams", _set("annuities_expiry_init", [12], float("inf")),
     "{file}: annuities_expiry_init must be a number, zero or more; it is not at point_id "
     "[12]"),
    ("a waived share on new business", _set("wop_waived_frac_init", [7], 0.01),
     _streams_where("wop_waived_frac_init", [7])),
    ("a cohort's share below 1 on new business", _set("cohort_frac_init", [1], 0.9),
     "{file}: cohort_frac_init must be 1 on a policy not yet in force, duration_mth 0 or "
     "less; it is not at point_id [1]"),
    ("a cohort's share below 1 on future business", _set("cohort_frac_init", [21], 0.9),
     "{file}: cohort_frac_init must be 1 on a policy not yet in force, duration_mth 0 or "
     "less; it is not at point_id [21]"),
    ("streams on new business", _set("annuities_expiry_init", [1], 0.001),
     _streams_where("annuities_expiry_init", [1])),
    ("streams on future business", _set("annuities_expiry_init", [21], 0.001),
     _streams_where("annuities_expiry_init", [21])),
    ("a waived share without the waiver", _set("wop_waived_frac_init", [10], 0.01),
     "{file}: wop_waived_frac_init must be 0 unless the waiver module is on; it is not at "
     "point_id [10]"),
    # Every stream of a claim up to N - G has made its last instalment by the expiry date,
    # and none ends there where the guarantee outlasts the term: point 15, the
    # reinstatement point, made a 12-month term to 71 under its five-year guarantee.
    ("streams to expiry at the expiry date", _set("annuities_expiry_init", [13], 0.001),
     "{file}: annuities_expiry_init must be 0 where no stream can be paying to the expiry "
     "date, from expiry on or where guar_m outlasts the term; it is not at point_id [13]"),
    ("streams to expiry where the guarantee outlasts the term",
     _set("expiry_age", [15], 71),
     "{file}: annuities_expiry_init must be 0 where no stream can be paying to the expiry "
     "date, from expiry on or where guar_m outlasts the term; it is not at point_id [15]"),
]


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears the table, and
    reads it afresh.  Returns ``(model, {case: filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed()),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    model.close()


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5)."""
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table, message.format(file=files[case]))


# Each malformed companion is the committed one with one fault, on the committed table.
# The lines are the file's, the header line 1.  The committed streams hold point 11's j 1
# on line 2, point 12's j 1 to 22 on lines 3 to 24, point 13's j 1 to 23 on lines 25 to 47,
# point 14's j 23 on line 48, point 15's j 1 to 6 on lines 49 to 54, point 16's j 2 to 59
# on lines 55 to 112, point 18's j 1 on line 113 and point 19's j 1 to 11 on lines 114 to
# 124; the pipeline holds point 15's lags 1 to 6 on lines 2 to 7 and point 16's on 8 to 13.
def _lines(edit_rows):
    """An edit of a companion by ``edit_rows(table)``, on a default index."""
    return lambda table: edit_rows(table.copy()).reset_index(drop=True)


def _cell(row, column, value):
    """An edit of a companion that writes ``value`` into ``column`` at its ``row``."""
    def edit(table):
        cells = table[column].astype(object)
        cells.iloc[row] = value
        return table.assign(**{column: cells})
    return _lines(edit)


def _extra(**row):
    """An edit of a companion that appends a row of its own."""
    return _lines(lambda table: pd.concat([table, pd.DataFrame([row])]))


def _without(point, key, value):
    """An edit of a companion that drops ``point``'s row at ``key`` ``value``."""
    return _lines(lambda t: t[~((t["point_id"] == point) & (t[key] == value))])


def _holds(*faults):
    """The message of a streams file a point does not hold whole, naming ``faults``."""
    return (f"{STREAMS}: each point must hold one row for each stream it is paying past "
            f"expiry at the valuation date; " + "; ".join(faults))


MALFORMED_STREAMS = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{STREAMS} has no {column} column")
      for column in ("point_id", "j", "annuities_guar_init")],
    ("a fractional point_id", _cell(0, "point_id", 11.5),
     f"{STREAMS}: point_id must be a whole number; it is not on line [2]"),
    ("a text j", _cell(2, "j", "two"),
     f"{STREAMS}: j must be a whole number; it is not on line [4]"),
    ("a blank j", _cell(7, "j", float("nan")),
     f"{STREAMS}: j must be a whole number; it is not on line [9]"),
    ("a j past int64", _cell(1, "j", 1e19),
     f"{STREAMS}: j must be below 2**53 in size; it is not on line [3]"),
    ("a point the table lacks", _extra(point_id=99, j=1, annuities_guar_init=0.0),
     f"{STREAMS}: point_id [99] on line [125] is no point of {TABLE}"),
    ("a j twice", _extra(point_id=12, j=3, annuities_guar_init=6e-5),
     f"{STREAMS}: each point_id and j must have one row; point_id 12 j 3 is on line "
     f"[5, 125]"),
    ("a j of 0", _cell(0, "j", 0),
     f"{STREAMS}: j must be from 1 to its point's guar_m - 1, the months the guarantee "
     f"runs past expiry; it is not on line [2]"),
    ("a j of the guarantee", _extra(point_id=13, j=24, annuities_guar_init=0.0),
     f"{STREAMS}: j must be from 1 to its point's guar_m - 1, the months the guarantee "
     f"runs past expiry; it is not on line [125]"),
    ("a claim in the valuation month", _extra(point_id=11, j=2, annuities_guar_init=0.0),
     f"{STREAMS}: a stream's claim, policy month N - G + j, must fall on or after issue and "
     f"before the valuation date; it does not on line [125]"),
    ("a claim on a point not yet in force",
     _extra(point_id=21, j=1, annuities_guar_init=0.0),
     f"{STREAMS}: a stream's claim, policy month N - G + j, must fall on or after issue and "
     f"before the valuation date; it does not on line [125]"),
    ("a claim on a twin issued at the valuation date",
     _extra(point_id=1, j=1, annuities_guar_init=0.0),
     f"{STREAMS}: a stream's claim, policy month N - G + j, must fall on or after issue and "
     f"before the valuation date; it does not on line [125]"),
    ("a stream that ended before the valuation date",
     _extra(point_id=14, j=22, annuities_guar_init=6e-5),
     f"{STREAMS}: a stream must still be paying at the valuation date, its last "
     f"instalment, policy month N + j - 1, at duration_mth or later; it is not on line "
     f"[125]"),
    ("negative streams", _cell(4, "annuities_guar_init", -1e-6),
     f"{STREAMS}: annuities_guar_init must be a number, zero or more; it is not on line "
     f"[6]"),
    ("blank streams", _cell(9, "annuities_guar_init", float("nan")),
     f"{STREAMS}: annuities_guar_init must be a number, zero or more; it is not on line "
     f"[11]"),
    ("infinite streams", _cell(3, "annuities_guar_init", float("inf")),
     f"{STREAMS}: annuities_guar_init must be a number, zero or more; it is not on line "
     f"[5]"),
    ("text streams", _cell(40, "annuities_guar_init", "many"),
     f"{STREAMS}: annuities_guar_init must be a number, zero or more; it is not on line "
     f"[42]"),
    ("a stream missing", _without(12, "j", 5),
     _holds("point_id 12 holds 21, where it pays one for each j from 1 to 22")),
    ("a point paying with no row", _lines(lambda t: t[t["point_id"] != 13]),
     _holds("point_id 13 holds 0, where it pays one for each j from 1 to 23")),
    ("two points short", _lines(lambda t: t[~t["point_id"].isin([14, 18])]),
     _holds("point_id 14 holds 0, where it pays one for each j from 23 to 23",
            "point_id 18 holds 0, where it pays one for each j from 1 to 1")),
]


@pytest.mark.parametrize("case, edit, message", MALFORMED_STREAMS,
                         ids=[c[0] for c in MALFORMED_STREAMS])
def test_a_malformed_streams_file_is_refused_naming_its_line(tmp_path, case, edit,
                                                             message):
    """``Data.annuities_guar()`` refuses the companion, naming the fault and its lines or
    its points, and so does a projection of a point in force that reads it (D6, D8, T5)."""
    model = _read_edited(tmp_path, lambda t: t, streams_edit=edit)
    try:
        _refused(model.Data.annuities_guar, message)
        _refused(_row(model, "derived", 1, 420).result_cf, message)
    finally:
        model.close()


MALFORMED_PIPELINE = [
    *[(f"no {column} column", _lines(lambda t, c=column: t.drop(columns=c)),
       f"{PIPELINE} has no {column} column")
      for column in ("point_id", "lag", "reinst_pipeline_init")],
    ("a fractional point_id", _cell(0, "point_id", 15.5),
     f"{PIPELINE}: point_id must be a whole number; it is not on line [2]"),
    ("a text lag", _cell(2, "lag", "three"),
     f"{PIPELINE}: lag must be a whole number; it is not on line [4]"),
    ("a blank lag", _cell(7, "lag", float("nan")),
     f"{PIPELINE}: lag must be a whole number; it is not on line [9]"),
    ("a lag past int64", _cell(1, "lag", 1e19),
     f"{PIPELINE}: lag must be below 2**53 in size; it is not on line [3]"),
    ("a point the table lacks", _extra(point_id=99, lag=1, reinst_pipeline_init=0.0),
     f"{PIPELINE}: point_id [99] on line [14] is no point of {TABLE}"),
    ("a lag twice", _extra(point_id=15, lag=3, reinst_pipeline_init=0.008),
     f"{PIPELINE}: each point_id and lag must have one row; point_id 15 lag 3 is on line "
     f"[4, 14]"),
    ("a lag of 0", _cell(0, "lag", 0),
     f"{PIPELINE}: lag must be from 1 to its point's duration_mth, the months since issue "
     f"at the valuation date; it is not on line [2]"),
    ("a lag before issue", _extra(point_id=15, lag=8, reinst_pipeline_init=0.0),
     f"{PIPELINE}: lag must be from 1 to its point's duration_mth, the months since issue "
     f"at the valuation date; it is not on line [14]"),
    ("a lag of a point not yet in force",
     _extra(point_id=21, lag=1, reinst_pipeline_init=0.0),
     f"{PIPELINE}: lag must be from 1 to its point's duration_mth, the months since issue "
     f"at the valuation date; it is not on line [14]"),
    ("a lag of a point without the module",
     _extra(point_id=10, lag=1, reinst_pipeline_init=0.0),
     f"{PIPELINE}: a pipeline row's point must have the reinstatement module on; it does "
     f"not on line [14]"),
    ("negative lapses", _cell(4, "reinst_pipeline_init", -0.01),
     f"{PIPELINE}: reinst_pipeline_init must be a number, zero or more; it is not on line "
     f"[6]"),
    ("blank lapses", _cell(9, "reinst_pipeline_init", float("nan")),
     f"{PIPELINE}: reinst_pipeline_init must be a number, zero or more; it is not on line "
     f"[11]"),
    ("infinite lapses", _cell(3, "reinst_pipeline_init", float("inf")),
     f"{PIPELINE}: reinst_pipeline_init must be a number, zero or more; it is not on line "
     f"[5]"),
    ("text lapses", _cell(5, "reinst_pipeline_init", "few"),
     f"{PIPELINE}: reinst_pipeline_init must be a number, zero or more; it is not on line "
     f"[7]"),
]


@pytest.mark.parametrize("case, edit, message", MALFORMED_PIPELINE,
                         ids=[c[0] for c in MALFORMED_PIPELINE])
def test_a_malformed_pipeline_is_refused_naming_its_line(tmp_path, case, edit, message):
    """``Data.reinst_pipeline()`` refuses the companion, naming the fault and its lines,
    and so does a projection of a reinstatement point in force that reads it (D6, D8,
    T5)."""
    model = _read_edited(tmp_path, lambda t: t, pipeline_edit=edit)
    try:
        _refused(model.Data.reinst_pipeline, message)
        _refused(_row(model, "derived", 8, 7).result_cf, message)
    finally:
        model.close()


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused.
    Setting the Reference clears the table, so each value is read afresh.
    """
    future = _label(_committed(), "future", 7, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 months "
             f"after the valuation date; it is not at point_id [{future}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [{future}]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        negative = "future_horizon_mth must be 0 months or more, not -1"
        for horizon, refusal in ((13, None), (12, later), (0, no_future), (-1, negative),
                                 (12.0, later), (-1.0, negative), (120, None)):
            model.Data.future_horizon_mth = horizon
            if refusal is None:
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
            else:
                _refused(model.Data.model_point_table, refusal)
    finally:
        model.close()


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    With ``check=False`` the finished process is returned instead, whatever its exit code,
    for a test that expects the runner to fail.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=300)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_frame_is_refused_by_proj_len(tmp_path):
    """A point whose frame has ended owes nothing, and ``proj_len()`` refuses it by name.

    The anchor cell in the last month of its frame is moved on to ``duration_mth`` 443, the
    month after the last instalment any claim can make.  That is a rule of the product, not
    of the table: it needs the frame the point's own term and guarantee give, read where
    the frame is defined, so the table reads, and the point is refused on its first
    projection, rather than projecting nothing.  A loop over the block would meet the point
    only when it reached it, after projecting the points before it, so ``run_sec.py
    --block``, run beside the table, asks every point for its frame first: it fails naming
    the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 442)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 443))
    message = (f"point_id {moved}: duration_mth 443 is at or past the end of the frame, "
               f"policy month 443, after the last instalment any claim can make")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, moved).result_cf, message)
    finally:
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message in done.stderr.decode(errors="replace")


def test_a_policy_in_cover_past_expiry_is_refused_by_proj_len(tmp_path):
    """Cover ends at the expiry date with nothing payable on survival, and ``proj_len()``
    refuses a point valued at or past it that still counts a policy in cover (§6.2).

    The anchor cell valued at the expiry date, 420, holds streams alone: its count and its
    cohort's share in cover are 0, as the generator wrote them from S's end-of-month count
    of the last month of cover.  Written 0.1, either is refused, naming the point, where
    the projection would carry a policy whose cover has ended; the table reads either way.
    In the last covered month, 419, a count is in cover, and reads.
    """
    expiry = _label(_committed(), "derived", 1, 420)
    for column in ("policy_count", "cohort_frac_init"):
        model = _read_edited(tmp_path / column, _set(column, [expiry], 0.1))
        values = {"policy_count": 0.0, "cohort_frac_init": 0.0, column: 0.1}
        try:
            assert len(model.Data.model_point_table()) == len(_committed())
            _refused(_point(model, expiry).result_cf,
                     f"point_id {expiry}: valued at duration_mth 420, at or past the "
                     f"expiry date, policy month 420, it holds policies in cover, "
                     f"policy_count {values['policy_count']} and cohort_frac_init "
                     f"{values['cohort_frac_init']}; cover ends at expiry with nothing "
                     f"payable on survival")
        finally:
            model.close()


# What the contract does not issue, refused by proj_len() as a point past its frame is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age as
# IncomeTerm_JP_S does, so each reads.  product-spec.md writes issue ages from 20 to 70,
# 歳満了 expiries from 45 to 90 and a 年金現価保険金額 of at most ¥300,000,000, and the
# compiled caches will be sized from the ages; each bound is refused just past it here,
# and accepted at it in the edges test.  And each bound, moved past a committed twin,
# refuses it, which at the shipped bound projects its frame: the Reference is what refuses
# it.  Point 1 is the anchor cell, 30 to 65, ¥150,000 a month, its 年金現価 at issue
# ¥56,352,381.90, 375.68 times its income; point 8, 70 to 75.
NOT_ISSUED = [
    ("an issue age of 19", _set("issue_age", [1], 19), {}, 1,
     "point_id 1: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 70",
     None),
    ("an issue age of 71", _set("issue_age", [8], 71), {}, 8,
     "point_id 8: the issue age, 71, is outside issue_age_min to issue_age_max, 20 to 70",
     None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 70",
     443),
    ("an issue age above a bound lowered to 69", None, {"issue_age_max": 69}, 8,
     "point_id 8: the issue age, 70, is outside issue_age_min to issue_age_max, 20 to 69",
     119),
    ("an expiry age of 44", _set("expiry_age", [1], 44), {}, 1,
     "point_id 1: the expiry age, 44, is outside expiry_age_min to expiry_age_max, 45 to "
     "90", None),
    ("an expiry age of 91", _set("expiry_age", [8], 91), {}, 8,
     "point_id 8: the expiry age, 91, is outside expiry_age_min to expiry_age_max, 45 to "
     "90", None),
    ("an expiry below a bound raised to 61", None, {"expiry_age_min": 61}, 4,
     "point_id 4: the expiry age, 60, is outside expiry_age_min to expiry_age_max, 61 to "
     "90", 383),
    ("an expiry above a bound lowered to 74", None, {"expiry_age_max": 74}, 8,
     "point_id 8: the expiry age, 75, is outside expiry_age_min to expiry_age_max, 45 to "
     "74", 119),
    ("an income whose value at issue passes the cap", _set("annuity_mth", [1], 800000),
     {}, 1,
     "point_id 1: the present value at issue, 300,546,037 JPY, of the annuity_mth over the "
     "420 instalments a claim at issue makes, at commute_rate, exceeds annuity_pv_max, "
     "300,000,000", None),
    ("a cap lowered below the anchor cell's value", None,
     {"annuity_pv_max": 56000000.0}, 1,
     "point_id 1: the present value at issue, 56,352,382 JPY, of the annuity_mth over the "
     "420 instalments a claim at issue makes, at commute_rate, exceeds annuity_pv_max, "
     "56,000,000", 443),
    # Each bound written as a float, which the compiled model will hold as an int, printed
    # as it will.
    ("an issue age below a bound raised to 31, written as a float", None,
     {"issue_age_min": 31.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 70",
     443),
    ("an expiry above a bound lowered to 74, written as a float", None,
     {"expiry_age_max": 74.0}, 8,
     "point_id 8: the expiry age, 75, is outside expiry_age_min to expiry_age_max, 45 to "
     "74", 119),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.2).

    ``IncomeTerm_JP_S`` raises outside the envelope as a cell first reads it, and has no
    cap on the 年金現価.  The contract does not write such a point, and the compiled model's
    caches will be sized from the contract's ages: a frame of at most 70 years, the
    guarantee and the horizon.  So the frame refuses such a point, naming it, as it refuses
    a point past its frame, and every report with it (:data:`NOT_ISSUED`): each value just
    past a bound, and each bound moved past a committed twin, which projects at the shipped
    bound, on a model read afresh.  A bound off by one, or a refusal lost, lets a point
    through.  The table reads either way.  Every Reference is set on a model just read,
    before its projection computes anything (K7).
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, point).result_cf, message)
    finally:
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) == frame
        finally:
            shipped.close()


def _short(point, held, last, months, lags):
    """What ``proj_len()`` says of a point whose pipeline holds ``held`` lags, its last
    ``last``, where in force ``months`` it must hold ``lags``."""
    return (f"point_id {point}: reinst_pipeline_sec.csv holds {held} lags, its last {last}, "
            f"where a reinstatement point in force {months} months holds one for each of "
            f"its last {lags}, min(reinst_lag_m, duration_mth), lags 1 to {lags}")


def _move_lag(point, lag, to):
    """An edit of the pipeline that moves ``point``'s row at ``lag`` to lag ``to``."""
    def edit(table):
        table.loc[(table["point_id"] == point) & (table["lag"] == lag), "lag"] = to
        return table
    return _lines(edit)


# What proj_len() refuses of a reinstatement point's pipeline, and of its lag, as (case,
# the pipeline's edit, the References set, the point, the message).  The committed
# reinstatement points in force each hold 6 lags, reinst_lag_m's months: point 15 in force 7
# months, point 16 past expiry, 61.  A point's lags are a rule of the product, since the lag
# is a Reference: so a lag lengthened or shortened refuses a pipeline Data accepts.  The
# count and the last lag are each checked: a pipeline with no row is refused by its count,
# and one with lags 1 to 5 and 7, as many lags as it should hold, by its last.  And the lag
# is a whole number of months from 1 to reinst_window_m, 36: a float, 6.0 as shipped, as
# the compiled model will hold it, so that 6.5 is refused as set in both engines, where an
# int Reference would hold it as 6.
SHORT_PIPELINE = [
    ("a reinstatement point in force with no pipeline",
     _lines(lambda t: t[t["point_id"] != 15]), {}, 15, _short(15, 0, 0, 7, 6)),
    ("a pipeline with a gap, lags 1 to 5 and 7", _move_lag(15, 6, 7), {}, 15,
     _short(15, 6, 7, 7, 6)),
    ("a pipeline missing a lag", _without(15, "lag", 3), {}, 15, _short(15, 5, 6, 7, 6)),
    ("a pipeline missing its last lag", _without(16, "lag", 6), {}, 16,
     _short(16, 5, 5, 61, 6)),
    ("a lag lengthened to 7 months", lambda t: t, {"reinst_lag_m": 7.0}, 15,
     _short(15, 6, 6, 7, 7)),
    ("a lag shortened to 5 months", lambda t: t, {"reinst_lag_m": 5.0}, 15,
     _short(15, 6, 6, 7, 5)),
    ("a lag lengthened past the months in force", lambda t: t, {"reinst_lag_m": 12.0}, 16,
     _short(16, 6, 6, 61, 12)),
    ("a lag lengthened to 7 months, written as an int", lambda t: t, {"reinst_lag_m": 7},
     15, _short(15, 6, 6, 7, 7)),
    ("a lag of 6.5 months", lambda t: t, {"reinst_lag_m": 6.5}, 15,
     "point_id 15: reinst_lag_m must be a whole number of months, 1 or more, not 6.5"),
    ("a lag of 0", lambda t: t, {"reinst_lag_m": 0.0}, 15,
     "point_id 15: reinst_lag_m must be a whole number of months, 1 or more, not 0.0"),
    ("a negative lag", lambda t: t, {"reinst_lag_m": -3}, 15,
     "point_id 15: reinst_lag_m must be a whole number of months, 1 or more, not -3.0"),
    ("a NaN lag", lambda t: t, {"reinst_lag_m": math.nan}, 15,
     "point_id 15: reinst_lag_m must be a whole number of months, 1 or more, not nan"),
    ("a lag past the window", lambda t: t, {"reinst_lag_m": 37.0}, 15,
     "point_id 15: reinst_lag_m, 37.0, is past reinst_window_m, 36, the reinstatement "
     "window"),
    ("a window shortened below the lag", lambda t: t, {"reinst_window_m": 5}, 15,
     "point_id 15: reinst_lag_m, 6.0, is past reinst_window_m, 5, the reinstatement "
     "window"),
]


@pytest.mark.parametrize("case, edit, refs, point, message", SHORT_PIPELINE,
                         ids=[c[0] for c in SHORT_PIPELINE])
def test_a_pipeline_the_frame_does_not_read_whole_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """``proj_len()`` refuses a reinstatement point in force whose pipeline is not exactly
    its lags, or whose lag is not one the window admits (§6.2).

    A reinstatement point in force reads its pipeline at every lag from 1 to
    ``min(reinst_lag_m, duration_mth)`` in the frame's first months, and a sparse companion
    would read as a ``KeyError`` there, naming nothing.  So the frame refuses it first,
    naming the point, the lags held and the last held, and so does every report and the
    pipeline's accessor, which asks the frame first (:data:`SHORT_PIPELINE`).  ``Data``
    reads the companion either way.  ``IncomeTerm_JP_S`` raises ``DeepReferenceError`` at a
    lag of 0 or below, projects 6.5 on float keys, and refuses a lag past the window only
    as a reinstatement is first read.
    """
    model = _read_edited(tmp_path, lambda t: t, pipeline_edit=edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        model.Data.reinst_pipeline()
        p = _point(model, point)
        _refused(p.result_cf, message)
        _refused(lambda: p.reinst_pipeline_init(1), message)
    finally:
        model.close()


# Each module's References at the edges of their domains, as (case, the Reference, its
# value, the points it is read on, what the model does): "accepted", every such point
# projected and the twin of the S point that reads it S's in every cell; "refused",
# proj_len() refusing the Reference on every such point.  A rate is one Reference with no
# factor, which IncomeTerm_JP_S leaves uncapped, so that past 1 its monthly rate,
# 1 - (1 - r)^(1/12), is complex there, and below 0 negative; a take-up or a reinstatement
# share past 1 settles more claims, or returns more lapses, than there are: 0 and 1 are in
# the range, the float next outside each and NaN are not.  A rate written as an int, which
# the compiled model will hold as a float, is refused in the same words.  ln_cap and
# ln_defer_m are read by the living-needs payout's clamp, max(0.0, min(ln_cap, gross)),
# which keeps IncomeTerm_JP_S's order and so loses a NaN at one bound or the other: a cap
# that is not a finite number, zero or more, and a deferral that is not a whole number of
# months, zero or more, are refused.  commute_rate is read on every point, which values a
# lump sum at it with the module on or off, and sel_lapse_ref on every point while the
# loading is on, a divisor.
RATE_EDGES = (("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
              ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
              ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
              ("the int 2", 2, "refused"), ("NaN", math.nan, "refused"))
MODULE_RATES = [
    *[(f"{ref} at {case}", ref, value, module, outcome)
      for ref, module in (("wop_inc_rate", "wop"), ("wop_rec_rate", "wop"),
                          ("reinst_rate", "reinstatement"),
                          ("ln_take_up", "living_needs"))
      for case, value, outcome in RATE_EDGES],
    *[(f"ln_cap at {case}", "ln_cap", value, "living_needs", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("100,000,000", 1e8, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("infinity", math.inf, "refused"), ("NaN", math.nan, "refused"))],
    *[(f"ln_defer_m at {case}", "ln_defer_m", value, "living_needs", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("12", 12.0, "accepted"), ("6.5", 6.5, "refused"),
          ("-1", -1.0, "refused"), ("NaN", math.nan, "refused"))],
    *[(f"commute_rate at {case}", "commute_rate", value, "every", outcome)
      for case, value, outcome in (
          ("0.03", 0.03, "accepted"),
          ("-0.5", -0.5, "refused-pv"),
          ("-1", -1.0, "refused"), ("infinity", math.inf, "refused"),
          ("NaN", math.nan, "refused"))],
]

# The S point whose twin each module's References are compared on.
MODULE_TWIN = {"wop": 7, "reinstatement": 8, "living_needs": 5, "every": 1}

# The message a Reference outside its domain is refused with, by Reference.
DOMAIN = {"ln_cap": "a finite number, 0 or more", "ln_defer_m":
          "a whole number of months, 0 or more", "commute_rate":
          "a finite number above -1"}


@pytest.mark.parametrize("case, ref, value, module, outcome", MODULE_RATES,
                         ids=[c[0] for c in MODULE_RATES])
def test_a_module_rate_outside_its_domain_is_refused(case, ref, value, module, outcome):
    """A module's Reference outside its domain is refused on the points that read it, and
    inside it every such point projects (§6.2, T5).

    ``wop_inc_rate``, ``wop_rec_rate``, ``reinst_rate`` and ``ln_take_up`` are each one
    Reference, with no factor, so the caps never reached them and ``IncomeTerm_JP_S``
    leaves them uncapped: ``wop_inc_rate = 1.5`` makes its premiums complex, and
    ``ln_take_up = 1.5`` takes point 5's ledger to -0.0052, every check passing
    (JPLIB-SEC-PLAN.md §6.2).  This model keeps S's formulas, and its frame refuses such a
    value on every point whose module reads it, naming the point and the Reference; the
    float next outside either edge is refused, and so is NaN, which no comparison passes.
    Inside it the frame refuses no such point, and the twin of S's point is S's in every
    cell (:data:`MODULE_RATES`).  A point without the module reads none of them, and its
    frame takes whatever they are.  A ``commute_rate`` of -0.5, a monthly discount factor
    above 1, takes the anchor cell's annuity factor far past the cap on the 年金現価, which
    refuses it there; within about 4e-5 of -1 the factor's power overflows, raising
    ``OverflowError`` in both models, which the C step's form for an overflowing power
    takes up.  The value is set in both models as each is read, before either computes
    anything, the form that runs compiled unchanged (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("rates"))
    s = mx.read_model(model_path(TWIN), name=_name("rates_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        if module == "every":
            reads = list(table.index)
            others = []
        else:
            reads = [label for label in table.index if table.at[label, module] == 1]
            others = [label for label in table.index if label not in reads]
            assert others
        assert reads
        if outcome == "refused":
            what = DOMAIN.get(ref, "a number from 0 to 1")
            for label in reads:
                _refused(_point(sec, label).result_cf,
                         f"point_id {label}: {ref} must be {what}, not {float(value)}")
        elif outcome == "refused-pv":
            _refused(_point(sec, MODULE_TWIN[module]).result_cf,
                     f"point_id {MODULE_TWIN[module]}: the present value at issue, ")
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, MODULE_TWIN[module])
            _sweep_s(s_proj)
            twin = _label(table, "twin", MODULE_TWIN[module], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        if others:
            assert _point(sec, others[0]).proj_len() > 0
    finally:
        sec.close()
        s.close()


SEL_LAPSE_REFS = [("0", 0.0, "refused"), ("the float below 0", math.nextafter(0.0, -1.0),
                                          "refused"),
                  ("NaN", math.nan, "refused"), ("infinity", math.inf, "refused"),
                  ("2", 2.0, "accepted"), ("the smallest float above 0", 5e-324,
                                           "accepted")]


@pytest.mark.parametrize("case, value, outcome", SEL_LAPSE_REFS,
                         ids=[c[0] for c in SEL_LAPSE_REFS])
def test_a_loading_reference_outside_its_domain_is_refused(case, value, outcome):
    """With the selective-lapse loading on, ``sel_lapse_ref``, which the loading divides
    by, must be a finite number above 0 (§6.2, T5).

    ``IncomeTerm_JP_S`` divides by zero at ``sel_lapse_ref = 0``, and reads no reference at
    all while the loading is off, ``sel_lapse_lambda = 0``, as this model does: there the
    frame takes whatever it is.  With the loading on at 0.25, the frame refuses a
    reference of 0, below it, NaN and infinity on every point, naming the Reference, and at
    2 and at the smallest float above 0 the twin of S's anchor cell is S's in every cell.
    """
    sec = mx.read_model(model_path(SEC), name=_name("ref"))
    s = mx.read_model(model_path(TWIN), name=_name("ref_s"))
    try:
        assert _point(sec, 1).proj_len() == 443
        for model in (sec, s):
            model.Projection.sel_lapse_lambda = 0.25
            model.Projection.sel_lapse_ref = value
        if outcome == "refused":
            for label in sec.Data.model_point_table().index:
                _refused(_point(sec, label).result_cf,
                         f"point_id {label}: sel_lapse_ref must be a finite number above 0, "
                         f"not {float(value)}")
        else:
            s_proj = _point(s, 1)
            _sweep_s(s_proj)
            assert _compare(s_proj, _row(sec, "twin", 1, 0), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
    finally:
        sec.close()
        s.close()
    off = mx.read_model(model_path(SEC), name=_name("ref_off"))
    try:
        off.Projection.sel_lapse_ref = 0.0
        assert len(_point(off, 1).result_cf()) == 443
    finally:
        off.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count in cover, whole numbers in any type, the horizon and each bound's edge
    are read.

    A count of 0 in cover is a point whose policies have all claimed or lapsed, which holds
    streams alone, with a cohort's share of 0: the anchor cell valued in its last covered
    month, 419, projects its streams and nothing on a policy.  ``130.0`` is a whole number of
    months, read back as the int the policy clock counts in; a policy issued 120 months
    after the valuation date, the shipped ``future_horizon_mth``, is the last one the table
    admits.  The reinstatement point valued in its first month holds a pipeline of one lag,
    the state a policy in force holds where one not yet in force holds none.  And each bound
    of the contract at its edge projects: an issue age of 20 and of 70, a 歳満了 expiry of 45
    and of 90, a guarantee longer than the term, 70 to 71 under the five-year guarantee, and
    an income of ¥790,000 on the anchor cell, its 年金現価 at issue ¥296,789,211, inside the
    cap.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 419)
    future = _label(committed, "future", 7, -13)
    mid = _label(committed, "derived", 1, 130)
    early = _label(committed, "derived", 8, 7)

    def edit(table):
        table = _set("policy_count", [last], 0.0)(table)
        table = _set("cohort_frac_init", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _set("duration_mth", [early], 1.0)(table)
        table = _set("annuities_expiry_init", [early], 0.0)(table)
        table = _set("issue_age", [2], 20)(table)
        table = _set("issue_age", [3], 44)(table)
        table = _set("expiry_age", [3], 45)(table)
        table = _set("expiry_age", [9], 90)(table)
        table = _set("expiry_age", [8], 71)(table)
        return _set("annuity_mth", [1], 790000)(table)

    def streams(t):
        return t[t["point_id"] != early]

    def pipeline(t):
        return t[(t["point_id"] != early) | (t["lag"] == 1)]

    model = _read_edited(tmp_path, edit, streams, pipeline)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        alone = _point(model, last)
        df = alone.result_cf()
        assert (df["pols_if"] == 0.0).all() and (df["premiums"] == 0.0).all()
        assert (df["claims_annuity"] > 0.0).all() and alone.check_annuity_ledger()
        p = _point(model, mid)
        assert p.duration_mth(0) == 130 and type(p.duration_mth(0)) is int
        assert frame_mismatches(_point(sec_model, mid).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 263, 1.0)
        one = _point(model, early)
        assert (one.duration_mth_init(), one.proj_len(), one.reinst_pipeline_init(1)) == (
            1, 118, _committed_pipeline().iloc[0]["reinst_pipeline_init"])
        assert one.check_pols_roll_fwd() and one.check_annuity_ledger()
        short = _point(model, 8)
        assert (short.term_m(), short.guar_m(), short.proj_len()) == (12, 60, 71)
        for point, months in ((1, 443), (2, 563), (3, 35), (8, 71), (9, 683)):
            assert len(_point(model, point).result_cf()) == months, point
            assert _point(model, point).check_pols_roll_fwd(), point
    finally:
        model.close()


def _every_state_months(start, end, term, guar):
    """The S months a point whose S frame runs from ``start`` to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which the pipeline fills and
    ``Data``'s rules for a policy not yet in force end; the last row of the lapse table;
    each anniversary and the month before it; the months either side of ``N - G``, between
    which the streams move from the column to the companion; the last 13 months of cover,
    either side of the living-needs bar, and the first two past it, where the column ends
    and no policy is left in cover; and the last month of the frame.  With
    ``JPLIB_SEC_FULL=1``, every month.  Each after ``start``, the twin's month.
    """
    if SEC_FULL:
        return list(range(start + 1, end))
    months = {*range(1, 14), 47, 48, 49, *range(term - 13, term + 2),
              *range(term - guar - 1, term - guar + 3), end - 1,
              *(m for a in range(12, end, 12) for m in (a - 1, a))}
    return sorted(m for m in months if start < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        p = projection(s, key)
        found += [(point_id, d) for d in _every_state_months(0, p.proj_len(), p.term_m(),
                                                              p.guar_m())]
    return found


# The rounding of IncomeTerm_JP_S's ledger with both settlement modules on
# (JPLIB-SEC-PLAN.md §6.2, S's own defects): a month's claims open D - (D - LN) - LN
# streams, 0 but for rounding of either sign, 3.4e-21 at most, which sums to as little as
# -3.7e-20.  A count of streams below 0 is no state a policy holds, and Data refuses one by
# name, in the column as model_point_table() reads it and in a companion row as
# annuities_guar() does.  The every-state test sets each state S reaches whose streams fall
# below 0 aside and shows it refused; each is rounding, above -ROUNDING.
ROUNDING = 1e-18


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table, aside)``.  But the rows whose streams in payment, the column or a
    row of the companion, are below 0 (:data:`ROUNDING`) are set aside, out of the folder
    and the table: ``aside`` holds them, each with its streams' least value, ``least``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    streams, pipeline = companions[STREAMS], companions[PIPELINE]
    least = pd.concat([table.set_index("point_id")["annuities_expiry_init"],
                       streams.groupby("point_id")["annuities_guar_init"].min()],
                      axis=1).min(axis=1)
    below = least.index[least < 0.0]
    out = table["point_id"].isin(below)
    aside = table[out].assign(least=table.loc[out, "point_id"].map(least))
    table = table[~out]
    folder = _sec_inputs(root, table, streams[~streams["point_id"].isin(below)],
                         pipeline[~pipeline["point_id"].isin(below)])
    return folder, table, aside


def _one_state(root, s, refs, state):
    """What ``Data`` and ``proj_len()`` refuse of the twins of ``s``'s points and a row in
    force at ``state``, ``(S point, month)``, alone, built by the generator, read with
    ``refs`` set first (:func:`_refused_in_force`): ``(refused, row, streams)``, the row's
    ``point_id`` and the companion's lines holding its streams, as the file numbers them."""
    spec = dataclasses.replace(SPEC, derived=(state,), future=())
    table, companions = build_sec_table(spec, s)
    streams = companions[STREAMS].reset_index(drop=True)
    row = int(table.loc[table["row_kind"] == "derived", "point_id"].iloc[0])
    lines = {int(i) + 2: value for i, value in streams.loc[
        streams["point_id"] == row, "annuities_guar_init"].items()}
    folder = _sec_inputs(root, table, streams, companions[PIPELINE])
    return _refused_in_force(folder, refs), row, lines


def _states_apart(a, b):
    """The state columns, the count's among them, in which two tables of :func:`_restated`
    differ on the states, ``(S policy, month)``, they share, of which there must be some."""
    both = a.index.intersection(b.index)
    assert len(both), "the two tables share no state"
    apart = set()
    for c in ("policy_count", *STATE):
        x, y = a.loc[both, c], b.loc[both, c]
        if not ((x == y) | (x.isna() & y.isna())).all():
            apart.add(c)
    return apart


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
            model.Data.annuities_guar()
            model.Data.reinst_pipeline()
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
        model.close()


# The cap's inputs, for the every-state test and the cap test (the caps section below):
# the splice's References and mort_be_factor raised to 100.
CAPPED_REFS = {**SPLICED_REFS, "mort_be_factor": 100.0}
CAPPED_POINT = 8


def _capped_s(tmp_path):
    """IncomeTerm_JP_S on :data:`CAPPED_POINT` alone, under :data:`CAPPED_REFS`, read from
    a copy of S's inputs; the caller closes it."""
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=_s_table().loc[[CAPPED_POINT]]),
                      name=_name("capped_s"))
    for ref, value in CAPPED_REFS.items():
        setattr(s.Projection, ref, value)
    return s


def test_every_state_s_reaches_is_accepted_in_force(s_model, spliced, tmp_path):
    """Every state ``IncomeTerm_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every month of its frame (:func:`_every_state_months`), into
    one table and two companions beside the twins: ``Data`` reads all three, and no row's
    ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The splice's
    loading moves three of the states S reaches in the table, the count, the cohort's share
    and the streams in payment, through mortality, and the companions with them; it leaves
    alone the waived share, which reads no count.  The cap's Reference moves the count to 0
    from the first month on, and the cohort's share with it, and makes every policy issued
    a stream.  Expense inflation moves no state.  So the test runs on each set of inputs on
    which those states differ (precised at M9), and asserts which states each moves:

    * S as shipped, its nine points under its own References, the loading off, as T1 and
      the committed rows read it (``s_model``);
    * the splice's, its points and seven variants under :data:`SPLICED_REFS`, the loading
      on (``spliced``);
    * the cap's, its point under :data:`CAPPED_REFS`, whose count falls to exactly 0 in its
      first month, every policy claiming, which neither other set reaches.

    But for the states the product refuses by name, set aside first and shown refused:
    streams in payment below 0, the rounding ``IncomeTerm_JP_S``'s ledger runs on with both
    settlement modules on (:data:`ROUNDING`), which the splice's variant 15 reaches, in
    the column, where ``model_point_table()`` refuses it naming the point, and in a row of
    the companion alone, where ``annuities_guar()`` refuses it naming the line.  They are
    the only states set aside, every one of them variant 15's and above -1e-18.
    """
    capped = _capped_s(tmp_path / "capped")
    try:
        sets = {"shipped": (s_model, {}), "spliced": (spliced[0], SPLICED_REFS),
                "capped": (capped, CAPPED_REFS)}
        found, states, aside = {}, {}, {}
        for tag, (s, refs) in sets.items():
            reached = _states(s)
            folder, rows, aside[tag] = _restated(tmp_path / tag, s, reached)
            assert len(rows) + len(aside[tag]) == (len(s.Data.model_point_table())
                                                   + len(reached))
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder, refs)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        below = aside["spliced"]
        column = below[below["annuities_expiry_init"] < 0.0]
        rows_only = below[below["annuities_expiry_init"] >= 0.0]
        assert aside["shipped"].empty and aside["capped"].empty, aside
        assert set(below["source_policy_id"]) == {VARIANTS[15][1]["policy_id"]}, below
        assert (below["least"] > -ROUNDING).all(), below["least"].min()
        assert len(column) and len(rows_only), (len(column), len(rows_only))
        s = spliced[0]
        refused, row, _ = _one_state(tmp_path / "column", s, SPLICED_REFS, (
            15, int(column["source_mth"].iloc[0])))
        assert refused == [f"Data: ValueError: {TABLE}: annuities_expiry_init must be a "
                           f"number, zero or more; it is not at point_id [{row}]"], refused
        refused, row, lines = _one_state(tmp_path / "rows", s, SPLICED_REFS, (
            15, int(rows_only["source_mth"].iloc[0])))
        negative = [line for line, value in lines.items() if value < 0.0]
        assert negative and refused == [
            f"Data: ValueError: {STREAMS}: annuities_guar_init must be a number, zero or "
            f"more; it is not on line {negative}"], (refused, lines)
    finally:
        capped.close()
    assert not found, found
    shipped, splice, cap = states["shipped"], states["spliced"], states["capped"]
    apart = _states_apart(shipped, splice)
    assert apart == {"policy_count", "cohort_frac_init", "annuities_expiry_init"}, apart
    count = cap["policy_count"]
    assert (count == 0.0).any() and (count > 0.0).any()
    assert (cap.loc[count == 0.0, "cohort_frac_init"] == 0.0).all()
    assert (cap.loc[count == 0.0, "annuities_expiry_init"] > 0.0).any()


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds F at ages 20 to 89 on lines 2 to 71, then M on lines 72 to 141; lapse_table.csv
# policy years 1 to 5 on lines 2 to 6; rate_class_table.csv nonsmoker_preferred,
# nonsmoker_standard, smoker_preferred and smoker_standard on lines 2 to 5.


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _mort(sex, age):
    return lambda t: (t["sex"] == sex) & (t["age"] == age)


def _key_is(column, value):
    return lambda t: t[column] == value


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
CLASSES = ("nonsmoker_preferred or nonsmoker_standard or smoker_preferred or "
           "smoker_standard")


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 20 to 89, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point.  A value no point reads is refused too: the
# female rate at 89, which no shipped female point reaches.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[102]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[87]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", float("inf"), _mort("F", 89)),
     "mort_age_first", RATE + "[71]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[22]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[112]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[2, 72]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [87]", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 20)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [2]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [3]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [22, 142]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 20 to 89"), 1),
    ("a sex shorter", MORT, _dropped(_mort("F", 89)), "mort_age_first",
     _ages_apart("no line holds sex F, age 89"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", -0.1, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a policy year not whole", LAPSE, _written("policy_year", 2.5,
                                                _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "no line holds policy_year 3", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 4)), "lapse_last_year",
     YEARS + "policy_year 4 repeats on lines [5, 7]", 1),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1", 1),
    ("an unknown rate class", CLASS,
     _written("rate_class", "preferred", _key_is("rate_class", "smoker_preferred")),
     "class_factors", f"{CLASS}: rate_class must be {CLASSES}; it is not on line [4]", 1),
    ("a rate class twice", CLASS, _repeated(_key_is("rate_class", "nonsmoker_standard")),
     "class_factors", f"{CLASS}: each rate_class must have exactly one row; "
     f"nonsmoker_standard on 2, lines [3, 6]", 1),
    ("a rate class missing", CLASS, _dropped(_key_is("rate_class", "smoker_standard")),
     "class_factors", f"{CLASS}: each rate_class must have exactly one row; "
     f"smoker_standard on 0 lines", 1),
    ("a blank class factor", CLASS,
     _written("class_factor", float("nan"), _key_is("rate_class", "nonsmoker_preferred")),
     "class_factors",
     f"{CLASS}: class_factor must be a number, zero or more; it is not on line [2]", 1),
    ("a negative class factor", CLASS,
     _written("class_factor", -0.7, _key_is("rate_class", "smoker_standard")),
     "class_factors",
     f"{CLASS}: class_factor must be a number, zero or more; it is not on line [5]", 1),
    ("an infinite class factor", CLASS,
     _written("class_factor", float("inf"), _key_is("rate_class", "smoker_preferred")),
     "class_factors",
     f"{CLASS}: class_factor must be a number, zero or more; it is not on line [4]", 1),
    ("a text mix weight", CLASS,
     _written("mix_weight", "most", _key_is("rate_class", "nonsmoker_standard")),
     "class_factors",
     f"{CLASS}: mix_weight must be a number, zero or more; it is not on line [3]", 1),
    ("mix weights summing to 0", CLASS, _written("mix_weight", 0.0, lambda t: t.index >= 0),
     "class_factors", f"{CLASS}: the mix weights must sum to more than 0, the divisor of "
     f"the normalization; they sum to 0.0", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file, edit,
                                                                  cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``IncomeTerm_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; an infinite one, which the cap reads as certain death; a key that is not whole,
    gapped or repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong
    row; and a rate class table with a class twice as a Series where a number is read.
    Here the cell the projection asks first refuses each, naming the file, the column and
    its lines (:data:`UNREADABLE`), and so does a projection of a point that reads the
    table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        model.close()


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read past the mortality table's ages is refused by the one cell that reads it.

    ``IncomeTerm_JP_S``'s lookup raises ``KeyError`` beyond the table, naming no point.
    Here the mortality rate at an attained age outside the table, above or below it, raises
    ``ValueError`` naming the point and the age: the table cut to ages 31 to 60 leaves the
    anchor cell issued at 30 without its first rate, and the point issued at 45 to 65
    without its rate at 61.  The lapse table takes its last year for every later one, as
    ``IncomeTerm_JP_S`` does, so no read is beyond it.
    """
    cut = {MORT: _dropped(lambda t: (t["age"] > 60) | (t["age"] < 31))}
    model = _read_edited(tmp_path, lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 30")
        _refused(_point(model, 3).result_cf,
                 "point_id 3: mort_table.csv has no rate at attained age 61")
    finally:
        model.close()


def test_a_key_written_as_a_float_reads_as_income_term_jp_s_reads_it(sec_model, tmp_path):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``IncomeTerm_JP_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's keys, the model point table's ``duration_mth`` and the
    companions' keys are written as floats, and every committed point projects what the
    committed tables project, exactly.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year")}
    model = _read_edited(tmp_path, as_float("duration_mth"), as_float("point_id", "j"),
                         as_float("point_id", "lag"), edits=edits)
    try:
        for point_id in _committed().index:
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates(s_model):
    """``model_point_table_sec.csv``, ``annuities_guar_sec.csv`` and
    ``reinst_pipeline_sec.csv`` are what IncomeTerm_JP_S and its table generate today.

    Every row and column, the text cells, the three opening-state columns, the streams and
    the pipeline included: an edit to an S row the table copies or derives from, or to an S
    formula a row's state is read from, fails here until ``python tools/gen_sec_points.py
    IncomeTerm_JP_SEC`` regenerates them, in the same commit.  Text and integers compare
    exactly, and a float by its value, to 1e-12, because the text the writer picks for a
    computed float depends on the platform's parser (§5).
    """
    assert check_generated(SEC, s_model=s_model) == []


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 130 is in policy year 11 at attained age 40 at
    ``t = 0``, has 290 months of cover left and a frame of 313, and is on the books from
    ``t = 0`` with no new business.  The point issued 13 months on has nothing in force and
    nothing to do before ``t = 13``, and a frame of 156 months.  The anchor cell valued at
    the expiry date has no month of cover, a frame of 23 months and streams in payment
    alone; in the last month of its frame, a one-month frame.  A timing the model does not
    know is refused rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 442)] == [0, 1, 442]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.term_m(), twin.end_mth(), twin.proj_len()) == (420, 443, 443)
    old = _row(sec_model, "derived", 1, 130)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (130, 11, 40)
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (313, 0, 0.0)
    assert old.is_active(289) and not old.is_active(290)
    assert old.in_frame(312) and not old.in_frame(313)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    fut = _row(sec_model, "future", 7, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 156)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    expiry = _row(sec_model, "derived", 1, 420)
    assert (expiry.proj_len(), expiry.pols_if(0), expiry.policy_count()) == (23, 0.0, 0.0)
    assert not expiry.is_active(0) and expiry.in_frame(0) and expiry.annuities_if(0) > 0.0
    assert _row(sec_model, "derived", 1, 442).proj_len() == 1
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_the_committed_rows_continue_their_s_points(sec_model, s_model):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell, at the
    shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the eleven
    derived rows from their months, and the row issued 13 months on from S's issue month,
    all to 1e-9 relative with no absolute floor but on the residuals, every cell but those
    expense inflation moves (:func:`_continues_s`), which the inflation test holds.
    """
    table = sec_model.Data.model_point_table()
    found = []
    for point_id in table.index:
        kind, month = table.at[point_id, "row_kind"], int(table.at[point_id, "source_mth"])
        if kind == "twin":
            continue
        policy = table.at[point_id, "source_policy_id"]
        s_point = int(s_model.Data.model_point_table().index[
            s_model.Data.model_point_table()["policy_id"] == policy][0])
        found += [f"point {point_id}: {line}" for line in _continues_s(
            _point(s_model, s_point), _point(sec_model, point_id), month)]
    assert not found, found[:20]


# The K14 streams test's column: streams of claims made before the valuation date on the
# commutation point, as though its election had been an income until then, 0.005 of a
# policy issued, ¥500 a month at its ¥100,000 income.
HELD_STREAMS = 0.005


def test_the_streams_in_payment_are_read_from_the_model_point(sec_model, s_model, tmp_path):
    """The streams in payment are history, read and not recomputed (UKLIB-SEC-PLAN.md
    K14; JPLIB-SEC-PLAN.md §6.2, §9 items 10 and 13).

    ``IncomeTerm_JP_S`` recomputes every stream from issue under today's flags: on its
    commutation point it opens none, every claim settled at once.  But an election changed
    after a claim leaves that claim's stream in payment, and a model that rebuilt the
    streams from today's flag would pass the splice, since S and the splice recompute
    alike.  So the commutation point valued at 100, which the generator writes with no
    stream, S's, is projected with :data:`HELD_STREAMS` ending at the expiry date, the
    figures worked by hand:

    * every month to the expiry date, ``t = 0 .. 259``, policy months 100 to 359, pays
      ``¥100,000 x 0.005 = ¥500`` of income and ``¥200 x 0.005 = ¥1`` of administration
      beside the month's commutations, which add no stream;
    * at ``t = 260``, policy month 360, the expiry date, the streams end together,
      ``annuities_ended(260) = 0.005``, and the ledger is empty from then on;
    * the counts and the commutations are the committed row's, and S's.

    And a stream past expiry is read at its key: the anchor cell valued at the expiry date,
    its stream ``j = 5`` written twice S's, pays ``¥150,000`` times the extra in each month
    to ``t = 4``, its last instalment, policy month 424, and ends with it at ``t = 5``, the
    ledger the committed row's from then on.
    """
    row = _label(_committed(), "derived", 4, 100)
    model = _read_edited(tmp_path / "column", _set("annuities_expiry_init", [row],
                                                    HELD_STREAMS))
    try:
        q, p = _point(model, row), _point(sec_model, row)
        assert p.annuities_if_init() == 0.0 and q.annuities_if_init() == HELD_STREAMS
        for t in (0, 100, 259):
            assert q.annuities_if(t) == HELD_STREAMS, t
            assert q.claims(t, _code(q, "ANNUITY")) == pytest.approx(500.0, rel=1e-15), t
            assert q.annuity_expenses(t) == pytest.approx(
                200.0 * (HELD_STREAMS + q.pols_commute(t)), rel=1e-15), t
            assert q.pols_commute(t) == p.pols_commute(t) and q.pols_if(t) == p.pols_if(t)
        assert q.annuities_ended(260) == HELD_STREAMS
        assert all(q.annuities_if(t) == 0.0 for t in range(260, q.proj_len()))
        assert all(p.annuities_if(t) == 0.0 for t in range(p.proj_len()))
    finally:
        model.close()
    expiry = _label(_committed(), "derived", 1, 420)
    s = _point(s_model, 1)
    extra = s.annuities_open(420 - 24 + 5)

    def doubled(streams):
        at = (streams["point_id"] == expiry) & (streams["j"] == 5)
        return streams.assign(annuities_guar_init=streams["annuities_guar_init"].where(
            ~at, 2.0 * streams["annuities_guar_init"]))

    model = _read_edited(tmp_path / "companion", lambda t: t, doubled)
    try:
        q, p = _point(model, expiry), _point(sec_model, expiry)
        assert q.annuities_guar_init(5) == pytest.approx(2.0 * extra, rel=1e-12)
        for t in range(5):
            assert q.claims(t, _code(q, "ANNUITY")) - p.claims(t, _code(p, "ANNUITY")) == (
                pytest.approx(150000.0 * extra, rel=1e-9)), t
        assert q.annuities_ended(5) == q.annuities_guar_init(5)
        for t in range(5, q.proj_len()):
            assert q.annuities_if(t) == pytest.approx(p.annuities_if(t), rel=1e-12), t
    finally:
        model.close()


def test_a_stream_keeps_its_key_at_every_valuation_date(sec_model, s_model):
    """A stream past expiry is keyed by the months past expiry it ends, at every valuation
    date (JPLIB-SEC-PLAN.md §6.2).

    A claim at policy month ``N - G + j`` opens a stream whose last instalment falls ``j``
    months past expiry, and the companion keys it by that ``j``, where a lag would move with
    the valuation date.  So the anchor cell valued at 398, 419, 420 and 442 holds each
    stream it holds under one key: ``j`` is S's ``annuities_open(N - G + j)`` on each, and
    the same float on every row that holds it.  At policy month ``N + j`` the stream of key
    ``j`` ends: on the row valued at the expiry date, ``annuities_ended(t)`` reads the
    stream ``j = t``, and the last, ``j = 23``, is the ledger in the frame's last month.
    """
    s = _point(s_model, 1)
    held = {}
    for d in (398, 419, 420, 442):
        p = _row(sec_model, "derived", 1, d)
        for j in range(p.annuities_guar_first(), p.annuities_guar_last() + 1):
            value = p.annuities_guar_init(j)
            assert value == pytest.approx(s.annuities_open(420 - 24 + j), rel=1e-12), (d, j)
            assert held.setdefault(j, value) == value, (d, j)
    assert sorted(held) == list(range(1, 24))
    p = _row(sec_model, "derived", 1, 420)
    for t in range(1, p.proj_len()):
        assert p.annuities_ended(t) == p.annuities_guar_init(t), t
    assert p.annuities_if(p.proj_len() - 1) == pytest.approx(p.annuities_guar_init(23),
                                                             rel=1e-12)


def test_the_run_off_past_expiry_owes_the_streams_alone(sec_model):
    """Valued at or past the expiry date, a point owes the instalments of its streams and
    their administration, and nothing on a policy (JPLIB-SEC-PLAN.md §6.2).

    The 最低支払保証期間 is a term extension past expiry, so the anchor cell valued at the
    expiry date, 420, and the reinstatement point valued past it, 61, are projected for the
    23 and 58 months their streams run on: no policy is in cover, so every premium,
    maintenance expense, commission, claim and claim expense is 0; the income is the
    ¥150,000 or ¥50,000 a month on the streams in payment, and its administration ¥200 on
    each; the net cash flow is their sum, an outflow.  No stream opens past expiry, and the
    ledger falls by each month's streams ended to the frame's last month.
    """
    for d, s_point, income in ((420, 1, 150000.0), (61, 8, 50000.0)):
        p = _row(sec_model, "derived", s_point, d)
        df = p.result_cf()
        for column in ("pols_if", "premiums", "claims_commutation", "claims_living_needs",
                       "claims_lapse", "claim_expenses", "expenses", "commissions"):
            assert (df[column] == 0.0).all(), (d, column)
        assert (df["claims_annuity"] == income * df["annuities_if"]).all(), d
        assert (df["annuity_expenses"] == 200.0 * df["annuities_if"]).all(), d
        assert np.allclose(df["net_cf"], -(df["claims_annuity"] + df["annuity_expenses"]),
                           rtol=1e-15, atol=0.0), d
        assert (df["annuities_if"] > 0.0).all() and p.annuities_open(0) == 0.0, d
        for t in range(1, p.proj_len()):
            assert p.annuities_if(t) == p.annuities_if(t - 1) - p.annuities_ended(t), (d, t)


def test_the_streams_ending_at_expiry_end_together(sec_model, s_model):
    """Every stream of a claim up to policy month ``N - G`` ends at the expiry date, the
    column's and the frame's alike (JPLIB-SEC-PLAN.md §6.2).

    The anchor cell valued in its last covered month, 419, carries them all in its column,
    and at ``t = 1``, the expiry date, they end at once: ``annuities_ended(1)`` is the
    column exactly, the claims since adding none, the last of them at 396.  Valued at 130,
    the column carries those of policy months 0 to 129 and the claims since add those of
    130 to 396: at ``t = 290`` they end together, S's ``annuities_ended(420)``, the same
    streams summed in another order.
    """
    s = _point(s_model, 1)
    last = _row(sec_model, "derived", 1, 419)
    assert last.annuities_ended(1) == last.annuities_expiry_init()
    assert last.annuities_ended(1) == pytest.approx(s.annuities_ended(420), rel=1e-12)
    mid = _row(sec_model, "derived", 1, 130)
    assert mid.annuities_ended(290) == pytest.approx(s.annuities_ended(420), rel=1e-12)
    assert mid.annuities_expiry_init() == pytest.approx(
        sum(s.annuities_open(m) for m in range(130)), rel=1e-12)


def test_the_pipeline_is_measured_at_the_valuation_instant(sec_model, s_model, tmp_path):
    """The committed pipeline is S's lapses yet to return, per policy in force, and a
    reinstatement rate changed at the valuation date applies to every one of them (K14;
    D6).

    The reinstatement point valued at 7 opens with the lapses of its last six months: each
    lag ``k`` S's lapses of month ``7 - k``, per policy in cover at the valuation instant,
    S's end-of-month count of month 6; each returns at ``t = 6 - k``, ``reinst_rate`` of it,
    on the count in force, and is S's reinstatement then, ``pols_reinst(7 + t)``.  The
    pipeline holds the lapses, not the returns, so with ``reinst_rate`` raised from 0.15 to
    0.30 at the valuation date each return at ``t = 0 .. 5`` is the new rate on the same
    lapses, as a rebuild from S's lapses at the new rate says.  And a lag written 0.02, a
    month of lapses today's lapse table does not give, returns ``0.15 x 0.02`` of the count
    at its month, ``t = 3``, worked by hand.
    """
    p, s = _row(sec_model, "derived", 8, 7), _point(s_model, 8)
    count = s.pols_if_at(6, "AFT_DECR")
    for k in range(1, 7):
        assert p.reinst_pipeline_init(k) == pytest.approx(s.pols_lapse(7 - k) / count,
                                                          rel=1e-12), k
    for t in range(12):
        assert p.pols_reinst(t) == pytest.approx(s.pols_reinst(7 + t), rel=1e-12), t
    model = mx.read_model(model_path(SEC), name=_name("reinstate"))
    try:
        model.Projection.reinst_rate = 0.3
        q = _row(model, "derived", 8, 7)
        for t in range(6):
            assert q.pols_reinst(t) == pytest.approx(
                0.3 * s.pols_lapse(t + 1) / count * q.pols_if_init(), rel=1e-12), t
            assert q.pols_reinst(t) == pytest.approx(2.0 * p.pols_reinst(t), rel=1e-15), t
    finally:
        model.close()
    row = _label(_committed(), "derived", 8, 7)

    def written(pipeline):
        at = (pipeline["point_id"] == row) & (pipeline["lag"] == 3)
        return pipeline.assign(reinst_pipeline_init=pipeline["reinst_pipeline_init"].where(
            ~at, 0.02))

    model = _read_edited(tmp_path, lambda t: t, pipeline_edit=written)
    try:
        q = _point(model, row)
        assert q.pols_reinst(3) == pytest.approx(0.15 * 0.02 * q.policy_count(), rel=1e-15)
        assert q.pols_reinst(2) == p.pols_reinst(2) and q.pols_reinst(4) == p.pols_reinst(4)
    finally:
        model.close()


def test_the_waived_share_is_read_from_the_model_point(sec_model, s_model, tmp_path):
    """The waived share entering the valuation month is the point's (K14; D6).

    The waiver point valued at 64 opens with S's waived share there, and its chain goes on
    as S's from month 64.  Written 0.1, which no incidence rate gives in five years, the
    share is 0.1 at ``t = 0``, the premium is collected from the other 90%, and the chain
    goes on from it: ``u(1) = 0.1 (1 - rec_m) + 0.9 inc_m``.  And with the incidence raised
    at the valuation date the opening share is unmoved: the months already run keep theirs.
    """
    p, s = _row(sec_model, "derived", 7, 64), _point(s_model, 7)
    assert p.wop_waived_frac(0) == pytest.approx(s.wop_waived_frac(64), rel=1e-12)
    assert p.wop_waived_frac(10) == pytest.approx(s.wop_waived_frac(74), rel=1e-12)
    row = _label(_committed(), "derived", 7, 64)
    model = _read_edited(tmp_path, _set("wop_waived_frac_init", [row], 0.1))
    try:
        q = _point(model, row)
        assert q.wop_waived_frac(0) == 0.1
        assert q.pols_payer(0) == pytest.approx(0.9 * q.pols_if(0), rel=1e-15)
        inc = 1.0 - (1.0 - q.wop_inc_rate) ** (1.0 / 12.0)
        rec = 1.0 - (1.0 - q.wop_rec_rate) ** (1.0 / 12.0)
        assert q.wop_waived_frac(1) == pytest.approx(0.1 * (1 - rec) + 0.9 * inc, rel=1e-15)
    finally:
        model.close()
    model = mx.read_model(model_path(SEC), name=_name("incidence"))
    try:
        model.Projection.wop_inc_rate = 0.01
        q = _row(model, "derived", 7, 64)
        assert q.wop_waived_frac(0) == p.wop_waived_frac(0)
        assert q.wop_waived_frac(1) > p.wop_waived_frac(1)
    finally:
        model.close()


def test_the_cohort_s_share_carries_on_from_the_issued_cohort(sec_model, s_model, tmp_path):
    """In force, the selective-lapse loading reads the share of the cohort issued.

    ``IncomeTerm_JP_S`` loads mortality by its count against ``sel_lapse_ref = 1.0``, the
    cohort at issue, which on a point it counted from its valuation date would read the
    cohort as whole and load nothing (§6.2: deaths 0.43 to 17.7% low without the share at
    λ = 0.25).  Here the anchor cell valued at 130 opens with S's share in cover there,
    0.5268, and with the loading switched on at 0.25 the row restated by the generator from
    S run so is S's from month 130 in every cell, its mortality loaded from ``t = 0`` by
    ``1 + 0.25 (1 - 0.5268)``.  Written 1, as though the cohort were whole, the share loads
    nothing in the first month, and the deaths fall.  The share is its own chain, which
    holds no count, so the same row counting 2.5 policies loads the same mortality, bit for
    bit (T4).
    """
    p, s = _row(sec_model, "derived", 1, 130), _point(s_model, 1)
    assert p.cohort_frac_init() == pytest.approx(s.pols_if(130) / s.pols_if_init(),
                                                 rel=1e-15)
    assert p.cohort_frac(0) == p.cohort_frac_init() < 0.53
    assert p.cohort_frac(10) == pytest.approx(s.pols_if(140), rel=1e-12)
    loaded = {"sel_lapse_lambda": 0.25, "inflation_rate": 0.0}
    s_on = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                     model_points=_s_table().loc[[1]]), name=_name("s_on"))
    on = whole = None
    try:
        for ref, value in loaded.items():
            setattr(s_on.Projection, ref, value)
        rows, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=((1, 130),), future=()), s_on)
        restart = rows.assign(cohort_frac_init=rows["cohort_frac_init"].where(
            rows["row_kind"] != "derived", 1.0))
        on = mx.read_model(_sec_inputs(tmp_path / "on", rows, companions[STREAMS],
                                       companions[PIPELINE]), name=_name("loaded"))
        whole = mx.read_model(_sec_inputs(tmp_path / "whole", restart, companions[STREAMS],
                                          companions[PIPELINE]), name=_name("whole"))
        for model in (on, whole):
            for ref, value in loaded.items():
                setattr(model.Projection, ref, value)
        mine, theirs = _row(on, "derived", 1, 130), _point(s_on, 1)
        _sweep_s(theirs)
        assert _compare(theirs, mine, 130, SPLICE_EXEMPT) == []
        assert mine.sel_lapse_factor(0) == pytest.approx(
            1.0 + 0.25 * (1.0 - mine.cohort_frac_init()), rel=1e-15)
        restarted = _row(whole, "derived", 1, 130)
        assert restarted.sel_lapse_factor(0) == 1.0
        assert restarted.pols_death(0) < mine.pols_death(0)
    finally:
        for model in (whole, on, s_on):
            if model is not None:
                model.close()


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Maintenance is in valuation-date yen, for every point alike (D7).

    At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point, whatever
    its duration, stepping on the valuation date's anniversaries.  So the anchor cell
    valued at 130 pays S's month-``130 + t`` maintenance deflated by the inflation S had
    applied by then, ``1.01^((130 + t) // 12 - t // 12)``, and the point issued 13 months on
    pays S's maintenance a year of inflation earlier than S's issue month would: its factor
    at ``t`` is ``1.01^(t // 12)``, where S's at ``t - 13`` is ``1.01^((t - 13) // 12)``.
    Acquisition is not inflated on either.  This is the only test that sees inflation run
    on the policy clock: the splice sets the rate to 0, and on a point issued at ``t = 0``
    the clocks agree.
    """
    assert sec_model.Projection.inflation_rate == INFLATION
    p, s = _row(sec_model, "derived", 1, 130), _point(s_model, 1)
    fut = _row(sec_model, "future", 7, -13)
    for t in (0, 11, 12, 30):
        assert p.inflation_factor(t) == fut.inflation_factor(t) == (1 + INFLATION) ** (t // 12)
    for t in range(p.proj_len()):
        assert p.expenses(t) == pytest.approx(
            s.expenses(130 + t) * (1 + INFLATION) ** (t // 12 - (130 + t) // 12),
            rel=1e-12), t
    s7 = _point(s_model, 7)
    acq = s7.expense_acq
    for t in range(13, fut.term_m() + 13):
        issued = acq if t == 13 else 0.0
        maint = (fut.expenses(t) - issued) / fut.pols_if(t)
        want = (s7.expenses(t - 13) - issued) / s7.pols_if(t - 13)
        assert maint == pytest.approx(
            want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥15,000 and 50% of the first year's premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``15,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part is ``comm_init_pp() *
    policy_count()`` there and 0 elsewhere: the twins of S's new business bear both at
    ``t = 0``, the point issued 13 months on at ``t = 13``, and the points already in force
    never, though on the valuation clock their row 0 is ``t = 0``.  ``IncomeTerm_JP_S``
    charges both at ``t = 0`` on the count in force there, which on a point issued at the
    valuation date is the issued count, so the twins agree with S at any count.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        ts = range(p.proj_len())
        issue = -table.at[point_id, "duration_mth"]
        acq = [p.expenses(t) - p.expense_maint / 12 * p.inflation_factor(t) * p.pols_if(t)
               for t in ts]
        assert acq == pytest.approx([p.expense_acq * p.policy_count() if t == issue
                                     else 0.0 for t in ts], abs=1e-9), point_id
        renew = [p.comm_renewal_rate * p.premiums(t) if p.duration_mth(t) >= 12 else 0.0
                 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        assert init == pytest.approx([p.comm_init_pp() * p.policy_count() if t == issue
                                      else 0.0 for t in ts], abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id


def test_renewal_commission_runs_on_the_policy_clock(sec_model):
    """Renewal commission starts at policy month 12, wherever the frame opens.

    ``IncomeTerm_JP_S`` tests ``t >= 12``, which is the policy's twelfth month only on a
    point issued at ``t = 0``.  On the anchor cell valued at 130, renewal commission is paid
    from ``t = 0``; on the point issued 13 months on, from ``t = 25``, its first
    anniversary, and not at ``t = 14 .. 24``, though they are past the valuation date's
    twelfth month.
    """
    old, fut = _row(sec_model, "derived", 1, 130), _row(sec_model, "future", 7, -13)
    assert old.commissions(0) == pytest.approx(0.05 * old.premiums(0), rel=1e-12)
    assert all(fut.commissions(t) == 0.0 for t in range(14, 25))
    assert fut.premiums(25) > 0.0
    assert fut.commissions(25) == pytest.approx(0.05 * fut.premiums(25), rel=1e-12)


def test_the_payment_modes_and_the_bar_run_on_the_issue_clock(sec_model):
    """A half-yearly premium falls where its period starts, from issue, and the
    living-needs bar is the last year of cover, on the policy clock (§6.2).

    ``IncomeTerm_JP_S`` pays where ``t % prem_mode_months() == 0``, its own policy months.
    The five-year guarantee's point valued at 302, half-yearly, pays nothing at ``t = 0``
    to 3 and six months' premium at ``t = 4``, policy month 306, then every sixth month;
    and the point issued 13 months on, monthly, pays from ``t = 13``.  The living-needs
    point valued at 228, the first month of its final year, ``N - 12`` on its 240 months,
    accelerates nothing in its frame, where S at policy month 227 accelerates.
    """
    half = _row(sec_model, "derived", 6, 302)
    p6 = 6.0 * half.premium_mth_pp()
    assert [half.prem_due_pp(t) for t in range(11)] == [
        0.0, 0.0, 0.0, 0.0, p6, 0.0, 0.0, 0.0, 0.0, 0.0, p6]
    fut = _row(sec_model, "future", 7, -13)
    assert [t for t in range(20) if fut.prem_due_pp(t) > 0.0] == list(range(13, 20))
    barred = _row(sec_model, "derived", 5, 228)
    assert all(barred.ln_benefit_pp(t) == 0.0 and barred.pols_living_needs(t) == 0.0
               for t in range(barred.proj_len()))
    twin = _row(sec_model, "twin", 5, 0)
    assert twin.ln_benefit_pp(227) > 0.0 and twin.ln_benefit_pp(228) == 0.0


def test_a_zero_discount_values_each_instalment_at_its_face(tmp_path):
    """At a ``commute_rate`` of 0 a lump sum is the instalments it settles, at their face
    (§6.2).

    ``IncomeTerm_JP_S``'s annuity-certain divides by ``1 - v``, so at a discount of 0, or
    one whose monthly factor rounds to 1, it raises ``ZeroDivisionError`` on all nine
    points: every point values a lump sum, the module on or off.  Here ``a(n)`` is ``n`` at
    ``v = 1``, the limit, so every committed point projects, and on the commutation point
    each commuting claim pays ``¥100,000 x n_pay``: 360 instalments at policy month 0, and
    at its valuation month 100, 260.
    """
    s = mx.read_model(model_path(TWIN), name=_name("zero_s"))
    try:
        s.Projection.commute_rate = 0.0
        with pytest.raises(Exception) as excinfo:
            _point(s, 1).result_cf()
        assert "ZeroDivisionError" in str(excinfo.value)
    finally:
        s.close()
    model = mx.read_model(model_path(SEC), name=_name("zero"))
    try:
        model.Projection.commute_rate = 0.0
        for point_id in _committed().index:
            assert len(_point(model, point_id).result_cf()) > 0, point_id
        p = _row(model, "twin", 4, 0)
        assert (p.annuity_certain_factor(360), type(p.annuity_certain_factor(360))) == (
            360.0, float)
        assert p.commute_pp(0) == 100000.0 * 360
        q = _row(model, "derived", 4, 100)
        assert q.commute_pp(0) == 100000.0 * 260
        assert q.claims(0, _code(q, "COMMUTATION")) == pytest.approx(
            100000.0 * 260 * q.pols_commute(0), rel=1e-15)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# The cap on mortality
#
# mort_rate caps the annual rate at 1 with its bound second, as IncomeTerm_JP_S does since
# M0.  At the shipped tables the rate stays below 0.03 to the end of every frame, so neither
# the committed points nor the splice grid come near the cap, and Data refuses a table rate
# past 1.  So the cap binds through the product: CAPPED_REFS raise mort_be_factor to 100,
# which takes the reinstatement point's annual rate past 1 from t = 0, where it stays, every
# check passing (JPLIB-SEC-PLAN.md §6.2): its whole count claims in its first month, each
# claim a stream of its 60 guaranteed instalments.


def test_an_annual_mortality_past_1_is_capped_in_both_models(tmp_path):
    """Where the annual mortality product passes 1, both models' rate is 1.

    On :data:`CAPPED_POINT` under :data:`CAPPED_REFS`, ``IncomeTerm_JP_S``'s product of the
    factor, the class factor, the table rate and the loading passes 1 in every month of
    cover.  Both models cap it: ``mort_rate`` and the monthly rate, ``1 - (1 - q)^(1/12)``,
    are 1.0 in every one of those months, the float, not the int 1, which compares equal to
    it.  So every policy in cover at the start of the first month claims in it, none is in
    cover after it, its stream pays to policy month 59, and every report holds finite
    floats alone.

    Three rows of the point, built from S by the generator: issued at the valuation date
    and 12 months after it, each compared with S in every cell, as T1 and T3 compare them,
    to 1e-9 relative with no absolute floor, but for the residuals, rounding around 0, which
    keep the floor of 1e-9 (USLIB-SEC-PLAN.md §5.1, step 6); and restated in force at 5,
    opened with S's streams there and one policy, since S's count there is 0.  On each, the
    rate is 1.0 from its first month of cover, every policy in cover there claims in it,
    and the count is 0.0 after it.
    """
    s = _capped_s(tmp_path / "s")
    sec = None
    try:
        sp = _point(s, CAPPED_POINT)
        n = sp.term_m()
        product = [sp.mort_be_factor * sp.class_factor() * sp.mort_rate_base(t)
                   * sp.sel_lapse_factor(t) for t in range(n)]
        assert all(q > 1 for q in product)
        for rate in (sp.mort_rate, sp.mort_rate_mth):
            assert [(type(rate(t)), rate(t)) for t in range(n)] == [(float, 1.0)] * n
        _sweep_s(sp)
        assert sp.pols_death(0) == sp.pols_if(0) == 1.0
        assert [sp.pols_if(t) for t in range(1, n)] == [0.0] * (n - 1)
        spec = dataclasses.replace(SPEC, derived=((CAPPED_POINT, 5),),
                                   future=((CAPPED_POINT, 12),))
        rows, companions = build_sec_table(spec, s)
        at = rows["source_mth"] == 5
        assert rows.loc[at, "policy_count"].tolist() == [0.0]
        rows.loc[at, "policy_count"] = 1.0
        rows.loc[at, "cohort_frac_init"] = 1.0
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[STREAMS],
                                        companions[PIPELINE]), name=_name("capped"))
        for ref, value in CAPPED_REFS.items():
            setattr(sec.Projection, ref, value)
        # Each row with its first month of cover, on its own clock, and the exemptions of
        # its comparison with S: none for the row S's count does not open.
        cases = ((("twin", CAPPED_POINT, 0), 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt),
                 (("future", CAPPED_POINT, -12), 12, FUTURE_EXEMPT),
                 (("derived", CAPPED_POINT, 5), 0, None))
        for case, first, exempt in cases:
            p = _row(sec, *case)
            if exempt is not None:
                assert _compare(sp, p, case[2], exempt) == [], case
            cover = [t for t in range(p.proj_len()) if p.is_active(t)]
            assert cover[0] == first, case
            for rate in (p.mort_rate, p.mort_rate_mth):
                assert [(type(rate(t)), rate(t)) for t in cover] == (
                    [(float, 1.0)] * len(cover)), case
            assert p.pols_if(first) > 0.0 and p.pols_death(first) == p.pols_if(first), case
            assert [p.pols_if(t) for t in cover[1:]] == [0.0] * (len(cover) - 1), case
            for report in ("result_cf", "result_pols"):
                frame = p.cells[report]()
                assert (frame.dtypes == "float64").all(), (case, report)
                assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, report)
    finally:
        if sec is not None:
            sec.close()
        s.close()


# A NaN sent to each bound written with its bound second, as (the bound, the References
# set on a model read for the test before it computes anything, the one fed NaN among
# them, the S point whose twin reads it, and the calls that must give the float NaN).  The
# mortality cap reads mort_be_factor; the selective-lapse loading's max reads
# sel_lapse_ref, through 1 - l/l_ref, with the loading on, since off it returns 1 and reads
# no reference, as IncomeTerm_JP_S's does.  A bound written first would turn each NaN into
# the bound: a blank input read as certain death, or as no loading.  This form runs compiled
# unchanged, since a compiled ItemSpace takes the References when it is made
# (USLIB-SEC-PLAN.md §5.1, step 6, precised at M12).
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", {"mort_be_factor": math.nan}, "mort_be_factor", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (419,)), ("pols_if", (1,))]),
    ("the loading's max, max(1 - l/l_ref, 0.0)",
     {"sel_lapse_lambda": 0.25, "sel_lapse_ref": math.nan}, "sel_lapse_ref", 1,
     [("sel_lapse_factor", (0,)), ("mort_rate", (0,)), ("pols_if", (1,))]),
]


@pytest.mark.parametrize("bound, refs, ref, s_point, calls", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, refs, ref, s_point, calls):
    """A NaN that reaches a bound written second stays NaN, and is not read as the bound.

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound.  Each is written
    with its bound second (:data:`NAN_BOUNDS`): the mortality cap as ``IncomeTerm_JP_S``
    writes it since M0, and the selective-lapse loading's ``max``, which
    ``IncomeTerm_JP_S`` writes bound first, here value first, its value a float that is
    never ``-0.0``.  The Reference that feeds it is set to NaN on a model read for the test,
    and every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        for name, value in refs.items():
            setattr(model.Projection, name, value)
        p = _row(model, "twin", s_point, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN {ref}: {lost}"
    finally:
        model.close()


def _outside_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from what its cells
    hold outside cover and outside the frame.

    In every month before issue and at ``t = proj_len()``, the first month after the frame,
    which the count's look-ahead reads, every cell of :data:`OUTSIDE_FRAME`, ``pols_if_at``
    at each timing and ``claims`` at each kind and its total, against 0 or False; the
    instalments to date 0 before issue and the frame's total at ``t = proj_len()``.  In
    every month of the frame past the expiry date, every cell of :data:`PAST_COVER`,
    ``pols_if_at`` at each timing, and ``claims`` at each kind but the annuity, against 0 or
    its value there.  Then whether any of :data:`IN_COVER_ONLY` was evaluated at a month
    outside cover on the way, which only a fresh ItemSpace can say.  A cell that raises is
    reported as a fault too, so the scan goes on.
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
        calls = [(name, (t,), want) for name, want in OUTSIDE_FRAME.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t, None), 0.0)]
        for name, args, want in calls:
            ask(name, args, want)
    for t in range(p.t_entry()):
        ask("annuities_cum", (t,), 0.0)
    if end > 0:
        ask("annuities_cum", (end,), p.annuities_cum(end - 1))
    past = [t for t in range(p.t_entry(), end) if not p.is_active(t)]
    for t in past:
        calls = [(name, (t,), want) for name, want in PAST_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS
                  if kind != "ANNUITY"]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys() if not p.is_active(t))
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults


def test_every_guarded_cell_holds_its_outside_cover_value(spliced):
    """Outside cover each cell holds its value there, and reads no rate.

    On every committed point, in every month before issue, in every month of the frame
    past the expiry date and in the first month after the frame, ``t = proj_len()``, on a
    model that evaluates nothing else: before issue and after the frame every cell of
    :data:`OUTSIDE_FRAME` is 0 or False, and so is every count and every claim; past the
    expiry date, inside the frame, every cell of the policies in cover, :data:`PAST_COVER`,
    while the streams in payment run on.  So afterwards none of :data:`IN_COVER_ONLY` may
    hold a value from outside cover: ``is_active``'s docstring promises that outside cover
    no cell evaluates a decrement rate, and no table is read at an attained age or a policy
    year the policy does not have in cover.

    The committed table's one point issued after the valuation date is the waiver point, so
    the same scan runs on the splice's future rows, the core's or, with
    ``JPLIB_SEC_FULL=1``, all of them: an annual payer, the five-year guarantee, the point
    whose guarantee is its term, both settlement modules and a guarantee longer than the
    term among them.  Each row is made afresh first and released after.

    Several of these guards change no number the frame shows: once the counts are zero
    outside cover, every cash flow on a policy is too, and an unguarded value multiplies a
    zero count.  They are held here because they are what the docstrings promise a caller,
    and because the C step needs them: a table read at an age or a policy year the policy
    does not have would wrap round in a compiled model rather than fail (USLIB-SEC-PLAN.md
    F4, R1).
    """
    faults = []
    model = mx.read_model(model_path(SEC), name=_name("cover"))
    try:
        table = model.Data.model_point_table()
        for key, point_id in zip(point_keys(model), table.index):
            faults += _outside_faults(projection(model, key), f"point {point_id}")
    finally:
        model.close()
    sec = spliced[1]
    futures = _selected(FUTURES, CORE_FUTURES)
    for s_point, k in futures:
        key = _row_key(sec, "future", s_point, -k)
        if key in sec.Projection.itemspaces:
            _release(sec, key)
        try:
            faults += _outside_faults(projection(sec, key), _case_id("future", s_point, -k))
        finally:
            _release(sec, key)
    assert futures and not faults, (
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    S point 1's twin, the point restated at month 12 and the point issued 12 months on,
    summed as ``run_sec.py --block`` sums them, are indexed 0..454 and equal S's frame added
    to itself moved 12 months earlier and 12 months later.  A model whose frames sat on the
    policy clock would fail it.
    """
    s, sec = spliced
    cases = (("derived", 1, 12), ("future", 1, -12))
    keys = [_row_key(sec, *case) for case in cases if SEC_FULL or case in CORE_GRID]
    assert len(keys) == 2, "the block's rows are the core's"
    twin = _row_key(sec, "twin", 1, 0)
    try:
        frames = [projection(sec, key).result_cf() for key in (twin, *keys)]
    finally:
        for key in (twin, *keys):
            _release(sec, key)
    block = pd.concat(frames).groupby(level="t").sum()
    sdf = _point(s, 1).result_cf()
    expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                          sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
    assert list(block.index) == list(range(455))
    assert frame_mismatches(expected, block) == []


# The labels an extract carries in the test below: the committed points' in reverse, from
# 121 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(121, 100, -1))


def _extract():
    """The committed table and companions as an administration extract would hold them:
    without the generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    relabel = dict(zip(extract.index, EXTRACT_LABELS))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    streams, pipeline = _committed_streams(), _committed_pipeline()
    streams["point_id"] = streams["point_id"].map(relabel)
    pipeline["point_id"] = pipeline["point_id"].map(relabel)
    return extract, streams, pipeline


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed in the table and both companions together, every point
    projects what the committed table projects, in ``result_cf`` and ``result_pols``, to
    1e-12, and ``run_sec.py``, run beside that extract, prints the point without saying
    where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract, streams, pipeline = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract, streams, pipeline)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key in zip(point_keys(model), point_keys(sec_model)):
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
    finally:
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "IG-JP-0001-M130"][0]
    out = _run_sec(runner, str(label))
    p = _row(sec_model, "derived", 1, 130)
    assert out.splitlines()[:2] == [
        f"model point {label}: IG-JP-0001-M130 - M30 sai manryo 35-year term to attained "
        f"age 65, income 150,000 JPY/month, guarantee 24 months, nonsmoker_preferred, "
        f"monthly mode",
        f"at the valuation date: in force 130 months: policy year 11, attained age 40, "
        f"{p.pols_if(0):.6f} in cover, {p.annuities_if_init():.6f} streams in payment"]
    last = extract.index[extract["policy_id"] == "IG-JP-0001-M442"][0]
    moved = _set("duration_mth", [last], 444)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved, streams[
        streams["point_id"] != last], pipeline), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 444 is at or past the end of the frame, "
                 f"policy month 443")
    finally:
        model.close()


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    if d >= p.term_m():
        return (f"valued {d} months from issue, past the expiry date: "
                f"{p.annuities_if_init():.6f} streams in payment")
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age {p.age(0)}, "
            f"{p.pols_if(0):.6f} in cover, {p.annuities_if_init():.6f} streams in payment")


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 6, the five-year guarantee;
    point 10, restated in force at S's month 130; point 13, valued at the expiry date, its
    streams alone; and point 21, to be issued 13 months on: each with the lines that say
    where its row came from and where it stands, which only the committed table's generator
    columns can say.  And the block: a line for each of the 21 points, in table order, its
    first twelve rows, which must be the committed points' frames summed row by row, as
    this test sums them, and those frames summed into projection years, each year's counts
    the ones in force in its first month.  Nothing else runs the runner on the committed
    table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        "model point 1: IG-JP-0001 (S's IG-JP-0001) - M30 sai manryo 35-year term to "
        "attained age 65, income 150,000 JPY/month, guarantee 24 months, "
        "nonsmoker_preferred, monthly mode",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 443 months from the valuation date (t = 0..442); cover ends at policy "
        "month 420, the frame at 443"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    mid, expiry = _row(sec_model, "derived", 1, 130), _row(sec_model, "derived", 1, 420)
    for point_id, lines in (
            ("6", ["model point 6: IG-JP-0006 (S's IG-JP-0006) - M35 sai manryo 30-year "
                   "term to attained age 65, income 150,000 JPY/month, guarantee 60 "
                   "months, smoker_standard, semiannual mode",
                   "at the valuation date: issued at the valuation date, t = 0"]),
            ("10", ["model point 10: IG-JP-0001-M130 (S's IG-JP-0001 at its month 130) - "
                    "M30 sai manryo 35-year term to attained age 65, income 150,000 "
                    "JPY/month, guarantee 24 months, nonsmoker_preferred, monthly mode",
                    f"at the valuation date: {_standing(mid)}",
                    "proj_len = 313 months from the valuation date (t = 0..312); cover ends "
                    "at policy month 420, the frame at 443",
                    f"streams carried in: {mid.annuities_expiry_init():.6f} ending at the "
                    f"expiry date, 0.000000 in 0 ending past it"]),
            ("13", ["model point 13: IG-JP-0001-M420 (S's IG-JP-0001 at its month 420) - "
                    "M30 sai manryo 35-year term to attained age 65, income 150,000 "
                    "JPY/month, guarantee 24 months, nonsmoker_preferred, monthly mode",
                    f"at the valuation date: {_standing(expiry)}",
                    "proj_len = 23 months from the valuation date (t = 0..22); cover ends "
                    "at policy month 420, the frame at 443",
                    f"streams carried in: 0.000000 ending at the expiry date, "
                    f"{expiry.annuities_if_init():.6f} in 23 ending past it"]),
            ("21", ["model point 21: IG-JP-0007-F13 (S's IG-JP-0007, issued 13 months on) "
                    "- M50 sai manryo 10-year term to attained age 60, income 200,000 "
                    "JPY/month, guarantee 24 months, nonsmoker_standard, monthly mode, "
                    "waiver",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [projection(sec_model, key) for key in point_keys(sec_model)]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<16} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    counts = ["pols_if", "annuities_if"]
    annual = block.drop(columns=counts).groupby(years).sum()
    for position, column in enumerate(counts):
        annual.insert(position, column, [block.at[12 * (y - 1), column]
                                         for y in annual.index])
    assert annual.head(12).round(2).to_string() in out


# run_sec.py run as though it sat at /m/products/income_guarantee, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/income_guarantee/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_cython_stops_saying_why_at_stage_e(tmp_path):
    """``run_sec.py --cython`` stops with the build tool's message at stage E, and outside
    a library says it cannot build.

    The runner is uklib Term's as it stands, ``--cython``, ``--build`` and ``_tool()``
    included (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*;
    UKLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changes nothing in it.  At
    stage E the model has no ``sample_sec.py``, and ``--cython`` runs the library's
    ``build_sec_cy.py``, which refuses, naming the missing sample; the runner then exits
    nonzero, having printed nothing, and says the build failed.  A product directory taken
    out of its library has no tool above it, wherever it is put: beside a copy of the model
    and its inputs, and in a ``products/`` folder whose parent carries no tool; each must
    exit nonzero having printed nothing, and say why.  None needs modelx-cython, since none
    gets as far as compiling.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    done = _run_sec(runner, "1", "--cython", check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert "sample_sec.py" in stderr and "the build failed" in stderr, stderr
    copy = _sec_inputs(tmp_path / "copy", _committed()).parent / "run_sec.py"
    shutil.copy(runner, copy)
    shallow = tmp_path / "shallow.py"
    shallow.write_text(SHALLOW_RUN, encoding="utf-8")
    for args in ((copy, "1", "--cython"), (shallow, runner)):
        done = _run_sec(*args, check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert "is in no library that carries one, so it cannot build" in stderr, stderr


def test_the_runner_sums_the_block_as_groupby_does(sec_model):
    """``run_sec.py``'s running sum of the block is pandas' ``groupby`` sum, bit for bit.

    A block run keeps one point's frame at a time, so it sums the frames as it goes,
    compensated, with ``add``, so that the block is the frames concatenated and summed by
    ``t``, as a runner that kept every point would, to the last bit.  The printed block, to
    two decimals, cannot show a last bit, so ``add`` itself is read from the runner, which
    runs the model when imported, and run here on the committed points' frames.  A plain
    running sum differs from ``groupby``'s on them, so the comparison can fail.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body
             if isinstance(node, ast.FunctionDef) and node.name == "add"]
    assert len(found) == 1
    space = {}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)
    frames = [projection(sec_model, key).result_cf() for key in point_keys(sec_model)]
    columns = list(frames[0].columns)
    rows = max(len(frame) for frame in frames)
    total, compensation = np.zeros((rows, len(columns))), np.zeros((rows, len(columns)))
    plain = np.zeros((rows, len(columns)))
    for frame in frames:
        space["add"](total, compensation, frame[columns].to_numpy())
        plain[:len(frame)] += frame[columns].to_numpy()
    want = pd.concat(frames).groupby(level="t").sum()[columns].to_numpy()
    assert np.array_equal(total, want)
    assert not np.array_equal(plain, want)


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
    outside the parentheses of the column, ``annuities_guar_init`` of
    ``annuities_guar_init(j)``; a cell of two names, ``sex(), rate_class()``, maps both.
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
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it.
    """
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


# What only IncomeTerm_JP_S's docstrings may say: a reference into its Spaces, which the
# SEC pages would link to the wrong model; its clock, t counting policy months from issue
# and t = 0 the first policy month; and its frame's reads at policy months passed as t.
STALE = re.compile(r"~\.IncomeTerm_JP_S\.|``t = 0`` is the first policy month"
                   r"|Policy month ``t`` is|``t >= 12``|``t == 0``|from ``t = 12``")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only IncomeTerm_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, its two companions and
    the product's guarantee.  The symbol map in it maps every cell running in force adds,
    which are exactly the cells ``IncomeTerm_JP_S`` lacks, and names nothing the model
    lacks: every name in it is a cell or a Reference.  No row of a simple table in any
    docstring puts text between two of its columns (:func:`_table_overruns`), which would
    drop the table from the rendered page.  And no docstring says what :data:`STALE`
    matches.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, STREAMS,
                   PIPELINE, "最低支払保証期間"):
        assert phrase in flat["Projection"], phrase
    for phrase in ("mechanics demonstration", "external", "once per model"):
        assert phrase in flat["model"], phrase
    assert set(NEW_CELLS) == set(sec_model.Projection.cells) - set(s_model.Projection.cells)
    mapped = _mapped_cells(sec_model.Projection.doc)
    missing = [cells for cells in NEW_CELLS if cells not in mapped]
    assert not missing, f"the symbol map does not map {missing}"
    known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    unknown = sorted(mapped - known)
    assert not unknown, f"the symbol map names what the model lacks: {unknown}"
    overruns = {where: rows for where, rows in ((where, _table_overruns(doc))
                                                for where, doc in _docs(sec_model)) if rows}
    assert not overruns, f"table rows that run into a column gap: {overruns}"
    stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
    assert not stale, f"docstrings that describe IncomeTerm_JP_S: {stale}"


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``JPLIB_REQUIRE_DOCUTILS=1``; the column check in the test above runs everywhere.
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


def test_the_sec_model_reads_the_s_tables_in_place(sec_model, s_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and two added, the
    companions': an edit to a table reaches both models, and the two can never drift apart.
    """
    assert sec_model.Data.input_dir() == s_model.Data.input_dir()
    files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "annuities_guar_file": STREAMS,
        "reinst_pipeline_file": PIPELINE}


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

    The default run thins the splice to a core (the module docstring), and this test is
    what keeps the thinning from costing a branch.  First, statically, over S's table with
    the variants, each property below holds of some core case: both sexes, every payment
    mode, both guarantees, every rate class, each module, both settlement modules together,
    the waiver and 復活 together, a guarantee that is the term and one longer than it; and
    each kind of valuation month: the first months, an anniversary, the last lapse row, the
    last claim whose stream ends at expiry and the first past it, the companion's first
    row, either side of the final-year bar, the last covered month, the expiry date, the
    run-off and the frame's last month.  And of some core future case: issued off the
    valuation anniversaries and on them, more than a year on, each guarantee, the waiver,
    an annual payer, 復活, both settlement modules and a guarantee longer than the term.

    Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
    :data:`IN_FRAME`, what no column of the table shows: every opening-state column in use,
    the streams carried to expiry and past it, the pipeline partly and wholly filled, a
    lapse returning at ``t = 0`` and a point holding streams alone; and every branch and
    both sides of every ``min`` and ``max`` the full grid reaches: the lapse table's last
    year, the loading's argument either side of 0, the streams ending at expiry carried in
    and opened since, a stream past expiry ending out of the companion and out of the frame,
    a reinstatement out of the pipeline and out of the frame, the living-needs cap binding
    and not and the final-year bar, a commutation and three kinds of claim in a month,
    maturity, the run-off, each mode's months between premiums and a waiver entrant.

    Each core row's branches were recorded by the T2 or T3 case that compared it
    (:func:`_settle`), and a row no case has recorded is evaluated here.  With
    ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
    the core does not.
    """
    s_table = _s_table_with_variants()

    def at(p, column):
        return s_table.at[p, column]

    splices = {
        **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
        **{f"{m} mode": (lambda k, p, d, m=m: at(p, "premium_mode") == m)
           for m in ("monthly", "semiannual", "annual")},
        **{f"a guarantee of {g}": (lambda k, p, d, g=g: SHAPE[p][1] == g) for g in (24, 60)},
        **{f"class {c}": (lambda k, p, d, c=c: at(p, "rate_class") == c)
           for c in ("nonsmoker_preferred", "nonsmoker_standard", "smoker_preferred",
                     "smoker_standard")},
        **{f"the {m} module": (lambda k, p, d, m=m: bool(at(p, m)))
           for m in ("commutation", "living_needs", "wop", "reinstatement")},
        "both settlement modules": lambda k, p, d: bool(
            at(p, "commutation") and at(p, "living_needs")),
        "the waiver and 復活 together": lambda k, p, d: bool(
            at(p, "wop") and at(p, "reinstatement")),
        "a guarantee that is the term": lambda k, p, d: SHAPE[p][0] == SHAPE[p][1],
        "a guarantee longer than the term": lambda k, p, d: SHAPE[p][0] < SHAPE[p][1],
        "in the second month": lambda k, p, d: d == 1,
        "on an anniversary": lambda k, p, d: d % 12 == 0 and d < SHAPE[p][0],
        "in the last lapse row": lambda k, p, d: 47 <= d <= 49,
        "the last claim ending at expiry": lambda k, p, d: d == SHAPE[p][0] - SHAPE[p][1],
        "the first claim past expiry": lambda k, p, d: d == SHAPE[p][0] - SHAPE[p][1] + 1,
        "the companion's first row": lambda k, p, d: d == SHAPE[p][0] - SHAPE[p][1] + 2,
        "the month before the living-needs bar": lambda k, p, d: (
            bool(at(p, "living_needs")) and d == SHAPE[p][0] - 13),
        "in the living-needs bar": lambda k, p, d: (
            bool(at(p, "living_needs")) and SHAPE[p][0] - 12 <= d < SHAPE[p][0]),
        "in the last covered month": lambda k, p, d: d == SHAPE[p][0] - 1,
        "at the expiry date": lambda k, p, d: d == SHAPE[p][0],
        "in the run-off": lambda k, p, d: SHAPE[p][0] < d < FRAME[p] - 1,
        "in the frame's last month": lambda k, p, d: d == FRAME[p] - 1,
    }
    futures = {
        "issued off the anniversaries": lambda p, k: k % 12 != 0,
        "issued on them": lambda p, k: k % 12 == 0,
        "issued more than a year on": lambda p, k: k > 12,
        **{f"a guarantee of {g}": (lambda p, k, g=g: SHAPE[p][1] == g) for g in (24, 60)},
        "the waiver": lambda p, k: bool(at(p, "wop")),
        "an annual payer": lambda p, k: at(p, "premium_mode") == "annual",
        "復活": lambda p, k: bool(at(p, "reinstatement")),
        "both settlement modules": lambda p, k: bool(
            at(p, "commutation") and at(p, "living_needs")),
        "a guarantee longer than the term": lambda p, k: SHAPE[p][0] < SHAPE[p][1],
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
        assert beyond <= reached, f"the full grid alone reaches: {sorted(beyond - reached)}"


# ---------------------------------------------------------------------------
# C4's also


def test_c4_s_also_asks_every_code_in_every_month_and_raises_nothing():
    """The spec's ``c4_also``, which C4 passes from the C step on, asks each cell of a code
    at every code it takes, in every month ``t = 0 .. proj_len()`` of every committed
    point, and raises nothing (``jp_sec_support.SecSpec``).

    The full sweep reaches a cell of a code only at the codes some swept cell asks of it,
    and no formula reads the count at ``BEF_NB`` but the count itself, nor at ``AFT_DECR``
    in the last month of cover or outside it: the compiled model's count there would go
    uncompared but for the also.  So on a model just read, where nothing else has asked,
    the also asks the count at each of :data:`TIMINGS` and the claims at each of
    :data:`KINDS`, the codes the model's cells take, read here and not from the also's own
    list, in every month: S's strings at stage E (``jp_sec_support._code_of``).
    """
    assert SPEC.c4_also is _income_c4_also, SPEC.c4_also
    model = mx.read_model(model_path(SEC), name=_name("also"))
    try:
        for key in point_keys(model):
            p = projection(model, key)
            _income_c4_also(p)
            for cell, names in (("pols_if_at", TIMINGS), ("claims", KINDS)):
                asked = set(_cached_args(p.cells[cell]))
                want = {(t, _code(p, name)) for t in range(p.proj_len() + 1)
                        for name in names}
                assert want <= asked, (key, cell, sorted(want - asked)[:3])
    finally:
        model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M15 committed it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    IncomeTerm_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# IncomeTerm_JP_SEC's fingerprint, frozen from the model as M15 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: IncomeTerm_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: IncomeTerm_JP_SEC
