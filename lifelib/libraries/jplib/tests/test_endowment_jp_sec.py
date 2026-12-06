"""In-force tests for Endowment_JP_SEC: the splice, future business, counts, regeneration.

``Endowment_JP_SEC`` is ``Endowment_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M5, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1).  It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in any month of any policy year, one issued at it, or one to be issued
after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with its two count
strands, the paying one, ``policy_count``, and on the 学資 cell the waived one,
``pols_wv_init``, whose premiums the 契約者's death waived; with its 契約者貸付 and APL
balance at two instants, the anniversary on or before the valuation date and the start of
month 0; and with the basis fixed at issue, ``i_cv``, ``alpha`` and ``i_std``, its own.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Endowment_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_endowment_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's, in
  ``result_pols`` and in ``result_val`` from the anniversary on or before ``d``.  The months
  straddle the product's events (JPLIB-SEC-PLAN.md §6.4): the first anniversary, each
  staged payment and the month after it, the refund limb's last month, the end of the
  premium term, the APL's and the loan's anniversaries, and each point's last two months,
  the last a one-row frame paying maturity in month 0.  Eight variants of S's points, in a
  copy of S's table, add a 学資 point paying to maturity, ``m = n``, one with both loans,
  the dynamic surrender off 1 and at its cap, the APL's cap binding, a staged payment at
  ``k = n``, and a binding cap on each life's mortality.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to its base,
  at the longest frame ``proj_len()`` admits on each shape; and no cell a chain recurses
  through formats a refusal.
* T4, the count algebra: the two strands roll forward through new business, the
  insured's decrements, the 契約者's, surrenders and maturity; ``result_pols`` is S's
  report with the new business beside it; multiplying both strands by 2.5 multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value; and the checks, whose
  tolerances scale with the count on the books, close on ten billion policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point; each assumption table, malformed or holding a value that is not a number in its
  range, is refused before a value of it is read, and a read beyond the mortality table is
  refused naming the point; the future horizon is a Reference that bounds future business;
  a point past its cover, one the contract does not issue, one whose cover reads past the
  mortality table, one whose mid-year history the contract does not give, and one under a
  Reference off its range are refused by the frame, each just past its bound, and a history
  it accepts is the one projected; a Reference not finite is refused on every point before
  anything else the frame refuses, and a value no point refuses fails a check or changes
  no number; the edges of the interface and of each bound are accepted;
  and so is every state ``Endowment_JP_S`` reaches, on each set of inputs on which those
  states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator
  makes of ``Endowment_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; the waived strand and the balances read and not rebuilt from
  issue, the balance at another loan rate and default multiplier (UKLIB-SEC-PLAN.md K14);
  the basis the point's own (K17); expense inflation on the valuation clock; acquisition
  and the initial commission on new business, renewal commission, the premiums, the staged
  benefits and maturity on the policy clock; the claims' total in S's order on a row where
  the order shows; the caps and the floors and a NaN that reaches one; a NaN or an infinite
  input that reaches a number and a power past the largest float (M22); each check failing
  a residual that is not a number at either end of its range; the values outside cover; the
  block; an in-force extract, on which each kind of the frame's refusals names its point by
  its label; each input read out of order; the runner; the docstrings; the shared input
  tables; and what the default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes from the C step on, asks each count
  at every timing on each strand and the claims at every kind and in total, in every
  month, which the full sweep leaves partly unasked (UKLIB-SEC-PLAN.md, M15).
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changes anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, about 230 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the slower tests' other cases (``GRIDS``), as in
uklib's IP_UK_SEC module: over the committed points, the default run takes four among
which every flow and counted cell is nonzero (``CORE_POINTS``), or two where a test asks
only how a table is read (``KEYED_POINTS``), and the full grid the rest; the cold chains
run on one shape by default and on the other three with the full grid; the every-state
test takes one set of inputs on the points whose state is more than a count, at the edges
of each window, by default, and every set on every point and variant, at every
anniversary and the months either side of it, with the full grid; and so on, each test's
docstring saying which.  They are never dropped: one leg of the CI matrix sets it, and
``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_endowment_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's two models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; S as shipped, swept, is read for its own class (``TestBesideS``)
and closed as that ends.  Each splice row is released once it has been read
(``_release``), as ``run_sec.py --block`` releases its points, and so is each committed
point once the cold sweep has run (``sec_read``), each test recomputing the points it reads.
The splice's S points are swept as the cases first need them (``_swept``), so the default
run sweeps only the core's.  Each swept model is frozen out of the collector (``_freeze``),
so that the collections after it do not scan it, and a class's fixture releases its models'
points as it closes them (``_release_all``), so that their memory serves the tests after
it.

Every test keeps four rules.  Each model is read under a name of its own and closed.  No
test writes inside the library tree: every changed input goes through
``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV added beside the
models, even briefly, would fail a concurrent ``test_every_csv_beside_the_model_is_actually_read``.
No test indexes ``Projection`` by hand: the keys come from ``jp_registry.point_keys`` and
the ItemSpaces from ``jp_registry.projection``, and a generated row is found by what it is,
its kind, its S policy and its month (``_row``), so neither a renumbered table nor the C
step's positions can point a test at the wrong row.  And a timing or a kind is passed
through ``_code``, which gives the model's int Reference of its name where the model has
one, as at stage ``"EC"`` it will, and the string at stage ``"E"``; every comparison with S
passes ``jp_sec_support.codes``, ``{}`` at stage ``"E"``, and the spec's ``twin_arg_map``.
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

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import _ENDOWMENT_CODED, _endowment_c4_also

SEC, TWIN = "Endowment_JP_SEC", "Endowment_JP_S"
TABLE = "model_point_table_sec.csv"
MORT, LAPSE, SCHEDULE = "mort_table.csv", "lapse_table.csv", "benefit_schedule_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points: the 養老 anchor cell, M30, a 30-year term paying for it,
# the APL elected at no default (1); the 学資 anchor cell, a boy of 0 to 22 with a father of
# 30, premiums to 17, the staged grid and the waiver (2); the same paying once, at 18 (3);
# the same with a 契約者 mortality loading of 1.5, a waiver share of 0.9, so that the rest
# ends the contract, PH_DEATH, and a mortality factor of 1.25 (4); a girl and a mother of
# 32, the waived strand surrendering at half the rate (5); F40, 20 years, dynamic surrender
# (6); M35, 25 years paying for 15 (7); the APL at the table's default rate (8); and a
# 契約者貸付 of half the value at issue (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.4).  On every point: 1, the first month after issue;
# 11, the last month before the first anniversary; 12 and 13, the first anniversary and the
# month after, the first renewal premium and the second lapse year; 24 and 25, the third
# lapse year, the table's last; 120, a renewal anniversary deep in the term; and each
# point's own last two months, T - 2 and T - 1, the last a one-row frame paying maturity in
# month 0.  On the 学資 points: each staged payment's month and the month after it, 35 to
# 37, 71, 72, 143, 144, 179, 180, 215, 216, 239 and 240, point 3 paying at 215 alone; the
# refund limb's last month and the month after, 132 and 133, and 193 and 194 on point 3;
# the end of the premium term, 191 to 193 and 203 to 205; and 220 and 250 on point 5.  On
# the 養老 points: point 7's 払込満了, 168, 169 and 179 to 181; the APL's and the loan's
# anniversaries, 6, 18, 186 and 347 to 349 on points 8 and 9; and point 6's dynamic
# surrender at 228 and 238.  A month at or past a point's cover is left out.  T3's: issued
# one month on, which puts the policy anniversaries a month off the valuation years,
# twelve, which puts them back on, and 120, the horizon; and later, more than a year after
# the valuation date.
SPLICE_MTHS = (1, 11, 12, 13, 24, 25, 120)
_STAGED_MTHS = (35, 36, 37, 71, 72, 143, 144, 179, 180, 215, 216, 239, 240)
_PREM_END_MTHS = (191, 192, 193, 203, 204, 205)
POINT_MTHS = {2: (*_STAGED_MTHS, 132, 133, *_PREM_END_MTHS),
              3: (193, 194, *_PREM_END_MTHS, 215, 216),
              4: (*_STAGED_MTHS, 132, 133, *_PREM_END_MTHS),
              5: (*_STAGED_MTHS, 132, 133, *_PREM_END_MTHS, 220, 250),
              6: (228, 238),
              7: (168, 169, 179, 180, 181),
              8: (6, 18, 186, 347, 348, 349),
              9: (6, 18, 186, 347, 348, 349)}
END_MTHS = (2, 1)
FUTURE_MTHS = (1, 12, 120)
LATE_FUTURES = ((4, 13), (9, 5))

# Eight more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.4, *Variants*):
#
# 10, S point 2 paying to maturity, m = n = 22: its 契約者 decrement runs into the
#   maturity month;
# 11, S point 2 with both loans, the APL at the table's default rate and a 契約者貸付 of half
#   the value at issue: a balance on the 学資 cell, netted off the return of premiums;
# 12, S point 1 at a premium of ¥120,000 with dynamic surrender on: the multiplier off 1,
#   to 1.78;
# 13, S point 8 at a hundred times the default rate: the APL's advance capped at the value
#   free of the balance at anniversaries 0 and 1;
# 14, S point 3 matured at 18, its single payment falling at k = n, the maturity
#   anniversary;
# 15, S point 1 at a mortality factor of 200: the insured's cap binding from t = 324;
# 16, S point 2 at a 契約者 loading of 1,000: the 契約者's cap binding from policy month 108,
#   every paying policy waived there, a point wholly waived after it;
# 17, S point 1 at a premium of ¥60,000 with dynamic surrender on: the multiplier at its
#   cap of 3, beyond the plan's list, so that both sides of the cap are reached.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.  The waived strand's surrender multiplier stays as shipped: at a
# multiplier whose rate passes 1 the strand's bound binds, where Endowment_JP_S's
# pols_lapse leaves the rate unbounded and its roll-forward fails (JPLIB-SEC-PLAN.md §6.4,
# *S's own defects met*), a defect this model keeps.
VARIANTS = {
    10: (2, {"policy_id": "EN-JP-9010", "prem_term": 22}),
    11: (2, {"policy_id": "EN-JP-9011", "apl_default_mult": 1.0, "pol_loan_util": 0.5}),
    12: (1, {"policy_id": "EN-JP-9012", "premium_annual": 120000, "dyn_lapse": True}),
    13: (8, {"policy_id": "EN-JP-9013", "apl_default_mult": 100.0}),
    14: (3, {"policy_id": "EN-JP-9014", "policy_term": 18}),
    15: (1, {"policy_id": "EN-JP-9015", "mort_adj": 200.0}),
    16: (2, {"policy_id": "EN-JP-9016", "wv_load": 1000.0}),
    17: (1, {"policy_id": "EN-JP-9017", "premium_annual": 60000, "dyn_lapse": True}),
}
VARIANT_MTHS = {10: (191, 192, 203, 204, 251, 252, 262, 263),
                11: (1, 6, 11, 12, 13, 36, 133, 216),
                12: (12, 13, 120, 300),
                13: (1, 6, 11, 12, 13, 24),
                14: (203, 204, 205, 214, 215),
                15: (323, 324, 325, 358),
                16: (107, 108, 109, 203),
                17: (12, 120, 330)}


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


def _cover(row):
    """The months of cover from issue of an S row: Endowment_JP_S's proj_len(), on its
    columns, ``12 n``."""
    return 12 * int(row["policy_term"])


COVER = {p: _cover(row) for p, row in _s_table_with_variants().iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for: the
# fewest among which the core-reach test finds every property and branch the full grid
# reaches.  The rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor cell in its second month",
    ("derived", 1, 12): "the first anniversary: a premium at t = 0, lapse year 2",
    ("derived", 1, 359): "the anchor cell's maturity month, a one-row frame",
    ("derived", 2, 35): "a staged payment at t = 0",
    ("derived", 4, 132): "the refund limb's last month, the 契約者 ending the contract",
    ("derived", 4, 204): "払込満了 on the 学資 cell at t = 0, the waived strand carried",
    ("derived", 5, 250): "the waived strand surrendering at half the rate",
    ("derived", 3, 193): "the single payment's point at its refund limb's last month",
    ("derived", 6, 228): "dynamic surrender at its floor of 1",
    ("derived", 7, 179): "the 養老 cell's last premium month, 払込満了 at t = 1",
    ("derived", 8, 186): "the APL mid-year, the year's advance carried",
    ("derived", 9, 1): "the loan in its second month, the surrender floored at 0",
    ("derived", 9, 186): "the loan mid-year",
    ("derived", 10, 262): "m = n: the 契約者's decrement in the maturity year",
    ("derived", 11, 13): "both loans on the 学資 cell",
    ("derived", 12, 120): "the dynamic multiplier between 1 and its cap",
    ("derived", 13, 12): "the APL's advance capped at t = 0",
    ("derived", 14, 215): "a staged payment at k = n, beside maturity, at t = 0",
    ("derived", 15, 324): "the insured's mortality at its cap",
    ("derived", 16, 108): "the 契約者's mortality at its cap at t = 0",
    ("derived", 16, 109): "a point wholly waived, policy_count 0",
    ("derived", 17, 120): "the dynamic multiplier at its cap",
}
CORE_FUTURES = {
    (1, 12): "issued a year on, its anniversaries on the valuation years",
    (2, 1): "the 学資 cell issued a month on, its anniversaries a month off them",
    (8, 120): "the APL point at the horizon",
    (13, 1): "a default rate of 1, the APL's at issue",
    (17, 1): "dynamic surrender past cover, where only its guard makes the multiplier 1",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The tests that run over every committed point run the core's by default and the rest on
# the full grid (GRIDS), as uklib's IP_UK_SEC does: the 学資 point with the 契約者 ending the
# contract at 100, its waived strand carried, its staged payments, maturity and the end of
# its premiums in the frame; the APL point mid-year at 186; the loan point at 126; and the
# 学資 anchor cell issued 13 months on, each by what it is, among which every flow and every
# counted cell is nonzero (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 4, 100), ("derived", 8, 186), ("derived", 9, 126),
             ("future", 2, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]
FULL_GRID = [pytest.param("full", id="full", marks=FULL_ONLY)]

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input Endowment reads on the valuation clock (D7): S
# inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses of
# a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# The clock itself is then asserted on its own, at the shipped rate.  There is no scenario
# table and no mortality improvement, so no input table moves with d, and every module
# that ships off is on in the points and variants that switch it on; no Reference ships
# off.  i_loan applies from the valuation date in SEC and from issue in S, so the splice
# leaves it as shipped in both, the same rate before and after d, and the history tests
# change it at the valuation date.
SPLICED_REFS = {"inflation_rate": 0.0}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  result_val starts at the anniversary on or before the valuation
# date, where S's starts at issue: it is compared from that anniversary on (_compare).
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "result_val"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The balance keyed by an anniversary, which carries state: a row restated at month d
# carries it from d0 = d // 12, the anniversary on or before d, and reads no anniversary
# before it.  So a comparison with S skips S's keys before d0 (_splice_map).
ANNIV_STATE = frozenset({"loan_pp"})

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "maint_expenses", "expenses", "net_cf",
                             "result_cf", "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_pol_val_roll_fwd_resid",
                       "check_pol_val_terminal_resid", "check_surr_charge_resid",
                       "check_staged_value_resid", "check_net_cf_resid"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "mort_rate_ph", "mort_rate_ph_mth",
                   "lapse_rate_base", "dyn_lapse_factor", "lapse_rate", "lapse_rate_mth",
                   "default_rate")

# The cells that scale with the count: both strands and everything they weight.  Every
# other cell is a per-policy amount, a balance, a value, a rate, a clock or a flag, and
# must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_wv_init", "pols_if_init", "pols_new_biz", "pols_if",
    "pols_if_pay", "pols_wv", "pols_if_pay_at", "pols_wv_at", "pols_if_at", "pols_death",
    "pols_ph_decr", "pols_waived", "pols_ph_term", "pols_surv", "pols_lapse",
    "pols_maturity", "premiums", "claims", "claim_expenses", "maint_expenses",
    "acq_expenses", "expenses", "commissions", "net_cf", "check_pols_roll_fwd_resid",
    "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the two
# strands, the month's decrements, then S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_if_pay", "pols_wv", "pols_death",
               "pols_ph_decr", "pols_waived", "pols_ph_term", "pols_surv", "pols_lapse",
               "pols_maturity", "mort_rate", "mort_rate_mth", "mort_rate_ph",
               "mort_rate_ph_mth", "lapse_rate", "lapse_rate_mth"]
RATES = RESULT_POLS[11:]

# The six checks, in the model's order.
CHECKS = ("check_pols_roll_fwd", "check_pol_val_roll_fwd", "check_pol_val_terminal",
          "check_surr_charge", "check_staged_value", "check_net_cf")

# S's three timings and BEF_NB, the one running in force adds; the kinds, in result_cf's
# order; and the cells of a timing, the paying strand's, the waived strand's and their
# total.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DEATH", "STAGED", "MATURITY", "LAPSE", "PH_DEATH")
COUNT_CELLS = ("pols_if_at", "pols_if_pay_at", "pols_wv_at")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have, no advance.  The type is part of the value: a count is a float in every branch and
# a flag a bool, because the C step types a cell by the values it returns
# (USLIB-SEC-PLAN.md F3).  The guard test also calls each of COUNT_CELLS at each timing,
# and claims at each kind and at none, all 0.0.  The strands and their total are 0 before
# issue and the survivors of the maturity month, 0, at t = proj_len().
OUTSIDE_COVER = {
    "is_active": False, "mort_rate": 0.0, "mort_rate_mth": 0.0, "mort_rate_ph": 0.0,
    "mort_rate_ph_mth": 0.0, "lapse_rate_base": 0.0, "dyn_lapse_factor": 1.0,
    "lapse_rate": 0.0, "lapse_rate_mth": 0.0, "default_rate": 0.0, "death_ben_pp": 0.0,
    "apl_advance_pp": 0.0, "pols_new_biz": 0.0, "pols_if": 0.0, "pols_if_pay": 0.0,
    "pols_wv": 0.0, "pols_death": 0.0, "pols_ph_decr": 0.0, "pols_waived": 0.0,
    "pols_ph_term": 0.0, "pols_surv": 0.0, "pols_lapse": 0.0, "pols_maturity": 0.0,
    "premiums": 0.0, "claim_expenses": 0.0, "maint_expenses": 0.0, "acq_expenses": 0.0,
    "expenses": 0.0, "commissions": 0.0, "net_cf": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract, each an attained age or a policy year the policy does not have there.  The
# reads that guard themselves are held by their values in OUTSIDE_COVER.
IN_COVER_ONLY = ("duration", "policy_year", "age", "age_ph")

# The basis fixed at issue and the opening state, in the table's order, and the cells
# running in force adds to Endowment_JP_S's, each of which the symbol map must name.
BASIS = ("i_cv", "alpha", "i_std")
STATE = ("pols_wv_init", "loan_pp_prev_anniv_init", "loan_pp_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "duration_init",
             "anniv_first", "t_entry", "end_mth", "maturity_mth", "is_active",
             "pols_new_biz", "loan_active", "default_rate_py", "apl_advance_py", *BASIS,
             *STATE)

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached: the committed points'
# sweep runs a few dozen cells deep, the anniversary loops and the value's age loops
# included, and passes under this limit.  A backward recursion over the frame, through
# t + 1, opens a chain as long as the frame, past this limit on the 18 committed frames
# longer than 80 months, the longest 360.
CALL_DEPTH = 80

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The rules test
# admits no other.
LOOK_AHEAD = frozenset()

# The cells of the 契約者 life, which raise on the endowment cell, as Endowment_JP_S's do:
# there is no second life there, and reading one is an error, not a missing value
# (ph_sex's docstring).  The full sweep calls every cell, so the rules test sets these
# calls apart, by cell and by their whole message, on the endowment cell alone.
NO_SECOND_LIFE = frozenset({"ph_sex", "ph_issue_age", "age_ph"})
NO_SECOND_LIFE_RAISES = "ValueError: the endowment cell has no 契約者 life"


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


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`).

    A fixture does this as it closes its model, so that each point's caches are freed as
    the last reference to them goes, though they are frozen (:func:`_freeze`) and though
    pytest still holds the model while the fixture's teardown runs: closing alone leaves
    them for a collection that the freeze defers to the module's end.
    """
    for key in point_keys(model):
        if key in model.Projection.itemspaces:
            _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector.

    Each fixture that sweeps a model calls this once its sweep is done, and the splice's
    S once more for each point it sweeps (:func:`_swept`), as uslib's ULSG_US_SEC module
    does, so that the collections after it no longer scan the objects a swept model
    holds.  The collection first means no garbage is frozen with them, and nothing released
    before it stays held.  :func:`_collector` undoes the freezes as the module ends; a
    fixture that closes its models before then releases their points first
    (:func:`_release_all`).
    """
    gc.collect()
    gc.freeze()


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the 学資 point at 100, which reads the schedule and both lives'
# rates, and the point issued 13 months on, whose duration_mth is below 0.  The full grid
# compares the rest.
KEYED_POINTS = CORE_POINTS[0], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """Endowment_JP_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits)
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


def _refused_exactly(call, message):
    """``call()`` raises ``ValueError`` with ``message`` and nothing more, its whole line.

    For a message that ends in a number a refusal prints as the model holds it, a bound as
    an int: :func:`_refused` would pass "75.0" where "75" is meant, and "75" where "750"
    is printed.
    """
    with pytest.raises(Exception) as excinfo:
        call()
    assert _raised(excinfo.value) == f"ValueError: {message}", str(excinfo.value)


def _raised(err):
    """The line that names an error: modelx's ``FormulaError`` puts it second."""
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}"


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the cells of a
    timing more.

    :func:`jp_sec_support.sweep` reaches ``Endowment_JP_S``'s counts at the timings no
    formula reads nowhere: each strand and their total at ``BEF_DECR`` and ``AFT_DECR``,
    and the total at ``BEF_LAPSE``; a cell S never evaluates is compared nowhere.  They are
    evaluated here, at S's three timings over the frame, so the splice and the future
    comparison see them too.  The scaling test runs it on SEC's points, whose timings are
    int codes from the C step on (:func:`_code`).
    """
    sweep(proj)
    for t in range(proj.proj_len()):
        for timing in TIMINGS[1:]:
            for cell in COUNT_CELLS:
                proj.cells[cell](t, _code(proj, timing))


def _splice_map(s_proj, month):
    """The ``arg_map`` that compares a row restated at S month ``month`` with S, on S's
    keys of the anniversary-keyed balance from the valuation date on.

    The row carries its balance from ``d0 = month // 12``, the anniversary on or before
    the valuation date, so S's keys of :data:`ANNIV_STATE` before ``d0`` are skipped, a
    history the row does not carry.  On a twin or a future row ``month`` is 0 or less and
    nothing is skipped.  Every other key passes, through the spec's ``twin_arg_map``.
    """
    d0 = max(month, 0) // 12

    def mapped(name, args):
        if name in ANNIV_STATE and args[0] < d0:
            return None
        return args if SPEC.twin_arg_map is None else SPEC.twin_arg_map(name, args)
    return mapped


def _mismatches(s_proj, sec_proj, *, arg_map=None, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`jp_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    spec's ``twin_arg_map``, ``None`` at stage ``"E"``, or ``arg_map``, which goes through
    it (:func:`_splice_map`).  Every comparison of a row with S goes through here, so each
    takes the C step's codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record --
    M14*, *Carried into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=SPEC.twin_arg_map if arg_map is None else arg_map,
                           **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in three passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock, the balance from the row's
    own anniversary on (:func:`_splice_map`).  Both to 1e-9 relative with no absolute
    floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11).  Then the cells of
    :data:`RESIDUALS` alone, at the floor of 1e-9: their exact value is 0.  Then the cell a
    restated row holds otherwise than S, by design: ``result_val``, from the anniversary on
    or before the valuation date, S's rows from it on, to 1e-9, and no anniversary before
    it.  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    amap = _splice_map(s_proj, month)
    found += _mismatches(s_proj, sec_proj, arg_map=amap, t_offset=month,
                         exempt=exempt | RESIDUALS, atol=0.0)
    found += _mismatches(s_proj, sec_proj, arg_map=amap, t_offset=month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    if "result_val" in exempt:
        d0 = sec_proj.duration_init()
        theirs, mine = s_proj.result_val().loc[d0:], sec_proj.result_val()
        if list(mine.index) != list(theirs.index):
            found.append(f"result_val's anniversaries: SEC {mine.index[0]} to "
                         f"{mine.index[-1]}, where S's from d0 run {theirs.index[0]} to "
                         f"{theirs.index[-1]}")
        found += [f"result_val: {line}" for line in frame_mismatches(theirs, mine,
                                                                     atol=0.0)]
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 1% expense inflation runs from issue in S and from the
    valuation date here (D7), so :data:`INFLATED`'s two columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute floor
    but on the residuals.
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


@pytest.fixture(scope="module", autouse=True)
def _collector():
    """Undo, as the module ends, the freezes its module fixtures made (:func:`_freeze`).

    Set up before every other fixture of the module, it is torn down after them all, once
    every model the module read is closed, and then returns what was frozen to the
    collector and collects it, so that nothing frozen here outlives the module.
    """
    yield
    gc.unfreeze()
    gc.collect()


@pytest.fixture(scope="module")
def sec_read():
    """Endowment_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(300)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2).  Then every point is released (:func:`_release`), so that its caches
    serve the fixtures and tests after it, and each test recomputes the points it reads;
    the model is frozen out of the collector (:func:`_freeze`).  Returns ``(model,
    record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(300)": first.duration_mth(300),
              "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    del first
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
    for key in point_keys(model):
        _release(model, key)
    _freeze()
    yield model, record
    _release_all(model)
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Endowment_JP_SEC read in place, as committed, once swept cold (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Endowment_JP_S read in place, as committed, with every point a committed row
    continues swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it, the committed rows comparing every cell of the points they continue;
    the other points' reports are computed as a test asks for them.  It is frozen out of
    the collector once swept (:func:`_freeze`).  Scoped to :class:`TestBesideS`, which
    holds every test that reads it, so that S is closed as the class ends, its points
    released first (:func:`_release_all`), and its memory serves the tests after it.
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    table = _committed()
    continued = set(table.loc[table["row_kind"] != "twin", "source_policy_id"])
    try:
        for point_id, policy in model.Data.model_point_table()["policy_id"].items():
            if policy in continued:
                _sweep_s(_point(model, point_id))
        _freeze()
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table of its own, built by
    the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), out of this S model, so each
    row opens with the state of the very run it is compared with.  No input table moves
    with ``d``: Endowment's one valuation-clock input is the ``inflation_rate`` Reference.
    Each S point is swept by the first case that compares a row of it (:func:`_swept`),
    and stays swept, frozen out of the collector, so the default run sweeps only the points
    its core reads; each SEC row is projected by the case that compares it and released
    once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed before the committed model is swept, their points released first
    (:func:`_release_all`).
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
    assert companions == {}
    sec = mx.read_model(_sec_inputs(root / "sec", table), name=_name("sec_spliced"))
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
    :data:`LOOK_AHEAD`'s, which is empty; and every call the full sweep found raising, but
    a call of :data:`NO_SECOND_LIFE` on the endowment cell refused as it is meant to be.
    A precedent is a call's as modelx's dependency graph records it.
    """
    sweep(proj)
    meant = proj.cell() == "endowment"
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()
              if not (meant and name in NO_SECOND_LIFE and text == NO_SECOND_LIFE_RAISES)]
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


def _claim(x, t, kind):
    """Row ``x``'s claims of ``kind`` in month ``t``, the kind passed by :func:`_code`."""
    return x.claims(t, _code(x, kind))


def _advance_room(x, k):
    """The value at anniversary ``k + 1`` free of the balance at ``k``, the APL's cap on
    the advance at ``k``: ``max(CV(k + 1) - L(k), 0)``."""
    return max(x.cv_pp(k + 1) - x.loan_pp(k), 0.0)


def _anniv(x, t):
    """Whether month ``t`` of row ``x`` opens a policy year inside cover."""
    return x.is_active(t) and x.duration_mth(t) % 12 == 0


def _advancing(x, t):
    """Whether row ``x`` makes an APL advance at month ``t``, an anniversary before 払込満了
    on a point that can hold a balance."""
    return (x.loan_active() and _anniv(x, t)
            and x.duration_mth(t) < x.prem_period_months())


def _waived_surrender(x, t):
    """Whether the waived strand surrenders in month ``t`` of row ``x``: in force, at a
    multiplier above 0, in a month before maturity, at a rate above 0."""
    return (x.is_active(t) and x.pols_wv(t) > 0.0 and x.wv_lapse_mult() > 0.0
            and x.duration_mth(t) < x.maturity_mth() and x.lapse_rate_mth(t) > 0.0)


def _refund(x, t):
    """The 学資 cell's return of premiums in month ``t`` of row ``x``, the limb its death
    benefit floors at the value."""
    u, k = x.duration_mth(t) + 1, x.duration(t)
    return x.prem_cum_pp_m(u) - x.sum_assured() * x.benefit_pct_cum(k) - x.loan_pp(k)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use, a
# waived strand carried and a point wholly waived, a balance carried and an APL advance
# made in the year under way, and each anniversary event made at t = 0: a premium, an
# advance, a staged payment, 払込満了 and maturity.  Later in the frame, every branch and
# both sides of every min and max the full grid reaches: the lapse table's last year,
# premiums and the months between them and past them, each kind of claim, a policy waived
# and the waived strand surrendering, the 契約者's decrement in the maturity year, the 学資
# death benefit's two limbs, a balance netted off a death, the APL's advance capped and
# not, its default rate at 1 and below it, a surrender at a value floored at 0 and one
# floored at 0 by the balance, the dynamic multiplier at 1, between 1 and its cap and at
# its cap, and the cap on each life's mortality.  The death benefit's floor at 0 binds on
# no row of the grid, at the shipped loan rate: there no balance passes the sum assured on
# the 養老 cell, and on the 学資 cell no value limb falls below 0.  It binds at the 約款's
# ceiling, where S's balance, tested against no value, passes the sum assured on variant
# 13 (test_a_death_benefit_is_floored_where_the_balance_passes_the_sum_assured).  Nor
# does the waived strand's surrender bound, which binds only at a multiplier whose rate
# passes 1, where S's pols_lapse fails its roll-forward (VARIANTS).
AT_VALUATION = {
    "a waived strand carried": lambda x: x.pols_wv_init() > 0.0,
    "a point wholly waived": lambda x: (
        x.policy_count() == 0.0 and x.pols_wv_init() > 0.0),
    "a balance carried": lambda x: x.loan_pp_init() > 0.0,
    "an APL advance in the year under way, carried": lambda x: (
        x.loan_pp_init() > x.loan_pp_prev_anniv_init()),
    "a premium at t = 0": lambda x: x.duration_mth_init() > 0 and x.premiums(0) > 0.0,
    "an APL advance at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.apl_advance_pp(0) > 0.0),
    "a staged payment at t = 0": lambda x: (
        x.duration_mth_init() > 0 and _claim(x, 0, "STAGED") > 0.0),
    "払込満了 at t = 0": lambda x: (
        x.prem_term() < x.policy_term()
        and x.duration_mth_init() == x.prem_period_months()),
    "maturity at t = 0": lambda x: (
        x.duration_mth_init() > 0 and _claim(x, 0, "MATURITY") > 0.0),
}
IN_FRAME = {
    "inside the lapse table": lambda x, t: (
        x.is_active(t) and x.policy_year(t) <= x.data.lapse_last_year()),
    "past the lapse table's last year": lambda x, t: (
        x.is_active(t) and x.policy_year(t) > x.data.lapse_last_year()),
    "a premium due": lambda x, t: x.premiums(t) > 0.0,
    "between annual premiums": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) < x.prem_period_months()
        and x.duration_mth(t) % 12 != 0),
    "past the premium term": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) >= x.prem_period_months()),
    "a death": lambda x, t: _claim(x, t, "DEATH") > 0.0,
    "a staged payment": lambda x, t: _claim(x, t, "STAGED") > 0.0,
    "maturity": lambda x, t: _claim(x, t, "MATURITY") > 0.0,
    "a surrender": lambda x, t: _claim(x, t, "LAPSE") > 0.0,
    "the 契約者 ending the contract": lambda x, t: _claim(x, t, "PH_DEATH") > 0.0,
    "a policy waived": lambda x, t: x.pols_waived(t) > 0.0,
    "the waived strand surrendering": _waived_surrender,
    "the 契約者's decrement in the maturity year": lambda x, t: (
        x.is_active(t) and x.waiver() and x.policy_year(t) == x.policy_term()
        and x.pols_ph_decr(t) > 0.0),
    "the 学資 death benefit's refund limb": lambda x, t: (
        x.cell() == "education" and x.pols_death(t) > 0.0
        and _refund(x, t) > x.pol_val_pre_at_m(x.duration_mth(t) + 1)),
    "the 学資 death benefit's value limb": lambda x, t: (
        x.cell() == "education" and x.pols_death(t) > 0.0
        and _refund(x, t) < x.pol_val_pre_at_m(x.duration_mth(t) + 1)),
    "a balance netted off a death": lambda x, t: (
        x.pols_death(t) > 0.0 and x.loan_pp(x.duration(t)) > 0.0),
    "an APL advance": lambda x, t: x.apl_advance_pp(t) > 0.0,
    "the APL's advance capped": lambda x, t: (
        _advancing(x, t) and x.premium_pp() * x.default_rate_py(x.duration(t))
        > _advance_room(x, x.duration(t))),
    "the APL's advance within its cap": lambda x, t: (
        _advancing(x, t) and 0.0 < x.premium_pp() * x.default_rate_py(x.duration(t))
        < _advance_room(x, x.duration(t))),
    "a default rate of 1": lambda x, t: (
        _advancing(x, t) and x.default_rate_py(x.duration(t)) == 1.0),
    "a default rate below 1": lambda x, t: (
        _advancing(x, t) and 0.0 < x.default_rate_py(x.duration(t)) < 1.0),
    "a surrender at a value floored at 0": lambda x, t: (
        x.pols_lapse(t) > 0.0 and x.pol_val_at_m(x.duration_mth(t) + 1)
        < x.surr_charge_at_m(x.duration_mth(t) + 1)),
    "a surrender floored at 0 by the balance": lambda x, t: (
        x.pols_lapse(t) > 0.0 and 0.0 < x.cv_at_m(x.duration_mth(t) + 1)
        < x.loan_pp(x.duration(t))),
    "the dynamic multiplier at 1": lambda x, t: (
        x.dyn_lapse() and x.is_active(t) and x.dyn_lapse_factor(t) == 1.0),
    "the dynamic multiplier between 1 and its cap": lambda x, t: (
        1.0 < x.dyn_lapse_factor(t) < x.dyn_lapse_cap),
    "the dynamic multiplier at its cap": lambda x, t: (
        x.dyn_lapse() and x.is_active(t) and x.dyn_lapse_factor(t) == x.dyn_lapse_cap),
    "the insured's mortality at its cap": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) == 1.0),
    "the 契約者's mortality at its cap": lambda x, t: (
        x.is_active(t) and x.waiver() and x.mort_rate_ph(t) == 1.0),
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


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, each of :data:`COUNT_CELLS` at each timing, and
    ``claims`` at each kind and its total, in every month before issue and at ``t =
    proj_len()``, the first month after cover, which the count's look-ahead reads, against
    :data:`OUTSIDE_COVER`, the counts 0.0 there; and a kind of claim the model does not
    know refused there as in cover.  Then whether any of :data:`IN_COVER_ONLY` was
    evaluated at a month outside cover on the way, and whether the mortality table was
    read at an age the policy does not reach, which only a fresh ItemSpace can say.  A cell
    that raises is reported as a fault too, so the scan goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")

    end = p.proj_len()
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(cell, (t, _code(p, timing)), 0.0) for cell in COUNT_CELLS
                  for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t, None), 0.0)]
        for name, args, want in calls:
            ask(name, args, want)
        try:
            got = p.cells["claims"](t, "ANNUITY")
        except Exception as err:            # the refusal, checked by its text
            if "invalid kind" not in str(err):
                faults.append(f"{where}: claims({t}, 'ANNUITY') raised {_raised(err)}")
        else:
            faults.append(f"{where}: claims({t}, 'ANNUITY') = {got!r}, not refused")
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY if name in p.cells}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    x, n = p.issue_age(), p.policy_term()
    ages = {(p.sex(), z) for z in range(x, x + n)}
    if p.waiver():
        y, m = p.ph_issue_age(), p.prem_term()
        ages |= {(p.ph_sex(), z) for z in range(y, y + m)}
    stray = sorted(key for key in p.cells["mort_rate_at_age"].keys()
                   if tuple(key) not in ages)
    if stray:
        faults.append(f"{where}: mort_table.csv read off the cover's ages: {stray[:5]}")
    return faults


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block and the core's reach."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, spliced, splice_records, kind,
                                                          s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a strand or a balance the
        SEC row did not carry, or carried from the wrong instant, would make SEC part from S
        here, and nowhere else, because on a point issued at ``t = 0`` the two clocks
        coincide and the opening state is the issue value.  For the same reason it is the
        test that catches a policy month passed as ``t`` (R1a).  The frame comparisons read
        SEC row ``t`` against S row ``t + d`` in every column of ``result_cf`` and every
        column of ``result_pols`` both reports hold, and fail frames that end apart.  The
        cell comparison then evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every
        argument S cached inside its own frame from month ``d`` on, moved onto SEC's clock:
        each strand and their total at every timing, the balance at every anniversary from
        the row's own, the values, the staged grid and the claims of each kind among them
        (:func:`_splice_map`).  Each compares to 1e-9 relative with no absolute floor, but
        the residuals, which keep the floor of 1e-9 (:func:`_compare`).  Then
        ``result_val`` from the anniversary on or before ``d``.  An S cell this model lacked
        would fail it.  The row is then recorded for the rules test and released
        (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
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
    def test_future_new_business_is_the_s_projection_k_months_on(self, spliced, splice_records,
                                                                 s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at maturity, in ``result_cf``
        and in every column of ``result_pols`` S's has, and every cell of S's but
        :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame, moved
        ``k`` later, the anniversary-keyed cells at S's own anniversaries, the policy's.
        Each compares as the splice compares, with no absolute floor but on the residuals
        (:func:`_compare`).  Before issue every column of ``result_cf`` and ``result_pols``
        is an exact zero, and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A count recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in both reports.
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
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2 on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(self, spliced,
                                                                            splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it, as ``Endowment_JP_S``'s loan base, which
          passed a policy month as ``t``, would.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`): every read ahead is of a
          closed form keyed by an anniversary or an elapsed month, which no month-keyed
          state reaches.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.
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

    # ---------------------------------------------------------------------------
    # What else reads the splice: the guards on its future rows, the block and the core's
    # reach

    @pytest.mark.parametrize("grid", GRIDS)
    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced, grid):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the strands and their total are 0.0 before issue and the
        survivors at ``t = proj_len()``, which maturity makes 0.0, as ``Endowment_JP_S``'s
        ``pols_if(proj_len())`` is.  So afterwards none of :data:`IN_COVER_ONLY` may hold a
        value from outside cover, and the mortality table has been read at no age the
        policy's lives do not reach: ``is_active``'s docstring promises that outside cover
        no count evaluates a rate, and no table is read at an attained age or a policy year
        the policy does not have.

        The committed table's one point issued after the valuation date is the 学資 anchor
        cell, so the same scan runs on the splice's future rows, the core's or, with
        ``JPLIB_SEC_FULL=1``, all of them: the 養老 cell, the APL, the loan and dynamic
        surrender at the horizon among them.  Each row is made afresh first and released
        after.  The default run scans :data:`CORE_POINTS` and the future rows, and the full
        grid the other committed points.

        Several of these guards change no number the frame shows: once the counts are zero
        outside cover, every cash flow is too, and an unguarded value multiplies a zero
        count.  They are held here because they are what the docstrings promise a caller,
        and because the C step needs them: a table read at an age or a policy year the
        policy does not have would wrap round in a compiled model rather than fail
        (USLIB-SEC-PLAN.md F4, R1).
        """
        faults = []
        model = mx.read_model(model_path(SEC), name=_name("cover"))
        try:
            table = model.Data.model_point_table()
            for key, point_id in zip(point_keys(model), table.index):
                if _on_grid(grid, point_id):
                    faults += _outside_cover_faults(projection(model, key),
                                                    f"point {point_id}")
        finally:
            model.close()
        if grid == "full":
            assert not faults, (
                f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))
            return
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
            f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..371 and equal S's frame
        added to itself moved 12 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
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
        assert list(block.index) == list(range(372))
        assert frame_mismatches(expected, block) == []

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both cells, both
        sexes, a premium term shorter than the cover and one to maturity, each schedule,
        each module and the two loans together, each loading of the two lives, the waiver's
        share below 1 and the waived strand's own surrender; and each kind of valuation
        month: the second month, an anniversary, mid-year, the month before an anniversary,
        the premium term's last month, 払込満了 itself and after it, the maturity year and
        the maturity month.  And of some core future case: issued off the valuation
        anniversaries and on them, more than a year on, each cell, the APL and the horizon.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, each anniversary event at ``t = 0``; and every branch and both sides of every
        ``min`` and ``max`` the full grid reaches.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        def prem_end(p):
            return 12 * int(at(p, "prem_term"))

        def module(p, name):
            return {"apl": bool(at(p, "apl_elected")) and at(p, "apl_default_mult") > 0,
                    "loan": at(p, "pol_loan_util") > 0,
                    "dynamic": bool(at(p, "dyn_lapse")),
                    "waiver": bool(at(p, "waiver"))}[name]

        modules = ("apl", "loan", "dynamic", "waiver")
        splices = {
            **{f"the {c} cell": (lambda k, p, d, c=c: at(p, "cell") == c)
               for c in ("endowment", "education")},
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "a premium term shorter than the cover": lambda k, p, d: (
                at(p, "prem_term") < at(p, "policy_term")),
            "premiums to maturity": lambda k, p, d: at(p, "prem_term") == at(p, "policy_term"),
            **{f"the schedule {sid}": (lambda k, p, d, sid=sid: at(p, "schedule_id") == sid)
               for sid in ("staged_0_1", "single_18")},
            **{f"the {m} module": (lambda k, p, d, m=m: module(p, m)) for m in modules},
            "both loans": lambda k, p, d: module(p, "apl") and module(p, "loan"),
            "a mortality factor": lambda k, p, d: at(p, "mort_adj") != 1.0,
            "a 契約者 loading": lambda k, p, d: module(p, "waiver") and at(p, "wv_load") != 1.0,
            "a waiver share below 1": lambda k, p, d: (
                module(p, "waiver") and at(p, "wv_frac") < 1.0),
            "the waived strand's own surrender": lambda k, p, d: (
                module(p, "waiver") and at(p, "wv_lapse_mult") != 1.0),
            "in the second month": lambda k, p, d: d == 1,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "mid-year": lambda k, p, d: d % 12 != 0,
            "in the month before an anniversary": lambda k, p, d: (d + 1) % 12 == 0,
            "in the premium term's last month": lambda k, p, d: d == prem_end(p) - 1,
            "at 払込満了": lambda k, p, d: d == prem_end(p) < COVER[p],
            "after 払込満了": lambda k, p, d: d > prem_end(p),
            "in the maturity year": lambda k, p, d: d >= COVER[p] - 12,
            "in the maturity month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"the {c} cell": (lambda p, k, c=c: at(p, "cell") == c)
               for c in ("endowment", "education")},
            "the APL": lambda p, k: module(p, "apl"),
            "at the horizon": lambda p, k: k == 120,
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


class _Asked:
    """A stand-in for a point, which records what :func:`_endowment_c4_also` asks of each
    cell, the arguments of each call; its References and its frame are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in proj.cells}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


@pytest.mark.parametrize("grid", GRIDS)
def test_c4_s_also_asks_every_code_in_every_month_and_raises_nothing(grid):
    """The spec's ``c4_also``, which C4 passes from the C step on, asks each cell of a code
    at every code it takes, in every month ``t = 0 .. proj_len()`` of every committed
    point, and the claims' total, and raises nothing (``jp_sec_support.SecSpec``).

    The full sweep reaches a cell of a code only at the codes some swept cell asks of it,
    and no formula reads a count at ``BEF_DECR`` or ``AFT_DECR``, nor the total at
    ``BEF_LAPSE``: the compiled model's counts there would go uncompared but for the also.
    The cells of a code are read from the space, each of a month and a timing or a kind,
    and must be :data:`COUNT_CELLS` and the claims; on each point each takes, in its first
    month on the books, exactly those of :data:`TIMINGS` or of :data:`KINDS` it does not
    refuse, the codes read here and not from the also's own list: S's strings at stage E
    (``jp_sec_support._code_of``).  Then the also is run on the point, and raises nothing,
    and on a stand-in of it (:class:`_Asked`), which records what the also itself asks: a
    cache would hold a code one cell asks of another, ``pols_if_at`` at ``AFT_DECR``
    asking each strand's, so that a code dropped from the also would still be found there.
    The also must ask each cell of a code at every code it takes, and the claims at none,
    their total, in every month, and nothing else.  The default run takes
    :data:`CORE_POINTS`, and the full grid the other committed points.
    """
    assert SPEC.c4_also is _endowment_c4_also, SPEC.c4_also
    assert set(_ENDOWMENT_CODED) == {*COUNT_CELLS, "claims"}
    model = mx.read_model(model_path(SEC), name=_name("also"))
    try:
        labels = model.Data.model_point_table().index
        for key, label in zip(point_keys(model), labels):
            if not _on_grid(grid, label):
                continue
            p = projection(model, key)
            coded = {name: cells.parameters[1] for name, cells in p.cells.items()
                     if tuple(cells.parameters[:1]) == ("t",) and len(cells.parameters) == 2
                     and cells.parameters[1] in ("timing", "kind")}
            assert coded == {**dict.fromkeys(COUNT_CELLS, "timing"), "claims": "kind"}, coded
            taken = {}
            for cell, parameter in coded.items():
                taken[cell] = set()
                for name in (*TIMINGS, *KINDS):
                    try:
                        p.cells[cell](p.t_entry(), _code(p, name))
                    except Exception as err:        # a code the cell does not take
                        assert _raised(err) == f"ValueError: invalid {parameter}", (
                            label, cell, name, _raised(err))
                        continue
                    taken[cell].add(name)
            assert taken == {**dict.fromkeys(COUNT_CELLS, set(TIMINGS)),
                             "claims": set(KINDS)}, (label, taken)
            _endowment_c4_also(p)
            stand_in = _Asked(p)
            _endowment_c4_also(stand_in)
            months = range(p.proj_len() + 1)
            want = {cell: {(t, _code(p, name)) for t in months for name in names}
                    for cell, names in taken.items()}
            want["claims"] |= {(t,) for t in months}
            assert stand_in.asked == want, (label, {
                cell: sorted(stand_in.asked.get(cell, set()) ^ want.get(cell, set()))[:3]
                for cell in {*want, *stand_in.asked}
                if stand_in.asked.get(cell) != want.get(cell)})
            _release(model, key)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# D3's closed-form clock, and R2's and D5's chains on the committed points


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(300)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 301 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, and so do the annual loops and the value's age loops.  A backward
      recursion over the frame, through ``t + 1``, opens a chain as long as the frame,
      which a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(300)"] == 300
    assert record["keys"] == [300]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# its base (D5): the cells above the chain and those below it, the first month's rates,
# the value's age loops and Data's first reads of its tables.  Measured at M5 on a model
# just read, at the longest frame proj_len() admits on each shape (_longest_rows): a cold
# net_cf in the last month runs 9 cells beyond its chain, 728 deep at t = 839 on the 養老
# row issued 120 months on, the count before new business 7, each strand 5 and each strand
# before new business 6; the balance, one cell a year from the last anniversary back to
# anniv_first(), 8 on the 養老 cell and 9 on the 学資 one.  Endowment_JP_S's cold net_cf
# runs 1,085 deep on a 30-year point and 2,165 on the 60-year one, each strand three cells
# a month (JPLIB-SEC-PLAN.md §6.4).  Any chain of two cells a month runs a frame's length
# beyond.
CHAIN_OVERHEAD = 12

# The longest frame proj_len() admits on each cell (JPLIB-SEC-PLAN.md §4, *Decided at the
# reviews of M10, M4 and Term's pool*): on the 養老 cell term_y_max, 60 years [S4], from
# issue_age_min, 6, 720 months from issue, which reads ages 6 to 65, past the shipped
# mortality table's 60, and so is read on the table carried on (_extended), as proj_len()
# admits any cover a table prices; on the 学資 cell a child of 0 to the latest maturity age
# the contract writes, 22, 264 months.  Each issued 120 months on, the shipped
# future_horizon_mth, adds 120.
YOUNGEST, LONGEST_TERM = 6, 60

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The two strands,
# each and their total before new business, and net_cf over them; and the balance, by
# anniversary, which loan_pp heads from the last anniversary of cover back to
# anniv_first() (_longest_rows).
CHAIN_HEADS = (("net_cf", None), ("pols_if_pay", None), ("pols_wv", None),
               ("pols_if_at", "BEF_NB"), ("pols_if_pay_at", "BEF_NB"),
               ("pols_wv_at", "BEF_NB"))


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
    """The two cells at the longest frame ``proj_len()`` admits, each paying to maturity
    and for a shorter term, issued now and 120 months on, and each row's frame and
    ``t_entry()``.

    S point 8's twin, the APL on the 養老 cell, issued at :data:`YOUNGEST` for
    :data:`LONGEST_TERM` years, paying for all of them and for 15; and S point 2's twin,
    the 学資 cell with the waiver, its child at 0 to 22, paying for 17 years and for 22;
    each issued now and 120 months on, the shipped ``future_horizon_mth``: frames of 720
    and 840 months on the 養老 cell, the longest ``proj_len()`` admits, and 264 and 384 on
    the 学資 one, whose chains stop at ``t_entry()``.  The rows are read on the mortality
    table carried past its last age (:func:`_extended`), the 養老 cover reading ages to
    65.  Returns ``(rows, frames)``, each frame ``(label, months, t_entry(), the grid it
    runs on)``: the 養老 cell paying to maturity issued 120 months on by default, its
    chains the longest, and the other seven with the full grid.
    """
    committed = _committed()
    endowment, education = _label(committed, "twin", 8, 0), _label(committed, "twin", 2, 0)
    top = committed.index.max()
    labels = [endowment, *range(top + 1, top + 8)]
    rows = pd.concat([
        committed.loc[[endowment] * 4].assign(issue_age=YOUNGEST, policy_term=LONGEST_TERM,
                                              prem_term=LONGEST_TERM),
        committed.loc[[education] * 4]]).set_axis(labels).rename_axis("point_id")
    rows = _set("prem_term", [top + 2, top + 3], 15)(rows)
    rows = _set("prem_term", [top + 6, top + 7], 22)(rows)
    rows = _set("duration_mth", [top + 1, top + 3, top + 5, top + 7], -120)(rows)
    frames = ((endowment, 720, 0, "full"), (top + 1, 840, 120, "core"),
              (top + 2, 720, 0, "full"), (top + 3, 840, 120, "full"),
              (top + 4, 264, 0, "full"), (top + 5, 384, 120, "full"),
              (top + 6, 264, 0, "full"), (top + 7, 384, 120, "full"))
    return rows, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path, grid):
    """Called cold, each chain runs one cell a month back to its base, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of three cells a month, which gives the same numbers, needs three times the
    stack on every platform (F7); ``Endowment_JP_S``'s strands run three cells a month, its
    cold ``net_cf`` 1,085 deep on a 30-year point.  On a model just read, nothing is
    cached, so modelx's stack trace counts how deep a call runs, against one cell a month
    back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in
    the last month of the frame, and the balance at the last anniversary of cover, one
    cell a year back to ``anniv_first()``, each on a read of its own, at the longest frame
    ``proj_len()`` admits on each cell, paying to maturity and for a shorter term, issued
    now and 120 months on (:func:`_longest_rows`), each row's frame asserted first, as
    uslib's §7.5 *Record — M5* and uklib's M1 ask: the 養老 row paying to maturity issued
    120 months on, 840 months, by default, and the other seven with the full grid.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, {MORT: _extended})
    found = []
    for label, months, entry, on in frames:
        if on != grid:
            continue
        heads = [(cell, timing, entry, months - 1) for cell, timing in CHAIN_HEADS]
        heads.append(("loan_pp", None, None, None))
        for cell, arg, base, last in heads:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                if cell == "loan_pp":
                    base, last = p.anniv_first(), p.proj_years()
                    args = (last,)
                else:
                    args = (last,) if arg is None else (last, _code(p, arg))
                depth, chain = _cold_depth(p, cell, args), last - base
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a step back to {base} is {chain} "
                                 f"and {CHAIN_OVERHEAD} more are allowed")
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
    ``"DEATH"``, which its chain cells compare, so that half waits for the C step, which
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


# The cells the chains recurse through, one a chain: the two strands, each of which reads
# its own month before, and the balance by anniversary, up to 55 deep from the last
# anniversary on a cold read.  A strand's timings read the strand and recurse through
# nothing themselves.  Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_pay", "pols_wv", "loan_pp"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
@pytest.mark.parametrize("grid", GRIDS)
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path, grid):
    """No cell a cold call's deepest path holds more than once formats a refusal
    (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and ``mort_rate_at_age``,
    which names an age outside the table, each held once at a chain's foot.  On a model
    just read, at the longest frame ``proj_len()`` admits on each cell, paying to maturity,
    issued now (:func:`_longest_rows`), each of :data:`CHAIN_HEADS` is called cold in the
    last month, and the balance at the last anniversary, under modelx's stack trace, and
    the cells on the stack at its deepest point are counted.  A cell held there twice or
    more is one a chain recurses through; none of them may raise other than one exception
    on one string constant, nor format text anywhere in its formula (:func:`_text_faults`).
    :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less than
    it says.  The default run takes the 学資 cell, whose two strands both run, and the full
    grid the 養老 one.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows, {MORT: _extended})
    found, checked = set(), set()
    shape = 4 if grid == "core" else 0         # the frames' order: 養老 first, 学資 fifth
    for label, months, entry, _ in frames[shape:shape + 1]:
        last = months - 1
        heads = [(cell, (last,) if timing is None else (last, timing))
                 for cell, timing in CHAIN_HEADS]
        heads.append(("loan_pp", None))
        for cell, args in heads:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                p = _point(fresh, label)
                args = ((p.proj_years(),) if args is None
                        else tuple(_code(p, a) if isinstance(a, str) else a for a in args))
                stack = _deepest_stack(p, cell, args)
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.add(f"point {label}: {cell}{args}: {name}, held "
                                  f"{stack.count(name)} times on the deepest path, formats "
                                  f"text: {faults}")
            finally:
                fresh.close()
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, sorted(found)


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_decrements_and_exits(sec_model):
    """The count leaves month t by its deaths, the 契約者's ends, surrenders and maturity.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t``, to 1e-12: the
    insured's deaths on both strands, the policies the 契約者's death ends, ``(1 - wv_frac)``
    of its decrement, surrenders and maturity; the policies the 契約者's death waives move
    from one strand to the other, and leave neither the count nor the books.  The count
    carried into ``t = proj_len()`` is the survivors of the maturity month, 0, and so the
    step from the last row closes too.  And the count carried into the next month is the
    end-of-month count, ``pols_if_at(t, "AFT_DECR")``, to 1e-12 of it, on each strand and
    in total: the strands are carried separately, so that the two are one sum in two
    orders.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t`` plus the new business of ``t + 1``, and row 0 opens from the two
    strands carried in, ``pols_if_init()`` and ``pols_wv_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_ph_term(t) + p.pols_lapse(t)
                   + p.pols_maturity(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            for cell in COUNT_CELLS:
                assert p.cells[cell](t + 1, bef_nb) == pytest.approx(
                    p.cells[cell](t, aft), rel=1e-12, abs=1e-15), (point_id, cell, t)
        for cell in COUNT_CELLS:
            assert p.cells[cell](p.proj_len(), bef_nb) == 0.0, (point_id, cell)
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        outflows = ["pols_death", "pols_ph_term", "pols_lapse", "pols_maturity"]
        carried = (pols["pols_if"] - pols[outflows].sum(axis=1)).shift(1)
        opening = p.pols_if_init() + p.pols_wv_init()
        expected = carried.fillna(opening) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id
        _release(sec_model, key)


# What T4 multiplies the counts by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 at every premium anniversary.
CANCELLING = frozenset({"net_cf"})


def _scaled(table, factor):
    """The table with both strands' counts multiplied by ``factor``."""
    return table.assign(policy_count=factor * table["policy_count"],
                        pols_wv_init=factor * table["pols_wv_init"])


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(sec_model, tmp_path,
                                                                    grid):
    """The counts are weights: 2.5 times every count, 2.5 times every flow, the same per
    policy.

    The committed model, and a copy of its table with both strands, ``policy_count`` and
    ``pols_wv_init``, multiplied by :data:`COUNT_FACTOR`, are each read.  Every module that
    ships off is on in the committed points that switch it on, the waiver, the APL, the
    契約者貸付 and dynamic surrender, so every flow is nonzero on some point.  On every point
    ``result_cf`` and the counts of ``result_pols`` are 2.5 times the committed table's,
    element by element, to 1e-12 relative: a scaled count is a computed float, which may
    come back from the CSV within two ulps (``jp_sec_support``'s module docstring).
    ``result_pols``'s rates are the committed table's exactly.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed point cached,
    :data:`CANCELLING`'s ``net_cf`` to 1e-12 of its largest magnitude on the point: each
    strand at each timing and the claims of each kind among them, and the residuals, a
    rounding about 0 on that many policies, to the residuals' floor of 1e-9.  And every
    cell outside :data:`COUNTED` (the balance, the APL's advance, the values, every rate,
    both clocks, the flags) agrees bit for bit at every argument that sweep cached.  So a
    flow that dropped the count, or read it as whole policies, which a table of counts of 1
    hides from every comparison with S and a count doubled hides here, fails, and so does a
    waived strand carried as a share of the paying count, which would not follow its own.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the
    residuals is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = sec_model
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", _scaled(table, COUNT_FACTOR)),
                           name=_name("scaled"))
    reports = ("result_cf", "result_pols")
    counted = sorted(COUNTED - set(reports))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if not _on_grid(grid, label):
                continue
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
            _release(scaled, scaled_key)
            _release(base, key)
    finally:
        scaled.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


# The count the checks are run on below, where Endowment_JP_S's checks give way, each of
# the two by a margin (JPLIB-SEC-PLAN.md H9).  Measured at M5 on the committed points: the
# roll-forward's worst residual passes its unscaled tolerance 302 times at 10**8 and 36,228
# times at 10**10, and the cash flow statement's, which S scales by the sum assured, 7.8
# times at 10**8 and 1,000 times at 10**10.
MANY = 1e10


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_billion_policies(tmp_path, grid):
    """The count checks scale their tolerances with the count on the books, and close at
    10**10.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` holds its to
    ``roll_fwd_tol``, 1e-10, times ``max(policy_count() + pols_wv_init(), 1)``, both
    strands carried in, and ``check_net_cf`` to ``val_tol`` times the sum assured times the
    same, where ``Endowment_JP_S``'s tolerances are a policy's, the second scaled by the sum
    assured alone, which at :data:`MANY` policies its residuals pass (H9): at the counts
    the other tests use, one policy or less, the two are one.  So every committed point is
    projected from a copy where both strands count :data:`MANY` times what they count:
    every check closes on each, and on some point the largest residual of each of the two
    exceeds its unscaled tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md
    §5.2, T4, precised at M10).  The value checks hold per-policy amounts, and keep
    ``Endowment_JP_S``'s tolerances.  The default run takes :data:`CORE_POINTS`, and the
    full grid the other committed points, each set showing every scaling at work.  And the
    default run takes the splice's variant 16 at 109, built from S and scaled the same, a
    point wholly waived: there the count on the books is the waived strand's alone, and a
    tolerance scaled by the paying count would refuse what the roll-forward's closes.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, _scaled(table, MANY)), name=_name("many"))
    unscaled = {"check_pols_roll_fwd_resid": lambda p: p.roll_fwd_tol,
                "check_net_cf_resid": lambda p: p.val_tol * max(p.sum_assured(), 1.0)}
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            for check in CHECKS:
                assert p.cells[check]() is True, (point_id, check)
            for check, tol in unscaled.items():
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > tol(p):
                    past.add(check)
            _release(model, key)
    finally:
        model.close()
    assert past == set(unscaled), past
    if grid == "core":
        s = mx.read_model(temp_inputs(tmp_path / "v16_s", model_path(TWIN),
                                      model_points=_s_table_with_variants().loc[[16]]),
                          name=_name("many_s"))
        try:
            rows, companions = build_sec_table(
                dataclasses.replace(SPEC, derived=((16, 109),), future=()), s)
        finally:
            s.close()
        rows = rows[rows["row_kind"] == "derived"]
        v16 = mx.read_model(_sec_inputs(tmp_path / "v16", _scaled(rows, MANY)),
                            name=_name("many_v16"))
        try:
            p = projection(v16, point_keys(v16)[0])
            assert p.policy_count() == 0.0 and p.pols_wv_init() > 1.0, p.pols_wv_init()
            for check in CHECKS:
                assert p.cells[check]() is True, check
            worst = max(abs(p.check_pols_roll_fwd_resid(t)) for t in range(p.proj_len()))
            assert worst > p.roll_fwd_tol, worst
        finally:
            v16.close()


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration, a rate or a
# state that is not a number.  The point_ids are the committed table's: 1 to 9 the twins
# of S's points; 10, the 養老 anchor cell at 125, mid-year; 11, at 120, on an anniversary;
# 12, in its maturity month, 359; 13, the 学資 anchor cell at 133, its waived strand
# carried; 14, at 204, its 払込満了; 15, the single-payment point at 215; 16, the
# refused-waiver point at 100; 17, the halved waived-surrender point at 250; 18, the
# dynamic-surrender point at 228; 19, the short-pay point at 180; 20, the APL point at
# 186, mid-year, the year's advance carried; 21, at 348, on an anniversary; 22, the loan
# point at 6, in its first policy year; 23, at 126; 24, the 学資 anchor cell issued 13
# months on.  A {file} in a message is the table's filename: every case is read by one
# model, from a file of its own (the malformed fixture).
EVERY_POINT = list(range(1, 25))


def _drop(column):
    return lambda table: table.drop(columns=column)


def _not_at(what, points):
    return f"{{file}}: {what}; it is not at point_id {points}"


NO_STRAND = ("pols_wv_init must be 0 on the endowment cell, without the waiver and on a "
             "policy not yet in force, duration_mth 0 or less")
NOT_IN_FORCE = ("loan_pp_prev_anniv_init and loan_pp_init must be 0 on a policy not yet in "
                "force, duration_mth 0 or less")
NO_BALANCE = ("loan_pp_prev_anniv_init and loan_pp_init must be 0 on a point that draws no "
              "契約者貸付 and can make no APL advance, pol_loan_util 0 and the APL not "
              "elected or apl_default_mult 0")
NO_ADVANCE = ("loan_pp_prev_anniv_init and loan_pp_init must be equal where no APL advance "
              "can be made at the anniversary on or before the valuation date, on a point "
              "that can make none or at or past 払込満了, duration_mth 12 prem_term or more")
MATURITY_AGES = ("issue_age + policy_term must be a maturity age the contract writes on the "
                 "education cell, 17, 18, 20, 21 or 22")

MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *BASIS, *STATE)],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[14]].assign(policy_id="EN-JP-9099")]),
     "{file}: point_id [14] appears more than once"),
    ("a negative count", _set("policy_count", [11], -0.1),
     _not_at("policy_count must be a number, zero or more", [11])),
    ("a blank count", _set("policy_count", [12], float("nan")),
     _not_at("policy_count must be a number, zero or more", [12])),
    ("a text count", _set("policy_count", [13], "abc"),
     _not_at("policy_count must be a number, zero or more", [13])),
    ("an infinite count", _set("policy_count", [14], float("inf")),
     _not_at("policy_count must be a number, zero or more", [14])),
    ("a fractional duration", _set("duration_mth", [10], 125.5),
     _not_at("duration_mth must be a whole number of months", [10])),
    ("a blank duration", _set("duration_mth", [24], float("nan")),
     _not_at("duration_mth must be a whole number of months", [24])),
    ("a duration past int64", _set("duration_mth", [14], 1e19),
     _not_at("duration_mth must be below 2**53 months", [14])),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     _not_at("duration_mth must be below 2**53 months", [11, 13])),
    ("issued beyond the horizon", _set("duration_mth", [24], -121),
     _not_at("duration_mth must be -120 or more, a policy issued at most 120 months after "
             "the valuation date", [24])),
    # Endowment_JP_S reads each flag with bool(), which reads a blank, NaN, as True; and a
    # text cell makes the column text, in which "False" is True too, on every point.
    ("a blank flag", _set("waiver", [3], float("nan")),
     _not_at("waiver must be True or False, 1 or 0", [3])),
    ("a flag of 2", _set("dyn_lapse", [6], 2),
     _not_at("dyn_lapse must be True or False, 1 or 0", EVERY_POINT)),
    ("a flag written yes", _set("apl_elected", [8], "yes"),
     _not_at("apl_elected must be True or False, 1 or 0", EVERY_POINT)),
    ("an unknown cell", _set("cell", [1], "term"),
     _not_at("cell must be endowment or education", [1])),
    ("an unknown sex", _set("sex", [2], "X"), _not_at("sex must be M or F", [2])),
    ("the five-year dividend", _set("dividend_type", [9], "five_year"),
     _not_at("dividend_type must be none: five_year, the ５年ごと利差配当 variant, needs a "
             "配当基準 no retrieved source publishes", [9])),
    ("a blank issue age", _set("issue_age", [1], float("nan")),
     _not_at("issue_age must be a finite number", [1])),
    ("an infinite issue age", _set("issue_age", [6], float("inf")),
     _not_at("issue_age must be a finite number", [6])),
    ("a text issue age", _set("issue_age", [7], "x35"),
     _not_at("issue_age must be a finite number", [7])),
    ("an issue age past int64", _set("issue_age", [1], 1e19),
     _not_at("issue_age must be below 2**53 in size", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     _not_at("issue_age must be below 2**53 in size", [1])),
    ("a negative issue age", _set("issue_age", [6], -1),
     _not_at("issue_age must be 0 or more", [6])),
    ("a blank term", _set("policy_term", [4], float("nan")),
     _not_at("policy_term must be a finite number", [4])),
    ("a blank premium term", _set("prem_term", [5], float("nan")),
     _not_at("prem_term must be a finite number", [5])),
    ("a premium term of 2**53", _set("prem_term", [7], 2.0 ** 53),
     _not_at("prem_term must be below 2**53 in size", [7])),
    ("an unknown 契約者 sex", _set("ph_sex", [2], "X"),
     _not_at("ph_sex must be M or F on the education cell", [2])),
    ("a blank 契約者 sex", _set("ph_sex", [13], float("nan")),
     _not_at("ph_sex must be M or F on the education cell", [13])),
    ("a blank 契約者 age", _set("ph_issue_age", [4], float("nan")),
     _not_at("ph_issue_age must be a finite number, 0 or more and below 2**53, on the "
             "education cell", [4])),
    ("a negative 契約者 age", _set("ph_issue_age", [5], -1),
     _not_at("ph_issue_age must be a finite number, 0 or more and below 2**53, on the "
             "education cell", [5])),
    ("the waiver on the endowment cell", _set("waiver", [1], True),
     _not_at("waiver must be False on the endowment cell", [1])),
    ("a sum assured of 0", _set("sum_assured", [1], 0.0),
     _not_at("sum_assured must be a number above 0", [1])),
    ("a text sum assured", _set("sum_assured", [9], "5m"),
     _not_at("sum_assured must be a number above 0", [9])),
    ("a blank premium", _set("premium_annual", [2], float("nan")),
     _not_at("premium_annual must be a number above 0", [2])),
    ("an infinite premium", _set("premium_annual", [6], float("inf")),
     _not_at("premium_annual must be a number above 0", [6])),
    ("a term of 0", _set("policy_term", [1], 0),
     _not_at("policy_term must be 1 or more", [1])),
    ("a premium term of 0", _set("prem_term", [1], 0),
     _not_at("prem_term must be from 1 to policy_term", [1])),
    ("a premium term past the term", _set("prem_term", [7], 26),
     _not_at("prem_term must be from 1 to policy_term", [7])),
    ("a schedule on the endowment cell", _set("schedule_id", [1], "staged_0_1"),
     _not_at("schedule_id must be none on the endowment cell, which pays no staged benefit",
             [1])),
    ("an unknown schedule", _set("schedule_id", [2], "staged_9"),
     _not_at(f"schedule_id must name a schedule of {SCHEDULE} on the education cell", [2])),
    ("no schedule on the education cell", _set("schedule_id", [3], "none"),
     _not_at(f"schedule_id must name a schedule of {SCHEDULE} on the education cell", [3])),
    # The staged grid's last payment falls at k = 20, after a maturity at 18.
    ("a payment after the maturity date", _set("policy_term", [2], 18),
     _not_at("the staged schedule's last payment must fall at or before the maturity "
             "date, k at most policy_term", [2])),
    ("a maturity at 19", _set("policy_term", [3], 19), _not_at(MATURITY_AGES, [3])),
    ("a child of 1 maturing at 23", _set("issue_age", [4], 1), _not_at(MATURITY_AGES, [4])),
    ("a negative mortality factor", _set("mort_adj", [9], -0.5),
     _not_at("mort_adj must be a finite number, 0 or more", [9])),
    ("a blank mortality factor", _set("mort_adj", [1], float("nan")),
     _not_at("mort_adj must be a finite number, 0 or more", [1])),
    ("an infinite mortality factor", _set("mort_adj", [1], float("inf")),
     _not_at("mort_adj must be a finite number, 0 or more", [1])),
    ("a negative 契約者 loading", _set("wv_load", [2], -1.0),
     _not_at("wv_load must be a finite number, 0 or more", [2])),
    ("a blank waived surrender multiplier", _set("wv_lapse_mult", [5], float("nan")),
     _not_at("wv_lapse_mult must be a finite number, 0 or more", [5])),
    ("an infinite default multiplier", _set("apl_default_mult", [8], float("inf")),
     _not_at("apl_default_mult must be a finite number, 0 or more", [8])),
    ("a waiver share past 1", _set("wv_frac", [4], 1.5),
     _not_at("wv_frac must be a number from 0 to 1", [4])),
    ("a negative loan share", _set("pol_loan_util", [9], -0.1),
     _not_at("pol_loan_util must be a number from 0 to 1", [9])),
    ("a blank loan share", _set("pol_loan_util", [9], float("nan")),
     _not_at("pol_loan_util must be a number from 0 to 1", [9])),
    ("a cash-value rate of -1", _set("i_cv", [1], -1.0),
     _not_at("i_cv must be a finite number, 0 or more", [1])),
    ("a cash-value rate the float below 0", _set("i_cv", [1], math.nextafter(0.0, -1.0)),
     _not_at("i_cv must be a finite number, 0 or more", [1])),
    ("a reserve rate the float below 0", _set("i_std", [12], math.nextafter(0.0, -1.0)),
     _not_at("i_std must be a finite number, 0 or more", [12])),
    ("a blank cash-value rate", _set("i_cv", [11], float("nan")),
     _not_at("i_cv must be a finite number, 0 or more", [11])),
    ("an infinite reserve rate", _set("i_std", [2], float("inf")),
     _not_at("i_std must be a finite number, 0 or more", [2])),
    ("a deduction rate past 1", _set("alpha", [3], 1.5),
     _not_at("alpha must be a number from 0 to 1", [3])),
    ("a negative deduction rate", _set("alpha", [3], -0.01),
     _not_at("alpha must be a number from 0 to 1", [3])),
    ("a negative waived count", _set("pols_wv_init", [13], -1.0),
     _not_at("pols_wv_init must be a finite number, 0 or more", [13])),
    ("a blank waived count", _set("pols_wv_init", [14], float("nan")),
     _not_at("pols_wv_init must be a finite number, 0 or more", [14])),
    ("a waived count on the endowment cell", _set("pols_wv_init", [10], 0.01),
     _not_at(NO_STRAND, [10])),
    ("a waived count on new business", _set("pols_wv_init", [2], 0.01),
     _not_at(NO_STRAND, [2])),
    ("a waived count on future business", _set("pols_wv_init", [24], 0.01),
     _not_at(NO_STRAND, [24])),
    ("a waived count without the waiver", _set("waiver", [13], False),
     _not_at(NO_STRAND, [13])),
    ("a negative balance", _set("loan_pp_init", [22], -1.0),
     _not_at("loan_pp_init must be a finite number, 0 or more", [22])),
    ("a blank year-opening balance", _set("loan_pp_prev_anniv_init", [20], float("nan")),
     _not_at("loan_pp_prev_anniv_init must be a finite number, 0 or more", [20])),
    ("a balance on new business", _set("loan_pp_init", [9], 100.0),
     _not_at(NOT_IN_FORCE, [9])),
    ("a balance on future business", _set("loan_pp_prev_anniv_init", [24], 100.0),
     _not_at(NOT_IN_FORCE, [24])),
    ("two balances apart on an anniversary", _set("loan_pp_init", [21], 50000.0),
     _not_at("loan_pp_prev_anniv_init and loan_pp_init must be equal on a point valued on "
             "an anniversary, whose advance there is month 0's event", [21])),
    ("a balance on a point that can hold none",
     _then(_set("loan_pp_prev_anniv_init", [10], 100.0), _set("loan_pp_init", [10], 100.0)),
     _not_at(NO_BALANCE, [10])),
    ("an advance on a point without the APL", _set("loan_pp_init", [23], 70000.0),
     _not_at(NO_ADVANCE, [23])),
    ("an advance at 払込満了",
     _then(_set("apl_default_mult", [19], 1.0), _set("duration_mth", [19], 181),
           _set("loan_pp_prev_anniv_init", [19], 100.0), _set("loan_pp_init", [19], 200.0)),
     _not_at(NO_ADVANCE, [19])),
    ("a negative advance", _set("loan_pp_init", [20], 20000.0),
     _not_at("loan_pp_init must be loan_pp_prev_anniv_init or more, an APL advance being 0 "
             "or more", [20])),
    ("a year-opening balance in the first policy year without a draw",
     _then(_set("duration_mth", [20], 6), _set("loan_pp_prev_anniv_init", [20], 100.0),
           _set("loan_pp_init", [20], 100.0)),
     _not_at("loan_pp_prev_anniv_init must be 0 in the first policy year on a point that "
             "draws no 契約者貸付 at issue", [20])),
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


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not a finite number, at which no comparison would hold.  Setting the
    Reference clears the table, so each value is read afresh.
    """
    future = _label(_committed(), "future", 2, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 months "
             f"after the valuation date; it is not at point_id [{future}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [{future}]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        negative = "future_horizon_mth must be 0 months or more, not -1"
        for horizon, refusal in (
                (13, None), (12, later), (0, no_future), (-1, negative), (12.0, later),
                (-1.0, negative),
                (math.nan, "future_horizon_mth must be a finite number of months, not nan"),
                (math.inf, "future_horizon_mth must be a finite number of months, not inf"),
                (120, None)):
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
                          timeout=600)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its maturity month is moved on to ``duration_mth`` 360, the month
    after its cover ends.  That is a rule of the product, not of the table: it needs the
    frame the point's own columns give, read where the frame is defined, so the table
    reads, and the point is refused on its first projection, rather than projecting
    nothing.  ``run_sec.py --block``, run beside the table, asks every point for its frame
    first: it fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 359)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 360))
    message = (f"point_id {moved}: duration_mth 360 is at or past the end of cover, policy "
               f"month 360")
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


# A schedule of the benefit table that pays once, at anniversary 5, so that a child of 12
# or 13 can be written on a term maturing at 18 with every payment inside it: no shipped
# schedule ends before k = 18.
LATE = "late_5"


def _with_late(table):
    """The shipped schedule table with :data:`LATE` appended."""
    row = pd.DataFrame([{"schedule_id": LATE, "k": 5, "benefit_pct": 1.0,
                         "provenance": "a test schedule"}])
    return pd.concat([table, row], ignore_index=True)


def _child(point, age, term):
    """An edit of the table that writes a child of ``age`` on S point ``point``'s education
    cell, on a term of ``term`` years paying for all of it, on :data:`LATE`."""
    return _then(_set("issue_age", [point], age), _set("policy_term", [point], term),
                 _set("prem_term", [point], term), _set("schedule_id", [point], LATE))


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads an age and a term as
# Endowment_JP_S does, so each reads.  The contract writes the 養老 cell from an issue age
# of 6 to 75 [S15], on a term of 10 to 60 years [S4], and the 学資 cell on a child of 12 or
# under, with a 契約者 of 18 to 65 [S5] [S14]; the compiled caches will be sized from them.
# Each bound is refused just past it here, and accepted at it in the edges test.  And each
# bound, moved past a committed twin, refuses it, which at the shipped bound projects its
# frame: the Reference is what refuses it.  Point 1 is the 養老 anchor cell, M30 for 30
# years; point 2, the 学資 anchor cell, a boy of 0 for 22 years with a father of 30.  Each
# bound is written as an int, and once as a float, which the compiled model will hold as
# an int, printed as it will.  The cell a point is not reads none of the other cell's
# bounds.
NOT_ISSUED = [
    ("an issue age of 5", _set("issue_age", [1], 5), {}, 1,
     "point_id 1: the issue age, 5, is outside issue_age_min to issue_age_max, 6 to 75",
     None),
    ("an issue age of 76", _set("issue_age", [1], 76), {}, 1,
     "point_id 1: the issue age, 76, is outside issue_age_min to issue_age_max, 6 to 75",
     None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 75",
     360),
    ("an issue age above a bound lowered to 29, written as a float", None,
     {"issue_age_max": 29.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 6 to 29",
     360),
    ("a term of 9 years", _then(_set("policy_term", [1], 9), _set("prem_term", [1], 9)),
     {}, 1, "point_id 1: the term, 9 years, is outside term_y_min to term_y_max, 10 to 60",
     None),
    ("a term of 61 years", _set("policy_term", [1], 61), {}, 1,
     "point_id 1: the term, 61 years, is outside term_y_min to term_y_max, 10 to 60", None),
    ("a term below a bound raised to 31, written as a float", None, {"term_y_min": 31.0}, 1,
     "point_id 1: the term, 30 years, is outside term_y_min to term_y_max, 31 to 60", 360),
    ("a term above a bound lowered to 29", None, {"term_y_max": 29}, 1,
     "point_id 1: the term, 30 years, is outside term_y_min to term_y_max, 10 to 29", 360),
    ("a child of 13", _child(3, 13, 5), {}, 3,
     "point_id 3: the child's issue age, 13, is above child_age_max, 12", None),
    ("a child above a bound lowered to -1", None, {"child_age_max": -1}, 2,
     "point_id 2: the child's issue age, 0, is above child_age_max, -1", 264),
    ("a 契約者 of 17", _set("ph_issue_age", [2], 17), {}, 2,
     "point_id 2: the 契約者's issue age, 17, is outside ph_age_min to ph_age_max, 18 to 65",
     None),
    ("a 契約者 of 66", _set("ph_issue_age", [2], 66), {}, 2,
     "point_id 2: the 契約者's issue age, 66, is outside ph_age_min to ph_age_max, 18 to 65",
     None),
    ("a 契約者 below a bound raised to 31", None, {"ph_age_min": 31}, 2,
     "point_id 2: the 契約者's issue age, 30, is outside ph_age_min to ph_age_max, 31 to 65",
     264),
    ("a 契約者 above a bound lowered to 29, written as a float", None, {"ph_age_max": 29.0},
     2, "point_id 2: the 契約者's issue age, 30, is outside ph_age_min to ph_age_max, 18 to "
     "29", 264),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's issue ages and terms, naming
    it (§6.4).

    ``Endowment_JP_S`` projects any age and term its tables hold.  The contract does not
    write them, and the compiled model's caches will be sized from the contract.  So the
    frame refuses such a point, naming it, as it refuses a point past its cover, and every
    report with it (:data:`NOT_ISSUED`): each value just past a bound, and each bound
    moved past a committed twin, which projects at the shipped bound, on a model read
    afresh, the refusal by its whole message, each bound printed as an int.  A bound off by
    one, or a refusal lost, lets a point through.  The table reads either way.  Every
    Reference is set on a model just read, before its projection computes anything (K7);
    the schedule table carries :data:`LATE` for the child of 13.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), {SCHEDULE: _with_late})
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused_exactly(_point(model, point).result_cf, message)
    finally:
        model.close()
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert _point(shipped, point).proj_len() == frame
        finally:
            shipped.close()


def _ages(low, high):
    """An edit of the mortality table that keeps the ages from ``low`` to ``high``."""
    return lambda t: t[(t["age"] >= low) & (t["age"] <= high)].reset_index(drop=True)


# A cover that reads the mortality table outside its ages, refused by proj_len(), as (case,
# the mortality table's edit, the model point table's edit, the References set, the point,
# its whole message, or None where the point projects, and its frame).  The shipped table
# gives rates at ages 0 to 60 for each sex.  The insured's cover reads the issue age to the
# last year of the term, 30 to 59 on the 養老 anchor cell, and the 契約者's the issue age to
# the last year of the premium term, 30 to 46 on the 学資 anchor cell: each is refused a
# year short and projects at its edge.  The 契約者 reads below the table only where it is
# younger than the child, at a ph_age_min lowered below child_age_max.
COVER_PAST = [
    ("the insured's cover a year past the table", _ages(0, 58), None, {}, 1,
     "point_id 1: mort_table.csv gives rates at ages 0 to 58, and the insured's cover reads "
     "ages 30 to 59", None),
    ("the insured's cover to the table's last age", _ages(0, 59), None, {}, 1, None, 360),
    ("the insured's cover a year below the table", _ages(31, 60), None, {}, 1,
     "point_id 1: mort_table.csv gives rates at ages 31 to 60, and the insured's cover reads "
     "ages 30 to 59", None),
    ("the 契約者's premium term a year past the table", _ages(0, 45), None, {}, 2,
     "point_id 2: mort_table.csv gives rates at ages 0 to 45, and the 契約者's premium term "
     "reads ages 30 to 46", None),
    ("the 契約者's premium term to the table's last age", _ages(0, 46), None, {}, 2, None,
     264),
    ("the 契約者's premium term below the table", _ages(12, 60),
     _then(_child(3, 12, 6), _set("ph_issue_age", [3], 11)), {"ph_age_min": 0}, 3,
     "point_id 3: mort_table.csv gives rates at ages 12 to 60, and the 契約者's premium term "
     "reads ages 11 to 16", None),
]


@pytest.mark.parametrize("case, mort, edit, refs, point, message, frame", COVER_PAST,
                         ids=[c[0] for c in COVER_PAST])
def test_a_cover_past_the_mortality_table_is_refused_by_proj_len(tmp_path, case, mort, edit,
                                                                 refs, point, message,
                                                                 frame):
    """``proj_len()`` refuses a point whose cover reads ``mort_table.csv`` outside its
    ages, naming the point, the table's ages and the cover's (§6.4, T5).

    ``Endowment_JP_S``'s lookup raises ``KeyError`` beyond the table, naming no point, and
    only where a projection reaches the age; the value construction reads every age of
    the term at issue.  Here the frame refuses the point before any of it is read, the
    insured's cover and, where the waiver is written, the 契約者's premium term, each a year
    past the table's last age, and the insured's a year below its first; and each projects
    at its edge (:data:`COVER_PAST`), by the whole message, on a model read for the case.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t), {MORT: mort, SCHEDULE: _with_late})
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, point)
        if message is None:
            assert len(p.result_cf()) == frame and p.check_pols_roll_fwd(), case
        else:
            _refused_exactly(p.result_cf, message)
    finally:
        model.close()


def test_a_read_outside_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read outside the mortality table is refused by the one cell that reads it.

    ``Endowment_JP_S``'s lookup raises ``KeyError`` beyond the table, naming no point.  Here
    ``mort_rate_at_age`` raises ``ValueError`` naming the point and the age, below the
    table's first age and past its last, on a point whose own cover reads neither and
    projects: ``proj_len()`` refuses a cover that would (the test above), so no projection
    reaches the read.  The table is cut to ages 31 to 59, and the F40 dynamic-surrender
    point, whose cover reads 40 to 59, is asked at 30 and at 60.
    """
    model = _read_edited(tmp_path, lambda t: t, {MORT: _ages(31, 59)})
    try:
        p = _point(model, 6)
        assert len(p.result_cf()) == 240 and p.check_pols_roll_fwd()
        for age in (30, 60):
            _refused_exactly(lambda: p.mort_rate_at_age("F", age),
                             f"point_id 6: mort_table.csv has no rate at attained age {age}")
    finally:
        model.close()


def _value_at(kind, s_point, month, d):
    """``cv_pp(d)`` of that committed row, read once from the committed model."""
    key = (kind, s_point, month, d)
    if key not in _VALUES:
        model = mx.read_model(model_path(SEC), name=_name("value"))
        try:
            _VALUES[key] = _row(model, kind, s_point, month).cv_pp(d)
        finally:
            model.close()
    return _VALUES[key]


_VALUES = {}


def _draw_refusal(point):
    """``proj_len()``'s whole message refusing a draw at issue past the elected share of
    the first anniversary's value, its values read from the model the test edited."""
    def message(model):
        p = _point(model, point)
        most = p.pol_loan_util() * p.cv_pp(1)
        return (f"point_id {point}: the 契約者貸付 drawn at issue, "
                f"{p.loan_pp_prev_anniv_init()}, is above the elected {p.pol_loan_util()} "
                f"of the value at anniversary 1, {p.cv_pp(1)}, which is {most}")
    return message


def _advance_refusal(point):
    """``proj_len()``'s whole message refusing an APL advance past the premium or the
    value free of the balance."""
    def message(model):
        p = _point(model, point)
        d0, prev, init = p.duration_init(), p.loan_pp_prev_anniv_init(), p.loan_pp_init()
        return (f"point_id {point}: the APL advance made at anniversary {d0}, {init - prev}, "
                f"is above the premium, {p.premium_pp()}, or the value at anniversary "
                f"{d0 + 1} free of the balance at {d0}, "
                f"{max(p.cv_pp(d0 + 1) - prev, 0.0)}")
    return message


def _drawn(point, past):
    """An edit that puts the loan point's draw at issue ``past`` the elected half of the
    value at anniversary 1, both instants alike."""
    def edit(table):
        draw = 0.5 * _value_at("derived", 9, 6, 1) + past
        table = _set("loan_pp_prev_anniv_init", [point], draw)(table)
        return _set("loan_pp_init", [point], draw)(table)
    return edit


def _advanced(point, advance):
    """An edit that puts the APL point's balance entering month 0 at its year-opening
    balance plus ``advance(table)``."""
    def edit(table):
        prev = float(table.at[point, "loan_pp_prev_anniv_init"])
        return _set("loan_pp_init", [point], prev + advance(table))(table)
    return edit


def _first_year(point, past):
    """An edit that moves the APL point to policy month 6, in its first policy year, with
    an advance at issue ``past`` the value at anniversary 1, the premium being more."""
    def edit(table):
        table = _set("duration_mth", [point], 6)(table)
        table = _set("loan_pp_prev_anniv_init", [point], 0.0)(table)
        return _set("loan_pp_init", [point], _value_at("derived", 8, 186, 1) + past)(table)
    return edit


# A mid-year history the contract does not give, refused by proj_len(), as (case, the
# table's edit, the point, its whole message, read from the model the edit makes, or None
# where it projects).  Point 22 is the loan point at 6, in its first policy year, its draw
# at issue half the value at anniversary 1, the share it elects; point 20 the APL point at
# 186, d0 15, its year's advance of ¥1,086.84 carried, the premium of ¥181,140 below the
# value at 16 free of the balance.  Moved to month 6, in its first year, the APL point's
# advance at issue is bounded by the value at anniversary 1, below the premium.  Each edge
# is a cent apart: a draw is held to at most the elected share of the value, and an
# advance to at most the premium and the value free of the balance, each refused two
# cents past and read 0.9 of a cent past.  Where a history projects, the balance it
# carries is the one projected, none of it rebuilt from today's value or default rate: a
# draw below the elected share, ¥25,138.88, where the share of today's value is
# ¥50,138.88, is the balance through the first year, the month-0 death benefit
# ¥4,974,861.12; and an advance of the premium, ¥181,140.01, where today's default rate
# advances ¥1,086.84, is in the balance a year on, ¥207,351.13.
P = 181140.0
HISTORY = [
    ("a draw two cents past the elected share of the value", _drawn(22, 0.02), 22,
     _draw_refusal(22)),
    ("a draw 0.9 of a cent past the elected share of the value", _drawn(22, 0.009), 22,
     None),
    ("a draw below the elected share", _drawn(22, -25000.0), 22, None),
    ("an advance two cents past the premium", _advanced(20, lambda t: P + 0.02), 20,
     _advance_refusal(20)),
    ("an advance 0.9 of a cent past the premium", _advanced(20, lambda t: P + 0.009), 20,
     None),
    ("an advance two cents past the value at anniversary 1", _first_year(20, 0.02), 20,
     _advance_refusal(20)),
    ("an advance 0.9 of a cent past the value at anniversary 1", _first_year(20, 0.009), 20,
     None),
]


@pytest.mark.parametrize("case, edit, point, message", HISTORY, ids=[c[0] for c in HISTORY])
def test_a_history_the_contract_does_not_give_is_refused_by_proj_len(tmp_path, case, edit,
                                                                     point, message):
    """``proj_len()`` holds a mid-year history to the contract, to a cent, and a history it
    accepts is the one projected (§6.4, after UKLIB-SEC-PLAN.md §6.4, *Record — M5*,
    *Carried*; K14).

    Mid-year the balances at the two instants differ by what the anniversary opening the
    year added, history the contract fixes: in the first policy year the 契約者貸付 drawn at
    issue, at most the elected share of the value at anniversary 1, the most the draw can
    be, since the value it was drawn against is the point's own; and the APL advance made
    at that anniversary, at most the premium then due and the value at the next
    anniversary free of the balance, the most it can be at any default rate.  The rate
    the balance grew at before is history no Reference gives, so it is not checked again
    against today's ``i_loan``, which a sensitivity may move.  Each is held to a cent
    (:data:`HISTORY`): refused two cents past, by the whole message, which names the point
    and every value it compares, and read 0.9 of a cent past.  Where the history is
    accepted, the point projects and the balance is the one its columns carry, by value:
    at ``duration_init()`` the year-opening one, ``loan_pp_prev_anniv_init``; at
    ``anniv_first()``, the anniversary after, the one entering month 0, ``loan_pp_init``,
    a year on at today's ``i_loan``; and the month-0 death benefit is the sum assured less
    the first, so that neither a draw nor an advance is rebuilt from today's value or
    default rate.
    """
    model = _read_edited(tmp_path, edit)
    try:
        p = _point(model, point)
        if message is None:
            row = model.Data.model_point_table().loc[point]
            prev, init = row["loan_pp_prev_anniv_init"], row["loan_pp_init"]
            d0, first = p.duration_init(), p.anniv_first()
            assert first == d0 + 1, case
            assert p.loan_pp(d0) == prev, case
            assert p.loan_pp(first) == init * (1.0 + model.Projection.i_loan), case
            assert p.death_ben_pp(0) == row["sum_assured"] - prev, case
            assert len(p.result_cf()) == p.proj_len() and p.check_pols_roll_fwd(), case
        else:
            _refused_exactly(p.result_cf, message(model))
    finally:
        model.close()


# Each Reference with a range, at its edges, as (case, the Reference, its value, the
# points that read it as a rate, what the model does): "accepted", every such point
# projected and the twin of the S point that reads it S's in every cell under the same
# value; "refused", proj_len() refusing the Reference on every such point and on no other.
# i_loan is the loans' rate, which the 約款 caps at 年8%, i_loan_max [S1] [S10], read as a
# rate on the points that can hold a balance, loan_active(), where off 0 to i_loan_max it
# is refused; dyn_lapse_beta and dyn_lapse_cap, which the dynamic surrender's clamp reads,
# min(max(1 + beta x, 1), cap), have no range, and at 1 the points with the module project
# as S does.  Each of the three not a finite number is refused on every point first, a
# point that does not read it among them (NONFINITE_DOMAINS).
REFERENCES = [
    *[(f"i_loan at {case}", "i_loan", value, "loan", outcome)
      for case, value, outcome in (
          ("0", 0.0, "accepted"), ("the ceiling, 0.08", 0.08, "accepted"),
          ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
          ("the float above the ceiling", math.nextafter(0.08, 1.0), "refused"))],
    *[(f"{ref} at 1", ref, 1.0, "dyn", "accepted")
      for ref in ("dyn_lapse_beta", "dyn_lapse_cap")],
]

# The S point whose twin each Reference is compared on, which points read it, and the
# message each refusal gives, by Reference.
REFERENCE_TWIN = {"loan": 9, "dyn": 6}
REFERENCE_READERS = {
    "loan": lambda p: p.loan_active(),
    "dyn": lambda p: p.dyn_lapse(),
}
REFERENCE_MESSAGES = {
    "i_loan": "i_loan must be a number from 0 to i_loan_max, 0.08, not {}",
}


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[4] == "accepted" else ())
     for c in REFERENCES])
def test_a_reference_off_its_domain_is_refused(case, ref, value, readers, outcome):
    """A Reference off its range is refused on the points that read it as a rate, and in
    it every such point projects (§6.4, T5).

    ``Endowment_JP_S`` reads each as it is: a loan rate past the 約款's ceiling or below 0
    among them.  This model keeps S's formulas, and its frame refuses ``i_loan`` off 0 to
    ``i_loan_max`` on every point that can hold a balance, naming the point and the
    Reference, by the whole message, the float next outside an edge, and projects every
    other point (:data:`REFERENCES`).  Inside the range, and with the dynamic surrender's
    two References at 1, the frame refuses no point that reads them, and the twin of S's
    point is S's in every cell under the same value: those cases run with the full grid,
    the refusals by default.  A value that is not a finite number is refused on every
    point first, by name (:data:`NONFINITE_DOMAINS`).  The value is set in both models as
    each is read, before either computes anything (K7).
    """
    sec = mx.read_model(model_path(SEC), name=_name("refs"))
    s = mx.read_model(model_path(TWIN), name=_name("refs_s"))
    try:
        setattr(sec.Projection, ref, value)
        setattr(s.Projection, ref, value)
        table = sec.Data.model_point_table()
        points = list(table.index)
        reads = [label for label in points
                 if REFERENCE_READERS[readers](_point(sec, label))]
        others = [label for label in points if label not in reads]
        assert reads and others
        if outcome == "refused":
            for label in reads:
                _refused_exactly(_point(sec, label).result_cf,
                                 f"point_id {label}: "
                                 + REFERENCE_MESSAGES[ref].format(float(value)))
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, REFERENCE_TWIN[readers])
            twin = _point(sec, _label(table, "twin", REFERENCE_TWIN[readers], 0))
            _sweep_s(s_proj)
            assert _compare(s_proj, twin, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        for label in others:
            assert _point(sec, label).proj_len() > 0, label
    finally:
        sec.close()
        s.close()


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 124 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(124, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# Each Reference any point reads, every point or some, that the frame refuses when it is not
# a finite number, as (case, the Reference, the value), refused by name on every point,
# first in the frame (JPLIB-SEC-PLAN.md §4): at NaN a bound bounds nothing, no comparison
# with NaN holding, and at an infinity it bounds nothing or its refusal's int() raises
# OverflowError in place of the message; i_loan, which every point reads, the balance's roll
# reading it at a balance of 0, turns every balance to NaN past the first anniversary the
# projection makes, and every benefit net of it with it; i_loan_max bounds nothing at +inf,
# and at NaN or -inf refuses the points that can hold a balance in words that blame i_loan;
# dyn_lapse_beta and dyn_lapse_cap feed the dynamic surrender's clamp, min(max(1 + beta x,
# 1), cap), which reads a cap of NaN or +inf as none, and absorbs an infinite beta at the
# cap or the floor where the value passes the premiums paid, x > 0; and a tolerance at
# infinity passes every check whatever it compares, and at NaN or minus infinity fails it
# whatever it compares.  Each is refused on every point, the points that do not read it
# among them: the bounds of the cell a point is not, i_loan_max on a point that can hold no
# balance, and the clamp's two on a point without the dynamic surrender.  Data's horizon not
# finite is Data's, in the horizon's own test.
NONFINITE_DOMAINS = [
    (f"{ref} at {case}", ref, value)
    for ref in ("issue_age_min", "issue_age_max", "term_y_min", "term_y_max",
                "child_age_max", "ph_age_min", "ph_age_max", "i_loan", "i_loan_max",
                "dyn_lapse_beta", "dyn_lapse_cap", "roll_fwd_tol", "val_tol")
    for case, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (J6): each bound at a value at which it breaks; i_loan at infinity;
# i_loan_max at infinity, the value at which the W1 probe found it bounding nothing;
# dyn_lapse_beta at infinity, which the clamp absorbs at its cap where x > 0, and
# dyn_lapse_cap at NaN, which it reads as no cap; and each tolerance at infinity, the value
# at which the probe found it vacuous, every check True on every point, where at NaN and
# minus infinity every check reading it failed already.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity", "term_y_min at minus infinity",
    "term_y_max at NaN", "child_age_max at infinity", "ph_age_min at minus infinity",
    "ph_age_max at NaN", "i_loan at infinity", "i_loan_max at infinity",
    "dyn_lapse_beta at infinity", "dyn_lapse_cap at NaN", "roll_fwd_tol at infinity",
    "val_tol at infinity"})

# The extract's point the frame refuses otherwise in the test below: its first, the 養老
# anchor cell, issued at 5, below issue_age_min, the first refusal after the Reference's.
NOT_ISSUED_AGE = 5


@pytest.mark.parametrize(
    "case, ref, value",
    [pytest.param(*c, id=c[0], marks=() if c[0] in NONFINITE_CORE else FULL_ONLY)
     for c in NONFINITE_DOMAINS])
def test_a_reference_not_finite_is_refused_on_every_point_first(tmp_path, case, ref,
                                                                value):
    """A Reference any point reads that is not a finite number is refused by name on every
    point, before anything else the frame refuses (T5; JPLIB-SEC-PLAN.md §4).

    The seven bounds are read by ``proj_len()`` alone, which compares each and prints it
    as an int; ``i_loan`` by every point, ``i_loan_max`` by ``proj_len()`` alone, which
    compares ``i_loan`` with it on a point that can hold a balance, and ``dyn_lapse_beta``
    and ``dyn_lapse_cap`` by the dynamic surrender's clamp on its points; and
    ``roll_fwd_tol`` and ``val_tol`` by the checks alone (:data:`NONFINITE_DOMAINS`).  On a
    model read for the value, on the extract labelled otherwise than by position
    (:func:`_extract`), its first point issued at an age the contract does not write
    (:data:`NOT_ISSUED_AGE`), every point's reports are refused, naming the point by its
    label and the Reference, its value printed as ``float()`` prints it, by the whole
    message, the point not issued among them, so that no refusal of the frame comes before
    the Reference's; and under a tolerance each of the six checks of every point is
    refused with the same message, so that no check answers on a point whose reports are
    refused, those over the anniversaries asking ``proj_len()`` as those over the months
    do.  By default each Reference at one value (:data:`NONFINITE_CORE`), and every value
    with the full grid.
    """
    extract = _set("issue_age", [EXTRACT_LABELS[0]], NOT_ISSUED_AGE)(_extract())
    assert extract.at[EXTRACT_LABELS[0], "cell"] == "endowment"
    model = mx.read_model(_sec_inputs(tmp_path, extract), name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(extract.index):
            assert label != position + 1, label
            message = f"point_id {label}: {ref} must be a finite number, not {float(value)}"
            p = _point(model, label)
            _refused_exactly(p.result_cf, message)
            for check in (CHECKS if ref.endswith("_tol") else ()):
                _refused_exactly(p.cells[check], message)
    finally:
        model.close()


# i_loan_max lowered below the shipped i_loan, as (the bound, as the refusal prints it):
# written as a float, and as an int, which the compiled model will hold as a C double and
# the refusal prints as float() prints it.
LOAN_CEILINGS = [(0.02, "0.02"), (0, "0.0")]


@pytest.mark.parametrize("ceiling, printed", LOAN_CEILINGS,
                         ids=[f"i_loan_max at {c!r}" for c, _ in LOAN_CEILINGS])
def test_i_loan_max_bounds_the_loan_rate(ceiling, printed):
    """``i_loan_max`` is the Reference that bounds ``i_loan``: lowered below the shipped
    2.40%, it refuses every point that can hold a balance, naming the bound, by the whole
    message, and every other point projects.  The bound is written as a float and as an
    int, each printed as ``float()`` prints it (:data:`LOAN_CEILINGS`)."""
    model = mx.read_model(model_path(SEC), name=_name("ceiling"))
    try:
        model.Projection.i_loan_max = ceiling
        table = model.Data.model_point_table()
        reads = [label for label in table.index
                 if REFERENCE_READERS["loan"](_point(model, label))]
        assert reads == [8, 9, 20, 21, 22, 23], reads
        for label in table.index:
            p = _point(model, label)
            if label in reads:
                _refused_exactly(p.result_cf,
                                 f"point_id {label}: i_loan must be a number from 0 to "
                                 f"i_loan_max, {printed}, not 0.024")
            else:
                assert p.proj_len() > 0, label
    finally:
        model.close()


# The References every point reads that no point refuses not finite, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): the
# three expenses and the two commission rates reach the cash flow statement in every month
# of cover, the acquisition expense and the initial commission times a count issued of 0 on
# a point in force, so that its residual is NaN, NaN itself or inf - inf, and check_net_cf
# fails on every committed point, but the renewal commission's, which reaches no month of
# the five points past their premiums or without one due in the frame, 12, 14, 15, 17 and
# 19, where no number changes; and the inflation reaches no month before the valuation
# date's first anniversary, NaN or an infinity to the power 0 being 1, so points 12, 18 and
# 21, whose frames are 12 months or fewer, change no number, and every other fails
# check_net_cf (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*;
# the W1 probe in M5's record).  No cap, floor or switch reads any of them as another
# value.  The default run asks each Reference at NaN, and the full grid at both infinities
# too (J6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value,
     {"inflation_rate": (12, 18, 21), "comm_renewal_rate": (12, 14, 15, 17, 19)}.get(ref, ()))
    for ref in ("expense_acq", "expense_maint", "expense_claim", "inflation_rate",
                "comm_init_rate", "comm_renewal_rate")
    for name, value in (("NaN", math.nan), ("infinity", math.inf),
                        ("minus infinity", -math.inf))]

# The three reports, which every number a point publishes is in.
REPORTS = ("result_cf", "result_pols", "result_val")


def _same_report(a, b):
    """Whether two reports hold the same numbers, NaN for NaN, under the same labels."""
    return (list(a.columns) == list(b.columns) and a.index.equals(b.index)
            and np.array_equal(a.to_numpy(dtype=float), b.to_numpy(dtype=float),
                               equal_nan=True))


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*case, id=case[0], marks=() if case[0].endswith(" NaN") else FULL_ONLY)
     for case in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        sec_model, case, ref, value, unchanged):
    """Each value of a Reference every point reads that no point refuses fails a check, or
    changes no number, on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the
    reviews of M10, M4 and Term's pool*).

    A Reference every point reads is held alike on every point: where any point refuses a
    value every point refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses
    must show where it reaches a number.  One model is read for each value of
    :data:`HELD_NONFINITE`, the Reference set before it computes anything; on each
    committed point ``check_net_cf`` is the bool False, or else every check is True and
    every report, ``result_cf``, ``result_pols`` and ``result_val``, is the shipped
    model's, NaN for NaN: on the points :data:`HELD_NONFINITE` names and no other.  So a
    value read silently as a number on a point, by a cap that absorbs an infinity or a
    switch that reads NaN as on, a check made vacuous, or a refusal of it on some points
    alone fails here.  The default run asks each Reference at NaN, and the full grid at
    both infinities too.
    """
    model = mx.read_model(model_path(SEC), name=_name("held"))
    left = []
    try:
        setattr(model.Projection, ref, value)
        for key, label in zip(point_keys(model), _committed().index):
            p = projection(model, key)
            if p.check_net_cf() is False:
                _release(model, key)
                continue
            assert all(p.cells[check]() is True for check in CHECKS), (case, label)
            q = projection(sec_model, key)
            for report in REPORTS:
                assert _same_report(q.cells[report](), p.cells[report]()), (case, label,
                                                                            report)
            left.append(label)
            _release(model, key)
    finally:
        model.close()
    assert left == list(unchanged), (case, left)


def _extended(table):
    """The shipped mortality table with each sex carried on past its last age, 60, to 134,
    at its rate there rising a tenth a year, held at 1: the ages each bound of the contract
    reads at its edge."""
    rows = []
    for sex in ("M", "F"):
        last = float(table.loc[(table["sex"] == sex) & (table["age"] == 60), "mort_rate"]
                     .iloc[0])
        rows += [{"sex": sex, "age": age, "mort_rate": min(last * 1.1 ** (age - 60), 1.0),
                  "provenance": "a test extension"} for age in range(61, 135)]
    return pd.concat([table, pd.DataFrame(rows)], ignore_index=True)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each bound's edge are read.

    A paying count of 0 is a point that projects its waived strand alone, or nothing: the
    anchor cell in its maturity month projects a row of zeros, and the 学資 anchor cell at
    204 its waived strand, rolling forward.  A duration of ``125.0`` is a whole number of
    months, read back as the int the policy clock counts in; a policy issued 120 months
    after the valuation date, the shipped ``future_horizon_mth``, is the last one the table
    admits.  A basis at 0, the least rate ``Data`` admits, keeps every value within the
    sum assured, as at every rate of 0 or more, and its checks close.  And each bound of
    the contract at its edge projects, on a mortality table carried past the shipped ages
    to the ages its cover reads (:func:`_extended`): a 養老 issue age of 6 on the longest
    term, 60 years, and of 75 on the shortest, 10 years; a child of 12, on a term maturing
    at 18 that pays once at 5 (:data:`LATE`); and a 契約者 of 18 and of 65.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 359)
    waived = _label(committed, "derived", 2, 204)
    future = _label(committed, "future", 2, -13)
    mid = _label(committed, "derived", 1, 125)

    def edit(table):
        table = _set("policy_count", [last, waived], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        table = _then(_set("issue_age", [1], 6), _set("policy_term", [1], 60),
                      _set("prem_term", [1], 60))(table)
        table = _then(_set("issue_age", [6], 75), _set("policy_term", [6], 10),
                      _set("prem_term", [6], 10))(table)
        table = _child(3, 12, 6)(table)
        table = _set("ph_issue_age", [4], 18)(table)
        table = _set("ph_issue_age", [5], 65)(table)
        return _then(_set("i_cv", [9], 0.0), _set("i_std", [9], 0.0))(table)

    model = _read_edited(tmp_path, edit, {MORT: _extended, SCHEDULE: _with_late})
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        w = _point(model, waived)
        assert w.check_pols_roll_fwd() and w.pols_wv(0) > 0.0
        assert all(w.pols_if_pay(t) == 0.0 and w.premiums(t) == 0.0
                   for t in range(w.proj_len()))
        p = _point(model, mid)
        assert p.duration_mth(0) == 125 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 384, 1.0)
        for point, months in ((1, 720), (6, 120), (3, 72), (4, 264), (5, 264)):
            q = _point(model, point)
            assert len(q.result_cf()) == months, point
            assert all(q.cells[check]() is True for check in CHECKS), point
        z = _point(model, 9)
        assert (z.i_cv(), z.i_std()) == (0.0, 0.0)
        assert all(z.cells[check]() is True for check in CHECKS)
        assert all(z.cv_pp(k) <= z.sum_assured() for k in range(z.proj_years() + 1))
    finally:
        model.close()


def _every_state_months(p):
    """The S months S point ``p`` is restated at, each after the twin's month, 0.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5), the months either side
    of each anniversary at which ``Data``'s rules or ``proj_len()``'s turn, and the
    anniversary itself, where the two instants of the balance meet: the first policy
    year's first and last months and the first anniversary, through which the rules for a
    draw at issue and for a policy not yet in force end; 払込満了, where the premiums, the
    advances and the 契約者's decrement end; and the last year's edges, its first two
    months and its last.  With ``JPLIB_SEC_FULL=1``, every anniversary and the months
    either side of it, the edges of every window: every rule ``Data`` and ``proj_len()``
    hold is anchored at an anniversary, on columns constant within a policy year, and a
    count crosses 0 only in an anniversary's month or the month after it, so these months
    reach every outcome of a rule that every month would.
    """
    end = p.proj_len()
    if SEC_FULL:
        return [m for m in range(1, end) if m % 12 in (11, 0, 1)]
    paid = 12 * p.prem_term()
    months = {1, 11, 12, 13, paid - 1, paid, paid + 1, end - 13, end - 12, end - 1}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        found += [(point_id, d) for d in _every_state_months(projection(s, key))]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    return _sec_inputs(root, table), table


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


# The loan rate the every-state test's first set of inputs runs S at, the 約款's ceiling,
# under which the balances grow faster.
CEILING = {"i_loan": 0.08}

# The S points whose opening state is more than a count, which the every-state test's
# default run restates: the 学資 points, whose waived strand is carried, and the APL and
# loan points, whose balance is.
STATEFUL_POINTS = (2, 3, 4, 5, 8, 9)


def test_every_state_s_reaches_is_accepted_in_force(tmp_path):
    """Every state ``Endowment_JP_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``JPLIB_SEC_FULL=1`` at every anniversary and the months either side of it
    (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it, and
    no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  The
    test runs on each set of inputs on which the states differ (precised at M9), the
    default run on the first, and asserts which states each moves:

    * the ceiling's, under :data:`CEILING`, the 約款's 8%, under which every balance grows
      faster: by default on :data:`STATEFUL_POINTS`, the points whose state is more than a
      count, and with ``JPLIB_SEC_FULL=1`` on S's nine points and eight variants, which add
      a 学資 point paying to maturity, both loans on the 学資 cell, the APL's advance at its
      cap, the dynamic multiplier off 1 and at its cap, and each life's mortality capped,
      the 契約者's waiving every paying policy;
    * and with ``JPLIB_SEC_FULL=1``, the splice's, the same points at the shipped loan rate,
      expense inflation at 0, which moves no state (:data:`SPLICED_REFS`), from which the
      ceiling moves the balances alone: no count reads the loan.

    S as shipped, under its own References, reaches the splice's states on its nine
    points, expense inflation moving no state, so it is not restated a third time.
    ``Endowment_JP_SEC`` refuses no state ``Endowment_JP_S`` reaches on these inputs, so
    none is set aside.
    """
    points = (_s_table_with_variants() if SEC_FULL
              else _s_table().loc[list(STATEFUL_POINTS)])
    sets = {"ceiling": CEILING, **({"spliced": SPLICED_REFS} if SEC_FULL else {})}
    models = {tag: mx.read_model(temp_inputs(tmp_path / f"{tag}_s", model_path(TWIN),
                                             model_points=points), name=_name(f"{tag}_s"))
              for tag in sets}
    try:
        for tag, refs in sets.items():
            for ref, value in refs.items():
                setattr(models[tag].Projection, ref, value)
        found, states = {}, {}
        for tag, refs in sets.items():
            s = models[tag]
            reached = _states(s)
            folder, rows = _restated(tmp_path / tag, s, reached)
            assert len(rows) == len(s.Data.model_point_table()) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder, refs)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
    finally:
        for model in models.values():
            model.close()
    assert not found, found
    if SEC_FULL:
        apart = _states_apart(states["spliced"], states["ceiling"])
        assert apart == {"loan_pp_prev_anniv_init", "loan_pp_init"}, apart


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell the projection asks
# first (JPLIB-SEC-PLAN.md §4; USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 9).  Each case
# is the shipped tables with one fault, read from a copy, refused by its Data cell alone,
# naming the file, the column and its lines, the header line 1, and through a projection of
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds M at ages 0 to 60 on lines 2 to 62, then F at 0 to 60 on lines 63 to 123;
# lapse_table.csv policy years 1 to 3 on lines 2 to 4; benefit_schedule_table.csv the
# staged grid's six payments, k = 3, 6, 12, 15, 18 and 20, on lines 2 to 7, and the
# single payment at 18 on line 8.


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


def _line(number):
    """The rows of a table on file line ``number``, the header line 1."""
    return lambda t: t.index == number - 2


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _appended(**row):
    return lambda table: pd.concat([table, pd.DataFrame([row])], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
DEFAULT_RATE = f"{LAPSE}: default_rate must be a number from 0 to 1; it is not on line "
K = f"{SCHEDULE}: k must be a whole number from 1, below 2**53; it is not on line "
PCT = f"{SCHEDULE}: benefit_pct must be a number from 0 to 1; it is not on line "


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 0, the table's first, to 60, its "
            f"last, one row an age, none below 0; " + "; ".join(faults))


YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap or a "
         f"repeat; ")


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, the schedule table by Data as it reads the
# model point table.  A value no point reads is refused too: no point reads F at 60.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _mort("M", 50)),
     "mort_age_first", RATE + "[52]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[37]", 1),
    ("an infinite rate no point reads", MORT,
     _written("mort_rate", float("inf"), _mort("F", 60)), "mort_age_first", RATE + "[123]",
     1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[103]", 1),
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.5, _mort("M", 60)),
     "mort_age_first", RATE + "[62]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _mort("F", 20)),
        _written("mort_rate", float("nan"), _mort("M", 20))),
     "mort_age_first", RATE + "[22, 83]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [37]", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 15)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [78]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 21)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [84]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("three ages missing", MORT,
     _dropped(lambda t: (t["sex"] == "F") & t["age"].between(50, 52)), "mort_age_first",
     _ages_apart("no line holds sex F, ages 50 to 52"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [103, 124]"), 1),
    ("an age below 0", MORT, _appended(sex="M", age=-1, mort_rate=0.001, provenance="x"),
     "mort_age_first", _ages_apart("age -1, below 0, is on lines [124]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", float("nan"),
                                           _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.5, _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", -0.1, _key_is("policy_year", 1)),
     "lapse_last_year", LAPSE_RATE + "[2]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a default rate past 1", LAPSE, _written("default_rate", 1.5,
                                              _key_is("policy_year", 1)),
     "lapse_last_year", DEFAULT_RATE + "[2]", 1),
    ("a blank default rate", LAPSE, _written("default_rate", float("nan"),
                                             _key_is("policy_year", 3)),
     "lapse_last_year", DEFAULT_RATE + "[4]", 1),
    ("a policy year not whole", LAPSE, _written("policy_year", 2.5,
                                                _key_is("policy_year", 2)),
     "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 2)), "lapse_last_year",
     YEARS + "no line holds policy_year 2", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "policy_year 3 repeats on lines [4, 5]", 1),
    ("no policy year 1", LAPSE, _dropped(_key_is("policy_year", 1)), "lapse_last_year",
     YEARS + "no line holds policy_year 1", 1),
    ("a policy year below 1", LAPSE,
     _appended(policy_year=0, lapse_rate=0.04, default_rate=0.01, provenance="x"),
     "lapse_last_year", YEARS + "policy_year 0, below 1, is on lines [5]", 1),
    ("a schedule named none", SCHEDULE, _written("schedule_id", "none", _line(2)),
     "schedule_last",
     f"{SCHEDULE}: schedule_id must be a name other than none; it is not on line [2]", 2),
    ("a blank schedule", SCHEDULE, _written("schedule_id", float("nan"), _line(8)),
     "schedule_last",
     f"{SCHEDULE}: schedule_id must be a name other than none; it is not on line [8]", 3),
    ("an anniversary not whole", SCHEDULE, _written("k", 6.5, _line(3)), "schedule_last",
     K + "[3]", 2),
    ("a payment at issue", SCHEDULE, _written("k", 0, _line(2)), "schedule_last",
     K + "[2]", 2),
    ("an anniversary written as text", SCHEDULE, _written("k", "ten", _line(4)),
     "schedule_last", K + "[4]", 2),
    ("an anniversary twice", SCHEDULE, _repeated(_line(4)), "schedule_last",
     f"{SCHEDULE}: a schedule must name each k once; schedule staged_0_1, k 12 is on lines "
     f"[4, 9]", 2),
    ("a payment past 1", SCHEDULE, _written("benefit_pct", 1.5, _line(7)), "schedule_last",
     PCT + "[7]", 2),
    ("a blank payment", SCHEDULE, _written("benefit_pct", float("nan"), _line(8)),
     "schedule_last", PCT + "[8]", 3),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file, edit,
                                                                  cell, message, point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Endowment_JP_S`` reads a blank rate as NaN, which its cap would keep and every flow
    carry; a key that is not whole, gapped or repeated, as a ``KeyError`` only where a
    projection reaches it, or as a wrong row; a schedule paying at issue, twice at one
    anniversary or more than the sum assured, as a value construction that pays what the
    contract does not.  Here the cell the projection asks first refuses each, naming the
    file, the column and its lines (:data:`UNREADABLE`), and so does a projection of a
    point that reads the table: the schedule's as the model point table is read.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, point).result_cf(), message)
    finally:
        model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_endowment_jp_s_reads_it(sec_model, tmp_path,
                                                                    grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Endowment_JP_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's keys and the model point table's ``duration_mth`` are written
    as floats, and every committed point projects what the committed tables project,
    exactly: :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"), SCHEDULE: as_float("k")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# Beside S as shipped: T6, result_pols, the product's own facts and K14's history
#
# Every test that reads S as shipped, swept, is in this class, whose fixture s_model is,
# so that S is closed as the class ends (s_model).


def _restated_from(tmp_path, tag, s_table, refs, rows):
    """S on ``s_table``, read from a copy of its inputs under ``refs``, and the SEC table
    the generator restates from it at ``rows``, ``(S point, month)``: ``(S model, SEC
    folder, SEC table)``; the caller closes the S model."""
    s = mx.read_model(temp_inputs(tmp_path / f"{tag}_s", model_path(TWIN),
                                  model_points=s_table), name=_name(f"{tag}_s"))
    for ref, value in refs.items():
        setattr(s.Projection, ref, value)
    table, companions = build_sec_table(
        dataclasses.replace(SPEC, derived=tuple(rows), future=()), s)
    assert companions == {}
    return s, _sec_inputs(tmp_path / f"{tag}_sec", table), table


# The loan rate the K14 balance test takes the history at, where today's is the shipped
# 2.40%, and the default multiplier it takes the APL point's at, a multiple of today's, so
# that the advance the year opened with is not the one today's default rate makes.
HISTORY_RATE = 0.04
HISTORY_MULT = 2.0


class TestBesideS:
    """T6, ``result_pols``, the committed rows against S, K14's history tests, the basis and
    inflation: the tests that read ``s_model``, with the product's facts between them."""

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Endowment_JP_S and its table generate
        today.

        Every row and column, the text cells, the basis and the opening state included: an
        edit to an S row the table copies or derives from, or to an S formula a row's state
        is read from, fails here until ``python tools/gen_sec_points.py Endowment_JP_SEC``
        regenerates it, in the same commit.  Text and integers compare exactly, and a float
        by its value, to 1e-12, because the text the writer picks for a computed float
        depends on the platform's parser (§5).
        """
        assert check_generated(SEC, s_model=s_model) == []

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                     s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the issue month and 0 in
        every other.  The counts and rates carry no inflation, so the shipped assumptions
        serve.
        """
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        assert twins == sorted(s_model.Data.model_point_table().index)
        for point_id in twins:
            p = _point(sec_model, point_id)
            mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
            assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                          *theirs.columns[1:]], point_id
            assert list(mine.columns) == RESULT_POLS, point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_two_clocks_on_the_shipped_points(self, sec_model):
        """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

        On a twin of S's new business the two coincide, and its policies enter as new
        business at ``t = 0``.  The 養老 anchor cell valued at 125 is in policy year 11, at
        attained age 40 at ``t = 0``, its anniversary on or before the valuation date 10
        and the first it makes 11, policy month 132, at ``t = 7``, where its premium falls;
        it has 235 months of cover left and no new business.  Valued at 120, its
        anniversary is the valuation date's, 10, both the anniversary on or before it and
        the first it makes, and its premiums fall at ``t = 0``, 12 and 24.  The 学資 point
        valued at 100 has a child of 8 and a 契約者 of 38 at ``t = 0``.  The point issued
        13 months on has nothing in force and nothing to do before ``t = 13``, and a frame
        of 277 months.  The anchor cell in its maturity month has a one-month frame, its
        survivors maturing there, none carried into ``t = 1``.  A timing the model does not
        know is refused rather than answered with another count, and so is a kind.
        """
        twin = _row(sec_model, "twin", 1, 0)
        assert [twin.duration_mth(t) for t in (0, 1, 359)] == [0, 1, 359]
        assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0),
                twin.pols_if(0)) == (0, 0.0, 1.0, 1.0)
        assert (twin.end_mth(), twin.proj_len(), twin.duration_init(),
                twin.anniv_first()) == (360, 360, 0, 0)
        old = _row(sec_model, "derived", 1, 125)
        assert (old.duration_mth(0), old.duration(0), old.policy_year(0), old.age(0)) == (
            125, 10, 11, 40)
        assert (old.duration_init(), old.anniv_first(), old.proj_len()) == (10, 11, 235)
        assert [t for t in range(30) if old.premiums(t) > 0.0] == [7, 19]
        assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
        on = _row(sec_model, "derived", 1, 120)
        assert (on.duration_init(), on.anniv_first()) == (10, 10)
        assert [t for t in range(30) if on.premiums(t) > 0.0] == [0, 12, 24]
        child = _row(sec_model, "derived", 4, 100)
        assert (child.age(0), child.age_ph(0), child.policy_year(0)) == (8, 38, 9)
        fut = _row(sec_model, "future", 2, -13)
        assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 277)
        assert not fut.is_active(12) and fut.is_active(13)
        assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0,
                                                                               1.0)
        last = _row(sec_model, "derived", 1, 359)
        assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 59, 30)
        assert last.pols_maturity(0) == last.pols_surv(0) > 0.0
        assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0
        _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")
        _refused(lambda: old.claims(0, "SURRENDER"), "invalid kind")

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself,
        so each committed row is compared with its S point frame by frame and cell by cell,
        at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the
        fourteen derived rows from their months, and the row issued 13 months on from S's
        issue month, all to 1e-9 relative with no absolute floor but on the residuals,
        every cell but those expense inflation moves (:func:`_continues_s`), which the
        inflation test holds.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found = []
        for point_id in table.index:
            kind, month = table.at[point_id, "row_kind"], int(table.at[point_id,
                                                                       "source_mth"])
            if kind == "twin":
                continue
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert not found, found[:20]

    def test_the_waived_strand_is_read_from_the_model_point_not_rebuilt(self, s_model,
                                                                        tmp_path):
        """The waived count at the valuation instant is history, read and not rebuilt from
        issue at today's 契約者 loading (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.4).

        ``Endowment_JP_S`` builds the waived strand from issue at the loading it is given,
        so a model that dropped the column and did the same would pass the splice, since S
        and the splice recompute alike.  So the 学資 anchor cell valued at 133 is read from
        S run on a 契約者 loading of 2, twice today's, until then, and projected at today's
        1: it opens with the waived count that history left, about twice today's, and the
        paying count beside it, and its first month moves both at today's rates, the
        waived strand gaining what the paying one's 契約者 decrement loses.
        """
        history = _s_table().loc[[2]].assign(wv_load=2.0)
        s, folder, table = _restated_from(tmp_path, "waived", history, {}, [(2, 133)])
        try:
            at = table["source_mth"] == 133
            table.loc[at, "wv_load"] = 1.0
            model = mx.read_model(_sec_inputs(tmp_path / "today", table),
                                  name=_name("waived"))
            try:
                p = _row(model, "derived", 2, 133)
                hist, shipped = _point(s, 2), _point(s_model, 2)
                assert p.pols_wv(0) == hist.pols_wv(133)
                assert p.policy_count() == hist.pols_if_pay(133)
                assert p.pols_wv(0) > 1.9 * shipped.pols_wv(133)
                assert p.wv_load() == 1.0 and hist.wv_load() == 2.0
                lp, h = p.pols_if_pay(0), p.pols_wv(0)
                q_m, w_m = p.mort_rate_mth(0), p.lapse_rate_mth(0)
                assert (p.ph_sex(), p.age_ph(0)) == ("M", 41)
                q_p = 1.0 - (1.0 - min(p.mort_rate_at_age("M", 41) * 1.0, 1.0)) ** (
                    1.0 / 12.0)
                assert p.mort_rate_ph_mth(0) == q_p
                assert p.pols_if_pay(1) == pytest.approx(
                    lp * (1 - q_m) * (1 - q_p) * (1 - w_m), rel=1e-15)
                assert p.pols_wv(1) == pytest.approx(
                    (h * (1 - q_m) + lp * (1 - q_m) * q_p) * (1 - w_m), rel=1e-15)
                assert p.check_pols_roll_fwd() and p.check_net_cf()
            finally:
                model.close()
        finally:
            s.close()

    def test_the_balances_are_read_from_the_model_point_not_recompounded(self, s_model,
                                                                         tmp_path):
        """The 契約者貸付 and the APL balance at the valuation instant are history, read and
        not recompounded from issue at today's rate (UKLIB-SEC-PLAN.md K14;
        JPLIB-SEC-PLAN.md §6.4, §9 item 10).

        ``Endowment_JP_S`` compounds every balance from issue at today's ``i_loan``, which
        rose from 2.00% to 2.40% in 2025 [S9], and which carriers revise on existing loans,
        and makes every APL advance at today's default rate, so a model that dropped the
        columns and did the same would pass the splice, since S and the splice recompute
        alike.  So the loan point valued at 126, d0 10, and the APL point valued at 186,
        d0 15, are read from S run at a rate of 4% until then, the APL point at twice
        today's default multiplier too (:data:`HISTORY_MULT`), and projected at the
        shipped 2.40% and multiplier, the figures worked by hand:

        * the loan point's draw at issue is half the value at anniversary 1, ¥50,138.88,
          and its balance at anniversary 10 the draw at 4% for ten years, ``50,138.88 x
          1.04^10 = 74,217.79``, where today's rate gives ``x 1.024^10 = 63,558.58``; it is
          the balance the valuation year's benefits are netted off, the month-0 death
          benefit ``5,000,000 - 74,217.79 = 4,925,782.21``; at anniversary 11 it is that
          balance a year on at today's rate, ``x 1.024 = 75,999.02``, where S at 4% gives
          77,186.50;
        * the APL point's balance at anniversary 15 is ¥49,130.35 at 4% and twice the
          default rate, where today's rate and multiplier give ¥21,351.33, and the advance
          made there, ¥2,173.68, the premium of ¥181,140 at twice the year's default rate
          of 0.6%, is carried beside it, where today's multiplier advances ¥1,086.84; at
          anniversary 16 the two are a year on at today's rate, ``51,304.03 x 1.024 =
          52,535.33``, where S at 4% and twice the rate gives 53,356.19, S as shipped
          22,976.69, and the year's advance made at today's default rate 51,422.41.
        """
        history = _s_table().loc[[8, 9]]
        today = history.at[8, "apl_default_mult"]
        history.loc[8, "apl_default_mult"] = HISTORY_MULT * today
        s, _, table = _restated_from(tmp_path, "loan", history, {"i_loan": HISTORY_RATE},
                                     [(9, 126), (8, 186)])
        model = None
        try:
            table.loc[table["source_mth"] == 186, "apl_default_mult"] = today
            model = mx.read_model(_sec_inputs(tmp_path / "today", table),
                                  name=_name("loan"))
            loan = _row(model, "derived", 9, 126)
            draw = 0.5 * loan.cv_pp(1)
            assert draw == pytest.approx(50138.88, abs=0.01)
            assert loan.loan_pp_prev_anniv_init() == loan.loan_pp_init()
            assert loan.loan_pp(10) == pytest.approx(draw * 1.04 ** 10, rel=1e-12)
            assert loan.loan_pp(10) == pytest.approx(74217.79, abs=0.01)
            assert _point(s_model, 9).loan_pp(10) == pytest.approx(63558.58, abs=0.01)
            assert loan.death_ben_pp(0) == pytest.approx(4925782.21, abs=0.01)
            assert loan.claims(0, "LAPSE") == pytest.approx(
                (loan.cv_at_m(127) - loan.loan_pp(10)) * loan.pols_lapse(0), rel=1e-12)
            assert loan.loan_pp(11) == pytest.approx(loan.loan_pp(10) * 1.024, rel=1e-15)
            assert loan.loan_pp(11) == pytest.approx(75999.02, abs=0.01)
            assert _point(s, 9).loan_pp(11) == pytest.approx(77186.50, abs=0.01)
            apl = _row(model, "derived", 8, 186)
            assert (apl.apl_default_mult(), _point(s, 8).apl_default_mult()) == (1.0, 2.0)
            assert apl.loan_pp(15) == pytest.approx(49130.35, abs=0.01)
            assert _point(s_model, 8).loan_pp(15) == pytest.approx(21351.33, abs=0.01)
            advance = apl.loan_pp_init() - apl.loan_pp_prev_anniv_init()
            assert advance == pytest.approx(181140.0 * 0.006 * 2.0, rel=1e-12)
            assert apl.apl_advance_py(15) == pytest.approx(1086.84, abs=0.01)
            assert apl.loan_pp(16) == pytest.approx(apl.loan_pp_init() * 1.024, rel=1e-15)
            assert apl.loan_pp(16) == pytest.approx(52535.33, abs=0.01)
            assert _point(s, 8).loan_pp(16) == pytest.approx(53356.19, abs=0.01)
            assert _point(s_model, 8).loan_pp(16) == pytest.approx(22976.69, abs=0.01)
            for p in (loan, apl):
                assert all(p.cells[check]() is True for check in CHECKS)
        finally:
            if model is not None:
                model.close()
            s.close()

    def test_the_basis_is_the_point_s_own(self, s_model, tmp_path):
        """The cash-value basis fixed at issue is each point's, not one Reference's
        (JPLIB-SEC-PLAN.md H3, K17, §9 item 11).

        ``Endowment_JP_S`` holds ``i_cv``, ``alpha`` and ``i_std`` as References, one
        vintage's for every point.  Here each is a column, every generated row carrying
        S's.  The 養老 anchor cell written with a cash-value rate of 2%, a reserve rate of
        1.5% and an acquisition deduction of 0.3 of the premium, beside the anchor cell at
        the shipped basis in the same table, projects what S projects with its three
        References set to match, in every cell, while the anchor cell beside it projects
        what S projects as shipped, in its reports: one block holds two vintages, each
        column read.  The reserve identity ``check_surr_charge`` asserts holds only where
        the two rates are one, as ``Endowment_JP_S`` writes: on the first it fails, as S's
        does under the same References, and on the second it holds.
        """
        table = _committed()
        other = table.loc[[1]].assign(policy_id="EN-JP-0001-B", i_cv=0.02, i_std=0.015,
                                      alpha=0.3)
        other.index = pd.Index([table.index.max() + 1], name="point_id")
        model = mx.read_model(_sec_inputs(tmp_path / "sec", pd.concat([table, other])),
                              name=_name("basis"))
        s = mx.read_model(model_path(TWIN), name=_name("basis_s"))
        try:
            s.Projection.i_cv, s.Projection.i_std, s.Projection.alpha = 0.02, 0.015, 0.3
            sp = _point(s, 1)
            _sweep_s(sp)
            mine = _point(model, other.index[0])
            assert (mine.i_cv(), mine.i_std(), mine.alpha()) == (0.02, 0.015, 0.3)
            assert (_point(model, 1).i_cv(), _point(model, 1).alpha()) == (0.01, 0.25)
            assert _compare(sp, mine, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == []
            assert mine.check_surr_charge() is False and sp.check_surr_charge() is False
            assert _point(model, 1).check_surr_charge() is True
            shipped = _point(s_model, 1)
            for report in ("result_cf", "result_pols"):
                assert frame_mismatches(shipped.cells[report](),
                                        _point(model, 1).cells[report](),
                                        atol=0.0) == [], report
            assert _point(model, 1).cv_pp(10) != mine.cv_pp(10)
        finally:
            s.close()
            model.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance is in valuation-date yen, for every point alike (D7).

        At the shipped 1%, the factor at ``t`` is ``1.01^(t // 12)`` on every point,
        whatever its duration, stepping on the valuation date's anniversaries.  So the 養老
        anchor cell valued at 125 pays S's month-``125 + t`` maintenance deflated by the
        inflation S had applied by then, ``1.01^(t // 12 - (125 + t) // 12)``, and the
        point issued 13 months on pays S's maintenance a year of inflation earlier than
        S's issue month would.  Acquisition is not inflated on either.  This is the only
        test that sees inflation run on the valuation clock: the splice sets the rate to
        0, and on a point issued at ``t = 0`` the clocks agree.
        """
        assert sec_model.Projection.inflation_rate == INFLATION
        p, s = _row(sec_model, "derived", 1, 125), _point(s_model, 1)
        fut = _row(sec_model, "future", 2, -13)
        for t in (0, 11, 12, 30):
            assert p.inflation_factor(t) == fut.inflation_factor(t) == (
                (1 + INFLATION) ** (t // 12))
        for t in range(p.proj_len()):
            assert p.expenses(t) == pytest.approx(
                s.expenses(125 + t) * (1 + INFLATION) ** (t // 12 - (125 + t) // 12),
                rel=1e-12), t
        s2 = _point(s_model, 2)
        acq = s2.expense_acq
        for t in range(13, fut.proj_len()):
            issued = acq if t == 13 else 0.0
            maint = (fut.expenses(t) - issued) / fut.pols_if(t) if fut.pols_if(t) else 0.0
            want = ((s2.expenses(t - 13) - issued) / s2.pols_if(t - 13)
                    if s2.pols_if(t - 13) else 0.0)
            assert maint == pytest.approx(
                want * (1 + INFLATION) ** (t // 12 - (t - 13) // 12), rel=1e-12), t


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """¥50,000 and 90% of the annual premium per policy issued, in the issue month.

    On every committed point, what ``expenses(t)`` holds beyond its maintenance part is
    ``50,000 * policy_count()`` in the issue month, ``t = -duration_mth``, and 0 in every
    other month, to 1e-9, and the commission beyond its renewal part, 3% of the premium on
    the paying strand at each anniversary of policy years 2 to the premium term's last, is
    ``0.9 * premium_pp() * policy_count()`` there and 0 elsewhere: the twins of S's new
    business bear both at ``t = 0``, the point issued 13 months on at ``t = 13``, and the
    points already in force never, though on the valuation clock their row 0 is ``t = 0``.
    ``Endowment_JP_S`` charges both at ``t = 0`` on the count in force there, which on a
    point issued at the valuation date is the issued count, so the twins agree with S at
    any count.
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
        renew = [p.comm_renewal_rate * p.premium_pp() * p.pols_if_pay(t)
                 if p.is_active(t) and p.duration_mth(t) % 12 == 0
                 and 12 <= p.duration_mth(t) < 12 * p.prem_term() else 0.0 for t in ts]
        init = [p.commissions(t) - renew[t] for t in ts]
        assert init == pytest.approx([p.comm_init_rate * p.premium_pp() * p.policy_count()
                                      if t == issue else 0.0 for t in ts],
                                     abs=1e-9), point_id
        assert (issue in ts) == (sum(acq) > 0.0), point_id
        _release(sec_model, key)


def test_the_contract_runs_on_the_policy_clock(sec_model):
    """The premiums, renewal commission, the staged benefits, maturity, the 契約者's
    decrement and the APL fall where the policy clock puts them, wherever the frame opens
    (R1a).

    ``Endowment_JP_S`` tests ``t % 12 == 0`` for a premium and a default, ``(t + 1) % 12 ==
    0`` for a staged payment, ``t == proj_len() - 1`` for maturity, ``t < 12 m`` for the
    契約者's decrement and ``policy_year(t)`` for renewal commission, each of which is the
    policy's month only on a point issued at ``t = 0``.  The refused-waiver 学資 point
    valued at 100 pays its annual premiums at ``t = 8``, 20, ... 92, policy months 108 to
    192, with renewal commission on each, 3%, and none from 払込満了, policy month 204, at
    ``t = 104``, where its 契約者's decrement ends; its 学資金 fall at the ends of policy
    months 143, 179, 215 and 239, the anniversaries 12, 15, 18 and 20, at ``t = 43``, 79,
    115 and 139, and its maturity at the end of policy month 263, at ``t = 163``.  The 学資
    anchor cell issued 13 months on pays its first premium and the initial commission at
    ``t = 13``, and at 25 its first renewal premium, with renewal commission.  And the APL
    point valued at 186 advances at ``t = 6``, 18, ..., policy months 192 to 348, at the
    default rate of each anniversary, and in no other month.
    """
    child = _row(sec_model, "derived", 4, 100)
    assert [t for t in range(child.proj_len()) if child.premiums(t) > 0.0] == list(
        range(8, 93, 12))
    for t in range(8, 93, 12):
        assert child.commissions(t) == pytest.approx(
            0.03 * child.premium_pp() * child.pols_if_pay(t), rel=1e-15)
    assert [t for t in range(child.proj_len()) if child.claims(t, "STAGED") > 0.0] == [
        43, 79, 115, 139]
    assert [t for t in range(child.proj_len())
            if child.claims(t, "MATURITY") > 0.0] == [163]
    assert [t for t in range(child.proj_len()) if child.mort_rate_ph(t) > 0.0] == list(
        range(104))
    fut = _row(sec_model, "future", 2, -13)
    assert [t for t in range(40) if fut.premiums(t) > 0.0] == [13, 25, 37]
    assert fut.commissions(13) == pytest.approx(0.9 * 108564.0, rel=1e-15)
    assert fut.commissions(25) == pytest.approx(0.03 * fut.premiums(25), rel=1e-15)
    apl = _row(sec_model, "derived", 8, 186)
    advancing = [t for t in range(apl.proj_len()) if apl.apl_advance_pp(t) > 0.0]
    assert advancing == list(range(6, 163, 12))
    assert advancing == [t for t in range(apl.proj_len()) if apl.default_rate(t) > 0.0]
    for t in advancing:
        assert apl.apl_advance_pp(t) == pytest.approx(
            181140.0 * apl.default_rate(t), rel=1e-15)


# ---------------------------------------------------------------------------
# The claims' total in S's order
#
# A compensated sum's order shows where a term lies below the rounding error the others'
# sum leaves, by less than that error's last bit, as in (1, 2**-53, 2**-106, 2**-106)
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).  No committed
# point reaches it, but an accepted input does (M5's review): S point 4's twin, the 学資
# cell with the waiver, in force at 35, on the schedule tiny, staged_0_1 but for its
# payment at anniversary 3, TINY_SHARE of the sum assured, as (the columns it changes).
# Its mortality factor, paying count and share waived bring month 0's deaths and
# surrenders to one binade, rounding a tie down, and leave the staged benefit and the
# 契約者's death claim each between a quarter and a half of the last bit of the error.
TINY_SHARE = 4.7387729453712844e-36
TINY_ROW = {"duration_mth": 35, "schedule_id": "tiny", "row_kind": "derived",
            "mort_adj": 40.308172578221836, "policy_count": 1.8094816078695797e-19,
            "pols_wv_init": 1.0, "wv_frac": 0.9999999999990905}


def _with_tiny(table):
    """The schedule table with ``tiny`` beside the others: ``staged_0_1`` with its
    payment at anniversary 3 :data:`TINY_SHARE` of the sum assured."""
    tiny = table[table["schedule_id"] == "staged_0_1"].copy()
    tiny["schedule_id"] = "tiny"
    tiny.loc[tiny["k"] == 3, "benefit_pct"] = TINY_SHARE
    return pd.concat([table, tiny], ignore_index=True)


def _neumaier(terms):
    """``terms`` summed as Python's ``sum`` sums floats from Python 3.12, on any Python:
    from the int 0, each addition's rounding error carried, Neumaier's way, and added back
    at the end where it is finite and not 0 (CPython's ``builtin_sum_impl``)."""
    total, c, first = 0, 0.0, True
    for x in terms:
        if first:
            total, first = total + x, False
            continue
        t = total + x
        if abs(total) >= abs(x):
            c += (total - t) + x
        else:
            c += (x - t) + total
        total = t
    if c and math.isfinite(c):
        total += c
    return total


def test_the_claims_total_is_s_sum_in_s_order_where_the_order_shows(tmp_path):
    """``claims(t)`` is ``sum`` over the five kinds in ``Endowment_JP_S``'s order, to the
    last bit, on a row where the order shows (JPLIB-SEC-PLAN.md §4).

    S totals its kinds with Python's ``sum``, which compensates from Python 3.12,
    Neumaier's way, and adds left to right on 3.11; this model's total is the same ``sum``
    over the same kinds in the same order, and the C step's the compensated loop written
    out (§6.4, *C*).  No committed point shows the order, every order of the kinds summing
    to the same bits in every month, but an accepted input does (:data:`TINY_ROW`): read
    on a copy of the tables holding the schedule ``tiny`` (:func:`_with_tiny`), the point
    projects 229 months and every check is True.  In month 0 a compensated sum with
    ``DEATH`` last, on any Python (:func:`_neumaier`), parts from one in S's order, and in
    every month of the frame the total must be ``sum`` of the kinds in S's order, by
    ``float.hex``: so a total in another order fails in month 0 wherever ``sum``
    compensates, and on Python 3.11, where it adds left to right, T1 holds the order on the
    twins.  The C step's compensated total is held on this row.
    """
    row = _committed().loc[[_label(_committed(), "twin", 4, 0)]].assign(**TINY_ROW)
    row.index = pd.Index([1], name="point_id")
    model = mx.read_model(_sec_inputs(tmp_path, row, {SCHEDULE: _with_tiny}),
                          name=_name("order"))
    try:
        p = _point(model, 1)
        assert p.proj_len() == 229 and all(p.cells[check]() is True for check in CHECKS)
        kinds = [_code(p, kind) for kind in KINDS]
        terms = [p.claims(0, kind) for kind in kinds]
        assert terms[2] == 0.0 and 0.0 < terms[1] < 1e-29 and 0.0 < terms[4] < 1e-29, terms
        assert float(_neumaier(terms[1:] + terms[:1])).hex() != float(
            _neumaier(terms)).hex(), terms
        for t in range(p.proj_len()):
            values = [p.claims(t, kind) for kind in kinds]
            assert p.claims(t).hex() == float(sum(values)).hex(), (t, values)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# The caps on mortality, a NaN that reaches a cap, and the checks
#
# mort_rate and mort_rate_ph cap the annual rate at 1 with the bound second, as
# Endowment_JP_S does.  At the shipped tables and factors the product stays below 1 on
# every point, and Data refuses a table rate past 1, so each cap binds through its factor
# alone: variant 15, S point 1 with a mortality factor of 200, takes the insured's annual
# rate past 1 at attained age 57, policy month 324, where it stays to maturity; variant 16,
# S point 2 with a 契約者 loading of 1,000, takes the 契約者's past 1 at attained age 39,
# policy month 108, where it stays to 払込満了, every paying policy waived there.  Each in a
# copy of S's table.  As (the variant, the rate cell, the first capped policy month, the
# policy month the cap ends at, the count the capped decrement empties).
CAPS = [
    pytest.param(15, "mort_rate", 324, 360, "pols_if", id="the insured's cap"),
    pytest.param(16, "mort_rate_ph", 108, 204, "pols_if_pay", id="the 契約者's cap"),
]


@pytest.mark.parametrize("variant, rate, first, until, count", CAPS)
def test_an_annual_mortality_past_1_is_capped_in_both_models(tmp_path, variant, rate, first,
                                                             until, count):
    """Where an annual mortality product passes 1, both models' rate is 1.

    On each variant of :data:`CAPS`, ``Endowment_JP_S``'s product of the factor and the
    table rate passes 1 in policy month ``first`` and stays past it to ``until``, the
    insured's to maturity and the 契約者's to 払込満了, where its decrement ends.  Both
    models cap it: the annual rate and the monthly one, ``1 - (1 - q)^(1/12)``, are 1.0 in
    every one of those months, the float, not the int 1, which compares equal to it, and
    S's are floats below 1 in every month before.  So every policy the decrement takes
    from leaves in the first capped month, the insured's every policy in force by death,
    the 契約者's every paying policy into the waived strand, and none is left after it.

    Four rows of the variant, built from S by the generator: issued at the valuation date
    and 12 months after it, and restated in force in the month before the cap, opened with
    S's state there, each compared with S in every cell, the capped months included, as
    T1, T3 and the splice compare them, to 1e-9 relative with no absolute floor, but for
    the residuals, which keep the floor of 1e-9; and restated five months into the capped
    years, opened with one paying policy beside S's state, since S's paying count there is
    0.  On each, the rate is 1.0 from its first capped month, every policy the decrement
    takes from leaves in it, and its count is 0.0 after it; every report holds finite
    floats alone.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table_with_variants().loc[[variant]]),
                      name=_name("capped_s"))
    sec = None
    monthly = f"{rate}_mth"
    try:
        for ref, value in SPLICED_REFS.items():
            setattr(s.Projection, ref, value)
        sp = _point(s, variant)
        capped = range(first, until)
        for cell in (rate, monthly):
            assert all(type(sp.cells[cell](t)) is float and sp.cells[cell](t) < 1.0
                       for t in range(first))
            assert [(type(sp.cells[cell](t)), sp.cells[cell](t)) for t in capped] == [
                (float, 1.0)] * len(capped)
        _sweep_s(sp)
        assert sp.cells[count](first) > 0.0
        assert [sp.cells[count](t) for t in range(first + 1, sp.proj_len())] == [0.0] * (
            sp.proj_len() - first - 1)
        spec = dataclasses.replace(SPEC, derived=((variant, first - 1), (variant, first + 5)),
                                   future=((variant, 12),))
        rows, companions = build_sec_table(spec, s)
        assert companions == {}
        at = rows["source_mth"] == first + 5
        assert (rows.loc[at, "policy_count"] == 0.0).all()
        rows.loc[at, "policy_count"] = 1.0
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows), name=_name("capped"))
        for ref, value in SPLICED_REFS.items():
            setattr(sec.Projection, ref, value)
        # Each row with the month its rate is first capped, on its own clock, and the
        # exemptions of its comparison with S: none for the row S's count does not open.
        cases = ((("twin", variant, 0), first, TWIN_EXEMPT_DEFAULT | SPEC.exempt),
                 (("future", variant, -12), first + 12, FUTURE_EXEMPT),
                 (("derived", variant, first - 1), 1, SPLICE_EXEMPT),
                 (("derived", variant, first + 5), 0, None))
        for case, start, exempt in cases:
            p = _row(sec, *case)
            if exempt is not None:
                assert _compare(sp, p, case[2], exempt) == [], case
            end = start + until - first - (5 if case[2] == first + 5 else 0)
            for cell in (rate, monthly):
                assert [(type(p.cells[cell](t)), p.cells[cell](t))
                        for t in range(start, end)] == [(float, 1.0)] * (end - start), case
            assert p.cells[count](start) > 0.0, case
            later = range(start + 1, p.proj_len())
            assert [p.cells[count](t) for t in later] == [0.0] * len(later), case
            for report in ("result_cf", "result_pols"):
                frame = p.cells[report]()
                assert (frame.dtypes == "float64").all(), (case, report)
                assert np.isfinite(frame.to_numpy()).all(), (case, report)
    finally:
        if sec is not None:
            sec.close()
        s.close()


# The loan rate at the 約款's ceiling, i_loan_max, 8%, which the model accepts, and the
# first policy month of variant 13 under it whose death benefit, the sum assured net of the
# balance, is below 0, from which it stays below 0 to maturity.
FLOOR_RATE = 0.08
PAST_THE_SUM_ASSURED = 300


def test_a_death_benefit_is_floored_where_the_balance_passes_the_sum_assured(tmp_path):
    """The 養老 death claim is ``max(S - L, 0) D(t)``, floored at 0 in both models.

    ``Endowment_JP_S`` tests no balance against the value: each APL advance is held to the
    value at the next anniversary free of the balance, but the balance then grows at
    ``i_loan`` with no 失効 when it passes the value, and is never repaid
    (JPLIB-SEC-PLAN.md §6.4, *S's own defects met*), a defect this model keeps.  At the
    shipped 2.40% the balance stays below the sum assured on every row of the grid
    (:data:`AT_VALUATION`'s note).  At the 約款's ceiling of 8%, which the model accepts,
    variant 13, S point 8 at a hundred times the default rate, carries a balance past the
    sum assured from policy month :data:`PAST_THE_SUM_ASSURED` to maturity, so that the
    death benefit is below 0 in each of those months.  There both models pay no death
    claim where deaths are above 0, and in every month before it each pays the benefit
    times the deaths.  The variant's twin,
    and the variant restated at the month before, opened with S's state there under the
    same rate, are each compared with S in every cell first, as T1 and the splice compare
    them.  A floor removed would pay the balance's negative.
    """
    refs = {**SPLICED_REFS, "i_loan": FLOOR_RATE}
    before = PAST_THE_SUM_ASSURED - 1
    s, folder, _ = _restated_from(tmp_path, "floor", _s_table_with_variants().loc[[13]],
                                  refs, [(13, before)])
    sec = None
    try:
        sp = _point(s, 13)
        _sweep_s(sp)
        sec = mx.read_model(folder, name=_name("floor"))
        for ref, value in refs.items():
            setattr(sec.Projection, ref, value)
        rows = ((_row(sec, "twin", 13, 0), 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt),
                (_row(sec, "derived", 13, before), before, SPLICE_EXEMPT))
        for p, month, exempt in rows:
            assert _compare(sp, p, month, exempt) == [], month
        for p, month in ((sp, 0), *((p, month) for p, month, _ in rows)):
            label = "S" if p is sp else month
            kind = "DEATH" if p is sp else _code(p, "DEATH")
            negative = [t for t in range(p.proj_len()) if p.death_ben_pp(t) < 0.0]
            assert negative == list(range(PAST_THE_SUM_ASSURED - month, p.proj_len())), label
            for t in range(p.proj_len()):
                claim = p.claims(t, kind)
                assert p.pols_death(t) > 0.0, (label, t)
                if t in negative:
                    assert p.loan_pp(p.duration(t)) > p.sum_assured(), (label, t)
                    assert claim == 0.0, (label, t)
                else:
                    assert claim == p.death_ben_pp(t) * p.pols_death(t), (label, t)
    finally:
        if sec is not None:
            sec.close()
        s.close()


def _nan_rate(sx, z):
    """NaN, what a blank rate carries: the formula a test puts in place of the table
    lookup's."""
    return float("nan")


def _nan_in_month(t):
    """NaN, as :func:`_nan_rate`, for a cell of the month."""
    return float("nan")


def _nan_at_elapsed(u):
    """NaN, as :func:`_nan_rate`, for a value at an elapsed month."""
    return float("nan")


def _nan_value():
    """NaN, as :func:`_nan_rate`, for a cell without parameters."""
    return float("nan")


def _nan_at_anniversary(k):
    """NaN, as :func:`_nan_rate`, for a value or a balance at an anniversary."""
    return float("nan")


def _finite(p, value):
    """Whether ``value`` is a finite float: a count the NaN must not reach, so that the
    NaN of the claim it weights is the floor's."""
    return type(value) is float and math.isfinite(value)


def _the_premium_s(p, value):
    """Whether ``value`` is the APL's advance at anniversary 0 at the premium's, the
    premium times the default rate: the advance's cap, written premium first, reading a
    room that is NaN as no bound, where a room floored with the bound first would be 0
    and advance nothing."""
    return value == p.premium_pp() * p.default_rate_py(0)


# A NaN sent to each cap and floor, as (the cap or the floor, the cell whose formula is
# replaced by one returning NaN, the S point whose twin reads it, and the calls: each
# must give the float NaN, or, where it names one, what its predicate asks).  Every input
# that feeds them is a column or a table row Data refuses blank, so no input sends one,
# and the formula that feeds each is replaced on a model read for the test, which modelx
# allows: the table rate, both mortality caps'; the lapse table's, the surrender cap's and
# the waived strand's; the default multiplier, the default cap's and then the APL's, its
# advance written premium first; the value at an elapsed month, the dynamic clamp's two
# floors and its cap, on a point with the dynamic surrender, whose surrenders it makes
# NaN; and the five floors of a value at 0, each on a point without it, whose counts stay
# finite, so that the claim's NaN is the floor's: the balance, the death claim's, max(DB,
# 0) D; the policy value at an anniversary, cv_pp's, max(W(k) - SC(k), 0); the policy
# value at an elapsed month, cv_at_m's, max(W(u) - SC(u), 0); the value at an elapsed
# month, the surrender claim's, max(CV(u) - L, 0) Sr; and the balance, the APL's room,
# max(CV(k + 1) - L(k), 0), the bound of the advance's cap, which reads a room that is
# NaN as no bound, so that there the advance is the premium's (_the_premium_s).  A bound
# written first would turn each NaN into the bound, a blank input read as certain death or
# certain surrender, a value or a room of 0, and every flow finite.
NAN_CAPS = [
    ("the insured's mortality cap, min(q, 1.0)", "mort_rate_at_age", _nan_rate, 1,
     [("mort_rate", (0,)), ("mort_rate", (359,)), ("mort_rate_mth", (0,)),
      ("pols_if", (1,))]),
    ("the 契約者's mortality cap, min(q_p, 1.0)", "mort_rate_at_age", _nan_rate, 2,
     [("mort_rate_ph", (0,)), ("mort_rate_ph", (203,)), ("mort_rate_ph_mth", (0,)),
      ("pols_wv", (1,))]),
    ("the surrender cap, min(w, 1.0)", "lapse_rate_base", _nan_in_month, 1,
     [("lapse_rate", (0,)), ("lapse_rate_mth", (0,)), ("pols_if", (1,))]),
    ("the waived strand's surrender cap, min(m w_m, 1.0)", "lapse_rate_base",
     _nan_in_month, 2, [("pols_wv", (1,)), ("pols_wv_at", (0, "AFT_DECR"))]),
    ("the default cap, min(u m, 1.0), and the APL's", "apl_default_mult", _nan_value, 8,
     [("default_rate_py", (0,)), ("default_rate", (0,)), ("apl_advance_py", (0,)),
      ("apl_advance_pp", (0,)), ("loan_pp", (1,)), ("premiums", (0,))]),
    ("the dynamic clamp, min(max(1 + beta x, 1), cap)", "cv_at_m", _nan_at_elapsed, 6,
     [("dyn_lapse_factor", (0,)), ("lapse_rate", (0,))]),
    ("the death claim's floor, max(DB, 0) D", "loan_pp", _nan_at_anniversary, 1,
     [("death_ben_pp", (0,)), ("claims", (0, "DEATH")), ("claims", (359, "DEATH")),
      ("pols_death", (0,), _finite)]),
    ("cv_pp's floor, max(W(k) - SC(k), 0)", "pol_val_pp", _nan_at_anniversary, 1,
     [("surr_val_pp", (1,)), ("cv_pp", (1,)), ("cv_pp", (29,))]),
    ("cv_at_m's floor, max(W(u) - SC(u), 0)", "pol_val_at_m", _nan_at_elapsed, 1,
     [("cv_at_m", (1,)), ("claims", (0, "LAPSE")), ("pols_lapse", (0,), _finite)]),
    ("the surrender claim's floor, max(CV(u) - L, 0) Sr", "cv_at_m", _nan_at_elapsed, 1,
     [("claims", (0, "LAPSE")), ("claims", (358, "LAPSE")), ("pols_lapse", (0,), _finite)]),
    ("the APL's room, max(CV(k + 1) - L(k), 0)", "loan_pp", _nan_at_anniversary, 8,
     [("apl_advance_py", (0,), _the_premium_s), ("apl_advance_pp", (0,), _the_premium_s)]),
]


@pytest.mark.parametrize("cap, cell, formula, s_point, calls", NAN_CAPS,
                         ids=[c[0] for c in NAN_CAPS])
def test_a_nan_that_reaches_a_cap_stays_nan(cap, cell, formula, s_point, calls):
    """A NaN that reaches a cap or a floor written with its bound second stays NaN, and is
    not read as the bound.

    ``min`` and ``max`` keep their first argument unless a later one compares past it, in
    modelx and compiled alike, and no comparison with NaN holds, so with its bound first
    each cap would turn a NaN into 1.0, and each floor into 0.  Each is written with its
    bound second, as ``Endowment_JP_S`` writes its caps, where it writes its floors with
    the bound first: the seven caps, the dynamic clamp's two floors and the five floors of
    a value at 0, the death claim's, ``cv_pp``'s, ``cv_at_m``'s, the surrender claim's and
    the APL's room (:data:`NAN_CAPS`).  The cell that feeds it is given a formula returning
    NaN on a model read for the test, on a point whose counts stay finite where a claim is
    asked, and every call must give the float NaN, but the APL's: its room is the bound of
    the advance's cap, written premium first, which reads a NaN bound as none, so the
    advance must be the premium times the default rate, where a room floored with the
    bound first would be 0.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", s_point, 0)
        lost = []
        for name, args, *want in calls:
            value = p.cells[name](*(_code(p, a) if isinstance(a, str) else a for a in args))
            if not (want[0](p, value) if want
                    else type(value) is float and math.isnan(value)):
                lost.append(f"{name}{args} = {value!r}")
        assert not lost, f"{cap} loses a NaN {cell}: {lost}"
    finally:
        model.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_issue(k):
    """A residual NaN at anniversary 0, the first a value check reads, and 0 elsewhere."""
    return float("nan") if k == 0 else 0.0


def _nan_in_the_last_year(k):
    """A residual NaN at ``proj_years() - 1``, the value roll's last year, 0 elsewhere."""
    return float("nan") if k == proj_years() - 1 else 0.0            # noqa: F821


def _nan_at_maturity(k):
    """A residual NaN at ``proj_years()``, the maturity anniversary, 0 elsewhere."""
    return float("nan") if k == proj_years() else 0.0                # noqa: F821


# Each check of the six, its residual, and the formulas that make the residual NaN at the
# first and at the last index of the check's own range, which NAN_INDEX gives on a point:
# the two monthly checks over the frame, t = 0 to proj_len() - 1; the value roll from
# anniversary 0 to proj_years() - 1, since it reads the value at k + 1; and the other
# three from 0 to proj_years(), the maturity anniversary.
NAN_CHECKS = [
    ("check_pols_roll_fwd", "check_pols_roll_fwd_resid", _nan_at_the_first_month,
     _nan_in_the_last_month),
    ("check_pol_val_roll_fwd", "check_pol_val_roll_fwd_resid", _nan_at_issue,
     _nan_in_the_last_year),
    ("check_pol_val_terminal", "check_pol_val_terminal_resid", _nan_at_issue,
     _nan_at_maturity),
    ("check_surr_charge", "check_surr_charge_resid", _nan_at_issue, _nan_at_maturity),
    ("check_staged_value", "check_staged_value_resid", _nan_at_issue, _nan_at_maturity),
    ("check_net_cf", "check_net_cf_resid", _nan_at_the_first_month,
     _nan_in_the_last_month),
]
NAN_INDEX = {
    _nan_at_the_first_month: lambda p: 0,
    _nan_in_the_last_month: lambda p: p.proj_len() - 1,
    _nan_at_issue: lambda p: 0,
    _nan_in_the_last_year: lambda p: p.proj_years() - 1,
    _nan_at_maturity: lambda p: p.proj_years(),
}
assert tuple(c[0] for c in NAN_CHECKS) == CHECKS


@pytest.mark.parametrize("check, resid, first, last", NAN_CHECKS,
                         ids=[c[0] for c in NAN_CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, first, last):
    """Each check returns False where its residual is NaN at one index of its range (USLIB
    §7.1, *Precised at M3*, item 11).

    A check is ``abs(resid) <= tolerance`` over its range, which no NaN passes, as
    ``Endowment_JP_S``'s are; but no input the model accepts gives most residuals a NaN,
    so the residual's formula is replaced, on a model read for the test, by one that is
    NaN at one index and 0 at every other: the first of the check's own range and then its
    last (:data:`NAN_CHECKS`), on the twin of S's 20-year point, whose frame is the
    shortest.  Then the check is the bool False each time, where with its own formula it
    is True.  A check that asked whether any residual was past its tolerance would pass
    NaN, and a loop that stopped an index short, or started one late, would pass the index
    it skips.
    """
    assert _row(sec_model, "twin", 6, 0).cells[check]() is True
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in (first, last):
            model.Projection.cells[resid].formula = formula
            key = _row_key(model, "twin", 6, 0)
            p = projection(model, key)
            assert math.isnan(p.cells[resid](NAN_INDEX[formula](p))), formula.__name__
            assert p.cells[check]() is False, formula.__name__
            _release(model, key)
    finally:
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN in some month of their own): a
# NaN and an infinite expense inflation, which no refusal reads and which reach the
# expenses alone: from the valuation date's first anniversary each makes the maintenance
# expense NaN or infinite, Python's power and C's alike from a base that is not a finite
# number, and so the cash flow statement's residual NaN, inf - inf where the expense is
# infinite, and every other check holds.  Before it the power is 1, NaN to the power 0
# among them.  inflation_factor calls Python's own power only where its own is infinite
# from a finite base (OVERFLOWS): from these it carries the NaN or the infinity on, where
# without the finite-base half it would raise the float Python's power returns, which is
# no exception (USLIB-SEC-PLAN.md, *Record -- M22*; JPLIB-SEC-PLAN.md §4).  No input the
# frame accepts reaches the counts' residual or a value's: Data refuses every column that
# feeds them not finite, and the frame every Reference.  The infinite inflation, the
# second value of the inflation whose NaN runs by default, runs on the full grid (J6).
NAN_INPUTS = [
    ("a NaN expense inflation", {"inflation_rate": math.nan}, 1, ("check_net_cf",)),
    ("an infinite expense inflation", {"inflation_rate": math.inf}, 1, ("check_net_cf",)),
]
NAN_INPUTS_FULL = frozenset({"an infinite expense inflation"})


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: every month of the frame for
    the two monthly checks, and its anniversaries for the four of the value."""
    if check in ("check_pols_roll_fwd", "check_net_cf"):
        return [(t,) for t in range(p.proj_len())]
    last = p.proj_years() - (1 if check == "check_pol_val_roll_fwd" else 0)
    return [(k,) for k in range(last + 1)]


@pytest.mark.parametrize(
    "case, refs, s_point, failing",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in NAN_INPUTS_FULL else ())
     for c in NAN_INPUTS])
def test_no_check_passes_a_residual_that_is_not_a_number(case, refs, s_point, failing):
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, and no comparison with NaN
    holds, so a NaN residual fails it, as ``Endowment_JP_S``'s does.  Two inputs the frame
    accepts make a residual NaN (:data:`NAN_INPUTS`), a NaN and an infinite expense
    inflation, the second on the full grid, each set on a model read for the test before
    it computes anything.  On the twin of S's point, each check named there finds its
    residual NaN in some month it reads (:func:`_check_args`) and is the bool False; every
    other check, whose residual the input does not reach, stays the bool True, and so does
    every check on the shipped References.
    :func:`test_a_check_fails_a_residual_that_is_not_a_number` holds every check with its
    residual NaN at the first and at the last index of its range.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_check"))
    shipped = mx.read_model(model_path(SEC), name=_name("nan_check_shipped"))
    try:
        for name, value in refs.items():
            setattr(model.Projection, name, value)
        p = _row(model, "twin", s_point, 0)
        q = _row(shipped, "twin", s_point, 0)
        for check in CHECKS:
            resid = f"{check}_resid"
            assert q.cells[check]() is True, check
            nan = any(math.isnan(p.cells[resid](*args)) for args in _check_args(p, check))
            assert nan == (check in failing), (case, check)
            assert p.cells[check]() is (check not in failing), (case, check)
    finally:
        shipped.close()
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the
# References, the S point and the call that meets it): expense inflation of 1e20 a year,
# past it at t = 192, (1e20)^16.  Python's float power raises OverflowError past the
# largest float, where C's pow gives an infinity, so the cell calls Python's own power
# where its is infinite from a finite base and power, and raises the platform's message in
# both engines (USLIB-SEC-PLAN.md, *Record -- M22*).
OVERFLOWS = [
    ("expense inflation past the largest float", {"inflation_rate": 1e20}, 1,
     "inflation_factor", (192,)),
]

# A power from a base already infinite, which no refusal reads, given as OVERFLOWS gives
# each: expense inflation at infinity, (1 + inf)^16 at t = 192, infinite in Python's power
# as in C's, so no overflow.  inflation_factor calls Python's own power only from a finite
# base, the finite-base half of M22's test (USLIB-SEC-PLAN.md, *Record -- M22*;
# JPLIB-SEC-PLAN.md §4), and returns S's value, the infinity Endowment_JP_S's power gives;
# without that half it would raise the float Python's power returns, which is no
# exception, a TypeError in both engines.  It runs on the full grid, the NaN inflation of
# NAN_INPUTS holding the half by default (J6).
INFINITE_BASES = [
    ("expense inflation at infinity", {"inflation_rate": math.inf}, 1, "inflation_factor",
     (192,)),
]


@pytest.mark.parametrize(
    "case, refs, s_point, cell, args",
    [*[pytest.param(*c, id=c[0]) for c in OVERFLOWS],
     *[pytest.param(*c, id=c[0], marks=FULL_ONLY) for c in INFINITE_BASES]])
def test_a_power_past_the_largest_float_raises_python_s_overflow(case, refs, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Endowment_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`).  From its C step on, the compiled refusal
    test holds the compiled model, whose C power gives an infinity there, to the same.

    A power from an infinite base passes no float (:data:`INFINITE_BASES`): there the call
    and the report each return, ``Endowment_JP_S``'s values on the twin, the infinity its
    power gives and a report whose every column is S's to T1's 1e-9 over the months of
    cover, which are the frame's, each infinity and NaN in S's place, the expenses
    infinite from the first anniversary.  On the full grid; the NaN inflation of
    :data:`NAN_INPUTS` holds the finite-base half by default.
    """
    s = mx.read_model(model_path(TWIN), name=_name("overflow_s"))
    sec = mx.read_model(model_path(SEC), name=_name("overflow"))
    try:
        for model in (s, sec):
            for ref, value in refs.items():
                setattr(model.Projection, ref, value)
        outcomes, values = [], []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    values.append(call())
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    values.append(None)
                    outcomes.append(_raised(err))
        if case not in {c[0] for c in INFINITE_BASES}:
            assert outcomes[0].startswith("OverflowError") and outcomes[2] == outcomes[0], (
                outcomes)
            return
        assert outcomes == ["returned"] * 4, outcomes
        s_value, s_report, sec_value, sec_report = values
        assert repr(sec_value) == repr(s_value) == "inf", (s_value, sec_value)
        assert list(sec_report.columns) == list(s_report.columns), sec_report.columns
        assert sec_report.index.equals(s_report.index), sec_report.index
        assert len(sec_report) == _row(sec, "twin", s_point, 0).proj_len()
        apart = [column for column in s_report.columns
                 if not np.isclose(sec_report[column].to_numpy(dtype=float),
                                   s_report[column].to_numpy(dtype=float),
                                   rtol=1e-9, atol=0.0, equal_nan=True).all()]
        assert not apart, apart
        assert np.isinf(sec_report["expenses"].to_numpy(dtype=float)[12:]).all()
    finally:
        sec.close()
        s.close()


# ---------------------------------------------------------------------------
# An extract, the runner and the docstrings


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them,
    and with every label changed, every point projects what the committed table projects,
    in ``result_cf``, ``result_pols`` and ``result_val``, to 1e-12, and ``run_sec.py``, run
    beside that extract, prints the point without saying where it came from.  On every
    shipped row in force ``source_mth`` equals ``duration_mth``, so a formula that read the
    one for the other would pass every test that leaves ``duration_mth`` as generated.
    And a refusal names the extract's label.  The default run compares
    :data:`KEYED_POINTS` and runs the runner and the moved row, and the full grid compares
    the other committed points.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key, label in zip(point_keys(model), point_keys(sec_model),
                                        _committed().index):
            if not _on_grid(grid, label, KEYED_POINTS):
                continue
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
    finally:
        model.close()
    if grid != "core":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "EN-JP-0004-M100"][0]
    out = _run_sec(runner, str(label))
    p = _row(sec_model, "derived", 4, 100)
    assert out.splitlines()[:2] == [
        f"model point {label}: EN-JP-0004-M100 - gakushi hoken (education endowment), "
        f"child M0, policyholder M30, cover 1,000,000 JPY for 22 years, 17-year premium "
        f"term, premium 108,564 JPY a year, schedule staged_0_1, premium waiver",
        f"at the valuation date: in force 100 months: policy year 9, attained age 8, "
        f"{p.pols_if(0):.6f} in force, {p.pols_if_init():.6f} paying"]
    last = extract.index[extract["policy_id"] == "EN-JP-0001-M359"][0]
    moved = _set("duration_mth", [last], 360)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused_exactly(_point(model, last).result_cf,
                         f"point_id {last}: duration_mth 360 is at or past the end of "
                         f"cover, policy month 360")
    finally:
        model.close()


# The labels of the extract, each the label of a committed point of each kind of refusal
# the frame makes on a table Data reads, as (case, the extract's edit, the References set,
# the committed point the edit is made on, the message, the label in it put as {label}).
# Each names the extract's label.
REFUSALS_BY_LABEL = [
    ("past its cover", lambda t, label: _set("duration_mth", [label], 360)(t), {}, 12,
     "point_id {label}: duration_mth 360 is at or past the end of cover, policy month 360"),
    ("an issue age the contract does not write",
     lambda t, label: _set("issue_age", [label], 76)(t), {}, 1,
     "point_id {label}: the issue age, 76, is outside issue_age_min to issue_age_max, 6 to "
     "75"),
    ("a cover past the mortality table",
     lambda t, label: _set("policy_term", [label], 32)(t), {}, 1,
     "point_id {label}: mort_table.csv gives rates at ages 0 to 60, and the insured's cover "
     "reads ages 30 to 61"),
    ("a Reference off its domain", lambda t, label: t, {"i_loan": 0.09}, 22,
     "point_id {label}: i_loan must be a number from 0 to i_loan_max, 0.08, not 0.09"),
    ("a history the contract does not give",
     lambda t, label: _then(_set("loan_pp_prev_anniv_init", [label], 60000.0),
                            _set("loan_pp_init", [label], 60000.0))(t), {}, 22, None),
    ("a bound not finite", lambda t, label: t, {"ph_age_max": math.nan}, 9,
     "point_id {label}: ph_age_max must be a finite number, not nan"),
]


@pytest.mark.parametrize("case, edit, refs, point, message", REFUSALS_BY_LABEL,
                         ids=[c[0] for c in REFUSALS_BY_LABEL])
def test_each_refusal_of_the_frame_names_a_point_by_its_label(tmp_path, case, edit, refs,
                                                              point, message):
    """Each kind of refusal ``proj_len()`` makes names the point by its label, not its
    position (:data:`REFUSALS_BY_LABEL`).

    On the extract labelled otherwise than by position (:func:`_extract`), the committed
    point is edited under its extract label, or the References set, and its reports are
    refused naming that label, by the whole message: a point past its cover, one the
    contract does not issue, one whose cover reads past the mortality table, one under a
    Reference off its domain, one whose mid-year history the contract does not give, and
    one under a bound that is not finite.  A label read as a position, or a position read
    as a label, names another point or none.
    """
    extract = _extract()
    label = EXTRACT_LABELS[list(_committed().index).index(point)]
    model = mx.read_model(_sec_inputs(tmp_path, edit(extract, label)), name=_name("labels"))
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        p = _point(model, label)
        if message is None:
            want = (f"point_id {label}: the 契約者貸付 drawn at issue, 60000.0, is above the "
                    f"elected 0.5 of the value at anniversary 1, {p.cv_pp(1)}, which is "
                    f"{0.5 * p.cv_pp(1)}")
        else:
            want = message.format(label=label)
        _refused_exactly(p.result_cf, want)
    finally:
        model.close()


# Each input read out of order, as (case, the edit): the model point table's rows reversed
# and its columns, the schedule table's rows reversed and shuffled, the mortality table's
# rows with each sex's ages descending and the sexes swapped, and the lapse table's years
# reversed.  Every reader reads by key, never by position.
OUT_OF_ORDER = [
    ("the model point rows reversed", lambda t: t.iloc[::-1], {}),
    ("the model point columns reversed", lambda t: t[t.columns[::-1]], {}),
    ("the schedule rows reversed", lambda t: t,
     {SCHEDULE: lambda t: t.iloc[::-1].reset_index(drop=True)}),
    ("the mortality ages descending", lambda t: t,
     {MORT: lambda t: t.sort_values(["sex", "age"], ascending=[True, False])
      .reset_index(drop=True)}),
    ("the lapse years reversed", lambda t: t,
     {LAPSE: lambda t: t.iloc[::-1].reset_index(drop=True)}),
]


@pytest.mark.parametrize("case, edit, edits", OUT_OF_ORDER, ids=[c[0] for c in OUT_OF_ORDER])
def test_each_input_read_out_of_order_reads_the_same(sec_model, tmp_path, case, edit, edits):
    """Each input table, written in another order, projects what the committed tables
    project, exactly (:data:`OUT_OF_ORDER`).

    An extract or an assumption table written by another tool need not keep the shipped
    order: the model point rows in another order, its columns, the staged schedule's
    payments, the mortality table's ages and sexes, the lapse table's years.  Every reader
    reads by key, the schedule in the order of its anniversaries, so every committed point
    projects what it projects on the shipped tables, in every report, exactly, and is
    found under its own label: :data:`KEYED_POINTS`.
    """
    model = _read_edited(tmp_path, edit, edits)
    try:
        assert sorted(model.Data.model_point_table().index) == list(_committed().index)
        for point_id in KEYED_POINTS:
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        model.close()


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force, {p.pols_if_init():.6f} paying")


ANCHOR = ("yoro hoken (endowment), insured M30, cover 5,000,000 JPY for 30 years, 30-year "
          "premium term, premium 181,140 JPY a year")
CHILD = ("gakushi hoken (education endowment), child M0, policyholder M30, cover 1,000,000 "
         "JPY for 22 years, 17-year premium term, premium 108,564 JPY a year, schedule "
         "staged_0_1, premium waiver")


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path, grid):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 16, the refused-waiver 学資
    point restated at S's month 100, with its waived strand carried; point 20, the APL
    point mid-year, with the balance at both instants; point 22, the loan point in its
    first policy year; point 18, the dynamic-surrender point; and point 24, to be issued 13
    months on: each with the lines that say where its row came from and where it stands,
    which only the committed table's generator columns can say.  And the block: a line for
    each point, in table order, its first twelve rows, which must be the points' frames
    summed row by row, as this test sums them, and those frames summed into projection
    years, each year's count the one in force in its first month.  Nothing else runs the
    runner on the committed table.  The default run takes point 16 and the block of
    :data:`CORE_POINTS`, run beside a copy of the table holding them alone, and the full
    grid the anchor cell, points 18, 20, 22 and 24 and the committed table's block, its 24
    points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    child = _row(sec_model, "derived", 4, 100)
    apl = _row(sec_model, "derived", 8, 186)
    loan = _row(sec_model, "derived", 9, 6)
    dyn = _row(sec_model, "derived", 6, 228)
    cases = (
        ("core", child, [
            f"model point 16: EN-JP-0004-M100 (S's EN-JP-0004 at its month 100) - {CHILD}",
            f"at the valuation date: {_standing(child)}",
            "proj_len = 164 months from the valuation date (t = 0..163); cover ends at "
            "policy month 264",
            f"waived at t = 0: {child.pols_wv_init():.6f} in force with premiums waived, "
            f"beside {child.policy_count():.6f} paying"]),
        ("full", apl, [
            f"model point 20: EN-JP-0008-M186 (S's EN-JP-0008 at its month 186) - {ANCHOR}, "
            f"APL, default multiplier 1",
            f"at the valuation date: {_standing(apl)}",
            "proj_len = 174 months from the valuation date (t = 0..173); cover ends at "
            "policy month 360",
            f"policy loan and APL balance at t = 0: {apl.loan_pp_init():,.2f} JPY a policy; "
            f"{apl.loan_pp_prev_anniv_init():,.2f} at anniversary 15, the one on or before "
            f"the valuation date"]),
        ("full", loan, [
            f"model point 22: EN-JP-0009-M6 (S's EN-JP-0009 at its month 6) - {ANCHOR}, "
            f"policy loan 50% of the value at issue",
            f"at the valuation date: {_standing(loan)}",
            "proj_len = 354 months from the valuation date (t = 0..353); cover ends at "
            "policy month 360",
            f"policy loan and APL balance at t = 0: {loan.loan_pp_init():,.2f} JPY a policy; "
            f"{loan.loan_pp_prev_anniv_init():,.2f} at anniversary 0, the one on or before "
            f"the valuation date"]),
        ("full", dyn, [
            "model point 18: EN-JP-0006-M228 (S's EN-JP-0006 at its month 228) - yoro hoken "
            "(endowment), insured F40, cover 3,000,000 JPY for 20 years, 20-year premium "
            "term, premium 170,217 JPY a year, dynamic surrender",
            f"at the valuation date: {_standing(dyn)}",
            "proj_len = 12 months from the valuation date (t = 0..11); cover ends at policy "
            "month 240"]),
        ("full", _row(sec_model, "future", 2, -13), [
            f"model point 24: EN-JP-0002-F13 (S's EN-JP-0002, issued 13 months on) - {CHILD}",
            "at the valuation date: to be issued at t = 13, 13 months after the valuation "
            "date",
            "proj_len = 277 months from the valuation date (t = 0..276); cover ends at "
            "policy month 264"]))
    for on, p, lines in cases:
        if on != grid:
            continue
        point_id = int(lines[0].split(":")[0].split()[-1])
        assert p.policy_id() == sec_model.Data.model_point_table().at[point_id,
                                                                      "policy_id"]
        assert _run_sec(runner, str(point_id)).splitlines()[:len(lines)] == lines, point_id
    labels = list(sec_model.Data.model_point_table().index)
    if grid == "full":
        _runs_the_anchor_cell(runner, sec_model)
    else:
        labels = list(CORE_POINTS)
        folder = _sec_inputs(tmp_path, _committed().loc[labels])
        runner = folder.parent / "run_sec.py"
        shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [_point(sec_model, label) for label in labels]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(labels, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", [block.at[12 * (y - 1), "pols_if"] for y in annual.index])
    assert annual.head(12).round(2).to_string() in out


def _runs_the_anchor_cell(runner, sec_model):
    """``run_sec.py`` with no argument prints the anchor cell, its first lines and its
    first twelve rows of cash flows and counts."""
    out = _run_sec(runner)
    assert out.splitlines()[:3] == [
        f"model point 1: EN-JP-0001 (S's EN-JP-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 360 months from the valuation date (t = 0..359); cover ends at policy "
        "month 360"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out


# run_sec.py run as though it sat at /m/products/endowment, in a products/ folder whose
# parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/endowment/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_cython_stops_saying_why_at_stage_e(tmp_path):
    """``run_sec.py --cython`` stops with the build tool's message at stage E, and outside
    a library says it cannot build.

    The runner is Term_JP_SEC's as it stands, ``--cython``, ``--build`` and ``_tool()``
    included, so that the C step changes nothing in it.  At stage E the model has no
    ``sample_sec.py``, and ``--cython`` runs the library's ``build_sec_cy.py``, which
    refuses, naming the missing sample; the runner then exits nonzero, having printed
    nothing, and says the build failed.  A product directory taken out of its library has
    no tool above it, wherever it is put: beside a copy of the model and its inputs, and in
    a ``products/`` folder whose parent carries no tool; each must exit nonzero having
    printed nothing, and say why.  None needs modelx-cython, since none gets as far as
    compiling.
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
    outside the parentheses of the column, ``mort_rate_at_age`` of
    ``mort_rate_at_age(sx, z)``; a cell of two names maps both.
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


# What only Endowment_JP_S's docstrings may say: a reference into its Spaces, which the
# SEC pages would link to the wrong model; its clock, t counting policy months from issue,
# t = 0 the first policy month and the policy year 1 + t // 12; and its counts, which are
# probabilities on one policy issued, where this model's count policies.
STALE = re.compile(r"~\.Endowment_JP_S\.|``t = 0`` is the first policy month"
                   r"|policy-month index|in policy month t\b|1 \+ t // 12"
                   r"|in-force probability")


def test_the_docstrings_describe_the_valuation_clock(sec_model):
    """The docstrings say what this model is, and none says what only Endowment_JP_S is.

    Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so that a
    phrase split across a line break still matches.  The Projection docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, the waived strand's
    opening count and the 契約者貸付.  The symbol map in it maps every cell running in force
    adds, which are exactly the cells ``Endowment_JP_S`` lacks, and names nothing the model
    lacks: every name in it is a cell or a Reference.  No row of a simple table in any
    docstring puts text between two of its columns (:func:`_table_overruns`), which would
    drop the table from the rendered page.  And no docstring says what :data:`STALE`
    matches.  S's cells are read off a model just read, which nothing evaluates.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, "pols_wv_init",
                   "契約者貸付", "APL"):
        assert phrase in flat["Projection"], phrase
    for phrase in ("mechanics demonstration", "external", "once per model"):
        assert phrase in flat["model"], phrase
    s = mx.read_model(model_path(TWIN), name=_name("s_cells"))
    try:
        s_cells = set(s.Projection.cells)
    finally:
        s.close()
    assert set(NEW_CELLS) == set(sec_model.Projection.cells) - s_cells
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
    assert not stale, f"docstrings that describe Endowment_JP_S: {stale}"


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


def test_the_sec_model_reads_the_s_tables_in_place(sec_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a table
    reaches both models, and the two can never drift apart.  S is read for it, and nothing
    of it evaluated but ``input_dir()``.
    """
    s = mx.read_model(model_path(TWIN), name=_name("s_tables"))
    try:
        assert sec_model.Data.input_dir() == s.Data.input_dir()
        files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    finally:
        s.close()
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE}


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M5 committed it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Endowment_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Endowment_JP_SEC's fingerprint, frozen from the model as M5 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Endowment_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3931162.6747571416, 181140.0, (
                181140.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (213842.47399470623, 1267.2116839716048, (
                283.42167727180015, 314.8698349498834, 480.29423455018383,
                828.6228842351632, 1237.1392916544066)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (899875.28819814, 4157.877908150812, (
                0.0, 1511.9073073755767, 2723.3176793702455, 3597.9620238739385, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (245871.0032688675, 50666.666666666664, (
                50666.666666666664, 593.3050689055452, 541.5197661523882,
                494.81077400066334, 440.5183288965436)),
            "claim_expenses": (855.3698959788251, 5.068846735886419, (
                1.1336867090872005, 1.2594793397995336, 1.9211769382007353,
                3.3144915369406527, 4.948557166617627)),
            "commissions": (275526.68024271424, 163026.0, (
                163026.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-179313.1291973705, 2476187.594531823, (
                -32837.222030647565, -2421.341690570805, -3747.052857011018,
                -4924.710173646706, -2476187.594531823)),
        },
        "result_pols": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04276849479894125, 0.00025344233679432094, (
                5.6684335454360024e-05, 6.297396698997668e-05, 9.605884691003676e-05,
                0.00016572457684703264, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (257.590451848246, 0.9999433156645456, (
                0.9999433156645456, 0.8300165506092048, 0.7065571569226774,
                0.5961279236373881, 0.494900997670821)),
            "pols_lapse": (0.46233050753023797, 0.003395860695898811, (
                0.003395860695898811, 0.0013962061592578635, 0.0011885298596023284,
                0.0010027721472267378, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.81612, 0.00598, (
                0.00068, 0.00091, 0.00163, 0.00333, 0.00598)),
            "mort_rate_mth": (0.06811457327036496, 0.0004997044231059844, (
                5.6684335454360024e-05, 7.586498055367485e-05, 0.00013593491795749202,
                0.00027792443763796637, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.539999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.6346909769208082, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    2: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (206.56946316624823, 1.0, (
                1.0, 0.8672401341370316, 0.7756109117118976, 0.6933692426339073,
                0.618782452776524)),
            "pols_if_pay": (204.68200708745195, 1.0, (
                1.0, 0.8639057740099796, 0.7685036411163179, 0.6812024007003447,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962515, 0.012788160855362087, (
                0.0, 0.0033343601270520665, 0.007107270595579652, 0.012166841933562624,
                0.011549831349496211)),
            "premiums": (1521101.6148588378, 108564.0, (
                108564.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3988.7786975362887, 37.76267130368876, (
                7.3307919546987925, 4.346402053921439, 7.658430795081869,
                29.032944748965402, 31.97951525667158)),
            "claims_staged": (771160.38891489, 470609.4569265884, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (308128.1901364102, 2007.2571747799423, (
                0.0, 814.9482388563664, 1533.327207738215, 1952.2535836083127, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (201918.51282297593, 50666.666666666664, (
                50666.666666666664, 607.6520645520616, 571.1713158582122, 542.0199779729588,
                508.38833842014185)),
            "claim_expenses": (99.24537005425086, 1.350501447017205, (
                1.350501447017205, 0.14454664753041116, 0.1292744104693912,
                0.346732299591442, 0.6395903051334315)),
            "commissions": (140083.72844576515, 97707.6, (
                97707.6, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-523027.70279006124, 619291.4807052494, (
                -39818.94796006838, -1427.0912521098799, -2112.2862288019787,
                -2523.653238629828, -619291.4807052494)),
        },
        "result_pols": {
            "pols_if": (206.56946316624823, 1.0, (
                1.0, 0.8672401341370316, 0.7756109117118976, 0.6933692426339073,
                0.618782452776524)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (204.68200708745195, 1.0, (
                1.0, 0.8639057740099796, 0.7685036411163179, 0.6812024007003447,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962515, 0.012788160855362087, (
                0.0, 0.0033343601270520665, 0.007107270595579652, 0.012166841933562624,
                0.011549831349496211)),
            "pols_death": (0.004962268502712542, 6.752507235086025e-05, (
                6.752507235086025e-05, 7.2273323765205584e-06, 6.46372052346956e-06,
                1.73366149795721e-05, 3.197951525667158e-05)),
            "pols_ph_decr": (0.01479519491810869, 0.00011183312038975731, (
                5.668050784050731e-05, 5.5453064894172595e-05, 7.560979595034372e-05,
                0.00011079167730743887, 0.0)),
            "pols_waived": (0.01479519491810869, 0.00011183312038975731, (
                5.668050784050731e-05, 5.5453064894172595e-05, 7.560979595034372e-05,
                0.00011079167730743887, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (206.56450089774552, 0.9999324749276491, (
                0.9999324749276491, 0.8672329068046551, 0.7756044479913741,
                0.6933519060189277, 0.6187504732612673)),
            "pols_lapse": (0.3762872582360195, 0.0033958238801795946, (
                0.0033958238801795946, 0.0014588093756721437, 0.001304677246060378,
                0.0011663167451375282, 0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.0768, 0.00081, (
                0.00081, 0.0001, 0.0001, 0.0003, 0.00062)),
            "mort_rate_mth": (0.006401293232325855, 6.752507235086025e-05, (
                6.752507235086025e-05, 8.333715302177858e-06, 8.333715302177858e-06,
                2.50034381590325e-05, 5.168135442945587e-05)),
            "mort_rate_ph": (0.22596, 0.00195, (
                0.00068, 0.00077, 0.00118, 0.00195, 0.0)),
            "mort_rate_ph_mth": (0.018840827657077064, 0.00016264541557053924, (
                5.6684335454360024e-05, 6.418932329932403e-05, 9.838655540561625e-05,
                0.00016264541557053924, 0.0)),
            "lapse_rate": (5.620000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.47320529185780913, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    3: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (206.56946316624823, 1.0, (
                1.0, 0.8672401341370316, 0.7756109117118976, 0.6933692426339073,
                0.618782452776524)),
            "pols_if_pay": (204.68200708745195, 1.0, (
                1.0, 0.8639057740099796, 0.7685036411163179, 0.6812024007003447,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962515, 0.012788160855362087, (
                0.0, 0.0033343601270520665, 0.007107270595579652, 0.012166841933562624,
                0.011549831349496211)),
            "premiums": (1521101.6148588378, 108564.0, (
                108564.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4157.709795709385, 42.10609142311673, (
                7.3307919546987925, 4.707768672747467, 7.859081727078671,
                32.538550937847134, 31.97951525667158)),
            "claims_staged": (672299.2241808405, 672299.2241808405, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (324002.82665662025, 2238.1296447832415, (
                0.0, 836.0194918057313, 1573.827830317193, 2188.0924255488076, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (201918.51282297593, 50666.666666666664, (
                50666.666666666664, 607.6520645520616, 571.1713158582122, 542.0199779729588,
                508.38833842014185)),
            "claim_expenses": (99.24537005425086, 1.350501447017205, (
                1.350501447017205, 0.14454664753041116, 0.1292744104693912,
                0.346732299591442, 0.6395903051334315)),
            "commissions": (140083.72844576515, 97707.6, (
                97707.6, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-440210.10567439534, 673956.5811541522, (
                -39818.94796006838, -1448.5238716780707, -2152.9875023129534,
                -2762.997686759205, -619291.4807052494)),
        },
        "result_pols": {
            "pols_if": (206.56946316624823, 1.0, (
                1.0, 0.8672401341370316, 0.7756109117118976, 0.6933692426339073,
                0.618782452776524)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (204.68200708745195, 1.0, (
                1.0, 0.8639057740099796, 0.7685036411163179, 0.6812024007003447,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962515, 0.012788160855362087, (
                0.0, 0.0033343601270520665, 0.007107270595579652, 0.012166841933562624,
                0.011549831349496211)),
            "pols_death": (0.004962268502712542, 6.752507235086025e-05, (
                6.752507235086025e-05, 7.2273323765205584e-06, 6.46372052346956e-06,
                1.73366149795721e-05, 3.197951525667158e-05)),
            "pols_ph_decr": (0.01479519491810869, 0.00011183312038975731, (
                5.668050784050731e-05, 5.5453064894172595e-05, 7.560979595034372e-05,
                0.00011079167730743887, 0.0)),
            "pols_waived": (0.01479519491810869, 0.00011183312038975731, (
                5.668050784050731e-05, 5.5453064894172595e-05, 7.560979595034372e-05,
                0.00011079167730743887, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (206.56450089774552, 0.9999324749276491, (
                0.9999324749276491, 0.8672329068046551, 0.7756044479913741,
                0.6933519060189277, 0.6187504732612673)),
            "pols_lapse": (0.3762872582360195, 0.0033958238801795946, (
                0.0033958238801795946, 0.0014588093756721437, 0.001304677246060378,
                0.0011663167451375282, 0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.0768, 0.00081, (
                0.00081, 0.0001, 0.0001, 0.0003, 0.00062)),
            "mort_rate_mth": (0.006401293232325855, 6.752507235086025e-05, (
                6.752507235086025e-05, 8.333715302177858e-06, 8.333715302177858e-06,
                2.50034381590325e-05, 5.168135442945587e-05)),
            "mort_rate_ph": (0.22596, 0.00195, (
                0.00068, 0.00077, 0.00118, 0.00195, 0.0)),
            "mort_rate_ph_mth": (0.018840827657077064, 0.00016264541557053924, (
                5.6684335454360024e-05, 6.418932329932403e-05, 9.838655540561625e-05,
                0.00016264541557053924, 0.0)),
            "lapse_rate": (5.620000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.47320529185780913, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    4: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (206.1439897771998, 1.0, (
                1.0, 0.8662783104839502, 0.7740276745402178, 0.6909198125991435,
                0.6160785255536931)),
            "pols_if_pay": (203.60638230361184, 1.0, (
                1.0, 0.8617828528788944, 0.7644592136944912, 0.6745769058618581,
                0.6005790678811901)),
            "pols_wv": (2.53760747358795, 0.017172065519419355, (
                0.0, 0.0044954576050557134, 0.009568460845726576, 0.016342906737285365,
                0.015499457672503082)),
            "premiums": (1515401.7830482102, 108564.0, (
                108564.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4970.935958864522, 47.02873597233695, (
                9.16434110490157, 5.427039217284628, 9.553606742759001, 36.164220406346196,
                39.802544950155635)),
            "claims_staged": (768614.2453195548, 468803.7128758498, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (616038.723008743, 616038.723008743, (
                0.0, 0.0, 0.0, 0.0, 616038.723008743)),
            "claims_lapse": (307315.2512295089, 1999.7453106368635, (
                0.0, 814.0349154463814, 1530.171763552386, 1945.298436398938, 0.0)),
            "claims_ph_death": (2219.84289618407, 28.293037435610426, (
                0.07911854766304051, 4.788499250906411, 13.370622110583623,
                27.57225126392166, 0.0)),
            "expenses": (201593.32467364578, 50666.666666666664, (
                50666.666666666664, 606.9781403348533, 570.005396651805, 540.1052117389596,
                506.16680634233995)),
            "claim_expenses": (123.79454587883392, 1.6882836124132439, (
                1.6882836124132439, 0.1804849885359314, 0.1612650048779827,
                0.43189912056271906, 0.7960508990031127)),
            "commissions": (139912.7334914463, 97707.6, (
                97707.6, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-525387.0680756154, 616585.4884109345, (
                -39821.198409931654, -1431.4090792379616, -2123.2626540624115,
                -2549.572018928728, -616585.4884109345)),
        },
        "result_pols": {
            "pols_if": (206.1439897771998, 1.0, (
                1.0, 0.8662783104839502, 0.7740276745402178, 0.6909198125991435,
                0.6160785255536931)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (203.60638230361184, 1.0, (
                1.0, 0.8617828528788944, 0.7644592136944912, 0.6745769058618581,
                0.6005790678811901)),
            "pols_wv": (2.53760747358795, 0.017172065519419355, (
                0.0, 0.0044954576050557134, 0.009568460845726576, 0.016342906737285365,
                0.015499457672503082)),
            "pols_death": (0.006189727293941696, 8.44141806206622e-05, (
                8.44141806206622e-05, 9.02424942679657e-06, 8.063250243899135e-06,
                2.1594956028135953e-05, 3.9802544950155635e-05)),
            "pols_ph_decr": (0.022087445755578364, 0.00016626436929084078, (
                8.503258485294699e-05, 8.298967734054776e-05, 0.00011284813672695907,
                0.00016464382390961706, 0.0)),
            "pols_waived": (0.019878701180020525, 0.0001496379323617567, (
                7.652932636765229e-05, 7.469070960649298e-05, 0.00010156332305426317,
                0.00014817944151865537, 0.0)),
            "pols_ph_term": (0.002208744575557836, 1.6626436929084076e-05, (
                8.503258485294697e-06, 8.298967734054774e-06, 1.1284813672695906e-05,
                1.6464382390961703e-05, 0.0)),
            "pols_surv": (206.1355913053303, 0.9999070825608941, (
                0.9999070825608941, 0.8662609872667894, 0.7740083264763011,
                0.6908817532607244, 0.6160387230087431)),
            "pols_lapse": (0.37556280512175755, 0.0033957376463512484, (
                0.0033957376463512484, 0.0014571744684596605, 0.0013019923421405308,
                0.0011621615960711875, 0.0)),
            "pols_maturity": (0.6160387230087431, 0.6160387230087431, (
                0.0, 0.0, 0.0, 0.0, 0.6160387230087431)),
            "mort_rate": (0.096, 0.0010125, (
                0.0010125, 0.000125, 0.000125, 0.00037499999999999995, 0.000775)),
            "mort_rate_mth": (0.008002020854249725, 8.44141806206622e-05, (
                8.44141806206622e-05, 1.0417263502482399e-05, 1.0417263502482399e-05,
                3.1255372380911695e-05, 6.460628523674572e-05)),
            "mort_rate_ph": (0.33894, 0.0029249999999999996, (
                0.00102, 0.001155, 0.00177, 0.0029249999999999996, 0.0)),
            "mort_rate_ph_mth": (0.02826937311539446, 0.00024407738931431222, (
                8.503976341489583e-05, 9.63009899740408e-05, 0.0001476197948646618,
                0.00024407738931431222, 0.0)),
            "lapse_rate": (5.620000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.47320529185780913, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    5: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (206.7735824133893, 1.0, (
                1.0, 0.8674510154267034, 0.7761414060642113, 0.6945414087081215,
                0.6213339132230908)),
            "pols_if_pay": (205.10432279417915, 1.0, (
                1.0, 0.8647807087188731, 0.7698910539894028, 0.6836899543633015,
                0.6104682157089653)),
            "pols_wv": (1.6692596192101248, 0.011431507483014473, (
                0.0, 0.0026703067078303203, 0.006250352074808489, 0.010851454344820028,
                0.010865697514125576)),
            "premiums": (1523218.1721828096, 108564.0, (
                108564.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2324.7224082616476, 18.931639135541744, (
                7.0591840138417234, 3.477935269213117, 5.370632694443797, 15.52430591148588,
                13.463839302705823)),
            "claims_staged": (772575.624006113, 471651.2950521801, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (621320.4493837882, 621320.4493837882, (
                0.0, 0.0, 0.0, 0.0, 621320.4493837882)),
            "claims_lapse": (307182.0185731977, 1996.0374318954498, (
                0.0, 814.8870368774154, 1529.9008741184437, 1942.0322919668927, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (202078.04346261494, 50666.666666666664, (
                50666.666666666664, 607.7998234552771, 571.5619797241932, 542.9362825775772,
                510.4846046137847)),
            "claim_expenses": (69.21901910936083, 1.3004649817327518, (
                1.3004649817327518, 0.11566437647869306, 0.09055273597711859,
                0.18522462585403687, 0.2692767860541165)),
            "commissions": (140147.2251654843, 97707.6, (
                97707.6, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-522479.12983575976, 621844.6671044906, (
                -39818.62631566224, -1426.2804599783844, -2106.924039273058,
                -2500.67810508181, -621844.6671044906)),
        },
        "result_pols": {
            "pols_if": (206.7735824133893, 1.0, (
                1.0, 0.8674510154267034, 0.7761414060642113, 0.6945414087081215,
                0.6213339132230908)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (205.10432279417915, 1.0, (
                1.0, 0.8647807087188731, 0.7698910539894028, 0.6836899543633015,
                0.6104682157089653)),
            "pols_wv": (1.6692596192101248, 0.011431507483014473, (
                0.0, 0.0026703067078303203, 0.006250352074808489, 0.010851454344820028,
                0.010865697514125576)),
            "pols_death": (0.0034609509554680415, 6.502324908663759e-05, (
                6.502324908663759e-05, 5.783218823934653e-06, 4.52763679885593e-06,
                9.261231292701844e-06, 1.3463839302705823e-05)),
            "pols_ph_decr": (0.012298887540836783, 9.379169687658622e-05, (
                3.75052977244852e-05, 4.97402915675225e-05, 6.418663775790684e-05,
                9.293609859935078e-05, 0.0)),
            "pols_waived": (0.012298887540836783, 9.379169687658622e-05, (
                3.75052977244852e-05, 4.97402915675225e-05, 6.418663775790684e-05,
                9.293609859935078e-05, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (206.77012146243385, 0.9999349767509134, (
                0.9999349767509134, 0.8674452322078795, 0.7761368784274125,
                0.6945321474768288, 0.6213204493837882)),
            "pols_lapse": (0.37521859966074533, 0.0033957686915113373, (
                0.0033957686915113373, 0.0014568787988397031, 0.0013002619234853156,
                0.0011590971887772475, 0.0)),
            "pols_maturity": (0.6213204493837882, 0.6213204493837882, (
                0.0, 0.0, 0.0, 0.0, 0.6213204493837882)),
            "mort_rate": (0.05076000000000001, 0.00078, (
                0.00078, 8e-05, 7e-05, 0.00016, 0.00026)),
            "mort_rate_mth": (0.004230653570950427, 6.502324908663759e-05, (
                6.502324908663759e-05, 6.666911123609509e-06, 5.833520494435973e-06,
                1.3334311211088412e-05, 2.1669249040123795e-05)),
            "mort_rate_ph": (0.18792, 0.00163, (
                0.00045, 0.00069, 0.001, 0.00163, 0.0)),
            "mort_rate_ph_mth": (0.015667531623173137, 0.00013593491795749202, (
                3.750773659938478e-05, 5.751819239530054e-05, 8.337155219761971e-05,
                0.00013593491795749202, 0.0)),
            "lapse_rate": (5.620000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.47320529185780913, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    6: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (189.33303626132334, 1.0, (
                1.0, 0.8735907487799566, 0.7838259954746505, 0.7006464724836342,
                0.6237814212880216)),
            "pols_if_pay": (189.33303626132334, 1.0, (
                1.0, 0.8735907487799566, 0.7838259954746505, 0.7006464724836342,
                0.6237814212880216)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2715221.7536775377, 170217.0, (
                170217.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (87467.36284494815, 545.8670418343312, (
                220.0887832531917, 249.10354681122604, 351.05023360328454,
                445.4293020900927, 534.1709460861033)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (1870810.0929179788, 1870810.0929179788, (
                0.0, 0.0, 0.0, 0.0, 1870810.0929179788)),
            "claims_lapse": (419255.6055191763, 3138.375693318438, (
                0.0, 971.6022258809488, 1845.0200224102778, 2564.4554859532095, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (187935.822192099, 50666.666666666664, (
                50666.666666666664, 606.0413575195503, 571.5059650651891, 536.9167018105607,
                502.39727878563076)),
            "claim_expenses": (583.1157522996543, 3.6391136122288743, (
                1.467258555021278, 1.6606903120748402, 2.3403348906885637,
                2.9695286806006176, 3.5611396405740217)),
            "commissions": (229545.4426103261, 153195.30000000002, (
                153195.30000000002, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-80375.68815929047, 1871850.2222824912, (
                -33866.52270847489, -1828.4078205238, -2769.91655596944, -3549.771018534463,
                -1871850.2222824912)),
        },
        "result_pols": {
            "pols_if": (189.33303626132334, 1.0, (
                1.0, 0.8735907487799566, 0.7838259954746505, 0.7006464724836342,
                0.6237814212880216)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (189.33303626132334, 1.0, (
                1.0, 0.8735907487799566, 0.7838259954746505, 0.7006464724836342,
                0.6237814212880216)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.029155787614982713, 0.00018195568061144373, (
                7.33629277510639e-05, 8.303451560374201e-05, 0.00011701674453442817,
                0.0001484764340300309, 0.0001780569820287011)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (189.30388047370838, 0.9999266370722489, (
                0.9999266370722489, 0.8735077142643528, 0.783708978730116,
                0.7004979960496042, 0.623603364305993)),
            "pols_lapse": (0.34724084807902333, 0.003395804054512088, (
                0.003395804054512088, 0.0014693644963103489, 0.0013183102220860018,
                0.0011783374872638371, 0.0)),
            "pols_maturity": (0.623603364305993, 0.623603364305993, (
                0.0, 0.0, 0.0, 0.0, 0.623603364305993)),
            "mort_rate": (0.46740000000000004, 0.00342, (
                0.00088, 0.00114, 0.00179, 0.00254, 0.00342)),
            "mort_rate_mth": (0.03899067151331259, 0.00028544771606220376, (
                7.33629277510639e-05, 9.504967368267891e-05, 0.00014928918562284732,
                0.00021191348256377474, 0.00028544771606220376)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (5.140000000000001, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.43283387059205936, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    7: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (224.6103426706814, 1.0, (
                1.0, 0.8509129442774076, 0.742353854511916, 0.6426934633460365,
                0.5497163135438846)),
            "pols_if_pay": (224.6103426706814, 1.0, (
                1.0, 0.8509129442774076, 0.742353854511916, 0.6426934633460365,
                0.5497163135438846)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (4419550.570367923, 350241.0, (
                350241.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (219366.49513200167, 1406.8648903571955, (
                320.94661649662015, 454.0866960833834, 662.5823211429303, 968.3212989237655,
                1373.4783666569765)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2747208.089352766, 2747208.089352766, (
                0.0, 0.0, 0.0, 0.0, 2747208.089352766)),
            "claims_lapse": (1114928.2815453047, 5349.448061221793, (
                0.0, 2509.054369628086, 4635.052643497012, 5081.737525438303, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (217186.56785630365, 50666.666666666664, (
                50666.666666666664, 602.1741578384627, 557.6686029859825, 512.5041092144545,
                465.32923344660276)),
            "claim_expenses": (877.4659805280069, 5.627459561428783, (
                1.2837864659864806, 1.8163467843335335, 2.650329284571721,
                3.873285195695062, 5.493913466627906)),
            "commissions": (437296.1871110377, 315216.9, (
                315216.9, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-317312.51661001984, 2749052.3908663364, (
                -15964.797069629305, -3567.1315703342657, -5857.953896910496,
                -6566.436218772218, -2749052.3908663364)),
        },
        "result_pols": {
            "pols_if": (224.6103426706814, 1.0, (
                1.0, 0.8509129442774076, 0.742353854511916, 0.6426934633460365,
                0.5497163135438846)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (224.6103426706814, 1.0, (
                1.0, 0.8509129442774076, 0.742353854511916, 0.6426934633460365,
                0.5497163135438846)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.043873299026400345, 0.0002813729780714391, (
                6.418932329932403e-05, 9.081733921667667e-05, 0.00013251646422858605,
                0.0001936642597847531, 0.0002746956733313953)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (224.56646937165502, 0.9999358106767007, (
                0.9999358106767007, 0.8508221269381909, 0.7422213380476874,
                0.6424997990862518, 0.5494416178705532)),
            "pols_lapse": (0.406685083103046, 0.003395835208560832, (
                0.003395835208560832, 0.0014312041045351223, 0.0012485220962813192,
                0.0010807762521696108, 0.0)),
            "pols_maturity": (0.5494416178705532, 0.5494416178705532, (
                0.0, 0.0, 0.0, 0.0, 0.5494416178705532)),
            "mort_rate": (0.7737599999999998, 0.00598, (
                0.00077, 0.00128, 0.00214, 0.00361, 0.00598)),
            "mort_rate_mth": (0.06458342944093598, 0.0004997044231059844, (
                6.418932329932403e-05, 0.0001067292956670185, 0.00017850848813294462,
                0.0003013322381971717, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (6.34, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.5337624237564338, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    8: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3906503.586404983, 179328.6, (
                179328.6, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (212603.96587777394, 1255.041259691669, (
                283.42167727180015, 314.26229639884735, 478.39572068024654,
                823.0575926900267, 1225.2576855555549)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (891555.7010840323, 4117.813759881605, (
                0.0, 1498.4374704336205, 2699.827490846508, 3564.2873604122215, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (245871.0032688675, 50666.666666666664, (
                50666.666666666664, 593.3050689055452, 541.5197661523882,
                494.81077400066334, 440.5183288965436)),
            "claim_expenses": (855.3698959788251, 5.068846735886419, (
                1.1336867090872005, 1.2594793397995336, 1.9211769382007353,
                3.3144915369406527, 4.948557166617627)),
            "commissions": (275526.68024271424, 163026.0, (
                163026.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-194414.122318489, 2476175.712925724, (
                -34648.62203064756, -2407.2643150778126, -3721.664154617344,
                -4885.470218639852, -2476175.712925724)),
        },
        "result_pols": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04276849479894125, 0.00025344233679432094, (
                5.6684335454360024e-05, 6.297396698997668e-05, 9.605884691003676e-05,
                0.00016572457684703264, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (257.590451848246, 0.9999433156645456, (
                0.9999433156645456, 0.8300165506092048, 0.7065571569226774,
                0.5961279236373881, 0.494900997670821)),
            "pols_lapse": (0.46233050753023797, 0.003395860695898811, (
                0.003395860695898811, 0.0013962061592578635, 0.0011885298596023284,
                0.0010027721472267378, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.81612, 0.00598, (
                0.00068, 0.00091, 0.00163, 0.00333, 0.00598)),
            "mort_rate_mth": (0.06811457327036496, 0.0004997044231059844, (
                5.6684335454360024e-05, 7.586498055367485e-05, 0.00013593491795749202,
                0.00027792443763796637, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.539999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.6346909769208082, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    9: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3931162.6747571416, 181140.0, (
                181140.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (210437.1455773075, 1241.9331122533295, (
                280.5795882002832, 311.14218284360857, 473.5813158548348, 814.6218347677201,
                1212.4606095485344)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (869267.4428000947, 4074.6626954302155, (
                0.0, 1429.260920636437, 2640.2591733486483, 3513.243977190647, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (245871.0032688675, 50666.666666666664, (
                50666.666666666664, 593.3050689055452, 541.5197661523882,
                494.81077400066334, 440.5183288965436)),
            "claim_expenses": (855.3698959788251, 5.068846735886419, (
                1.1336867090872005, 1.2594793397995336, 1.9211769382007353,
                3.3144915369406527, 4.948557166617627)),
            "commissions": (275526.68024271424, 163026.0, (
                163026.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-145299.95538192615, 2476162.9158497173, (
                -32834.379941576044, -2334.96765172539, -3657.281432294072,
                -4825.991077495971, -2476162.9158497173)),
        },
        "result_pols": {
            "pols_if": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (257.63322034304497, 1.0, (
                1.0, 0.8300795245761947, 0.7066532157695874, 0.5962936482142351,
                0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04276849479894125, 0.00025344233679432094, (
                5.6684335454360024e-05, 6.297396698997668e-05, 9.605884691003676e-05,
                0.00016572457684703264, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (257.590451848246, 0.9999433156645456, (
                0.9999433156645456, 0.8300165506092048, 0.7065571569226774,
                0.5961279236373881, 0.494900997670821)),
            "pols_lapse": (0.46233050753023797, 0.003395860695898811, (
                0.003395860695898811, 0.0013962061592578635, 0.0011885298596023284,
                0.0010027721472267378, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.81612, 0.00598, (
                0.00068, 0.00091, 0.00163, 0.00333, 0.00598)),
            "mort_rate_mth": (0.06811457327036496, 0.0004997044231059844, (
                5.6684335454360024e-05, 7.586498055367485e-05, 0.00013593491795749202,
                0.00027792443763796637, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.539999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.6346909769208082, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    10: {"rows": 235, "months": (0, 58, 117, 175, 234),
        "result_cf": {
            "pols_if": (148.3366066201537, 0.7788506294953921, (
                0.7788506294953921, 0.701504260208609, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_if_pay": (148.3366066201537, 0.7788506294953921, (
                0.7788506294953921, 0.701504260208609, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2180219.5470361086, 139332.13768369274, (
                0.0, 0.0, 0.0, 101553.72336962396, 0.0)),
            "claims_death": (176591.09002394121, 1267.2116839716048, (
                383.14215305773746, 517.779574943406, 747.100959648763, 987.6979464190898,
                1237.1392916544066)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (766465.8075640288, 4157.877908150812, (
                2039.0881601998171, 2769.335578209409, 3369.5025358678377,
                3826.4250736332547, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (107857.1505242986, 519.233752996928, (
                519.233752996928, 486.6587641367746, 458.1195444872171, 429.62491727080214,
                398.7954964531939)),
            "claim_expenses": (706.3643600957648, 5.068846735886419, (
                1.5325686122309499, 2.0711182997736244, 2.988403838595052,
                3.9507917856763592, 4.948557166617627)),
            "commissions": (65406.586411083255, 4179.9641305107825, (
                0.0, 0.0, 0.0, 3046.6117010887187, 0.0)),
            "net_cf": (-1411312.440201444, 2476145.8716993793, (
                -2942.9966348667135, -3775.8450355893633, -4577.711443842413,
                93259.4129394264, -2476145.8716993793)),
        },
        "result_pols": {
            "pols_if": (148.3366066201537, 0.7788506294953921, (
                0.7788506294953921, 0.701504260208609, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (148.3366066201537, 0.7788506294953921, (
                0.7788506294953921, 0.701504260208609, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03531821800478824, 0.00025344233679432094, (
                7.662843061154749e-05, 0.00010355591498868121, 0.0001494201919297526,
                0.00019753958928381797, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (148.30128840214894, 0.7787740010647806, (
                0.7787740010647806, 0.7014007042936203, 0.6281659954890371,
                0.5604391136602688, 0.494900997670821)),
            "pols_lapse": (0.24863141381978324, 0.0013100088861583217, (
                0.0013100088861583217, 0.0011798559712138056, 0.0010566647511961245,
                0.0009427384813075888, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.71278, 0.00598, (
                0.00118, 0.00177, 0.00285, 0.00422, 0.00598)),
            "mort_rate_mth": (0.059499536978012246, 0.0004997044231059844, (
                9.838655540561625e-05, 0.0001476197948646618, 0.00023781080043661085,
                0.000352348688118842, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (4.68, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.3936213573410603, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    11: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (152.25174604118786, 0.7858210012405881, (
                0.7858210012405881, 0.7066532157695874, 0.6319338765518091,
                0.5617642136078913, 0.4951484255291519)),
            "pols_if_pay": (152.25174604118786, 0.7858210012405881, (
                0.7858210012405881, 0.7066532157695874, 0.6319338765518091,
                0.5617642136078913, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2322563.1632008282, 142343.61616472012, (
                142343.61616472012, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (178517.07543178264, 1267.2116839716048, (
                386.57110738726976, 480.29423455018383, 682.7728629150452,
                914.5026739754776, 1237.1392916544066)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (776452.2149808332, 4157.877908150812, (
                1969.223157187591, 2723.3176793702455, 3342.2942662024657,
                3819.569662249009, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (110902.00140528084, 523.8806674937254, (
                523.8806674937254, 490.2307800061519, 460.75784939670035,
                430.48898497465507, 398.7954964531939)),
            "claim_expenses": (714.0683017271306, 5.068846735886419, (
                1.5462844295490792, 1.9211769382007353, 2.7310914516601805,
                3.6580106959019103, 4.948557166617627)),
            "commissions": (69676.89489602487, 4270.308484941604, (
                4270.308484941604, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1288204.0801689255, 2476145.8716993793, (
                135192.08646328037, -3695.763870864782, -4488.556069965872,
                -5168.219331895043, -2476145.8716993793)),
        },
        "result_pols": {
            "pols_if": (152.25174604118786, 0.7858210012405881, (
                0.7858210012405881, 0.7066532157695874, 0.6319338765518091,
                0.5617642136078913, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (152.25174604118786, 0.7858210012405881, (
                0.7858210012405881, 0.7066532157695874, 0.6319338765518091,
                0.5617642136078913, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03570341508635653, 0.00025344233679432094, (
                7.731422147745396e-05, 9.605884691003676e-05, 0.00013655457258300902,
                0.00018290053479509552, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (152.2160426261015, 0.7857436870191106, (
                0.7857436870191106, 0.7065571569226774, 0.6317973219792261,
                0.5615813130730962, 0.494900997670821)),
            "pols_lapse": (0.25521658848341083, 0.0013217328914813314, (
                0.0013217328914813314, 0.0011885298596023284, 0.0010627731600081618,
                0.00094465982354362, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.71868, 0.00598, (
                0.00118, 0.00163, 0.00259, 0.0039, 0.00598)),
            "mort_rate_mth": (0.05999146975504033, 0.0004997044231059844, (
                9.838655540561625e-05, 0.00013593491795749202, 0.00021608997024835652,
                0.00032558238913160675, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (4.779999999999999, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.40203207010475817, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    12: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.4951484255291519, 0.4951484255291519, (
                0.4951484255291519,)),
            "pols_if_pay": (0.4951484255291519, 0.4951484255291519, (
                0.4951484255291519,)),
            "pols_wv": (0.0, 0.0, (
                0.0,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (1237.1392916544066, 1237.1392916544066, (
                1237.1392916544066,)),
            "claims_staged": (0.0, 0.0, (
                0.0,)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                2474504.988354105,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_ph_death": (0.0, 0.0, (
                0.0,)),
            "expenses": (330.09895035276793, 330.09895035276793, (
                330.09895035276793,)),
            "claim_expenses": (4.948557166617627, 4.948557166617627, (
                4.948557166617627,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-2476077.175153279, 2476077.175153279, (
                -2476077.175153279,)),
        },
        "result_pols": {
            "pols_if": (0.4951484255291519, 0.4951484255291519, (
                0.4951484255291519,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_if_pay": (0.4951484255291519, 0.4951484255291519, (
                0.4951484255291519,)),
            "pols_wv": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.00024742785833088135, 0.00024742785833088135, (
                0.00024742785833088135,)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0,)),
            "pols_waived": (0.0, 0.0, (
                0.0,)),
            "pols_ph_term": (0.0, 0.0, (
                0.0,)),
            "pols_surv": (0.494900997670821, 0.494900997670821, (
                0.494900997670821,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.494900997670821,)),
            "mort_rate": (0.00598, 0.00598, (
                0.00598,)),
            "mort_rate_mth": (0.0004997044231059844, 0.0004997044231059844, (
                0.0004997044231059844,)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0,)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
        },
    },
    13: {"rows": 131, "months": (0, 32, 65, 97, 130),
        "result_cf": {
            "pols_if": (90.8380550298163, 0.7729895577543039, (
                0.7729895577543039, 0.7321765164534197, 0.6921855892737901,
                0.6551756294837887, 0.618782452776524)),
            "pols_if_pay": (89.41017760370084, 0.7657492163189534, (
                0.7657492163189534, 0.7226408884997947, 0.6799289120940143,
                0.6429465043835482, 0.6072326214270278)),
            "pols_wv": (1.427877426115471, 0.012788160855362087, (
                0.007240341435350502, 0.009535627953625074, 0.012256677179775827,
                0.012229125100240495, 0.011549831349496211)),
            "premiums": (390252.60880666727, 81502.69313177459, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3112.1745390733545, 37.76267130368876, (
                9.318345325622534, 14.024669357681264, 29.16826589789399, 30.4048735059457,
                31.97951525667158)),
            "claims_staged": (682609.5840713985, 470609.4569265884, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (200814.44487969117, 2007.2571747799423, (
                1555.2671428709898, 1762.9820192515774, 1961.5137785172467,
                1179.9444105052326, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (63526.69167199875, 515.3263718362026, (
                515.3263718362026, 497.92884295608894, 484.9960072407629, 472.9742158337461,
                455.68052543544144)),
            "claim_expenses": (49.63055005782997, 0.6519158447366354, (
                0.15460641508822104, 0.19526139063680986, 0.3461403915196136,
                0.5679542540284986, 0.6395903051334315)),
            "commissions": (11707.57826420002, 2445.080793953238, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1190317.96843102, 619238.7728922646, (
                -2080.066466447903, -2275.1307929559844, -2476.024192047423,
                -1683.8914540989529, -619238.7728922646)),
        },
        "result_pols": {
            "pols_if": (90.8380550298163, 0.7729895577543039, (
                0.7729895577543039, 0.7321765164534197, 0.6921855892737901,
                0.6551756294837887, 0.618782452776524)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (89.41017760370084, 0.7657492163189534, (
                0.7657492163189534, 0.7226408884997947, 0.6799289120940143,
                0.6429465043835482, 0.6072326214270278)),
            "pols_wv": (1.427877426115471, 0.012788160855362087, (
                0.007240341435350502, 0.009535627953625074, 0.012256677179775827,
                0.012229125100240495, 0.011549831349496211)),
            "pols_death": (0.0024815275028914983, 3.259579223683177e-05, (
                7.730320754411052e-06, 9.763069531840493e-06, 1.730701957598068e-05,
                2.839771270142493e-05, 3.197951525667158e-05)),
            "pols_ph_decr": (0.006745401910036465, 0.00011183312038975731, (
                8.172705719159435e-05, 9.0994091960135e-05, 0.00011058455540272714, 0.0,
                0.0)),
            "pols_waived": (0.006745401910036465, 0.00011183312038975731, (
                8.172705719159435e-05, 9.0994091960135e-05, 0.00011058455540272714, 0.0,
                0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (90.83557350231342, 0.7729818274335496, (
                0.7729818274335496, 0.7321667533838879, 0.6921682822542141,
                0.6551472317710872, 0.6187504732612673)),
            "pols_lapse": (0.1517575569901442, 0.0013002656244203718, (
                0.0013002656244203718, 0.0012316088515682193, 0.0011643257212364698,
                0.001102051036871682, 0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.0444, 0.00062, (
                0.00012, 0.00016, 0.0003, 0.00052, 0.00062)),
            "mort_rate_mth": (0.0037007318692073854, 5.168135442945587e-05, (
                1.0000550042188472e-05, 1.3334311211088412e-05, 2.50034381590325e-05,
                4.33436645435048e-05, 5.168135442945587e-05)),
            "mort_rate_ph": (0.11308000000000001, 0.00195, (
                0.00128, 0.00151, 0.00195, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.009430356181218014, 0.00016264541557053924, (
                0.0001067292956670185, 0.00012592050459359072, 0.00016264541557053924, 0.0,
                0.0)),
            "lapse_rate": (2.6, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.2186785318561446, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    14: {"rows": 60, "months": (0, 14, 29, 44, 59),
        "result_cf": {
            "pols_if": (39.08864988436315, 0.6851259815951211, (
                0.6851259815951211, 0.6688609255000274, 0.651790131343612,
                0.6350935938249185, 0.618782452776524)),
            "pols_if_pay": (38.35904400782589, 0.672337820739759, (
                0.672337820739759, 0.6563763586686159, 0.6396241979715428,
                0.6232393082566876, 0.6072326214270278)),
            "pols_wv": (0.7296058765372715, 0.012788160855362087, (
                0.012788160855362087, 0.012484566831411519, 0.012165933372069117,
                0.01185428556823088, 0.011549831349496211)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1896.156703799812, 37.76267130368876, (
                37.76267130368876, 27.172904842290784, 30.327146093839954,
                30.824450369557542, 31.97951525667158)),
            "claims_staged": (535113.8135963498, 470609.4569265884, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (75619.87208040412, 2005.5511755916125, (
                2005.5511755916125, 1192.1037295264089, 1176.9279853443359,
                1054.2619806853984, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (26574.561888271146, 456.75065439674734, (
                456.75065439674734, 450.3663565033517, 443.260741989079, 436.2250432076049,
                429.271667784591)),
            "claim_expenses": (33.329135052867834, 0.6519158447366354, (
                0.4339887132316889, 0.5129015219380447, 0.565019456114489,
                0.6246776418402874, 0.6395903051334315)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1257988.2066651448, 619212.3640346137, (
                -2500.49849000528, -1670.1558923939895, -1651.0808928833692,
                -1521.936151904401, -619212.3640346137)),
        },
        "result_pols": {
            "pols_if": (39.08864988436315, 0.6851259815951211, (
                0.6851259815951211, 0.6688609255000274, 0.651790131343612,
                0.6350935938249185, 0.618782452776524)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (38.35904400782589, 0.672337820739759, (
                0.672337820739759, 0.6563763586686159, 0.6396241979715428,
                0.6232393082566876, 0.6072326214270278)),
            "pols_wv": (0.7296058765372715, 0.012788160855362087, (
                0.012788160855362087, 0.012484566831411519, 0.012165933372069117,
                0.01185428556823088, 0.011549831349496211)),
            "pols_death": (0.0016664567526433916, 3.259579223683177e-05, (
                2.1699435661584445e-05, 2.5645076096902237e-05, 2.8250972805724453e-05,
                3.123388209201437e-05, 3.197951525667158e-05)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (39.086983427610505, 0.6851042821594595, (
                0.6851042821594595, 0.6688352804239306, 0.6517618803708062,
                0.6350623599428264, 0.6187504732612673)),
            "pols_lapse": (0.06470905158120964, 0.0011524430660845265, (
                0.0011524430660845265, 0.0011250762859745993, 0.0010963563932252928,
                0.0010682654193030442, 0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.030839999999999996, 0.00062, (
                0.00038, 0.00046, 0.00052, 0.00059, 0.00062)),
            "mort_rate_mth": (0.002570623044925835, 5.168135442945587e-05, (
                3.167218328381516e-05, 3.834141765379773e-05, 4.33436645435048e-05,
                4.917996716657935e-05, 5.168135442945587e-05)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (1.1800000000000002, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.09924641061163486, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    15: {"rows": 49, "months": (0, 12, 24, 36, 48),
        "result_cf": {
            "pols_if": (31.616511046641957, 0.6723205180395133, (
                0.6723205180395133, 0.6585754179221175, 0.6450715264614636,
                0.63180080311615, 0.618782452776524)),
            "pols_if_pay": (31.02637574333839, 0.6597713764772093, (
                0.6597713764772093, 0.6462828343593584, 0.6330309986385411,
                0.6200079788533985, 0.6072326214270278)),
            "pols_wv": (0.5901353033035657, 0.012549141562304009, (
                0.012549141562304009, 0.01229258356275906, 0.012040527822922528,
                0.011792824262751361, 0.011549831349496213)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1422.9998924576414, 41.7120610220189, (
                41.7120610220189, 24.465720733568638, 27.37569136646992, 30.745225889667143,
                31.97951525667158)),
            "claims_staged": (672299.2241808405, 672299.2241808405, (
                672299.2241808405, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (51020.48475765347, 1084.3975892380572, (
                1084.3975892380572, 1073.336733827828, 1062.3886991427835,
                1051.552334411526, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (21401.0611955364, 448.21367869300883, (
                448.21367869300883, 443.4407814008924, 438.69164276222597,
                433.96333283424826, 429.271667784591)),
            "claim_expenses": (28.595956037059445, 0.6519158447366354, (
                0.4258771734563404, 0.5050143031015258, 0.5591952769902452,
                0.6214388550614144, 0.6395903051334315)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1364922.8392437925, 673873.9733869671, (
                -673873.9733869671, -1541.7482502653904, -1529.0152285484696,
                -1516.8823319905027, -619212.3640346137)),
        },
        "result_pols": {
            "pols_if": (31.616511046641957, 0.6723205180395133, (
                0.6723205180395133, 0.6585754179221175, 0.6450715264614636,
                0.63180080311615, 0.618782452776524)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (31.02637574333839, 0.6597713764772093, (
                0.6597713764772093, 0.6462828343593584, 0.6330309986385411,
                0.6200079788533985, 0.6072326214270278)),
            "pols_wv": (0.5901353033035657, 0.012549141562304009, (
                0.012549141562304009, 0.01229258356275906, 0.012040527822922528,
                0.011792824262751361, 0.011549831349496213)),
            "pols_death": (0.001429797801852972, 3.259579223683177e-05, (
                2.129385867281702e-05, 2.5250715155076293e-05, 2.795976384951226e-05,
                3.107194275307072e-05, 3.197951525667158e-05)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (31.615081248840106, 0.6722992241808405, (
                0.6722992241808405, 0.6585501672069625, 0.6450435666976141,
                0.6317697311733967, 0.6187504732612673)),
            "pols_lapse": (0.0521402469763924, 0.0011309031331683942, (
                0.0011309031331683942, 0.0011077752593725931, 0.0010850552319129642,
                0.001062726748339612, 0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.026659999999999996, 0.00062, (
                0.00038, 0.00046, 0.00052, 0.00059, 0.00062)),
            "mort_rate_mth": (0.002222229028803868, 5.168135442945587e-05, (
                3.167218328381516e-05, 3.834141765379773e-05, 4.33436645435048e-05,
                4.917996716657935e-05, 5.168135442945587e-05)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (0.9600000000000001, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.08074284253149955, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    16: {"rows": 164, "months": (0, 40, 81, 122, 163),
        "result_cf": {
            "pols_if": (116.74505810631865, 0.816102576821133, (
                0.816102576821133, 0.7621963075240016, 0.7103361184008241,
                0.6616830116127407, 0.6160785255536931)),
            "pols_if_pay": (114.55283519228936, 0.8090962829624885, (
                0.8090962829624885, 0.7518052822712268, 0.6958262668689582,
                0.6450362248709226, 0.6005790678811901)),
            "pols_wv": (2.19222291402927, 0.017172065519419355, (
                0.007006293858644514, 0.010391025252774773, 0.014509851531865889,
                0.01664678674181806, 0.015499457672503082)),
            "premiums": (641415.5241593925, 86570.57357097536, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4160.771218093565, 47.02873597233695, (
                7.456510368725822, 12.172253210569952, 25.61484252879286, 33.72030561975069,
                39.802544950155635)),
            "claims_staged": (680148.3212523005, 468803.7128758498, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (616038.723008743, 616038.723008743, (
                0.0, 0.0, 0.0, 0.0, 616038.723008743)),
            "claims_lapse": (245096.70467896032, 1999.7453106368635, (
                1177.578439093395, 1627.1320747591083, 1794.6316565039924,
                1183.402283895152, 0.0)),
            "claims_ph_death": (1842.6252781810263, 28.293037435610426, (
                8.731961974175455, 15.380366042423278, 23.19619255696666, 0.0, 0.0)),
            "expenses": (82698.54867190743, 544.0683845474219, (
                544.0683845474219, 523.5277452255243, 502.69073558811505,
                487.27312975743484, 467.4365534346045)),
            "claim_expenses": (67.30506490372174, 0.811506963338137, (
                0.17003111175601254, 0.1905621783856021, 0.3404142490650279,
                0.6342800627127207, 0.7960508990031127)),
            "commissions": (19242.465724781774, 2597.117207129261, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1007879.9407384788, 616546.7581580267, (
                -1738.0053270954745, -2178.4030014160116, -2346.4738414269323,
                -1705.0299993350504, -616546.7581580267)),
        },
        "result_pols": {
            "pols_if": (116.74505810631865, 0.816102576821133, (
                0.816102576821133, 0.7621963075240016, 0.7103361184008241,
                0.6616830116127407, 0.6160785255536931)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (114.55283519228936, 0.8090962829624885, (
                0.8090962829624885, 0.7518052822712268, 0.6958262668689582,
                0.6450362248709226, 0.6005790678811901)),
            "pols_wv": (2.19222291402927, 0.017172065519419355, (
                0.007006293858644514, 0.010391025252774773, 0.014509851531865889,
                0.01664678674181806, 0.015499457672503082)),
            "pols_death": (0.003365253245186087, 4.057534816690685e-05, (
                8.501555587800627e-06, 9.528108919280105e-06, 1.7020712453251393e-05,
                3.171400313563604e-05, 3.9802544950155635e-05)),
            "pols_ph_decr": (0.013609856621999962, 0.00016626436929084078, (
                0.00010019283402688128, 0.00012039332433813564, 0.00015413552633734896, 0.0,
                0.0)),
            "pols_waived": (0.012248870959799967, 0.0001496379323617567, (
                9.017355062419315e-05, 0.00010835399190432208, 0.00013872197370361406, 0.0,
                0.0)),
            "pols_ph_term": (0.0013609856621999961, 1.6626436929084076e-05, (
                1.0019283402688126e-05, 1.2039332433813561e-05, 1.5413552633734892e-05, 0.0,
                0.0)),
            "pols_surv": (116.74033186741124, 0.8160840559821425, (
                0.8160840559821425, 0.7621747400826485, 0.7103036841357371,
                0.6616512976096051, 0.6160387230087431)),
            "pols_lapse": (0.19533761490500384, 0.0013727697171798665, (
                0.0013727697171798665, 0.0012820865629162477, 0.0011948320524524127,
                0.0011129918027844726, 0.0)),
            "pols_maturity": (0.6160387230087431, 0.6160387230087431, (
                0.0, 0.0, 0.0, 0.0, 0.6160387230087431)),
            "mort_rate": (0.05964999999999999, 0.000775, (
                0.000125, 0.00015000000000000001, 0.0002875, 0.000575, 0.000775)),
            "mort_rate_mth": (0.0049719969277250975, 6.460628523674572e-05, (
                1.0417263502482399e-05, 1.250085945736501e-05, 2.3961490922874695e-05,
                4.7929299345828014e-05, 6.460628523674572e-05)),
            "mort_rate_ph": (0.2241, 0.0029249999999999996, (
                0.001485, 0.0019200000000000003, 0.0026550000000000002, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.018694266848225283, 0.00024407738931431222, (
                0.00012383430734108636, 0.00016014097295680152, 0.0002215196911672379, 0.0,
                0.0)),
            "lapse_rate": (3.26, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.27418923609655055, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    17: {"rows": 14, "months": (0, 3, 6, 9, 13),
        "result_cf": {
            "pols_if": (8.79499092659145, 0.6351394097149952, (
                0.6351394097149952, 0.6319272406588603, 0.6287303371431845,
                0.6255496748923287, 0.6213339132230908)),
            "pols_if_pay": (8.642014455200362, 0.6241511283619617, (
                0.6241511283619617, 0.6209673560124549, 0.6177987940424972,
                0.6146464000479737, 0.6104682157089653)),
            "pols_wv": (0.1529764713910845, 0.010988281353033418, (
                0.010988281353033418, 0.010959884646405401, 0.01093154310068733,
                0.010903274844355012, 0.010865697514125576)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (188.48115059219697, 13.588831805981538, (
                13.088077087400398, 13.577469472046579, 13.54338126076141,
                13.509291934203059, 13.463839302705823)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (621320.4493837882, 621320.4493837882, (
                0.0, 0.0, 0.0, 0.0, 621320.4493837882)),
            "claims_lapse": (13548.408592962645, 1047.4853203267103, (
                1047.4853203267103, 1044.830457216656, 1042.1845974260748,
                1039.5387107010727, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5871.618744957236, 423.4262731433301, (
                423.4262731433301, 421.28482710590686, 419.1535580954563,
                417.03311659488577, 418.3648349035478)),
            "claim_expenses": (3.790458587137495, 0.27433117543144536, (
                0.2646717490543673, 0.27386777506150173, 0.2724822850927332,
                0.27110383384420694, 0.2692767860541165)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-640932.7483308873, 621752.5473347803, (
                -1484.264342306495, -1479.9666215696711, -1475.1540190673852,
                -1470.3522230640056, -621752.5473347803)),
        },
        "result_pols": {
            "pols_if": (8.79499092659145, 0.6351394097149952, (
                0.6351394097149952, 0.6319272406588603, 0.6287303371431845,
                0.6255496748923287, 0.6213339132230908)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (8.642014455200362, 0.6241511283619617, (
                0.6241511283619617, 0.6209673560124549, 0.6177987940424972,
                0.6146464000479737, 0.6104682157089653)),
            "pols_wv": (0.1529764713910845, 0.010988281353033418, (
                0.010988281353033418, 0.010959884646405401, 0.01093154310068733,
                0.010903274844355012, 0.010865697514125576)),
            "pols_death": (0.0001895229293568747, 1.3716558771572268e-05, (
                1.3233587452718364e-05, 1.3693388753075086e-05, 1.362411425463666e-05,
                1.3555191692210346e-05, 1.3463839302705823e-05)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (8.79480140366209, 0.6351261761275425, (
                0.6351261761275425, 0.6319135472701072, 0.6287167130289298,
                0.6255361197006365, 0.6213204493837882)),
            "pols_lapse": (0.013629437401850502, 0.0010591310319624308, (
                0.0010591310319624308, 0.0010537508230953345, 0.001048397128927691,
                0.0010430706926504434, 0.0)),
            "pols_maturity": (0.6213204493837882, 0.6213204493837882, (
                0.0, 0.0, 0.0, 0.0, 0.6213204493837882)),
            "mort_rate": (0.003619999999999999, 0.00026, (
                0.00025, 0.00026, 0.00026, 0.00026, 0.00026)),
            "mort_rate_mth": (0.0003017024302163218, 2.1669249040123795e-05, (
                2.083572086741814e-05, 2.1669249040123795e-05, 2.1669249040123795e-05,
                2.1669249040123795e-05, 2.1669249040123795e-05)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (0.25999999999999995, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.02186785318561446, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    18: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (7.567057249643587, 0.6374396093321433, (
                0.6374396093321433, 0.6349342481250853, 0.6311946572419567,
                0.6274770915370483, 0.6237814212880216)),
            "pols_if_pay": (7.567057249643587, 0.6374396093321433, (
                0.6374396093321433, 0.6349342481250853, 0.6311946572419567,
                0.6274770915370483, 0.6237814212880216)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (108503.05798168943, 108503.05798168943, (
                108503.05798168943, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (6479.99762766811, 545.8670418343312, (
                545.8670418343312, 543.7215929309345, 540.5192199011462, 537.3357079818145,
                534.1709460861033)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (1870810.0929179788, 1870810.0929179788, (
                0.0, 0.0, 0.0, 0.0, 1870810.0929179788)),
            "claims_lapse": (34039.270198632694, 3138.375693318438, (
                3049.879808626589, 3067.9549700113143, 3094.7133455804046,
                3121.0500979492526, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5044.704833095725, 424.95973955476217, (
                424.95973955476217, 423.2894987500568, 420.7964381613044,
                418.31806102469886, 415.854280858681)),
            "claim_expenses": (43.19998418445406, 3.6391136122288743, (
                3.6391136122288743, 3.6248106195395633, 3.603461466007641,
                3.5822380532120963, 3.5611396405740217)),
            "commissions": (3255.0917394506832, 3255.0917394506832, (
                3255.0917394506832, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1811169.299319321, 1871763.6792845642, (
                101223.62053861085, -4038.590872311845, -4059.6324651088626,
                -4080.2861050089778, -1871763.6792845642)),
        },
        "result_pols": {
            "pols_if": (7.567057249643587, 0.6374396093321433, (
                0.6374396093321433, 0.6349342481250853, 0.6311946572419567,
                0.6274770915370483, 0.6237814212880216)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (7.567057249643587, 0.6374396093321433, (
                0.6374396093321433, 0.6349342481250853, 0.6311946572419567,
                0.6274770915370483, 0.6237814212880216)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0021599992092227035, 0.00018195568061144373, (
                0.00018195568061144373, 0.00018124053097697817, 0.00018017307330038206,
                0.00017911190266060482, 0.0001780569820287011)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (7.564897250434363, 0.6372576536515319, (
                0.6372576536515319, 0.6347530075941082, 0.6310144841686562,
                0.6272979796343877, 0.623603364305993)),
            "pols_lapse": (0.011676245816927576, 0.0010719582162662192, (
                0.0010719582162662192, 0.0010677450445534754, 0.001061456315215109,
                0.0010552046247905662, 0.0)),
            "pols_maturity": (0.623603364305993, 0.623603364305993, (
                0.0, 0.0, 0.0, 0.0, 0.623603364305993)),
            "mort_rate": (0.04104, 0.00342, (
                0.00342, 0.00342, 0.00342, 0.00342, 0.00342)),
            "mort_rate_mth": (0.003425372592746445, 0.00028544771606220376, (
                0.00028544771606220376, 0.00028544771606220376, 0.00028544771606220376,
                0.00028544771606220376, 0.00028544771606220376)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (0.21999999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.018503568080135313, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    19: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (74.84337693149948, 0.7002447208251343, (
                0.7002447208251343, 0.6620082568891547, 0.6236735020522203,
                0.5863071995913981, 0.5497163135438846)),
            "pols_if_pay": (74.84337693149948, 0.7002447208251343, (
                0.7002447208251343, 0.6620082568891547, 0.6236735020522203,
                0.5863071995913981, 0.5497163135438846)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (129368.18048659008, 1406.8648903571955, (
                832.6287878046815, 919.9413625380434, 1015.2855441811896, 1231.644210849894,
                1373.4783666569765)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2747208.089352766, 2747208.089352766, (
                0.0, 0.0, 0.0, 0.0, 2747208.089352766)),
            "claims_lapse": (593754.2064904429, 5343.510788768246, (
                5343.510788768246, 5171.356225988877, 4991.643661042656, 4808.648698695005,
                0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (52097.727973485016, 466.82981388342284, (
                466.82981388342284, 450.20974856841775, 432.6647647775224, 419.067117251199,
                400.8110908515233)),
            "claim_expenses": (517.4727219463603, 5.627459561428783, (
                3.3305151512187257, 3.6797654501521735, 4.061142176724759,
                4.926576843399576, 5.493913466627906)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3522945.6770252306, 2748987.8727237415, (
                -6646.299905607569, -6545.187102545491, -6443.655112178093,
                -6464.286603639498, -2748987.8727237415)),
        },
        "result_pols": {
            "pols_if": (74.84337693149948, 0.7002447208251343, (
                0.7002447208251343, 0.6620082568891547, 0.6236735020522203,
                0.5863071995913981, 0.5497163135438846)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (74.84337693149948, 0.7002447208251343, (
                0.7002447208251343, 0.6620082568891547, 0.6236735020522203,
                0.5863071995913981, 0.5497163135438846)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.025873636097318013, 0.0002813729780714391, (
                0.0001665257575609363, 0.00018398827250760868, 0.00020305710883623793,
                0.0002463288421699788, 0.0002746956733313953)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (74.81750329540216, 0.7000781950675734, (
                0.7000781950675734, 0.661824268616647, 0.623470444943384,
                0.5860608707492281, 0.5494416178705532)),
            "pols_lapse": (0.12492946685726315, 0.0011776313221682814, (
                0.0011776313221682814, 0.001113282764675808, 0.001048766165814742,
                0.000985837929182884, 0.0)),
            "pols_maturity": (0.5494416178705532, 0.5494416178705532, (
                0.0, 0.0, 0.0, 0.0, 0.5494416178705532)),
            "mort_rate": (0.50508, 0.00598, (
                0.00285, 0.00333, 0.0039, 0.00503, 0.00598)),
            "mort_rate_mth": (0.04217600752378825, 0.0004997044231059844, (
                0.00023781080043661085, 0.00027792443763796637, 0.00032558238913160675,
                0.000420136137406546, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (2.38, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.2001749637760093, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    20: {"rows": 174, "months": (0, 43, 86, 129, 173),
        "result_cf": {
            "pols_if": (103.29624736229192, 0.6976610643144223, (
                0.6976610643144223, 0.6440532993244201, 0.5927950229116763,
                0.5437206155583808, 0.4951484255291519)),
            "pols_if_pay": (103.29624736229192, 0.6976610643144223, (
                0.6976610643144223, 0.6440532993244201, 0.5927950229116763,
                0.5437206155583808, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (1503621.5977269458, 124243.47238354268, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (148329.30343708018, 1255.041259691669, (
                512.7439724753331, 691.9578288358085, 818.22847849793, 1037.9151386325332,
                1225.2576855555549)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (612556.3170135499, 4117.813759881605, (
                2778.259022543737, 3218.933081423874, 3588.1349730128422, 3886.342372808033,
                0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (73415.73719327997, 465.10737620961487, (
                465.10737620961487, 442.3791722314996, 423.704333744462, 400.4038813253247,
                379.4402312473129)),
            "claim_expenses": (597.6763256752342, 5.068846735886419, (
                2.059771663983133, 2.783469165787396, 3.2950444675462607, 4.186439707524902,
                4.948557166617627)),
            "commissions": (45380.933533006406, 3749.802989442938, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1851163.3581297514, 2476114.634828075, (
                -3758.170142892668, -4356.053551656969, -4833.362829722781,
                -5328.847832473416, -2476114.634828075)),
        },
        "result_pols": {
            "pols_if": (103.29624736229192, 0.6976610643144223, (
                0.6976610643144223, 0.6440532993244201, 0.5927950229116763,
                0.5437206155583808, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (103.29624736229192, 0.6976610643144223, (
                0.6976610643144223, 0.6440532993244201, 0.5927950229116763,
                0.5437206155583808, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.029883816283761716, 0.00025344233679432094, (
                0.00010298858319915665, 0.0001391734582893698, 0.00016475222337731304,
                0.0002093219853762451, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (103.26636354600817, 0.6975580757312232, (
                0.6975580757312232, 0.6439141258661307, 0.592630270688299,
                0.5435112935730045, 0.494900997670821)),
            "pols_lapse": (0.17287625035983967, 0.0011733921221946247, (
                0.0011733921221946247, 0.0010831553514295245, 0.00099688859636636,
                0.0009142634748136819, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.6241799999999998, 0.00598, (
                0.00177, 0.00259, 0.00333, 0.00461, 0.00598)),
            "mort_rate_mth": (0.05211120936932234, 0.0004997044231059844, (
                0.0001476197948646618, 0.00021608997024835652, 0.00027792443763796637,
                0.00038498077760262817, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (3.46, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.2910106616239463, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    21: {"rows": 12, "months": (0, 2, 5, 8, 11),
        "result_cf": {
            "pols_if": (6.013734747290945, 0.507184497625644, (
                0.507184497625644, 0.5049745649228432, 0.5016777075797076,
                0.4984023746243255, 0.4951484255291519)),
            "pols_if_pay": (6.013734747290945, 0.507184497625644, (
                0.507184497625644, 0.5049745649228432, 0.5016777075797076,
                0.4984023746243255, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (91320.1715005097, 91320.1715005097, (
                91320.1715005097, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (14881.14338672558, 1255.041259691669, (
                1255.041259691669, 1249.5727236142825, 1241.4145641825119,
                1233.3096674092935, 1225.2576855555549)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (45029.663001999244, 4117.813759881605, (
                4068.783826050269, 4078.9184536395355, 4093.8103480307404,
                4108.333928573915, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4009.1564981939628, 338.12299841709597, (
                338.12299841709597, 336.64970994856213, 334.4518050531384,
                332.2682497495503, 330.09895035276793)),
            "claim_expenses": (60.10179705214868, 5.068846735886419, (
                5.068846735886419, 5.0467604729592965, 5.013811389025011, 4.981077421726026,
                4.948557166617627)),
            "commissions": (2756.1419969972744, 2756.1419969972744, (
                2756.1419969972744, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2449921.023534564, 2476065.2935471805, (
                82897.01257261752, -5670.18764767534, -5674.6905286554165,
                -5678.892923154485, -2476065.2935471805)),
        },
        "result_pols": {
            "pols_if": (6.013734747290945, 0.507184497625644, (
                0.507184497625644, 0.5049745649228432, 0.5016777075797076,
                0.4984023746243255, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (6.013734747290945, 0.507184497625644, (
                0.507184497625644, 0.5049745649228432, 0.5016777075797076,
                0.4984023746243255, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.003005089852607434, 0.00025344233679432094, (
                0.00025344233679432094, 0.00025233802364796483, 0.00025069056945125056,
                0.0002490538710863013, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (6.010729657438338, 0.5069310552888496, (
                0.5069310552888496, 0.5047222268991952, 0.5014270170102564,
                0.4981533207532392, 0.494900997670821)),
            "pols_lapse": (0.009278410102215431, 0.0008527302994065516, (
                0.0008527302994065516, 0.0008490147351806147, 0.0008434717224062224,
                0.0008379648986275495, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.07176, 0.00598, (
                0.00598, 0.00598, 0.00598, 0.00598, 0.00598)),
            "mort_rate_mth": (0.005996453077271813, 0.0004997044231059844, (
                0.0004997044231059844, 0.0004997044231059844, 0.0004997044231059844,
                0.0004997044231059844, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (0.21999999999999997, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.018503568080135313, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    22: {"rows": 354, "months": (0, 88, 176, 264, 353),
        "result_cf": {
            "pols_if": (251.6847707336379, 0.9794627098567867, (
                0.9794627098567867, 0.8228092295282392, 0.7027900244184727,
                0.5951251514901613, 0.4951484255291519)),
            "pols_if_pay": (251.6847707336379, 0.9794627098567867, (
                0.9794627098567867, 0.8228092295282392, 0.7027900244184727,
                0.5951251514901613, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (3750022.6747571416, 173776.15180800002, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (208768.13203546993, 1241.9331122533295, (
                274.8172437891506, 308.41702771790796, 511.3044902460996, 813.0255022424018,
                1212.4606095485344)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (869267.4428000947, 4074.6626954302155, (
                0.0, 1506.584825200996, 2673.322090606175, 3521.338175126403, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (190969.2687445391, 652.9751399045244, (
                652.9751399045244, 588.1085753447709, 538.5593402597823, 493.84114306431553,
                440.5183288965436)),
            "claim_expenses": (848.6262177169651, 5.068846735886419, (
                1.110403856211172, 1.2484481239508811, 2.074914384751712,
                3.3079964610422525, 4.948557166617627)),
            "commissions": (112500.68024271424, 5213.28455424, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-106836.46363749867, 2476162.9158497173, (
                -928.9027875498862, -2404.358876387626, -3725.260835496809,
                -4831.512816894163, -2476162.9158497173)),
        },
        "result_pols": {
            "pols_if": (251.6847707336379, 0.9794627098567867, (
                0.9794627098567867, 0.8228092295282392, 0.7027900244184727,
                0.5951251514901613, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (251.6847707336379, 0.9794627098567867, (
                0.9794627098567867, 0.8228092295282392, 0.7027900244184727,
                0.5951251514901613, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04243131088584826, 0.00025344233679432094, (
                5.55201928105586e-05, 6.242240619754406e-05, 0.0001037457192375856,
                0.00016539982305211262, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (251.642339422752, 0.9794071896639762, (
                0.9794071896639762, 0.8227468071220416, 0.7026862786992352,
                0.5949597516671092, 0.494900997670821)),
            "pols_lapse": (0.4421304013001179, 0.003326118919501203, (
                0.003326118919501203, 0.001383977414390605, 0.001182018490626203,
                0.0010008071154466141, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.8120399999999999, 0.00598, (
                0.00068, 0.00091, 0.00177, 0.00333, 0.00598)),
            "mort_rate_mth": (0.0677744672576388, 0.0004997044231059844, (
                5.6684335454360024e-05, 7.586498055367485e-05, 0.0001476197948646618,
                0.00027792443763796637, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.299999999999999, 0.04, (
                0.04, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.6143146577273029, 0.003396053198917559, (
                0.003396053198917559, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    23: {"rows": 234, "months": (0, 58, 116, 174, 233),
        "result_cf": {
            "pols_if": (147.55775599065834, 0.7774639921786223, (
                0.7774639921786223, 0.7002208483224065, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_if_pay": (147.55775599065834, 0.7774639921786223, (
                0.7774639921786223, 0.7002208483224065, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (2180219.5470361086, 139332.13768369274, (
                0.0, 0.0, 0.0, 101553.72336962396, 0.0)),
            "claims_death": (173229.40081626282, 1241.9331122533295, (
                377.5982974827742, 509.4353241673145, 735.0621638544309, 969.7783721463818,
                1212.4606095485344)),
            "claims_staged": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (2474504.988354105, 2474504.988354105, (
                0.0, 0.0, 0.0, 0.0, 2474504.988354105)),
            "claims_lapse": (744803.6328789814, 4074.6626954302155, (
                1969.7791490406921, 2696.435334955645, 3284.3669795656515,
                3740.9056478979946, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (107251.46832815363, 518.3093281190814, (
                518.3093281190814, 485.768415099932, 458.1195444872171, 429.62491727080214,
                398.7954964531939)),
            "claim_expenses": (704.8317914835338, 5.068846735886419, (
                1.5298400828470722, 2.0673291597862624, 2.988403838595052,
                3.9507917856763592, 4.948557166617627)),
            "commissions": (65406.586411083255, 4179.9641305107825, (
                0.0, 0.0, 0.0, 3046.6117010887187, 0.0)),
            "net_cf": (-1385681.3615439618, 2476121.1930172737, (
                -2867.2166147253947, -3693.7064033826778, -4480.537091745894,
                93362.85193943436, -2476121.1930172737)),
        },
        "result_pols": {
            "pols_if": (147.55775599065834, 0.7774639921786223, (
                0.7774639921786223, 0.7002208483224065, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (147.55775599065834, 0.7774639921786223, (
                0.7774639921786223, 0.7002208483224065, 0.6283154156809668,
                0.5606366532495526, 0.4951484255291519)),
            "pols_wv": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03524158957417669, 0.00025344233679432094, (
                7.649200414235361e-05, 0.00010336645798931313, 0.0001494201919297526,
                0.00019753958928381797, 0.00024742785833088135)),
            "pols_ph_decr": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_waived": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (147.52251440108415, 0.7773875001744799, (
                0.7773875001744799, 0.7001174818644171, 0.6281659954890371,
                0.5604391136602688, 0.494900997670821)),
            "pols_lapse": (0.24732140493362492, 0.0013076765940113356, (
                0.0013076765940113356, 0.001177697408161013, 0.0010566647511961245,
                0.0009427384813075888, 0.0)),
            "pols_maturity": (0.494900997670821, 0.494900997670821, (
                0.0, 0.0, 0.0, 0.0, 0.494900997670821)),
            "mort_rate": (0.7116, 0.00598, (
                0.00118, 0.00177, 0.00285, 0.00422, 0.00598)),
            "mort_rate_mth": (0.05940115042260663, 0.0004997044231059844, (
                9.838655540561625e-05, 0.0001476197948646618, 0.00023781080043661085,
                0.000352348688118842, 0.0004997044231059844)),
            "mort_rate_ph": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate_ph_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (4.66, 0.02, (
                0.02, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.3919392147883207, 0.001682142552739574, (
                0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.001682142552739574, 0.0)),
        },
    },
    24: {"rows": 277, "months": (0, 69, 138, 207, 276),
        "result_cf": {
            "pols_if": (206.56946316624823, 1.0, (
                0.0, 0.8805613596099692, 0.7835245132533506, 0.6969323610126971,
                0.618782452776524)),
            "pols_if_pay": (204.68200708745198, 1.0, (
                0.0, 0.877673909249666, 0.7768031759343283, 0.6850371956573522,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962518, 0.012788160855362087, (
                0.0, 0.002887450360303141, 0.006721337319022252, 0.011895165355344883,
                0.011549831349496211)),
            "premiums": (1521101.6148588378, 108564.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3988.7786975362887, 37.76267130368876, (
                0.0, 5.424851084150732, 7.337257111872398, 28.623686796545556,
                31.97951525667158)),
            "claims_staged": (771160.38891489, 470609.4569265884, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (618750.4732612673, 618750.4732612673, (
                0.0, 0.0, 0.0, 0.0, 618750.4732612673)),
            "claims_lapse": (308128.1901364102, 2007.2571747799423, (
                0.0, 696.343700000163, 1467.3199100301856, 1924.248158563593, 0.0)),
            "claims_ph_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (203564.27327548043, 50673.333333333336, (
                0.0, 616.9858924531986, 582.7689988487417, 550.2533890096931,
                518.6069440223866)),
            "claim_expenses": (99.24537005425086, 1.350501447017205, (
                0.0, 0.2201554760014095, 0.13059340451461812, 0.34851410379218967,
                0.6395903051334315)),
            "commissions": (140083.72844576515, 97707.6, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-524673.4632425657, 619301.6993108515, (
                0.0, -1318.9745990135139, -2057.556759395314, -2503.4737484736243,
                -619301.6993108515)),
        },
        "result_pols": {
            "pols_if": (206.56946316624823, 1.0, (
                0.0, 0.8805613596099692, 0.7835245132533506, 0.6969323610126971,
                0.618782452776524)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_if_pay": (204.68200708745198, 1.0, (
                0.0, 0.877673909249666, 0.7768031759343283, 0.6850371956573522,
                0.6072326214270278)),
            "pols_wv": (1.8874560787962518, 0.012788160855362087, (
                0.0, 0.002887450360303141, 0.006721337319022252, 0.011895165355344883,
                0.011549831349496211)),
            "pols_death": (0.004962268502712543, 6.752507235086025e-05, (
                0.0, 1.1007773800070475e-05, 6.529670225730906e-06, 1.7425705189609483e-05,
                3.197951525667158e-05)),
            "pols_ph_decr": (0.01479519491810869, 0.00011183312038975731, (
                0.0, 5.414091306434678e-05, 7.642635178755616e-05, 0.00011141537353190928,
                0.0)),
            "pols_waived": (0.01479519491810869, 0.00011183312038975731, (
                0.0, 5.414091306434678e-05, 7.642635178755616e-05, 0.00011141537353190928,
                0.0)),
            "pols_ph_term": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_surv": (206.56450089774552, 0.9999324749276491, (
                0.0, 0.880550351836169, 0.783517983583125, 0.6969149353075076,
                0.6187504732612673)),
            "pols_lapse": (0.37628725823601955, 0.0033958238801795946, (
                0.0, 0.0014812112166534234, 0.0013179889410218815, 0.0011723102683205058,
                0.0)),
            "pols_maturity": (0.6187504732612673, 0.6187504732612673, (
                0.0, 0.0, 0.0, 0.0, 0.6187504732612673)),
            "mort_rate": (0.07680000000000002, 0.00081, (
                0.0, 0.00015, 0.0001, 0.0003, 0.00062)),
            "mort_rate_mth": (0.006401293232325855, 6.752507235086025e-05, (
                0.0, 1.250085945736501e-05, 8.333715302177858e-06, 2.50034381590325e-05,
                5.168135442945587e-05)),
            "mort_rate_ph": (0.22596000000000002, 0.00195, (
                0.0, 0.00074, 0.00118, 0.00195, 0.0)),
            "mort_rate_ph_mth": (0.018840827657077064, 0.00016264541557053924, (
                0.0, 6.168759183811101e-05, 9.838655540561625e-05, 0.00016264541557053924,
                0.0)),
            "lapse_rate": (5.619999999999999, 0.04, (
                0.0, 0.02, 0.02, 0.02, 0.0)),
            "lapse_rate_mth": (0.47320529185780913, 0.003396053198917559, (
                0.0, 0.001682142552739574, 0.001682142552739574, 0.001682142552739574,
                0.0)),
        },
    },
}
# END generated fingerprint: Endowment_JP_SEC
