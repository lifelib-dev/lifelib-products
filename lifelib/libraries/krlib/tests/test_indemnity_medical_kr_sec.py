"""In-force tests for Medical_KR_SEC: the splice, future business, counts, regeneration.

``Medical_KR_SEC`` is ``Medical_KR_S`` taught to run in force at a valuation date
(KRLIB-SEC-PLAN.md, milestone M9, after Term's M1 and JPLIB-SEC-PLAN.md's Medical), at stage
``"E"``: string timings and kinds, a ``point_id`` parameter and pandas lookups, as its C
step will leave the numbers and change how they are represented.  It runs on two clocks:
``t`` counts months from the valuation date, the same month for every model point, and
``duration_mth(t)`` counts the months the policy has been in force, ``duration_mth_init() +
t``.  A model point may be a policy already in force at the valuation date, in any month of
any policy year, one issued at it, or one to be issued after it, as in
``basiclife/BasicTerm_SE``.  All of this contract's memory is in its premium, every limit
resetting at the anniversary, so a policy in force opens with ten columns of state beside
its count, the renewal ledger of the policy year in force entering the valuation month,
each measured at the valuation instant: its two 기준보험료 (base premiums), its five 요율
상대도 (experience relativity) band shares, its 무사고 (no-claim) share, and, where read,
the office premium of a year under way and the rated 비급여 (non-covered) claim of a year
that closed at the valuation date.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Medical_KR_S``, and ``test_model_conventions_kr.py``
asserts that cell by cell on the twins of S's ten new-business points (T1), so every
golden of ``test_indemnity_medical_kr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's, in
  ``result_pols`` and in the renewal ledger, ``result_prem``.  The months straddle the
  product's events (KRLIB-SEC-PLAN.md §6.4, *Splice months*): the first policy year, each
  renewal and the months either side of it, the first 무사고 year, the relativity's
  commencement, the discount cap's first binding, the 재가입 (re-entry) and the
  utilisation band's step, mid-year, and the last covered month.  Both cost trends are 0 in
  both models, and ``max_cover_age`` 72, so that a frame ends at the age ceiling; and nine
  variants of S's points, in a copy of S's table, lower the annual limit and the per-visit
  cap, take the cell outside 국민건강보험 to 1,000 and 2,000 times the frequencies, put the
  anchor on 중지 (suspension), take the relativity without the 무사고 할인 and the reverse,
  and drive the public truncation deep.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, none reads beyond ``t +
  1``, and no year-keyed cell reads a policy year before the ledger the point carries or
  after its frame; on the committed points no recursion runs backward over the frame; the
  policy clock is a closed form; each chain, called cold, runs one cell a month, or the
  premium's one a year, back to ``t_entry()``, at the contract's longest cover; and no
  cell a chain recurses through formats a refusal.
* T4, the count algebra: the count rolls forward through new business, deaths, lapses,
  suspensions, renewal declines and maturities, ``result_pols`` is S's report with the new
  business beside it, multiplying ``policy_count`` by 2.5 multiplies every flow and every
  counted cell by 2.5 and moves no per-policy value, and the roll-forward, whose tolerance
  scales with the policies, closes on a million.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, an annual limit or a per-visit cap past the 표준약관's ceiling and an opening state
  the year in force cannot hold among them; each assumption table, malformed or holding a
  value that is not a number in its range, is refused before a value of it is read, naming
  its lines, and a read below the mortality table is refused naming the point; the future
  horizon is a Reference that bounds future business; a point past its cover, one the
  contract does not issue, and a point under a Reference outside its domain are refused by
  the frame, each value just past a bound; each Reference that some point would read as
  another is refused on every point; the edges of the interface and of each bound are
  accepted; and so is every state ``Medical_KR_S`` reaches, on each set of inputs on which
  those states differ.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Medical_KR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the medical cost
  trend on the valuation clock, a row restated in force continuing ``Medical_KR_S`` with its
  trend re-based to the valuation date's year, the corridor's two clips among it (§6.4,
  *Decided* 1); the committed rows continuing their S points in every cell the trend does
  not reach; the renewal ledger read rather than recomputed, and a cost trend, an age
  loading or a discount moved at the valuation date reaching back over no renewal already
  made (UKLIB-SEC-PLAN.md K14); a renewal at the valuation date made at today's References,
  its band mix drawn from the year just closed (D6, precised at uslib's M7); the renewal,
  its decline, the relativity's deferral and the 무사고 lookback on the policy clock; the
  uncapped rates refused past 1, each floor and clamp held to its inputs, each value-first
  ``max`` and each check failing a NaN; the values outside cover; the block; an in-force
  extract; the runner; the docstrings; the shared input tables; and what the default grid
  reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changes anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``kr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.  A policy year is the same label on both models, so
the year-keyed cells and ``result_prem`` compare at the same years, from the first the
point's ledger holds.

**The core grid and the full one** (KRLIB-SEC-PLAN.md KR6).  T2 and T3 over every S point
at every month, about 350 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``KRLIB_SEC_FULL=1`` is set.  So do the other cases of T4's two tests over the
committed points and of the float keys' test (``GRIDS``), as in Term's module, and the
values of the Reference tests beyond one a Reference: the default run takes four points
among which every counted cell is nonzero and the roll-forward's scaling shows
(``CORE_POINTS``), or two where the test asks only how a table is read (``KEYED_POINTS``),
and the full grid the rest.  They are never dropped: one leg of the CI matrix sets it, and
``KRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/krlib/tests/test_indemnity_medical_kr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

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

What jplib's Medical module holds that this one does not, and why: the 通算 ledgers of days
and of surgeries used across life, their companion and their limits' refusals, since this
contract carries no benefit ledger, every limit resetting at the anniversary and applied to
the year's expectation (§6.4, *Decided* 3); the cohort's share of the issued cohort in
force, since ``Medical_KR_S`` has no selective lapsation; the caps' tests, since
``Medical_KR_S`` writes no cap, its rates refused past 1 instead; and the C step's
representation, its compiled tests and C4's, which come with the C step.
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
import textwrap

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from kr_registry import model_path, point_keys, projection
from kr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)

SEC, TWIN = "Medical_KR_SEC", "Medical_KR_S"
TABLE = "model_point_table_sec.csv"
MORT, LAPSE, UTIL = "mort_table.csv", "lapse_table.csv", "utilisation_table.csv"
SEV, SHAPE, OOP = "severity_table.csv", "claim_shape_table.csv", "oop_ceiling_table.csv"
SPEC = SEC_SPECS[SEC]

# S's ten new-business points: the anchor cell, male 40, every cover at the full limit (1);
# the same cell female (2); the youngest issue age, 0 (3); the oldest, female 65 (4); the
# 급여 (covered) main contract alone, no rider (5); the rider without the 3대비급여 (the
# three sub-limited classes) (6); the lower limit rung, 10,000,000 won a year and 100,000 a
# visit (7); the top decile of use at the lowest 본인부담상한액 (out-of-pocket ceiling), its
# public truncation binding (8); the relativity and the 무사고 할인 off, on 중지 (9); and
# the cell outside 국민건강보험 (National Health Insurance) at four and a half times the
# cost trend, its rider's re-rate clipped by the corridor at every renewal (10).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# T2's months (KRLIB-SEC-PLAN.md §6.4, *Splice months*): 1 and 6, the first policy year,
# every contract at 2단계 and the bases the issue split; 11 to 13, the first renewal: its
# decline at t = 0, the renewal at t = 0, its band mix drawn from year 1's rated claim, a
# column, and the mix a column; 23 to 25, the renewal into year 3, the first 무사고 year,
# read at 24 from band 1 of year 2, and 30, that year under way, its 무사고 share a column;
# 35 to 37, the relativity's commencement in year 4, live at t = 0 at 36; 47 to 49, the
# year in which the discount cap first binds on the anchor; 59 to 61, the first 재가입, a
# no-op, and the utilisation band's step at age + 5 on every point; 66, mid-year 6, and 71
# and 72 the renewal into year 7; 84, 95 and 96, 107 and 108, 113 and 118; and 119, a frame
# of one month, the maturity at t = 0.  Then each point's
# own: T - 12 and T - 1, the last year's renewal and the last covered month, which differ
# from 108 and 119 on the oldest point alone, whose frame the splice's max_cover_age ends
# at 84.  A month at or past a point's cover is left out.  T3's: issued one month on, which
# puts the policy anniversaries a month off the valuation years, and twelve, which puts them
# back on; and later, more than a year after the valuation date and at the horizon itself
# (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 6, 11, 12, 13, 23, 24, 25, 30, 35, 36, 37, 47, 48, 49, 59, 60, 61, 66, 71,
               72, 84, 95, 96, 107, 108, 113, 118, 119)
END_MTHS = (12, 1)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((1, 13), (8, 60), (10, 120), (4, 119))

# Nine more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (§6.4, *Splice months*, its variants):
#
# 11, S point 1 with an annual limit of 30,000 won: both aggregates bind, on both units;
# 12, S point 1 with a per-visit cap of 20,000 won: the cap binds on every visit stream;
# 13, S point 10, outside 국민건강보험, at 1,000 times the frequencies: the inpatient
#   top-up, the 100-visit cap, both 50-act counters, the physiotherapy gate, the three
#   sub-limits, and the solved band-1 relativity below 0, which the discount cap absorbs;
# 14, the same at 2,000 times with a 10,000,000 won limit: the aggregates beside the rest;
# 15, S point 1 on 중지 at 3% a year: the suspension with the relativity and the 무사고
#   할인 on;
# 16, S point 1 without the 무사고 할인: the relativity alone;
# 17, S point 1 without the relativity: the 무사고 할인 alone;
# 18, S point 8 at 40 times the frequencies: the public truncation deep, on the top decile;
# 19, S point 3 at 300 times: the truncation deep on the youngest cell.
#
# The plan's variant of the corridor's lower clip, trend_mult -4, is the two-clocks test's:
# the splice runs both trends at 0, where no re-rate clips.  And its female cell issued at
# 65 with the rider is S point 4 itself.  Each variant is (the S point it changes, the
# columns it changes); the policy_id keeps the generated ids apart.
VARIANTS = {
    11: (1, {"policy_id": "KR-MED-9011", "annual_limit": 30000}),
    12: (1, {"policy_id": "KR-MED-9012", "visit_cap": 20000}),
    13: (10, {"policy_id": "KR-MED-9013", "util_mult": 1000.0}),
    14: (10, {"policy_id": "KR-MED-9014", "util_mult": 2000.0, "annual_limit": 10000000}),
    15: (1, {"policy_id": "KR-MED-9015", "suspend_rate": 0.03}),
    16: (1, {"policy_id": "KR-MED-9016", "noclaim_on": 0}),
    17: (1, {"policy_id": "KR-MED-9017", "reld_on": 0}),
    18: (8, {"policy_id": "KR-MED-9018", "util_mult": 40.0}),
    19: (3, {"policy_id": "KR-MED-9019", "util_mult": 300.0}),
}
VARIANT_MTHS = {11: (1, 12, 36, 66, 119),
                12: (1, 12, 47, 66),
                13: (1, 6, 12, 13, 48, 61, 66, 119),
                14: (1, 12, 61, 119),
                15: (1, 12, 36, 66, 119),
                16: (12, 24, 36, 48, 66),
                17: (12, 24, 36, 48, 66),
                18: (1, 12, 30, 60, 119),
                19: (1, 12, 30, 60, 119)}

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# The medical cost trend is the one input Medical reads on the valuation clock (D7; §6.4,
# *Decided* 1): S counts its anniversaries from issue and SEC from the valuation date, so
# at the shipped trends the claims of a point opened at d differ by the trend's level
# between the two, by design, and at 0 both levels are 1.  The clock itself is then
# asserted on its own, at the shipped trend, by re-basing S to the valuation date's year
# (test_the_cost_trend_runs_on_the_valuation_clock).  The re-rate of each renewal, the
# trend clipped to the corridor, is a rate on no clock, and at 0 it is 0 in both.  No input
# table moves with d.  And max_cover_age at 72 ends the oldest point's frame at the age
# ceiling, 84 months from 65, which no shipped point reaches at the shipped 100.  Every
# module of the contract is a model point column, so no switch ships off.  The identity
# does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"med_trend_ge": 0.0, "med_trend_np": 0.0, "max_cover_age": 72.0}

# The References the K14 rows were read from S under (SPEC.derived_refs): a 15% 비급여
# trend, a 3% 급여 trend and a 6% age loading, which no row restated at the shipped
# References holds.
K14_REFS = {"med_trend_np": 0.15, "med_trend_ge": 0.03, "age_load": 0.06}
assert all(refs == K14_REFS for refs in SPEC.derived_refs.values())

# The every-state test's third set of inputs: the K14 rows' References, with a renewal
# decline of 5% and the relativity from policy year 2, on which S's count, bases, band mix,
# rated claim and office premium each reach states that neither the shipped References nor
# the splice's do.
MOVED_REFS = {**K14_REFS, "renewal_decline_rate": 0.05, "reld_start_year": 2.0}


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


def _cover(row, max_cover_age=SPLICED_REFS["max_cover_age"]):
    """The months of cover from issue of an S row: Medical_KR_S's proj_len(), on its
    columns, two five-year cycles or the run to ``max_cover_age``, the splice's 72 unless
    another is given."""
    return 12 * int(min(2.0 * 5.0, max_cover_age - int(row["issue_age"])))


COVER = {p: _cover(row) for p, row in _s_table_with_variants().iterrows()}

# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last ones, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *(COVER[p] - e for e in END_MTHS)})
                 if 0 < d < COVER[p])
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with KRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 6): "the anchor cell mid-year 1: every contract at 2단계, the issue split",
    ("derived", 1, 11): "the first renewal's decline at t = 0, year 1's premium held",
    ("derived", 1, 12): "the first renewal at t = 0, its mix drawn from year 1's claim",
    ("derived", 1, 24): "the renewal into year 3 at t = 0, the first 무사고 year",
    ("derived", 1, 36): "the relativity live at t = 0, its commencement in year 4",
    ("derived", 1, 49): "the anchor in year 5, the relativity in operation",
    ("derived", 1, 60): "the first 재가입 and the utilisation band's step at t = 0",
    ("derived", 1, 66): "mid-year 6, its office premium and 무사고 share carried",
    ("derived", 1, 119): "the anchor's last month: a one-row frame, the maturity at t = 0",
    ("derived", 4, 83): "the oldest cell's last month, its frame ending at the age ceiling",
    ("derived", 5, 24): "the 급여 main contract alone on an anniversary, its rider base 0",
    ("derived", 6, 48): "the rider without the 3대비급여, on an anniversary",
    ("derived", 7, 71): "the lower limit rung in the month before a renewal",
    ("derived", 8, 30): "the top decile mid-year 3, the public truncation binding",
    ("derived", 9, 13): "중지 with the relativity and the 무사고 할인 off",
    ("derived", 10, 61): "outside 국민건강보험, its 60% retention",
    ("derived", 11, 66): "both aggregates binding",
    ("derived", 12, 47): "the per-visit cap binding",
    ("derived", 13, 61): "the heavy cell: the top-up, every counter, gate and sub-limit",
    ("derived", 15, 36): "중지 with the loop on, the relativity live at t = 0",
    ("derived", 16, 36): "the relativity without the 무사고 할인",
    ("derived", 17, 36): "the 무사고 할인 without the relativity",
    ("derived", 19, 60): "the truncation deep on the youngest cell, at its band step",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (1, 13): "the anchor more than a year on, no renewal decline before issue",
    (4, 1): "the oldest cell, its frame ending at the age ceiling",
    (10, 120): "outside 국민건강보험, issued at the horizon",
    (13, 1): "the heavy cell, every counter and sub-limit",
}

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)

SEC_FULL = os.environ.get("KRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "KRLIB_SEC_FULL=1 (KRLIB-SEC-PLAN.md KR6)"))

# The tests below that would run over every committed point, T4's two and the float keys',
# run the core's by default and the rest on the full grid (GRIDS), as Term's module's do,
# so that the default run stays within KR6's five minutes: the suspension point in its
# second year, its office premium carried; the top-decile cell mid-year 3, the truncation
# binding; the cell outside 국민건강보험 at issue, its corridor clipping; and the anchor
# issued 13 months on; each by what it is, among which every counted cell is nonzero and
# the roll-forward's residual passes its unscaled tolerance at a million policies
# (CORE_POINTS, below the helpers).
CORE_ROWS = (("derived", 9, 13), ("derived", 8, 30), ("twin", 10, 0), ("future", 1, -13))
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  result_prem is indexed by policy year, the same label on both
# models, and a point in force reports from the year in force, so it is compared as a frame
# on its own years (_compare).  Both tests compare result_pols column by column too.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "result_prem"}
FUTURE_EXEMPT = SPLICE_EXEMPT

# The cells the shipped cost trend moves on a row restated in force, and the result_cf
# columns made of them: on the committed rows, at the shipped trends, the only places an
# in-force row departs from S, by design (D7).  The trend's level, the claims made of it,
# and through them the rated claim, the band mix of every renewal after the year in force,
# the relativity, the office premium and every flow on premium or claims.  The bases,
# re-rated by the trend clipped, a rate on no clock, the 무사고 share, band 1's share
# being the no-claim mass at any level, the counts and the rates are not among them
# (_continues_s).
TREND_CELLS = frozenset({
    "trend_ge", "trend_np", "oop_incurred_ge", "oop_trunc", "claims_ge_in_pp",
    "claims_ge_out_pp", "claims_ge_pp", "claims_np_in_pp", "claims_np_out_pp",
    "claims_np_main_pp", "claims_physio_pp", "claims_inject_pp", "claims_mri_pp",
    "claims_np_three_pp", "claims_np_pp", "claims_ann_pp", "loss_incurred_pp",
    "claims_np_rated_pp", "band_share", "reld_surcharge", "reld_solved", "reld_one",
    "reld_avg", "prem_gross_mth", "premiums", "claims", "expenses", "claim_expenses",
    "commissions", "net_cf", "result_cf"})
TREND_COLUMNS = ("premiums", "claims_ge_in", "claims_ge_out", "claims_np_in",
                 "claims_np_out", "claims_np_three", "expenses", "claim_expenses",
                 "commissions", "net_cf")
TREND_PREM = ("claims_np_rated_pp", "band_2", "band_3", "band_4", "band_5",
              "reld_surcharge", "reld_solved", "reld_one", "reld_avg", "prem_gross_mth")

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_net_cf_resid",
                       "check_claim_shape_resid", "check_band_shares_resid",
                       "check_relativity_neutral_resid", "check_renewal_corridor_resid",
                       "check_annual_limits_resid", "check_indemnity_resid",
                       "check_oop_ceiling_resid", "check_expense_split_resid"})

# The decrement rates, none of which a count may evaluate before issue (R1, D4).  Each
# guards itself, answering 0 outside cover before any table is read, and the guard test
# holds those values (OUTSIDE_COVER); a count recursion based at t == 0 rather than at
# t_entry() would still evaluate them before issue, and give the right numbers.
DECREMENT_RATES = ("mort_rate", "mort_rate_mth", "lapse_rate", "lapse_rate_mth",
                   "suspend_rate_mth", "renewal_decline")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does: the whole renewal
# ledger among them, a premium or a share per policy in force.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_suspend", "pols_renewal_decline", "pols_maturity",
    "premiums", "claims", "expenses", "claim_expenses", "commissions", "net_cf",
    "check_pols_roll_fwd_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, lapses, suspensions, renewal declines and maturities in processing order, then
# S's rates, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "pols_suspend",
               "pols_renewal_decline", "pols_maturity", "mort_rate", "lapse_rate"]
OUTFLOWS = RESULT_POLS[2:7]
RATES = RESULT_POLS[7:]

# S's five timings and BEF_NB, the one running in force adds; and the kinds, in result_cf's
# order.  S's total, claims(t), its kind None, is the same cell at stage "E".
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "BEF_SUSPEND", "BEF_RENEWAL", "AFT_DECR")
KINDS = ("GE_IN", "GE_OUT", "NP_IN", "NP_OUT", "NP_THREE")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow and no rate read at an age or a policy year the policy does
# not have.  The type is part of the value.  A count is a float in every branch and a flag a
# bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md F3).
# The guard test also calls pols_if_at at each timing but BEF_NB and BEF_DECR, and claims
# at each kind and at None, its total, all 0.0.  The counts BEF_NB and BEF_DECR and pols_if
# are 0 before issue; at t = proj_len() the count is 0.0, every survivor having matured in
# the frame's last month, as Medical_KR_S's pols_if(proj_len()) is (the guard test asserts
# each side).  suspend_rate_mth is a rate of the point, read at no age and no year, and is
# not among them.
OUTSIDE_COVER = {
    "is_active": False, "mort_rate": 0.0, "mort_rate_mth": 0.0, "lapse_rate": 0.0,
    "lapse_rate_mth": 0.0, "renewal_decline": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_suspend": 0.0, "pols_renewal_decline": 0.0, "pols_maturity": 0.0,
    "premiums": 0.0, "expenses": 0.0, "claim_expenses": 0.0, "commissions": 0.0,
    "net_cf": 0.0}

# The clocks of the contract, which no guarded cell may evaluate at a month outside cover:
# the policy year and the attained age the policy does not have there, at which a compiled
# model would read a table by an index past its bounds.  The reads that guard themselves
# are held by their values in OUTSIDE_COVER instead.
IN_COVER_ONLY = ("policy_year", "age")

# The opening state, in the table's order, and the cells running in force adds to
# Medical_KR_S's, each of which the symbol map must name.
STATE = ("prem_ge_base_init", "prem_np_base_init", "band_share_1_init",
         "band_share_2_init", "band_share_3_init", "band_share_4_init",
         "band_share_5_init", "noclaim_share_init", "claims_np_rated_init",
         "prem_gross_mth_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "duration_mth", "t_entry", "end_mth",
             "entry_year", "policy_year_init", "is_active", "pols_new_biz", *STATE,
             "prem_gross_held")

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached, and the premium's, a
# year a cell, finds the year before: the committed points' sweep runs about two dozen
# cells deep, the claim of a year read through the band mix and the relativity into the
# office premium, and passes under this limit.  A backward recursion over the frame,
# through t + 1, opens a chain as long as the frame, and every committed frame but two runs
# 48 months or more.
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


def _spec(derived=(), future=(), derived_refs=None):
    """The registered spec with its rows replaced: ``derived`` and ``future`` as given, and
    no row read under References of its own unless ``derived_refs`` names some.

    ``build_sec_table`` reads a ``derived_refs`` row by setting its References on S's
    ``Projection``, which drops every ItemSpace S holds, a swept point among them, and
    names a point S's table must have: a test that builds rows of its own builds none of
    the committed table's K14 rows unless it asks.
    """
    return dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(future),
                               derived_refs=dict(derived_refs or {}))


# The labels of CORE_ROWS in the committed table.
CORE_POINTS = tuple(_label(_committed(), *row) for row in CORE_ROWS)

# The committed points the default run compares where a test asks only how a table is read,
# not how a flow is made: the top-decile cell mid-year 3, whose frame reads the mortality
# table from attained age 47 and every utilisation band from 45, and the anchor issued 13
# months on, whose duration_mth is below 0 and whose policy years read every table from its
# issue.  The full grid compares the rest.
KEYED_POINTS = CORE_POINTS[1], CORE_POINTS[3]


def _on_grid(grid, label, core=CORE_POINTS):
    """Whether committed point ``label`` is one the ``grid`` case of a test runs on, the
    default run's ``core``, :data:`CORE_POINTS` unless a test names its own."""
    return (label in core) == (grid == "core")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`kr_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """Medical_KR_SEC read from a copy whose SEC table is ``edit(_committed())``, other
    inputs changed by ``edits``."""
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


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the counts more.

    :func:`kr_sec_support.sweep` reaches ``Medical_KR_S``'s ``pols_if_at(t, "BEF_DECR")``
    nowhere, since S's ``pols_if`` is a recursion of its own, nor its ``"AFT_DECR"`` count
    in the frame's last month, which no S formula reads; a cell S never evaluates is
    compared nowhere.  They are evaluated here over the frame, so the splice and the
    future comparison see them too.  The timing is passed through :func:`_code`, so the
    same sweep serves an SEC point.
    """
    sweep(proj)
    bef_decr, aft = _code(proj, "BEF_DECR"), _code(proj, "AFT_DECR")
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, bef_decr)
        proj.pols_if_at(t, aft)


def _ledger_map(sec_proj):
    """The ``arg_map`` a comparison of SEC row ``sec_proj`` with S takes: each key of a
    cell of the policy year at a year before the one in force at the valuation date,
    ``policy_year_init()``, skipped, and every other key as the spec's ``twin_arg_map``
    maps it, ``None`` at stage ``"E"``.

    The years before the ledger a row carries are history: S rebuilds each from issue,
    where the row has no state for them, answering the ledger's cells there with the year
    in force's or not at all, and no formula of the row reads one of them, which the rules
    test holds (:func:`_rule_breaches`).  So they are no part of the row to compare, and a
    comparison that evaluated the row there would leave years in its caches the row never
    computes.  From the year in force on, every cell of the policy year is S's.
    """
    first, base = sec_proj.policy_year_init(), SPEC.twin_arg_map
    yearly = {name for name, cells in sec_proj.cells.items()
              if tuple(cells.parameters[:1]) == ("y",)}

    def amap(name, args):
        if name in yearly and args and args[0] < first:
            return None
        return args if base is None else base(name, args)
    return amap


def _mismatches(s_proj, sec_proj, **kwargs):
    """:func:`kr_sec_support.twin_mismatches` of an S point and an SEC row, the one place
    this module calls it.

    It passes the SEC Space's :func:`kr_sec_support.codes`, which map S's timing and kind
    strings to the int codes the C step will give them, ``{}`` at stage ``"E"``, and the
    row's :func:`_ledger_map`, which carries the spec's ``twin_arg_map``, ``None`` at stage
    ``"E"``.  Every comparison of a row with S goes through here, so each takes the C
    step's codes and map when they come (USLIB-SEC-PLAN.md §7.1, *Record -- M14*, *Carried
    into Phase 1*).
    """
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_ledger_map(sec_proj), **kwargs)


def _compare(s_proj, sec_proj, month, exempt, columns=None, prem_columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together, and
    ``result_prem`` (over ``prem_columns``, or every column), SEC's policy years against
    S's same years, from the first SEC reports, its year in force or renewing at the
    valuation date; then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every
    argument S cached inside its frame from ``month`` on, moved onto SEC's clock, a year
    before the ledger the row carries skipped (:func:`_mismatches`).  Both to 1e-9
    relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor
    of 1e-9 passes an error of 1% in any value below 1e-7.  Then the cells of
    :data:`RESIDUALS` alone, at the floor of 1e-9: their exact value is 0, and the computed
    one moves by an ulp of what it closes when an opening state comes back from the CSV one
    ulp off.  Returns the mismatch lines, empty when the row is S's.
    """
    found = []
    for report, keep in (("result_cf", columns), ("result_pols", None)):
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += [f"result_prem: {line}" for line in frame_mismatches(
        s_proj.result_prem(), sec_proj.result_prem(), columns=prem_columns, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | RESIDUALS,
                         atol=0.0)
    return found + _mismatches(s_proj, sec_proj, t_offset=month,
                               exempt=exempt | (set(s_proj.cells) - RESIDUALS))


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions: frame by frame, ``result_cf``, ``result_pols`` and ``result_prem``, then
    cell by cell over every cell of S's but :data:`SPLICE_EXEMPT`.  The shipped cost trend
    runs from issue in S and from the valuation date here (D7), so :data:`TREND_COLUMNS`,
    :data:`TREND_PREM` and :data:`TREND_CELLS` differ by design and are left out; the
    two-clocks test holds them.  Every other column and cell must agree, to 1e-9 relative,
    with no absolute floor but on the residuals.
    """
    keep = [c for c in s_proj.result_cf().columns if c not in TREND_COLUMNS]
    prem = [c for c in s_proj.result_prem().columns if c not in TREND_PREM]
    return _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | TREND_CELLS, keep, prem)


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
# class (TestBesideS).  The committed model is the module's, swept once, cold (sec_read).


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
def sec_read():
    """Medical_KR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`kr_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  The model is then frozen out of the
    collector (:func:`_freeze`).  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(500)": first.duration_mth(500),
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
    _freeze()
    try:
        yield model, record
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Medical_KR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Medical_KR_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  T6 reads the K14 rows under their References too, which drops S's
    ItemSpaces (:func:`_spec`), so it runs after every other test of the class that reads
    a swept point (:class:`TestBesideS`).  Scoped to :class:`TestBesideS`, which holds
    every test that reads it, so that S is closed as the class ends, its points released
    first (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    try:
        for key in point_keys(model):
            _sweep_s(projection(model, key))
        _freeze()
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended.
    SEC runs on the same assumption tables, and on a model point table of its own, built
    by the generator from the registered spec with its rows replaced by the cases this run
    selects, the core or the full grid (:func:`_selected`), out of this S model, so each
    row opens with the state of the very run it is compared with.  No input table moves
    with ``d``: Medical's one valuation-clock input is the cost trend, a pair of
    References.  Each S point is swept by the first case that compares a row of it
    (:func:`_swept`), and stays swept, frozen out of the collector; each SEC row is
    projected by the case that compares it and released once compared (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its two
    models are closed as the class ends, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(root / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("s_spliced"))
    for ref, value in SPLICED_REFS.items():
        setattr(s.Projection, ref, value)
    derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)]
    spec = _spec(derived, _selected(FUTURES, CORE_FUTURES))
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
    """The argument tuple of every key ``cells`` has cached (kr_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole, and its policy years.

    The row's reports and checks are run (:func:`kr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`kr_sec_support.full_sweep`), and C4's also, every timing and every
    kind at every month (``SPEC.c4_also``): no report of a row need read every state, and a
    base at ``t == 0`` would hide in a cell the reports leave unread (USLIB-SEC-PLAN.md
    §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...], "ahead": [...],
    "years": [...], "raised": [...]}``: every cached call with a negative argument; every
    precedent keyed by a month before ``t_entry()`` of a call keyed by a month at or after
    it; every precedent keyed by a month beyond ``t + 1`` of a call keyed by ``t``, but
    :data:`LOOK_AHEAD`'s, which is empty; every cached call of a year-keyed cell at a policy
    year before the ledger the row carries, ``max(1, policy_year_init())``, or after the
    frame's last, ``policy_year(proj_len() - 1)``, years the row has no state for; and every
    call the full sweep found raising.  A precedent is a call's as modelx's dependency graph
    records it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    try:
        SPEC.c4_also(proj)
    except Exception as err:                    # reported, so the scan goes on
        raised.append(f"c4_also: {_raised(err)}")
    entry = proj.t_entry()
    first, last = max(1, proj.policy_year_init()), proj.policy_year(proj.proj_len() - 1)
    negative, early, ahead, years = [], [], [], []
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        y_pos = cells.parameters.index("y") if "y" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if y_pos is not None and not first <= args[y_pos] <= last:
                years.append(f"{name}{args}")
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
    return {"negative": negative, "early": early, "ahead": ahead, "years": years,
            "raised": raised}


def _active_years(x):
    """The policy years of row ``x``'s frame on the books, each with its first month."""
    found = {}
    for t in range(x.t_entry(), x.proj_len()):
        found.setdefault(x.policy_year(t), t)
    return found


def _visit_cap_binds(x, y):
    """Whether the per-visit cap binds on some cost point of a visit stream in year ``y``:
    the payment before the cap, the cost less ``max(floor, retain x cost)``, above it."""
    tr_ge = x.trend_ge(y) * x.oop_trunc(y)
    streams = [("ge_out", x.ded_clinic, x.retain_rate_ge(), tr_ge),
               ("ge_out", x.ded_hospital, x.retain_rate_ge(), tr_ge)]
    if x.np_rider():
        streams.append(("np_out", x.ded_np_out, x.retain_rate_np(), x.trend_np(y)))
    return any(c * tr - max(floor, r * c * tr) > x.visit_cap()
               for stream, floor, r, tr in streams for c, _ in x.sev_points(stream))


def _room_cap_binds(x, y):
    """Whether the 상급병실료 daily cap binds on some cost point in year ``y``."""
    return x.np_rider() and any(
        x.room_rate * c * x.trend_np(y) > x.room_cap_day * x.los_days(y)
        for c, _ in x.sev_points("np_room"))


def _top_up(x, y):
    """Whether the inpatient retention passes the annual cap in year ``y``, the top-up."""
    retained = (x.adm_rate(y) * x.sev_mean("ge_in") * x.trend_ge(y) * x.oop_trunc(y)
                * x.retain_rate_ge())
    return retained > x.cap_inpatient_retain


def _anniversary(x):
    """Whether row ``x`` is valued on a policy anniversary, a renewal at ``t = 0``."""
    d = x.duration_mth_init()
    return d > 0 and d % 12 == 0


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some year of its frame.  At the valuation date, every opening-state column in use: the
# first year's mix all 2단계, a renewal at t = 0 drawing its mix from the year just closed,
# on a point with the rider and without it, the office premium of a year under way, a
# 무사고 share and a band above 2단계 carried, the relativity commencing at t = 0, a decline
# and a maturity at t = 0.  Later in the frame, every branch and both sides of each min and
# max the full grid reaches: a renewal and its decline, a suspension, the frame's end at the
# re-entry horizon and at the age ceiling, the relativity deferred and in operation, the
# discount cap binding and slack, the solved band-1 relativity below 0, the 무사고 할인
# earned, a band above 2단계 drawn, the public truncation, both aggregates, the per-visit
# and the room cap, the inpatient top-up, the 비급여 visit count, the act counters, the
# physiotherapy gate and the three sub-limits each binding, and each unit's scheme and
# elections.  The corridor's clips are not among them: the splice runs both trends at 0,
# where no re-rate clips, and T1, on the twin of the cell outside 국민건강보험, and the
# two-clocks test hold them.
AT_VALUATION = {
    "year 1 mid-year, every contract at 2단계": lambda x: (
        0 < x.duration_mth_init() < 12 and x.band_share_2_init() == 1.0),
    "a renewal at t = 0 drawing its mix from the year closed": lambda x: (
        _anniversary(x) and x.claims_np_rated_init() > 0.0),
    "a renewal at t = 0 without the rider": lambda x: (
        _anniversary(x) and not x.np_rider()),
    "the office premium of a year under way carried": lambda x: (
        x.prem_gross_held(x.entry_year())),
    "a 무사고 share carried": lambda x: (
        x.duration_mth_init() > 0 and x.noclaim_share_init() > 0.0),
    "a band above 2단계 carried": lambda x: (
        x.duration_mth_init() > 0 and x.band_share_3_init() + x.band_share_4_init()
        + x.band_share_5_init() > 0.0),
    "the relativity commencing at t = 0": lambda x: (
        _anniversary(x) and x.reld_active(x.entry_year())
        and not x.reld_active(x.entry_year() - 1)),
    "a decline at t = 0": lambda x: x.pols_renewal_decline(0) > 0.0,
    "a maturity at t = 0": lambda x: x.pols_maturity(0) > 0.0,
}
IN_FRAME = {
    "a renewal in the frame": lambda x, t, y: (
        t > x.t_entry() and x.duration_mth(t) % 12 == 0),
    "a renewal declined": lambda x, t, y: x.pols_renewal_decline(t) > 0.0,
    "a suspension": lambda x, t, y: x.pols_suspend(t) > 0.0,
    "the frame's end at the re-entry horizon": lambda x, t, y: (
        t == x.proj_len() - 1 and x.end_mth() == 12 * x.reentry_cycles * x.reentry_period),
    "the frame's end at the age ceiling": lambda x, t, y: (
        t == x.proj_len() - 1 and x.end_mth() == 12 * (x.max_cover_age - x.issue_age())),
    "the relativity deferred": lambda x, t, y: (
        x.reld_on() and x.np_rider() and not x.reld_active(y)),
    "the relativity in operation": lambda x, t, y: x.reld_active(y),
    "the discount cap binding": lambda x, t, y: (
        x.reld_active(y) and x.reld_one(y) > x.reld_solved(y)),
    "the discount cap slack": lambda x, t, y: (
        x.reld_active(y) and x.reld_one(y) == x.reld_solved(y)),
    "the solved band-1 relativity below 0": lambda x, t, y: (
        x.reld_active(y) and x.reld_solved(y) < 0.0),
    "the 무사고 할인 earned": lambda x, t, y: x.noclaim_share(y) > 0.0,
    "a band above 2단계 drawn": lambda x, t, y: (
        y > x.policy_year_init()
        and sum(x.band_share(y, b) for b in (3, 4, 5)) > 0.0),
    "the public truncation binding": lambda x, t, y: (
        x.nhi_covered() and x.oop_trunc(y) < 1.0),
    "the 급여 aggregate binding": lambda x, t, y: x.ge_limit_factor(y) < 1.0 - 1e-9,
    "the 비급여 aggregate binding": lambda x, t, y: (
        x.np_rider() and x.np_limit_factor(y) < 1.0 - 1e-9),
    "the per-visit cap binding": lambda x, t, y: _visit_cap_binds(x, y),
    "the room cap binding": lambda x, t, y: _room_cap_binds(x, y),
    "the inpatient top-up": lambda x, t, y: _top_up(x, y),
    "the 비급여 visit count binding": lambda x, t, y: (
        x.np_rider() and x.visit_rate_np(y) > x.visit_limit_np),
    "an act counter binding": lambda x, t, y: (
        x.three_np() and max(x.act_rate_physio(y), x.act_rate_inject(y))
        > x.act_limit_three),
    "the physiotherapy gate": lambda x, t, y: (
        x.three_np() and min(x.act_rate_physio(y), x.act_limit_three)
        > x.physio_gate_acts),
    "a 3대비급여 sub-limit binding": lambda x, t, y: (
        x.three_np() and (x.claims_physio_pp(y) == x.limit_physio
                          or x.claims_inject_pp(y) == x.limit_inject
                          or x.claims_mri_pp(y) == x.limit_mri)),
    "outside 국민건강보험": lambda x, t, y: not x.nhi_covered(),
    "the rider without the 3대비급여": lambda x, t, y: x.np_rider() and not x.three_np(),
    "the 급여 main contract alone": lambda x, t, y: not x.np_rider(),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``, the
    latter in some month of its frame on the books, each in its policy year."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = [(t, x.policy_year(t)) for t in range(x.t_entry(), x.proj_len())]
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t, y) for t, y in frame)}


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
        record = {"negative": [], "early": [], "ahead": [], "years": [], "raised": [],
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
# Helpers of the every-state test, which TestTheSplice holds


def _every_state_months(end):
    """The S months a point whose S frame runs to ``end`` is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month of the
    first policy year and the first anniversary, through which ``Data``'s rules for the
    first year's mix hold; each anniversary and the months either side of it, between which
    a row turns from the year under way, its office premium carried, to a renewal at
    ``t = 0``, its rated claim carried, and from which the 무사고 share and the relativity
    begin; and the last 13 months of the frame.  With ``KRLIB_SEC_FULL=1``, every month.
    Each after the twin's month, 0, and before ``end``.
    """
    if SEC_FULL:
        return list(range(1, end))
    months = {*range(1, 14), *range(end - 13, end),
              *(m for a in range(12, end, 12) for m in (a - 1, a, a + 1))}
    return sorted(m for m in months if 0 < m < end)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    labels = s.Data.model_point_table().index
    found = []
    for key, point_id in zip(point_keys(s), labels):
        end = projection(s, key).proj_len()
        found += [(point_id, d) for d in _every_state_months(end)]
    return found


def _restated(root, s, states):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory:
    ``(folder, table)``."""
    table, _ = build_sec_table(_spec(states), s)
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
        _release_all(model)
        model.close()


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each timing but the two that
    carry the count, and ``claims`` at each kind of :data:`KINDS` and at none, its total,
    in every month before issue and at ``t = proj_len()``, the first month after cover,
    which the count's look-ahead reads, against :data:`OUTSIDE_COVER`; the counts carried,
    ``pols_if``, ``"BEF_NB"`` and ``"BEF_DECR"``, 0 before issue, and the count 0.0 at
    ``t = proj_len()``, every survivor having matured.  Then whether any of
    :data:`IN_COVER_ONLY` was evaluated at a month outside cover on the way, and whether
    any year-keyed cell was evaluated at all, which only a fresh ItemSpace can say.  A
    cell that raises is reported as a fault too, so the scan goes on.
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
    for t in range(p.t_entry()):
        ask("pols_if", (t,), 0.0)
        for timing in ("BEF_NB", "BEF_DECR"):
            ask("pols_if_at", (t, _code(p, timing)), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0)
                  for timing in TIMINGS if timing not in ("BEF_NB", "BEF_DECR")]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t,), 0.0)]
        for name, args, want in calls:
            ask(name, args, want)
    for timing in ("BEF_NB", "BEF_DECR"):
        ask("pols_if_at", (end, _code(p, timing)), 0.0)
    ask("pols_if", (end,), 0.0)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    yearly = sorted(name for name, cells in p.cells.items()
                    if "y" in cells.parameters and len(cells))
    if yearly:
        faults.append(f"{where}: a year read outside cover: {yearly}")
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
        the wrong year.  The frame comparisons read SEC row ``t`` against S row ``t + d``
        in every column of ``result_cf`` and every column of ``result_pols`` both reports
        hold, failing frames that end apart, and ``result_prem`` at the policy years SEC
        reports, from the year in force or renewing at the valuation date.  The cell
        comparison then evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every
        argument S cached inside its own frame from month ``d`` on, moved onto SEC's clock,
        a year before the ledger the row carries skipped (:func:`_ledger_map`): the counts
        at every timing, the bases, the band mix, the 무사고 share, the relativity, the
        office premium and every limit among them.  Each compares to 1e-9 relative with no
        absolute floor, but the residuals, which keep the floor of 1e-9 (:func:`_compare`).
        An S cell this model lacked would fail it.

        The months either side of each anniversary are the ones that see a column read in
        the wrong case: mid-year the year under way's office premium is the row's, and on
        an anniversary the renewal at ``t = 0`` draws its band mix from the rated claim of
        the year just closed.  The row is then recorded for the rules test and released
        (:func:`_settle`).
        """
        s, sec = spliced
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT) == []
        finally:
            del sec_proj
            _settle(splice_records, (kind, s_point, month), sec, key)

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

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and in every column of ``result_pols`` S's has, ``result_prem`` is
        S's, year for year, and every cell of S's but :data:`FUTURE_EXEMPT` agrees at every
        argument S cached inside its own frame, moved ``k`` later.  Each compares as the
        splice compares, with no absolute floor but on the residuals (:func:`_compare`).
        Before issue every column of ``result_cf`` and ``result_pols`` is an exact zero,
        and the policies arrive in month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate has been evaluated at a month before issue.  A count recursion based
        at ``t == 0`` rather than at ``t_entry()`` still gives the right numbers, each rate
        answering 0 outside cover, and this is the only test that sees it.  The pre-issue
        rows are asserted present before they are asserted zero, in both reports: a frame
        that opened at issue would have none, and its zeros would hold of nothing.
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
            _settle(splice_records, ("future", s_point, -k), sec, key)

    # ---------------------------------------------------------------------------
    # D11's R1 and R2

    @pytest.mark.parametrize("grid", GRIDS)
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, spliced, splice_records, grid):
        """R1, its look-back and R2's look-ahead, and the years read, on the rows T2 and T3
        compare: core or rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks, the full sweep
        and C4's also are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument.  modelx evaluates one without complaint,
          and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A
          policy month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes
          negative on a point in force past it.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * The years: no year-keyed cell was evaluated at a policy year before the ledger the
          row carries, ``max(1, policy_year_init())``, or after the frame's last.  A
          recursion that opened below the year in force would read a year whose history
          the row does not have, and a compiled cache sized from the contract a year it
          does not hold.
        * And no call of the full sweep raised.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``KRLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        found = {what: [] for what in ("negative", "early", "ahead", "years", "raised")}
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
                "ahead": "read beyond t + 1", "years": "years read outside the ledger"}
        for what, lines in found.items():
            assert not lines, f"{said[what]}: {lines[:10]}"

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, spliced, tmp_path):
        """Every state ``Medical_KR_S`` reaches is a valid opening state (T5).

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``KRLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside the twins: ``Data`` reads it,
        and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10).  The inputs move the states S reaches: the cost trends move the claims, and
        with them the rated claim, the band mix and the office premium, and the re-rate,
        and with it the bases; the age loading moves the bases; the renewal decline moves
        the count; and none moves the 무사고 share, band 1's share being the no-claim mass
        at any level.  So the test runs on each set of inputs on which those states differ
        (precised at M9), and asserts which states each moves:

        * S as shipped, its ten points under its own References, as T1 and the committed
          rows read it, read here;
        * the splice's, its points and nine variants under :data:`SPLICED_REFS`, both
          trends at 0 (``spliced``);
        * the moved References', its points under :data:`K14_REFS`, from which the K14
          rows are read, with a renewal decline of 5% and the relativity from year 2
          (:data:`MOVED_REFS`), on which the count falls faster and the relativity runs
          from the first renewal.

        ``Medical_KR_SEC`` refuses no state ``Medical_KR_S`` reaches on these inputs, so
        none is set aside.
        """
        shipped = mx.read_model(model_path(TWIN), name=_name("every_s"))
        moved = mx.read_model(model_path(TWIN), name=_name("every_moved"))
        for ref, value in MOVED_REFS.items():
            setattr(moved.Projection, ref, value)
        try:
            sets = {"shipped": (shipped, {}), "spliced": (spliced[0], SPLICED_REFS),
                    "moved": (moved, MOVED_REFS)}
            found, states = {}, {}
            for tag, (s, refs) in sets.items():
                reached = _states(s)
                folder, rows = _restated(tmp_path / tag, s, reached)
                assert len(rows) == len(s.Data.model_point_table()) + len(reached)
                states[tag] = rows.set_index(["source_policy_id", "source_mth"])
                refused = _refused_in_force(folder, refs)
                if refused:
                    found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
        finally:
            for model in (moved, shipped):
                _release_all(model)
                model.close()
        assert not found, found
        priced = {"prem_ge_base_init", "prem_np_base_init", "band_share_2_init",
                  "band_share_3_init", "band_share_4_init", "band_share_5_init",
                  "claims_np_rated_init", "prem_gross_mth_init"}
        assert _states_apart(states["shipped"], states["spliced"]) == priced
        assert _states_apart(states["shipped"], states["moved"]) == {"policy_count",
                                                                     *priced}

    # ---------------------------------------------------------------------------
    # The guards outside cover, on the splice's future rows

    def test_every_guarded_cell_holds_its_outside_cover_value(self, spliced):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

        On every committed point, in every month before issue and in the first month after
        cover, ``t = proj_len()``, which the count's look-ahead reads, on a model that
        evaluates nothing else; the counts carried are 0 before issue, and the count is
        0.0 at ``t = proj_len()``, every survivor having left through the maturity in the
        frame's last month, as ``Medical_KR_S``'s ``pols_if(proj_len())`` is.  So
        afterwards none of :data:`IN_COVER_ONLY` may hold a value from outside cover, and
        no year-keyed cell may hold a value at all: ``is_active``'s docstring promises that
        outside cover no count evaluates a rate, and no table is read at an attained age or
        a policy year the policy does not have.

        The committed table's points issued after the valuation date are two, the anchor
        and the cell outside 국민건강보험, so the same scan runs on the splice's future
        rows, the core's or, with ``KRLIB_SEC_FULL=1``, all of them: the oldest cell, its
        frame ending at the age ceiling, and the heavy cell among them.  Each row is made
        afresh first and released after.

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
            f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))

    # ---------------------------------------------------------------------------
    # The block

    def test_the_points_sum_row_by_row_into_a_block(self, spliced):
        """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

        S point 1's twin, the point restated at month 12 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..131 and equal S's frame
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
        sdf = _swept(s, 1).result_cf()
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(132))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # What the core reaches

    def test_the_core_grid_reaches_every_branch(self, spliced, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        envelope ages, each unit and election and the scheme's two branches, each module on
        and off, the lower limit rung, the heavy cell and the deep truncation; and each kind
        of valuation month: the first year, an anniversary, the month before one and the
        months between, the first 무사고 year, the relativity's commencement, the
        re-entry, and the last covered month at the re-entry horizon and at the age
        ceiling.  And of some core future case: issued off the valuation anniversaries and
        on them, more than a year on, the horizon itself, the scheme's two branches, and a
        frame ending at each of its two ends, the re-entry horizon and the age ceiling.

        Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use, the renewal at ``t = 0`` in each case, the relativity commencing at ``t =
        0``, a decline and a maturity at ``t = 0``; and every branch and both sides of
        every ``min`` and ``max`` the full grid reaches: the relativity deferred and in
        operation, the discount cap binding and slack, the solved relativity below 0, the
        무사고 할인, the truncation, the aggregates, every cap and counter, the gate and
        the sub-limits, and the frame's end at each of its two kinds.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``KRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = _s_table_with_variants()

        def at(p, column):
            return s_table.at[p, column]

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "issue age 0": lambda k, p, d: at(p, "issue_age") == 0,
            "issue age 65": lambda k, p, d: at(p, "issue_age") == 65,
            **{f"{m} {v}": (lambda k, p, d, m=m, v=v: at(p, m) == v)
               for m in ("np_rider", "three_np", "nhi_covered", "reld_on", "noclaim_on")
               for v in (0, 1)},
            "중지": lambda k, p, d: at(p, "suspend_rate") > 0.0,
            "the lower limit rung": lambda k, p, d: at(p, "annual_limit") < 50000000,
            "the heavy cell": lambda k, p, d: at(p, "util_mult") >= 1000.0,
            "the deep truncation": lambda k, p, d: 40.0 <= at(p, "util_mult") < 1000.0,
            "in the first year": lambda k, p, d: d < 12,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "in the month before one": lambda k, p, d: (d + 1) % 12 == 0,
            "between them": lambda k, p, d: d % 12 not in (0, 11),
            "in the first 무사고 year": lambda k, p, d: d // 12 + 1 == 3,
            "at the relativity's commencement": lambda k, p, d: d == 36,
            "at the re-entry": lambda k, p, d: d == 60,
            "in the last month at the re-entry horizon": lambda k, p, d: (
                d == COVER[p] - 1 and COVER[p] == 120),
            "in the last month at the age ceiling": lambda k, p, d: (
                d == COVER[p] - 1 and COVER[p] < 120),
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            "issued at the horizon": lambda p, k: k == 120,
            **{f"nhi_covered {v}": (lambda p, k, v=v: at(p, "nhi_covered") == v)
               for v in (0, 1)},
            "a frame ending at the re-entry horizon": lambda p, k: COVER[p] == 120,
            "a frame ending at the age ceiling": lambda p, k: COVER[p] < 120,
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


# ---------------------------------------------------------------------------
# D3's closed-form clock, R2's forward recursions and D5's chains


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate it
      at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, or the premium's, through ``y - 1``, finds
      the month or the year before already cached and stays shallow.  A backward recursion
      over the frame, through ``t + 1``, keeps every step within the look-ahead but opens a
      chain as long as the frame, which a compiled model would run on the C stack (F7), and
      fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry(), or one a year back to the year the ledger opens (D5): the cells above the
# chain and those below it, the first month's rates and Data's first reads of its tables.
# Measured at M9 on a model just read, at the contract's longest cover, issued at age 0 and
# run to max_cover_age_max, 100, a frame of 1,200 months: a cold net_cf in the last month
# runs 9 cells beyond its chain, 1,208 deep, the count's head 5, and each base premium's 2,
# issued now or 120 months on; KRLIB-SEC-PLAN.md §6.4 measured 1,206 on its prototype.
# Term's 16, as for uslib's, uklib's and jplib's Term (USLIB-SEC-PLAN.md D5).  Any chain of
# two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# The contract's longest cover (product-spec.md, held by proj_len()): issued at
# issue_age_min, 0, and covered to max_cover_age_max, 100, which the frame reaches with
# reentry_cycles raised to 20 five-year cycles, 100 years, 1,200 months.
YOUNGEST, LONGEST_CYCLES = 0, 20.0

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, or its last policy year, each on a read of its own: (cell, the timing it takes, or
# "year" for a cell of the policy year, or None).  The count, one cell a month, and the two
# base premiums, one cell a year; and net_cf over them.  Each runs back to t_entry(), or the
# first year on the books (_chain_base).
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("prem_ge_base", "year"),
               ("prem_np_base", "year"))


def _chain_args(p, cell, timing):
    """The arguments the chain head ``cell`` is called at on ``p``: the last month of the
    frame, with ``timing`` where it takes one, or the frame's last policy year."""
    last = p.proj_len() - 1
    if timing == "year":
        return (p.policy_year(last),)
    return (last,) if timing is None else (last, _code(p, timing))


def _chain_base(p, cell, timing):
    """The month or year the chain ``cell`` heads runs back to on ``p``: ``t_entry()``, or
    for a base premium the year its recursion opens at, the year in force at the valuation
    date or the first, ``max(1, policy_year_init())``.  Returns ``(base, args)``, so that
    the chain is ``args[0] - base`` steps."""
    args = _chain_args(p, cell, timing)
    if timing == "year":
        return max(1, p.policy_year_init()), args
    return p.t_entry(), args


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
    """The contract's longest cover, every module on, issued now and 120 months on, and
    each row's frame and ``t_entry()``.

    S point 3's twin, issued at 0, which holds the rider and the 3대비급여, the relativity
    and the 무사고 할인, read with ``reentry_cycles`` at :data:`LONGEST_CYCLES` so that its
    frame runs to ``max_cover_age``, 100, and issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,200 and 1,320 months, whose chains stop at
    ``t_entry()``.  The shipped tables serve both: the mortality table runs from 0 to 110.
    Returns ``(rows, frames)``.
    """
    committed = _committed()
    youngest = _label(committed, "twin", 3, 0)
    top = committed.index.max()
    rows = committed.loc[[youngest, youngest]].set_axis(
        [youngest, top + 1]).rename_axis("point_id")
    rows = _set("duration_mth", [top + 1], -120)(rows)
    frames = ((youngest, 1200, 0), (top + 1, 1320, 120))
    return rows, frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month, or a year, back to its base, no more
    (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so
    a chain of two cells a month, which gives the same numbers, needs twice the stack on
    every platform (F7); ``Medical_KR_S``'s count chain runs five cells a month, its cold
    ``net_cf`` 6,000 deep at a 1,200-month cover (KRLIB-SEC-PLAN.md §6.4,
    *Measurements*).  On a model just read, nothing is cached, so modelx's stack trace
    counts how deep a call runs, against one cell a month back to ``t_entry()``, or one a
    year back to the first year the ledger holds (:func:`_chain_base`), and
    :data:`CHAIN_OVERHEAD` more: each of :data:`CHAIN_HEADS` in the last month or year of
    the frame, each on a read of its own, at the contract's longest cover, 100 years from
    issue age 0, issued now and 120 months on, every module on (:func:`_longest_rows`),
    each row's frame asserted first, as uslib's §7.5 *Record — M5* and uklib's M1 ask.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found = []
    for label, months, entry in frames:
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                fresh.Projection.reentry_cycles = LONGEST_CYCLES
                p = _point(fresh, label)
                assert p.proj_len() == months and p.t_entry() == entry, label
                assert p.age(p.proj_len() - 1) == 99, label
                base, args = _chain_base(p, cell, timing)
                depth, chain = _cold_depth(p, cell, args), args[0] - base
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where one cell a step back to its base {base} "
                                 f"is {chain} and {CHAIN_OVERHEAD} more are allowed")
                del p
            finally:
                _release_all(fresh)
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
    side (:func:`_is_text`).  A ``%`` or ``+`` on numbers, ``duration_mth(t) % 12``,
    formats none.  This is the half of uklib's form (UKLIB-SEC-PLAN.md, M10) that stage
    ``"E"`` can hold, as jplib's Term held it from its M1's rework: this model's timings
    and kinds are strings, which its chain cells compare, so the other half, which refuses
    every other string constant, waits for the C step, which makes them int codes
    (JPLIB-SEC-PLAN.md §4, *Settled by Term's E step*).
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


# The cells the chains recurse through, one a chain: the count and the two base premiums.
# Each must be among those the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "prem_ge_base", "prem_np_base"})


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_no_cell_a_chain_recurses_through_formats_a_refusal(tmp_path):
    """No cell a cold call's deepest path holds more than once formats text
    (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §0 and UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
    recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB of C
    stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every
    refusal of this model whose message is formatted sits in a cell no chain recurses
    through: ``proj_len()``, which every report reads first, and ``mort_rate``, which names
    an age below the table, held once at a chain's foot.  On a model just read, at the
    contract's longest cover, issued now (:func:`_longest_rows`), each of
    :data:`CHAIN_HEADS` is called cold in the last month or year, under modelx's stack
    trace, and the cells on the stack at its deepest point are counted.  A cell held there
    twice or more is one a chain recurses through; none of them may format text anywhere
    in its formula, at a raise, in an error branch or into a local, nor raise other than
    one exception on one string constant (:func:`_text_faults`): the frame holds a
    message's code whether or not its branch runs.  :data:`CHAIN_CELLS` must be among the
    cells checked, or the test would check less than it says.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path, rows)
    found, checked = [], set()
    for label, months, entry in frames:
        if entry != 0:
            continue
        for cell, timing in CHAIN_HEADS:
            fresh = mx.read_model(folder, name=_name("deepest"))
            try:
                fresh.Projection.reentry_cycles = LONGEST_CYCLES
                p = _point(fresh, label)
                base, args = _chain_base(p, cell, timing)
                stack = _deepest_stack(p, cell, args)
                assert len(stack) > args[0] - base, (label, cell, len(stack))
                held = {name for name in stack if stack.count(name) > 1}
                checked |= held
                for name in sorted(held):
                    faults = _text_faults(p.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, held "
                                     f"{stack.count(name)} times on the deepest path, "
                                     f"formats text: {faults}")
                del p
            finally:
                _release_all(fresh)
                fresh.close()
    assert CHAIN_CELLS <= checked, sorted(checked)
    assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses, suspensions, renewal declines and
    maturities.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the five outflows of month ``t``, to 1e-12.  The
    count carried into ``t = proj_len()`` is 0.0, every survivor of the last month having
    matured, as S's ``pols_if(proj_len())`` is, and so the step from the last row closes
    too.  And the count carried into the next month is exactly the end-of-month count,
    ``pols_if_at(t, "AFT_DECR")``, the same products in the same order, which is 0 in the
    frame's last month, its survivors leaving through the maturity.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_lapse(t) + p.pols_suspend(t)
                   + p.pols_renewal_decline(t) + p.pols_maturity(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        end = p.proj_len()
        assert p.pols_if_at(end, bef_nb) == 0.0 == p.pols_if(end), point_id
        assert p.pols_if_at(end - 1, aft) == 0.0 < p.pols_maturity(end - 1), point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the claims pass the premium.
CANCELLING = frozenset({"net_cf"})


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same
    per policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`,
    are each read at the shipped References, every module of the contract a model point
    column, on some point on.  On every point ``result_cf`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``kr_sec_support``'s module docstring).  ``result_pols``'s rates are the
    committed table's exactly.  So is every other cell of :data:`COUNTED`, at every argument
    the sweep of the committed table's point cached, :data:`CANCELLING`'s ``net_cf`` to
    1e-12 of its largest magnitude on the point, where it crosses 0: the count at each
    timing and the claims of each kind, which no report shows, among them, and the
    residuals, a rounding about 0 on that many policies, to the residuals' floor of 1e-9.
    And every cell outside :data:`COUNTED` (the whole renewal ledger, the bases, the band
    mix, the 무사고 share, the relativity and the office premium, every rate, both clocks,
    the flags) agrees bit for bit at every argument that sweep cached.  So a flow that
    dropped the count, or read it as whole policies, which a table of counts of 1 hides from
    every comparison with S and a count doubled hides here, fails, and so does a premium or
    a share that read the count.

    The default run takes :data:`CORE_POINTS`, on which each counted cell but the residuals
    is nonzero somewhere, and the full grid the other committed points.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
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
            del one, many
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        for model in (scaled, base):
            _release_all(model)
            model.close()
    want = set(counted) - RESIDUALS
    if grid == "core":
        assert want <= nonzero, f"0 on every core point: {sorted(want - nonzero)}"


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_a_million_policies(tmp_path, grid):
    """The roll-forward scales its tolerance with the policies, and closes at 1e6.

    A residual is rounding on that many lives, so ``check_pols_roll_fwd`` holds its residual
    to ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, where ``Medical_KR_S``'s
    tolerance is absolute: at the counts the other tests use, one policy or less, the two
    are one.  So every committed point is projected from a copy where each counts a million
    policies: every check closes on each, and on some point the largest roll-forward
    residual exceeds its unscaled tolerance, so the scaling is what closes it
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M10; KRLIB-SEC-PLAN.md §6.4, *Counts*:
    1.49e-10 on every row tried).  ``check_net_cf`` keeps ``Medical_KR_S``'s unscaled
    ``cash_tol``: its residual recomputes ``net_cf``'s own expression, and is exactly 0 at
    every count, which is asserted.  The other checks hold per-policy amounts and shares,
    and keep ``Medical_KR_S``'s tolerances.  The default run takes :data:`CORE_POINTS`,
    and the full grid the other committed points, each set showing the scaling at work.
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e6)),
                          name=_name("million"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if not _on_grid(grid, point_id):
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e6
            for check in CHECK_CELLS:
                assert getattr(p, check)() is True, (point_id, check)
            frame = range(p.proj_len())
            if max(abs(p.check_pols_roll_fwd_resid(t)) for t in frame) > p.roll_fwd_tol:
                past.add(point_id)
            assert all(p.check_net_cf_resid(t) == 0.0 for t in frame), point_id
            del p
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    assert past, "no point's roll-forward residual passes its unscaled tolerance"


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 10 the twins of S's points; 11, the anchor cell
# mid-year 1, at 6; 12, at its first renewal, 12, a renewal at t = 0; 13, mid-year 3, at
# 30, its 무사고 share carried; 14, at 36, a renewal at t = 0; 15, mid-year 4, at 47; 16, at
# 60, a renewal at t = 0; 17, mid-year 6, at 65; 18, in its last month, 119; 19, the
# top-decile cell at 30; 20, the cell outside 국민건강보험 at 61; 21, the suspension point at
# 13, the 무사고 할인 off; 22, the 급여-only point at 24, a renewal at t = 0 without the
# rider; 23, the point without the 3대비급여 at 48; 24, the lower limit rung at 72; 25, the
# point issued at 0 at 60; 26, the point issued at 65 at 100; 27, the anchor issued 13
# months on; 28, the cell outside 국민건강보험 issued 120 months on; and the K14 rows, 29,
# the anchor at 66, and 30, at 48.  A {file} in a message is the table's filename: every
# case is read by one model, from a file of its own (the malformed fixture).


def _drop(column):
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


def _unit(column, points):
    return (f"{{file}}: {column} must be a number from 0 to 1; it is not at point_id "
            f"{points}")


def _ceiling(column, ceiling, points):
    return (f"{{file}}: {column} must be a number above 0, at most {ceiling} won; it is "
            f"not at point_id {points}")


def _not_yet(points):
    return (f"{{file}}: the opening state must be blank on a policy not yet in force, "
            f"duration_mth 0 or less; it is not at point_id {points}")


def _base_ge(points):
    return (f"{{file}}: prem_ge_base_init must be a number above 0 on a point in force; it "
            f"is not at point_id {points}")


def _base_np(points):
    return (f"{{file}}: prem_np_base_init must be a number above 0 on a point in force "
            f"holding the rider; it is not at point_id {points}")


def _base_np_off(points):
    return (f"{{file}}: prem_np_base_init must be 0 on a point in force without the rider; "
            f"it is not at point_id {points}")


def _bands(points):
    return (f"{{file}}: each band_share_b_init must be a number from 0 to 1 on a point in "
            f"force; it is not at point_id {points}")


def _band_sum(points):
    return (f"{{file}}: the five band_share_b_init must sum to 1 within band_share_tol, "
            f"1e-12, on a point in force; they do not at point_id {points}")


def _year_one(points):
    return (f"{{file}}: the band shares must be 0, 1, 0, 0 and 0, every contract at 2단계, "
            f"in the first policy year; they are not at point_id {points}")


def _noclaim(points):
    return (f"{{file}}: noclaim_share_init must be a number from 0 to band_share_1_init "
            f"on a point in force; it is not at point_id {points}")


def _noclaim_off(points):
    return (f"{{file}}: noclaim_share_init must be 0 without the noclaim discount and "
            f"before the third policy year; it is not at point_id {points}")


def _rated(points):
    return (f"{{file}}: claims_np_rated_init must be a number, zero or more, on a point in "
            f"force valued on a policy anniversary; it is not at point_id {points}")


def _rated_off(points):
    return (f"{{file}}: claims_np_rated_init must be 0 on a point without the rider; it is "
            f"not at point_id {points}")


def _rated_blank(points):
    return (f"{{file}}: claims_np_rated_init must be blank where no year closed at the "
            f"valuation date, the only one whose claim a renewal at t = 0 reads; it is not "
            f"at point_id {points}")


def _gross(points):
    return (f"{{file}}: prem_gross_mth_init must be a number above 0 on a point in force "
            f"valued in the middle of a policy year; it is not at point_id {points}")


def _gross_blank(points):
    return (f"{{file}}: prem_gross_mth_init must be blank where no policy year under way "
            f"began before the valuation month, whose premium is priced at the valuation "
            f"date; it is not at point_id {points}")


HORIZON_121 = ("{file}: duration_mth must be -120 or more, a policy issued at most 120 "
               "months after the valuation date; it is not at point_id [27]")
NAN = float("nan")

MALFORMED = [
    ("a negative count", _set("policy_count", [11], -0.1), _count([11])),
    ("a count one float below 0", _set("policy_count", [12], math.nextafter(0.0, -1.0)),
     _count([12])),
    ("a blank count", _set("policy_count", [12], NAN), _count([12])),
    ("two bad counts", _set("policy_count", [11, 13], -1.0), _count([11, 13])),
    ("a text count", _set("policy_count", [14], "abc"), _count([14])),
    ("an infinite count", _set("policy_count", [14], float("inf")), _count([14])),
    ("a fractional duration", _set("duration_mth", [11], 6.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [11]"),
    ("a blank duration", _set("duration_mth", [27], NAN),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("a text duration", _set("duration_mth", [13], "x30"),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [13]"),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [11], 1e19),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11]"),
    ("durations of 2**53 months at two points", _set("duration_mth", [11, 13], 2.0 ** 53),
     "{file}: duration_mth must be below 2**53 months; it is not at point_id [11, 13]"),
    ("issued beyond the horizon", _set("duration_mth", [27], -121), HORIZON_121),
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *STATE, "sex", "issue_age",
                     "premium", "np_share", "np_rider", "three_np", "annual_limit",
                     "visit_cap", "oop_decile", "clinic_share", "nhi_covered", "trend_mult",
                     "util_mult", "reld_on", "noclaim_on", "suspend_rate")],
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[11]].assign(policy_id="KR-MED-9099")]),
     "{file}: point_id [11] appears more than once"),
    # Medical_KR_S reads each flag with bool(int(...)), which raises an unnamed ValueError
    # at a blank, reads 0.5 as off and 2 and -1 as on.
    ("a blank flag", _set("np_rider", [3], NAN), _flag("np_rider", [3])),
    ("a flag written yes", _set("three_np", [2], "yes"), _flag("three_np", [2])),
    ("a flag of 2", _set("nhi_covered", [1], 2), _flag("nhi_covered", [1])),
    ("a flag of 0.5", _set("reld_on", [10], 0.5), _flag("reld_on", [10])),
    ("a flag of -1", _set("noclaim_on", [4], -1), _flag("noclaim_on", [4])),
    ("an unknown sex", _set("sex", [2], "X"),
     "{file}: sex must be M or F; it is not at point_id [2]"),
    # Medical_KR_S reads an issue age and a decile with int(), which truncates 40.5 to 40.
    ("a blank issue age", _set("issue_age", [1], NAN), _whole("issue_age", [1])),
    ("an infinite issue age", _set("issue_age", [2], float("inf")),
     _whole("issue_age", [2])),
    ("a text issue age", _set("issue_age", [3], "x0"), _whole("issue_age", [3])),
    ("an issue age of 40.5", _set("issue_age", [1], 40.5), _whole("issue_age", [1])),
    # numpy casts a number past int64 to the least int64, without a word: the table refuses
    # an age or a decile of 2**53 or more, which an int64 vector cannot hold whole.
    ("an issue age past int64", _set("issue_age", [1], 1e19), _below("issue_age", [1])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53), _below("issue_age", [1])),
    ("a decile of 6.5", _set("oop_decile", [1], 6.5), _whole("oop_decile", [1])),
    ("a decile of 2**53", _set("oop_decile", [2], 2.0 ** 53), _below("oop_decile", [2])),
    # Medical_KR_S raises an unnamed KeyError at a decile the 본인부담상한제 lacks.
    ("a decile of 0", _set("oop_decile", [1], 0),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [1]"),
    ("a decile of 11", _set("oop_decile", [2], 11),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [2]"),
    *[(f"a premium {case}", _set("premium", [p], value),
       f"{{file}}: premium must be a number above 0; it is not at point_id [{p}]")
      for case, p, value in (("of 0", 1, 0.0), ("of -1", 2, -1.0), ("blank", 3, NAN),
                             ("infinite", 4, float("inf")), ("as text", 5, "11982 won"))],
    # The rider's share of the first-year premium: at 0 with the rider its premium would be
    # nothing, and without it the share would take the main contract's away (§6.4, *Caches
    # and bounds*).
    *[(f"a rider's share {case}", _set("np_share", [p], value),
       f"{{file}}: np_share must be a number above 0 and below 1 on a point holding the "
       f"rider; it is not at point_id [{p}]")
      for case, p, value in (("of 0 with the rider", 1, 0.0),
                             ("of 1 with the rider", 2, 1.0), ("of 1.5", 3, 1.5),
                             ("blank with the rider", 4, NAN))],
    ("a rider's share without the rider", _set("np_share", [5], 0.6),
     "{file}: np_share must be 0 on a point without the rider; it is not at point_id [5]"),
    ("a blank rider's share without the rider", _set("np_share", [5], NAN),
     "{file}: np_share must be 0 on a point without the rider; it is not at point_id [5]"),
    # The 표준약관's ceilings [S1 제5조], which Medical_KR_S accepts past, or at 0 or -1.
    ("an annual limit of 0", _set("annual_limit", [1], 0),
     _ceiling("annual_limit", "50,000,000", [1])),
    ("an annual limit past the ceiling", _set("annual_limit", [2], 50000001),
     _ceiling("annual_limit", "50,000,000", [2])),
    ("a blank annual limit", _set("annual_limit", [3], NAN),
     _ceiling("annual_limit", "50,000,000", [3])),
    ("a per-visit cap past the ceiling", _set("visit_cap", [4], 200001),
     _ceiling("visit_cap", "200,000", [4])),
    ("a per-visit cap of -1", _set("visit_cap", [5], -1),
     _ceiling("visit_cap", "200,000", [5])),
    ("a negative clinic share", _set("clinic_share", [1], -0.1),
     _unit("clinic_share", [1])),
    ("a clinic share past 1", _set("clinic_share", [2], math.nextafter(1.0, 2.0)),
     _unit("clinic_share", [2])),
    # Past 1, Medical_KR_S's monthly 중지 rate has no real value, and its counts go complex
    # with every check True (§6.4, *Caps*).
    ("a suspension rate past 1", _set("suspend_rate", [9], 1.5),
     _unit("suspend_rate", [9])),
    ("a blank suspension rate", _set("suspend_rate", [3], NAN), _unit("suspend_rate", [3])),
    ("an infinite trend multiplier", _set("trend_mult", [1], float("inf")),
     "{file}: trend_mult must be a finite number; it is not at point_id [1]"),
    # A blank trend multiplier reads as a re-rate of renewal_corridor while the claims go
    # NaN (§6.4, *Bound first in projection cells*).
    ("a blank trend multiplier", _set("trend_mult", [2], NAN),
     "{file}: trend_mult must be a finite number; it is not at point_id [2]"),
    ("a negative utilisation multiplier", _set("util_mult", [1], -1.0),
     "{file}: util_mult must be a number, zero or more; it is not at point_id [1]"),
    ("an infinite utilisation multiplier", _set("util_mult", [2], float("inf")),
     "{file}: util_mult must be a number, zero or more; it is not at point_id [2]"),
    # A policy not yet in force has no year in force, and holds no opening state.
    ("a base on new business", _set("prem_ge_base_init", [1], 4792.8), _not_yet([1])),
    ("a band share on future business", _set("band_share_2_init", [27], 1.0),
     _not_yet([27])),
    ("a rated claim on new business", _set("claims_np_rated_init", [5], 0.0),
     _not_yet([5])),
    ("an office premium on future business", _set("prem_gross_mth_init", [28], 10300.0),
     _not_yet([28])),
    ("a base of 0", _set("prem_ge_base_init", [17], 0.0), _base_ge([17])),
    ("a blank base", _set("prem_ge_base_init", [13], NAN), _base_ge([13])),
    ("an infinite base", _set("prem_ge_base_init", [14], float("inf")), _base_ge([14])),
    ("a rider's base of 0 with the rider", _set("prem_np_base_init", [17], 0.0),
     _base_np([17])),
    ("a blank rider's base with the rider", _set("prem_np_base_init", [12], NAN),
     _base_np([12])),
    ("a rider's base without the rider", _set("prem_np_base_init", [22], 100.0),
     _base_np_off([22])),
    ("a blank rider's base without the rider", _set("prem_np_base_init", [22], NAN),
     _base_np_off([22])),
    ("a negative band share", _set("band_share_3_init", [17], -0.001), _bands([17])),
    ("a band share past 1", _set("band_share_1_init", [13], 1.5), _bands([13])),
    ("a blank band share", _set("band_share_4_init", [14], NAN), _bands([14])),
    ("band shares summing past 1", _set("band_share_2_init", [17], 0.253988),
     _band_sum([17])),
    # The tolerance, 1e-12, pinned from the other side by the edges test, which reads a mix
    # off 1 by half of it.
    ("band shares off 1 by twice the tolerance",
     _set("band_share_2_init", [16], 0.252988 + 2e-12), _band_sum([16])),
    ("a year-1 mix off 2단계 mid-year", _then(_set("band_share_1_init", [11], 0.5),
                                            _set("band_share_2_init", [11], 0.5)),
     _year_one([11])),
    ("a year-1 mix off 2단계 at the first renewal",
     _then(_set("band_share_1_init", [12], 0.729012),
           _set("band_share_2_init", [12], 0.270988)),
     _year_one([12])),
    ("a 무사고 share past band 1", _set("noclaim_share_init", [17], 0.8), _noclaim([17])),
    ("a negative 무사고 share", _set("noclaim_share_init", [13], -0.1), _noclaim([13])),
    ("a blank 무사고 share", _set("noclaim_share_init", [15], NAN), _noclaim([15])),
    ("a 무사고 share without the discount", _set("noclaim_share_init", [21], 0.1),
     _noclaim_off([21])),
    ("a 무사고 share before the third policy year",
     _then(_set("noclaim_on", [22], 1), _set("noclaim_share_init", [22], 0.1)),
     _noclaim_off([22])),
    ("no rated claim on an anniversary", _set("claims_np_rated_init", [14], NAN),
     _rated([14])),
    ("a negative rated claim", _set("claims_np_rated_init", [16], -1.0), _rated([16])),
    ("an infinite rated claim", _set("claims_np_rated_init", [24], float("inf")),
     _rated([24])),
    ("a rated claim without the rider", _set("claims_np_rated_init", [22], 100.0),
     _rated_off([22])),
    ("a rated claim mid-year", _set("claims_np_rated_init", [17], 60000.0),
     _rated_blank([17])),
    ("no office premium mid-year", _set("prem_gross_mth_init", [17], NAN), _gross([17])),
    # The year under way's premiums are its office premium times the count: at 0 the year
    # would collect nothing.
    ("an office premium of 0", _set("prem_gross_mth_init", [13], 0.0), _gross([13])),
    ("an infinite office premium", _set("prem_gross_mth_init", [18], float("inf")),
     _gross([18])),
    ("a text office premium", _set("prem_gross_mth_init", [19], "15902 won"),
     _gross([19])),
    ("an office premium on an anniversary", _set("prem_gross_mth_init", [16], 18000.0),
     _gross_blank([16])),
    # Data's rules are held in their order (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    # M12*): each case below breaks two rules, one in each stretch of the list, and is named
    # by the first, as the docstring of Data.model_point_table numbers them.
    ("a repeated point_id whose copy counts below 0 (rules 2, 3)",
     lambda t: pd.concat([t, t.loc[[11]].assign(
         policy_id="KR-MED-9099", policy_count=-1.0)]),
     "{file}: point_id [11] appears more than once"),
    ("a negative count and a fractional duration (rules 3, 4)",
     _then(_set("policy_count", [15], -1.0), _set("duration_mth", [15], 47.5)),
     _count([15])),
    ("a fractional duration beyond the horizon (rules 4, 5)",
     _set("duration_mth", [27], -121.5),
     "{file}: duration_mth must be a whole number of months; it is not at point_id [27]"),
    ("issued beyond the horizon with a flag of 2 (rules 5, 6)",
     _then(_set("duration_mth", [27], -121), _set("np_rider", [27], 2)), HORIZON_121),
    ("a flag of 2 and an unknown sex (rules 6, 7)",
     _then(_set("np_rider", [9], 2), _set("sex", [9], "X")), _flag("np_rider", [9])),
    ("an unknown sex and an infinite issue age (rules 7, 8)",
     _then(_set("sex", [8], "X"), _set("issue_age", [8], float("inf"))),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("a blank issue age and a decile of 0 (rules 8, 9)",
     _then(_set("issue_age", [2], NAN), _set("oop_decile", [2], 0)),
     _whole("issue_age", [2])),
    ("a decile of 11 and a premium of 0 (rules 9, 10)",
     _then(_set("oop_decile", [3], 11), _set("premium", [3], 0.0)),
     "{file}: oop_decile must be from 1 to 10; it is not at point_id [3]"),
    ("a premium of 0 and a rider's share of 0 (rules 10, 11)",
     _then(_set("premium", [4], 0.0), _set("np_share", [4], 0.0)),
     "{file}: premium must be a number above 0; it is not at point_id [4]"),
    ("a rider's share of 1.5 and an annual limit of 0 (rules 11, 12)",
     _then(_set("np_share", [6], 1.5), _set("annual_limit", [6], 0)),
     "{file}: np_share must be a number above 0 and below 1 on a point holding the rider; "
     "it is not at point_id [6]"),
    ("a per-visit cap of 0 and a clinic share of 2 (rules 12, 13)",
     _then(_set("visit_cap", [7], 0), _set("clinic_share", [7], 2.0)),
     _ceiling("visit_cap", "200,000", [7])),
    ("a negative suspension rate and utilisation multiplier (rules 13, 14)",
     _then(_set("suspend_rate", [9], -0.1), _set("util_mult", [9], -1.0)),
     _unit("suspend_rate", [9])),
    ("a blank trend multiplier and a state on new business (rules 14, 15)",
     _then(_set("trend_mult", [1], NAN), _set("prem_ge_base_init", [1], 4792.8)),
     "{file}: trend_mult must be a finite number; it is not at point_id [1]"),
    ("a state on new business and a base of 0 in force (rules 15, 16)",
     _then(_set("noclaim_share_init", [2], 0.0), _set("prem_ge_base_init", [17], 0.0)),
     _not_yet([2])),
    ("a rider's base of 0 and a negative band share (rules 16, 17)",
     _then(_set("prem_np_base_init", [13], 0.0), _set("band_share_3_init", [13], -0.1)),
     _base_np([13])),
    ("a band share past 1 and a 무사고 share of 2 (rules 17, 18)",
     _then(_set("band_share_1_init", [17], 1.5), _set("noclaim_share_init", [17], 2.0)),
     _bands([17])),
    ("a negative 무사고 share and no rated claim (rules 18, 19)",
     _then(_set("noclaim_share_init", [14], -0.1),
           _set("claims_np_rated_init", [14], NAN)),
     _noclaim([14])),
    ("a rated claim mid-year and no office premium (rules 19, 20)",
     _then(_set("claims_np_rated_init", [13], 60000.0),
           _set("prem_gross_mth_init", [13], NAN)),
     _rated_blank([13])),
]


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears the table, and
    reads it afresh.  Each table is edited by its committed labels and then relabelled as
    an extract is, :data:`EXTRACT_LABELS`, no row's position plus one, so that a refusal
    naming a row by its position names another (:func:`_relabelled`).  Returns ``(model,
    {case: filename})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    try:
        yield model, files
    finally:
        model.close()


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

    Each table is relabelled off its positions (:func:`malformed`), and each message names
    the rows at fault by the labels the file gives them.  The last cases hold the rules'
    order, each breaking two rules and named by the first.
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message.format(file=files[case])))


# Each horizon the horizon test sets, as (horizon, what modelx does, the future points it
# refuses): None, the committed table read; or the refusal's kind, "later" the future
# points issued past it, "no future" every future point at 0, and "negative", "not finite"
# and "not whole" the horizon itself.  The committed future points are issued 13 and 120
# months on, points 27 and 28.
HORIZONS = [(120, None, []), (119, "later", [28]), (13, "later", [28]),
            (12, "later", [27, 28]), (0, "no future", [27, 28]), (-1, "negative", []),
            (119.0, "later", [28]), (-1.0, "negative", []),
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

    The committed table's future points are issued 13 and 120 months on.  They read at the
    shipped 120 months, the shortest horizon that admits both, and the later is refused at
    119 and at 13, the earlier with it at 12, each by name.  At 0 the model takes no future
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
    assert [_label(committed, "future", 1, -13), _label(committed, "future", 10, -120)] == [
        27, 28]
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
                          timeout=300)
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell in its last covered month is moved on to ``duration_mth`` 120, the
    month its cover ends.  That is a rule of the product, not of the table: it needs the
    frame the point's own columns and the References give, read where the frame is defined,
    so the table reads, and the point is refused on its first projection, rather than
    projecting nothing.  A loop over the block would meet the point only when it reached
    it, after projecting the points before it, so ``run_sec.py --block``, run beside the
    table, asks every point for its frame first: it fails naming the point, and prints
    nothing but its header before.  Policy month 120 is an anniversary, whose renewal
    would be month 0's event, so the row's office premium is blanked with the move, and its
    rated claim written, as ``Data`` asks.
    """
    moved = _label(_committed(), "derived", 1, 119)
    model = _read_edited(tmp_path, _then(
        _set("duration_mth", [moved], 120), _set("prem_gross_mth_init", [moved], NAN),
        _set("claims_np_rated_init", [moved], 70000.0)))
    message = (f"point_id {moved}: duration_mth 120 is at or past the end of cover, policy "
               f"month 120")
    try:
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, moved).result_cf, message)
    finally:
        _release_all(model)
        model.close()
    runner = tmp_path / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0
    assert done.stdout.decode(errors="replace").splitlines()[1:] == []
    assert message in done.stderr.decode(errors="replace")


# What the contract does not issue, or the frame's References do not cover, refused by
# proj_len() as a point past its cover is, as (case, the table's edit, the References set,
# the point, the message, and the frame the point projects at the shipped References, or
# None).  Data reads an issue age as Medical_KR_S does, so each reads.  product-spec.md
# writes issue ages from 0 to 65 and cover to 100 [std] (3), and the compiled caches will be
# sized from them; each bound is refused just outside it here, and accepted at it in the
# edges test.  And each bound, moved past a committed twin, refuses it, which at the
# shipped bound projects its frame: the Reference is what refuses it.  Point 1 is the
# anchor cell, issued at 40; point 3 the youngest, issued at 0; point 4 the oldest, female
# 65.  The frame's References are refused unless whole and, for the cycles and the period,
# 1 or more, a domain chosen (§6.4, *Decided* 4), the cover age at or below its bound and
# above the issue age; and a cover age that ends a frame before a point in force refuses it
# as past its cover.  An annual limit or a per-visit cap off the 표준약관's ceilings is
# Data's, in MALFORMED.
def _age_bounds(point, age, low, high):
    return (f"point_id {point}: the issue age, {age}, is outside issue_age_min to "
            f"issue_age_max, {low} to {high}")


def _cover_age(point, value, bound):
    return (f"point_id {point}: max_cover_age, {value}, is above max_cover_age_max, "
            f"{bound}: a frame would outrun the contract's longest cover")


def _no_cover(point, value, age):
    return (f"point_id {point}: max_cover_age, {value}, is at or below the issue age, "
            f"{age}, which leaves no cover")


NOT_ISSUED = [
    ("an issue age of -1", _set("issue_age", [3], -1), {}, 3, _age_bounds(3, -1, 0, 65),
     None),
    ("an issue age of 66", _set("issue_age", [4], 66), {}, 4, _age_bounds(4, 66, 0, 65),
     None),
    ("an issue age below a bound raised to 1", None, {"issue_age_min": 1}, 3,
     _age_bounds(3, 0, 1, 65), 120),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 4,
     _age_bounds(4, 65, 0, 64), 120),
    ("a cover age past its bound", None, {"max_cover_age": 101.0}, 1,
     _cover_age(1, 101.0, 100), 120),
    ("a cover age past a bound lowered to 99", None, {"max_cover_age_max": 99}, 1,
     _cover_age(1, 100.0, 99), 120),
    ("a cover age at the issue age", None, {"max_cover_age": 65.0}, 4,
     _no_cover(4, 65.0, 65), 120),
    ("a cover age of 71.5", None, {"max_cover_age": 71.5}, 1,
     "point_id 1: max_cover_age must be a whole number of years, not 71.5", 120),
    ("a cover age ending the frame before a point in force", None,
     {"max_cover_age": 72.0}, 26,
     "point_id 26: duration_mth 100 is at or past the end of cover, policy month 84", 20),
    ("two and a half cycles", None, {"reentry_cycles": 2.5}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 2.5", 120),
    ("no cycle", None, {"reentry_cycles": 0.0}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 0.0", 120),
    ("a cycle of half a year", None, {"reentry_period": 0.5}, 1,
     "point_id 1: reentry_period must be a whole number of years, 1 or more, not 0.5", 120),
    # Each age bound written as a float too, which a message prints as an int either way:
    # a refusal printing a bound as set would print 1.0 here, and 1 above.  And each
    # computation parameter written as an int, which a message prints as the float a
    # compiled model holds.
    ("an issue age below a bound raised to 1, written as a float", None,
     {"issue_age_min": 1.0}, 3, _age_bounds(3, 0, 1, 65), 120),
    ("an issue age above a bound lowered to 64, written as a float", None,
     {"issue_age_max": 64.0}, 4, _age_bounds(4, 65, 0, 64), 120),
    ("a cover age past a bound lowered to 99, written as a float", None,
     {"max_cover_age_max": 99.0}, 1, _cover_age(1, 100.0, 99), 120),
    ("a cover age at the issue age, written as an int", None, {"max_cover_age": 65}, 4,
     _no_cover(4, 65.0, 65), 120),
    ("no cycle, written as an int", None, {"reentry_cycles": 0}, 1,
     "point_id 1: reentry_cycles must be a whole number, 1 or more, not 0.0", 120),
    ("a negative period, written as an int", None, {"reentry_period": -5}, 1,
     "point_id 1: reentry_period must be a whole number of years, 1 or more, not -5.0",
     120),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.4).

    ``Medical_KR_S`` enforces none of the product's bounds: issue age 95 projects 60
    months, and 100 and 101 an empty frame, every check True; ``reentry_cycles`` 20
    lengthens the frame to 720 months on the anchor without a word, and 2.5 cycles are
    truncated to 144 months; and ``max_cover_age`` below an issue age gives an empty frame
    (KRLIB-SEC-PLAN.md §6.4, *Caches and bounds*).  The contract does not write them, and
    the compiled model's caches will be sized from the contract: a cover of at most 100
    years from issue at 0, and policy years to 100.  So the frame refuses such a point,
    naming it, as it refuses a point past its cover, and every report with it
    (:data:`NOT_ISSUED`): each value just past a bound, and each bound moved past a
    committed twin, which projects at the shipped bound, on a model read afresh.  A bound
    off by one, or a refusal lost, lets a point through.  The table reads either way.  Each
    message is asserted whole, so that a bound printed as set, ``1.0`` where the message
    ends ``1``, fails, as a substring would not (JPLIB-SEC-PLAN.md §4).  Every Reference is
    set on a model just read, before its projection computes anything (K7).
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
            assert len(_point(shipped, point).result_cf()) == frame
        finally:
            _release_all(shipped)
            shipped.close()


# Each Reference the frame holds to a domain, at the edges of it, as (case, the Reference,
# its value, the points that read it, what the model does, and the refusal after the
# point's label, or None): "accepted", every such point projected and the twin of the S
# point that reads it S's in every cell; "refused", proj_len() refusing the Reference on
# every such point.  A rate or a share is one Reference with no factor, which Medical_KR_S
# leaves uncapped: the renewal decline past 1 takes more lives than are left, and below 0
# adds lives, with every check True; a 자기부담률 (retention) past 1 pays a negative claim; a
# probability or a share past 1 is no probability: 0 and 1 are in the range, the float next
# outside each is not.  An amount, a count, a sub-limit, a relativity or the corridor's
# half-width is refused below 0; the age loading at or below -1, at which a base premium
# would fall to nothing or below, a domain chosen; a band threshold out of the bands'
# order; the relativity's deferral unless a whole number of policy years, 1 or more, a
# domain chosen; and a cost trend that a point's trend_mult takes to -1 or below, at which
# that point's cost of care would fall to nothing (§6.4, *Caps*).  A value written as an
# int, which a compiled model will hold as a float, is refused in the same words.  NaN and
# the infinities are refused on every point, whether it reads the Reference or not
# (NONFINITE_DOMAINS).  The readers: "nhi" and "nonhi" the points inside and outside
# 국민건강보험, which read a 급여 retention of their own; "rider" the points holding the
# 비급여 rider, which read its room charge; "stressed" the points whose trend_mult, 4.5,
# takes the cost trend below -1; "all" every point.
def _rate(ref, value):
    return f"{ref} must be a number from 0 to 1, not {float(value)}"


def _amount(ref, value):
    return f"{ref} must be a number, 0 or more, not {float(value)}"


def _rates(ref, readers):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _rate(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("1", 1.0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the float above 1", math.nextafter(1.0, 2.0), "refused"),
                ("the int 2", 2, "refused"))]


def _amounts(ref, readers="all"):
    return [(f"{ref} at {case}", ref, value, readers, outcome,
             None if outcome == "accepted" else _amount(ref, value))
            for case, value, outcome in (
                ("0", 0.0, "accepted"), ("the int 0", 0, "accepted"),
                ("the float below 0", math.nextafter(0.0, -1.0), "refused"),
                ("the int -1", -1, "refused"))]


def _trend(ref, value, mult=4.5):
    return (f"{ref}, {float(value)}, times trend_mult, {mult}, is -1 or below, at which "
            f"the cost of care would fall to nothing")


DOMAINS = [
    *_rates("renewal_decline_rate", "all"), *_rates("retain_rate_ge_base", "nhi"),
    *_rates("retain_rate_np_base", "nhi"), *_rates("retain_rate_nonhi", "nonhi"),
    *_rates("room_rate", "rider"), *_rates("physio_cont_prob", "all"),
    *_rates("inject_carve_share", "all"), *_rates("share_injury", "all"),
    *_rates("reld_disc_cap", "all"), *_rates("reld_exempt_share", "all"),
    *_rates("noclaim_disc", "all"),
    *_amounts("ded_clinic"), *_amounts("ded_hospital"), *_amounts("ded_np_out"),
    *_amounts("cap_inpatient_retain"), *_amounts("room_cap_day", "rider"),
    *_amounts("visit_limit_np"), *_amounts("act_limit_three"),
    *_amounts("physio_gate_acts"), *_amounts("limit_physio"), *_amounts("limit_inject"),
    *_amounts("limit_mri"), *_amounts("renewal_corridor"), *_amounts("reld_r2"),
    *_amounts("reld_r3"), *_amounts("reld_r4"), *_amounts("reld_r5"),
    *[(f"age_load at {case}", "age_load", value, "all", outcome,
       None if outcome == "accepted"
       else f"age_load must be a number above -1, not {float(value)}")
      for case, value, outcome in (("the float above -1", math.nextafter(-1.0, 0.0),
                                    "accepted"),
                                   ("0", 0.0, "accepted"), ("-1", -1.0, "refused"),
                                   ("the int -2", -2, "refused"))],
    *[(f"band_thr_3 at {case}", "band_thr_3", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_3 must be a number above 0, not {float(value)}")
      for case, value, outcome in (("the float above 0", math.nextafter(0.0, 1.0),
                                    "accepted"),
                                   ("0", 0.0, "refused"), ("the int -1", -1, "refused"))],
    *[(f"band_thr_4 at {case}", "band_thr_4", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_4, {float(value)}, must be at or above band_thr_3, 1000000.0")
      for case, value, outcome in (("band_thr_3", 1000000.0, "accepted"),
                                   ("the float below band_thr_3",
                                    math.nextafter(1000000.0, 0.0), "refused"),
                                   ("the int 0", 0, "refused"))],
    *[(f"band_thr_5 at {case}", "band_thr_5", value, "all", outcome,
       None if outcome == "accepted"
       else f"band_thr_5, {float(value)}, must be at or above band_thr_4, 1500000.0")
      for case, value, outcome in (("band_thr_4", 1500000.0, "accepted"),
                                   ("the float below band_thr_4",
                                    math.nextafter(1500000.0, 0.0), "refused"))],
    *[(f"reld_start_year at {case}", "reld_start_year", value, "all", outcome,
       None if outcome == "accepted"
       else f"reld_start_year must be a whole number of policy years, 1 or more, not "
            f"{float(value)}")
      for case, value, outcome in (("1", 1.0, "accepted"), ("the int 2", 2, "accepted"),
                                   ("0", 0.0, "refused"), ("4.5", 4.5, "refused"),
                                   ("the float past 4", math.nextafter(4.0, 5.0),
                                    "refused"))],
    # The cost trends against each point's trend_mult: at -0.2 every point's 비급여 cost
    # still grows by a factor above 0, 1 - 0.2 x 4.5 = 0.1 on the stressed cell; at -1 / 4.5
    # the stressed cell's factor is exactly 0 and it alone is refused, and at the float
    # above it, 2.2e-16, read; at -0.25 the stressed cell's falls to -0.125; and the 급여
    # trend the same at its edge and past it.
    ("med_trend_np at -0.2", "med_trend_np", -0.2, "all", "accepted", None),
    ("med_trend_np at the float above -1 / 4.5", "med_trend_np",
     math.nextafter(-1.0 / 4.5, 0.0), "stressed", "accepted", None),
    ("med_trend_np at -1 / 4.5", "med_trend_np", -1.0 / 4.5, "stressed", "refused",
     _trend("med_trend_np", -1.0 / 4.5)),
    ("med_trend_np at -0.25", "med_trend_np", -0.25, "stressed", "refused",
     _trend("med_trend_np", -0.25)),
    ("med_trend_ge at -1 / 4.5", "med_trend_ge", -1.0 / 4.5, "stressed", "refused",
     _trend("med_trend_ge", -1.0 / 4.5)),
    ("med_trend_ge at -0.5", "med_trend_ge", -0.5, "stressed", "refused",
     _trend("med_trend_ge", -0.5)),
]

# The S point whose twin each reader's value is compared on.
DOMAIN_TWIN = {"all": 1, "nhi": 1, "nonhi": 10, "rider": 1, "stressed": 10}



def _later_accepted(cases):
    """The accepted cases of ``cases`` but the first of each Reference."""
    seen, later = set(), set()
    for case, ref, _, _, outcome, _ in cases:
        if outcome == "accepted":
            if ref in seen:
                later.add(case)
            seen.add(ref)
    return frozenset(later)


# The default run asks every refusal and, of the values accepted, the first of each
# Reference (KR6): each takes a twin's comparison with S, which costs most.  The full grid
# asks the rest.
DOMAINS_FULL = _later_accepted(DOMAINS)


def _readers(table, readers):
    """The labels of ``table``'s points that read a Reference of ``readers``
    (:data:`DOMAINS`)."""
    if readers == "all":
        return list(table.index)
    if readers in ("nhi", "nonhi"):
        return [label for label in table.index
                if (table.at[label, "nhi_covered"] == 1) == (readers == "nhi")]
    if readers == "rider":
        return [label for label in table.index if table.at[label, "np_rider"] == 1]
    return [label for label in table.index if table.at[label, "trend_mult"] == 4.5]


@pytest.mark.parametrize(
    "case, ref, value, readers, outcome, message",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in DOMAINS_FULL else ())
     for c in DOMAINS])
def test_a_reference_outside_its_domain_is_refused(case, ref, value, readers, outcome,
                                                   message):
    """A Reference outside its domain is refused on the points that read it, and inside it
    every such point projects (§6.4, T5).

    Each is one Reference with no factor and no annual-rate cell, which ``Medical_KR_S``
    leaves unbounded: the renewal decline at 1.5 takes the count below 0 and at -0.5 above
    1, every check True; a retention past 1 pays a negative claim; a deductible, a cap or a
    sub-limit below 0 pays more than the loss; and a NaN in any of them reads as no bound
    (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*).  This model keeps S's formulas, and its
    frame refuses such a value on every point that reads it, naming the point and the
    Reference, the message whole; the float next outside an edge is refused, and so is a
    value written as an int, which the message prints as the float a compiled model holds
    (JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*); NaN and the infinities are
    refused on every point (:data:`NONFINITE_DOMAINS`).  Inside it the frame refuses no
    such point, and the twin of S's point is S's in every cell.  A point that does not read
    the Reference takes whatever finite number it is.  The value is set in both models as
    each is read, before either computes anything, the form that runs compiled unchanged
    (K7).  By default every refusal and the first accepted edge of each Reference, and
    every value with the full grid.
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
        else:
            for label in reads:
                assert _point(sec, label).proj_len() > 0, label
            s_proj = _point(s, DOMAIN_TWIN[readers])
            _sweep_s(s_proj)
            twin = _label(table, "twin", DOMAIN_TWIN[readers], 0)
            assert _compare(s_proj, _point(sec, twin), 0,
                            TWIN_EXEMPT_DEFAULT | SPEC.exempt) == [], case
        for label in others[:1]:
            assert _point(sec, label).proj_len() > 0
    finally:
        for model in (s, sec):
            _release_all(model)
            model.close()


# The References every point reads, refused by name on every point, first in the frame, at
# each value read as another, a check vacuous at, or a refusal unformable at
# (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), as (case, the
# Reference, the value, the message after the point's label).  A contract bound, which only
# refusals read, not finite, at NaN bounding nothing and at an infinity bounding nothing or
# its refusal's int() raising OverflowError, or not a whole number; a tolerance not finite,
# at infinity passing every check and at NaN or minus infinity failing each; the frame's
# References, whose int() would raise unnamed; and every other Reference the projection
# reads but the four expense and commission rates, not finite, on every point, its range
# refused on the points that read it (DOMAINS): a NaN cap, deductible, limit or counter
# bounding nothing and an infinite one bounding nothing either, a NaN trend read by the
# corridor's clamp as a re-rate of renewal_corridor, a NaN threshold putting every claimant
# in band 5 and a NaN deferral keeping the relativity off (§6.4, *S's own defects met*).
# Data's horizon and its tolerances not finite are Data's, in their own tests.
_BOUNDS = ("issue_age_min", "issue_age_max", "max_cover_age_max")
_TOLERANCES = ("roll_fwd_tol", "cash_tol", "shape_tol")
_FINITE = ("reentry_cycles", "reentry_period", "max_cover_age", "renewal_decline_rate",
           "retain_rate_ge_base", "retain_rate_np_base", "retain_rate_nonhi", "ded_clinic",
           "ded_hospital", "ded_np_out", "cap_inpatient_retain", "room_rate",
           "room_cap_day", "visit_limit_np", "act_limit_three", "physio_gate_acts",
           "physio_cont_prob", "limit_physio", "limit_inject", "limit_mri",
           "inject_carve_share", "share_injury", "med_trend_ge", "med_trend_np",
           "age_load", "renewal_corridor", "band_thr_3", "band_thr_4", "band_thr_5",
           "reld_r2", "reld_r3", "reld_r4", "reld_r5", "reld_disc_cap", "reld_start_year",
           "reld_exempt_share", "noclaim_disc")
_VALUES = (("NaN", math.nan), ("infinity", math.inf), ("minus infinity", -math.inf))
NONFINITE_DOMAINS = [
    *[(f"{ref} at {name}", ref, value, f"{ref} must be a finite number, not {float(value)}")
      for ref in (*_BOUNDS, *_TOLERANCES, *_FINITE) for name, value in _VALUES],
    *[(f"{ref} at {half}", ref, half, f"{ref} must be a whole number, not {half}")
      for ref, half in zip(_BOUNDS, (0.5, 64.5, 99.5))],
]

# The default run asks each Reference of NONFINITE_DOMAINS at one value, and the full grid
# at every one (KR6): each bound at a value at which it would bound nothing, each tolerance
# at infinity, the value at which it would be vacuous, and the rest at NaN, which only the
# points reading them would otherwise refuse.
NONFINITE_CORE = frozenset({
    "issue_age_min at NaN", "issue_age_max at infinity",
    "max_cover_age_max at minus infinity",
    *[f"{ref} at infinity" for ref in _TOLERANCES], *[f"{ref} at NaN" for ref in _FINITE],
    "issue_age_min at 0.5"})

# The checks, each refused under a tolerance the frame refuses, and each reading
# proj_len() first.
CHECK_CELLS = ("check_pols_roll_fwd", "check_net_cf", "check_claim_shape",
               "check_band_shares", "check_relativity_neutral", "check_renewal_corridor",
               "check_annual_limits", "check_indemnity", "check_oop_ceiling",
               "check_expense_split")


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
    outside 국민건강보험 the 급여 retention inside it, the points without the rider its
    room charge.  Under a tolerance each of the ten checks of every point is refused with
    the same message, each reading ``proj_len()`` first, so that no check answers on a
    point whose reports are refused.  By default each Reference at one value
    (:data:`NONFINITE_CORE`), and every value with the full grid.
    """
    extract = _extract()
    model = mx.read_model(_sec_inputs(tmp_path, extract), name=_name("nonfinite"))
    try:
        setattr(model.Projection, ref, value)
        for position, label in enumerate(extract.index):
            assert label != position + 1, label
            p = _point(model, label)
            _refused_exactly(p.result_cf, f"point_id {label}: {message}")
            for check in (CHECK_CELLS if ref.endswith("_tol") else ()):
                _refused_exactly(p.cells[check], f"point_id {label}: {message}")
            del p
    finally:
        _release_all(model)
        model.close()


# The values of the References every point reads that no point refuses, as (case, the
# Reference, the value, the committed points whose numbers it leaves as they are): NaN and
# the infinities of the commission rate, the maintenance and claim expense rates and the
# published aggregate they are a split of (JPLIB-SEC-PLAN.md §4).  Each fails a check on
# every committed point, the expense split's, which reads all four, and, but for the
# aggregate, the cash flow statement's too: a NaN or an infinity times a premium or a claim,
# or an infinity less itself, is NaN in the statement's residual.  No cap, floor or switch
# reads any of them as another value.  The default run asks each Reference at NaN, and the
# full grid at both infinities too (KR6).
HELD_NONFINITE = [
    (f"{ref} at {name}", ref, value, ())
    for ref in ("comm_rate", "expense_maint_rate", "expense_claim_rate",
                "expense_total_rate")
    for name, value in _VALUES]

# The checks in the order the held test asks them, the expense split's first, which every
# value above reaches, so that a point stops at its first failing check.
CHECKS_FIRST_SPLIT = ("check_expense_split", *(c for c in CHECK_CELLS
                                               if c != "check_expense_split"))


@pytest.fixture(scope="module")
def held_model():
    """Medical_KR_SEC read once for :data:`HELD_NONFINITE`, each case setting its Reference
    and restoring the shipped value after it, modelx clearing every value as each is set."""
    model = mx.read_model(model_path(SEC), name=_name("held"))
    try:
        yield model
    finally:
        _release_all(model)
        model.close()


@pytest.mark.parametrize(
    "case, ref, value, unchanged",
    [pytest.param(*c, id=c[0], marks=() if c[0].endswith(" NaN") else FULL_ONLY)
     for c in HELD_NONFINITE])
def test_a_value_no_point_refuses_fails_a_check_or_changes_no_number(
        held_model, sec_model, case, ref, value, unchanged):
    """Each value of a Reference that no point refuses fails a check, or changes no number,
    on every committed point (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
    Term's pool*).

    A Reference is held alike on every point: where any point refuses a value every point
    refuses it (:data:`NONFINITE_DOMAINS`), and a value no point refuses must show where it
    reaches a number.  On the model read once, each value of :data:`HELD_NONFINITE` is
    set; on each committed point some check is the bool False, the expense split's asked
    first (:data:`CHECKS_FIRST_SPLIT`), or else every check is True and ``result_cf`` and
    ``result_pols`` are the shipped model's, bit for bit, on the points the case names and
    no other.  So a value read silently as a number on a point, a check made vacuous, or a
    refusal of it on some points alone fails here.  The cash flow statement's check is
    False too, but for the aggregate's, which no flow reads.  The shipped value is then
    restored.  The default run asks each Reference at NaN, and the full grid at both
    infinities too.
    """
    model = held_model
    shipped = getattr(model.Projection, ref)
    setattr(model.Projection, ref, value)
    try:
        left = []
        for label in _committed().index:
            p = _point(model, label)
            if all(p.cells[check]() is True for check in CHECKS_FIRST_SPLIT):
                q = _point(sec_model, label)
                for report in ("result_cf", "result_pols"):
                    assert frame_mismatches(q.cells[report](), p.cells[report](), rtol=0,
                                            atol=0) == [], (case, label, report)
                left.append(label)
            else:
                assert p.check_net_cf() is (ref == "expense_total_rate"), (case, label)
            del p
        assert left == list(unchanged), (case, left)
    finally:
        setattr(model.Projection, ref, shipped)
        _release_all(model)


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count, whole numbers in any type, the horizon and each range's edge are read.

    A count of 0 is a point that projects zeros, here in the last month of cover; ``65.0``
    is a whole number of months, read back as the int the policy clock counts in; a policy
    issued 120 months after the valuation date, the shipped ``future_horizon_mth``, is the
    last one the table admits.  A row valued in its first month, 1, holds the ledger of a
    year under way, its first, every contract at 2단계, the bases the issue split and the
    office premium the first year's.  Each range's edge is read too, as one float past it
    is refused (:data:`MALFORMED`; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*): a
    band mix all in 1단계, its other four shares 0; a 무사고 share equal to band 1's; a
    mix off 1 by half its tolerance; a rated claim of 0, a year closed without one; a
    rider's share of 1e-300, a premium of its own still a normal float, and one float
    below 1; a clinic share of 0 and of 1; a suspension
    rate of 1, every policy suspended in its first month; a utilisation multiplier of 0,
    the truncation's empty branch; and a trend multiplier of -4, the corridor's lower clip.
    Each such point projects, every check True.  And each bound of the contract at its edge
    projects: an issue age of 0 and of 65, and the 표준약관's ceilings, an annual limit of
    50,000,000 won and a per-visit cap of 200,000 won, the shipped points'.
    """
    committed = _committed()
    last = _label(committed, "derived", 1, 119)
    year_6 = _label(committed, "derived", 1, 65)
    first = _label(committed, "derived", 1, 6)
    future = _label(committed, "future", 1, -13)
    year_3 = _label(committed, "derived", 1, 30)
    renewal = _label(committed, "derived", 1, 36)
    sixty = _label(committed, "derived", 1, 60)
    edges = {
        year_6: _then(*[_set(f"band_share_{b}_init", [year_6], 1.0 if b == 1 else 0.0)
                        for b in range(1, 6)]),
        year_3: _set("noclaim_share_init", [year_3], 0.729012),
        sixty: _set("band_share_2_init", [sixty], 0.252988 + 5e-13),
        renewal: _set("claims_np_rated_init", [renewal], 0.0),
        1: _set("np_share", [1], 1e-300),
        2: _set("np_share", [2], math.nextafter(1.0, 0.0)),
        5: _set("clinic_share", [5], 0.0),
        6: _set("clinic_share", [6], 1.0),
        9: _set("suspend_rate", [9], 1.0),
        7: _set("util_mult", [7], 0.0),
        8: _set("trend_mult", [8], -4.0),
    }

    def edit(table):
        for each in edges.values():
            table = each(table)
        table = _set("policy_count", [last], 0.0)(table)
        table = table.assign(duration_mth=table["duration_mth"].astype(float))
        table = _set("duration_mth", [future], -120.0)(table)
        return _set("duration_mth", [first], 1.0)(table)

    model = _read_edited(tmp_path, edit)
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        df = _point(model, last).result_cf()
        assert len(df) == 1 and (df == 0.0).all().all()
        p = _point(model, 15)
        assert p.duration_mth(0) == 47 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 240, 1.0)
        one = _point(model, first)
        assert (one.duration_mth_init(), one.proj_len(), one.prem_gross_held(1)) == (
            1, 119, True)
        assert one.premiums(0) == pytest.approx(11982.0 * one.pols_if(0), rel=1e-15)
        assert frame_mismatches(_point(sec_model, 15).result_cf(), p.result_cf(),
                                rtol=0, atol=0) == []
        assert _point(model, year_6).band_share(6, 1) == 1.0
        assert _point(model, 7).oop_trunc(1) == 1.0 == _point(model, 7).band_share(2, 1)
        assert _point(model, 8).basis_incr_np(2) == -0.25
        for label in (*edges, 3, 4, 10, one.point_id):
            q = _point(model, label)
            assert np.isfinite(q.result_cf().to_numpy(dtype=float)).all(), label
            failed = [c for c in CHECK_CELLS if q.cells[c]() is not True]
            assert not failed, (label, failed)
        for point, months in ((3, 120), (4, 120)):
            assert len(_point(model, point).result_cf()) == months, point
        del p, late, one, q
    finally:
        _release_all(model)
        model.close()


def test_the_data_tolerances_are_finite_numbers(tmp_path):
    """``Data.band_share_tol`` and ``Data.sev_prob_tol`` are each refused unless a finite
    number (T5; JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).

    Each holds a sum to 1, the band mix of a point in force and each severity stream's
    probabilities: at infinity no sum could fail its rule, and at NaN or minus infinity
    every sum would, each then named as off 1.  So each value not finite is refused by name,
    before the sums are compared, by the cell that reads it, and every point reads it
    alike.  Each tolerance is pinned from both sides as well: a sum off 1 by twice it is
    refused (:data:`MALFORMED`, :data:`UNREADABLE`), and one off by half of it read (the
    edges tests).  Restored, each reads the shipped tables again.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("tolerances"))
    try:
        for ref, cell in (("band_share_tol", "model_point_table"),
                          ("sev_prob_tol", "sev_table")):
            assert getattr(model.Data, ref) == 1e-12
            for _, value in _VALUES:
                setattr(model.Data, ref, value)
                _refused(model.Data.cells[cell],
                         f"{ref} must be a finite number, not {float(value)}")
            setattr(model.Data, ref, 1e-12)
            model.Data.cells[cell]()
        assert _point(model, 1).check_claim_shape()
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
# the first point that reads the table.  The lines are the shipped files': mort_table.csv
# holds M at ages 0 to 110 on lines 2 to 112, then F on lines 113 to 223, so age a of M is
# on line a + 2 and of F on line a + 113; lapse_table.csv policy years 1 to 10 on lines 2 to
# 11; utilisation_table.csv the bands 0 to 85 of M on lines 2 to 19 and of F on 20 to 37, so
# band b of M is on line b / 5 + 2 and of F on b / 5 + 20; severity_table.csv the streams
# ge_in on lines 2 to 6, ge_out 7 to 11, np_in 12 to 15, np_room 16 to 18, np_out 19 to 23,
# physio 24 to 27, inject 28 to 31 and mri 32 to 34, each point k of a stream on its first
# line + k - 1; claim_shape_table.csv buckets 0 to 9 on lines 2 to 11; and
# oop_ceiling_table.csv deciles 1 to 10 on lines 2 to 11.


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


def _band(sex, start):
    return lambda t: (t["sex"] == sex) & (t["age_start"] == start)


def _sev(stream, point):
    return lambda t: (t["stream"] == stream) & (t["point"] == point)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
COST = f"{SEV}: cost must be a number, zero or more; it is not on line "
PROB = f"{SEV}: prob must be a number from 0 to 1; it is not on line "
AMOUNT = f"{SHAPE}: claim_amount must be a number, zero or more; it is not on line "
SHARE = f"{SHAPE}: share must be a number from 0 to 1; it is not on line "
CEILING = f"{OOP}: ceiling must be a number above 0; it is not on line "
STREAMS = (f"{SEV}: the streams must be ge_in, ge_out, np_in, np_room, np_out, physio, "
           f"inject, mri, each on a line; ")
DECILES = f"{OOP}: the deciles must be 1 to 10, one row each; "
YEARS = (f"{LAPSE}: the policy years must run from 1 to 10, the table's last, one row a "
         f"year; ")
BANDS = (f"{UTIL}: each sex must hold the bands 0, 5, 10, ... to 85, the table's last, one "
         f"row a band; ")


def _ages_apart(*faults):
    """The message of a mortality table whose sexes do not run one row an age, naming
    ``faults``: each repeat with its lines, each span a sex lacks."""
    return (f"{MORT}: the ages of each sex must run from 0 to 110, the table's first and "
            f"last, one row an age, none below 0; " + "; ".join(faults))


def _util(column, line):
    return f"{UTIL}: {column} must be a number, zero or more; it is not on line [{line}]"


# A ge_out stream whose probabilities sum to 0.95 (§6.4, *S's own defects met*: +16.3% on
# point 1, every check passing), the sum written as the check finds it.
GE_OUT_95 = sum([0.25, 0.30, 0.25, 0.12, 0.03])

# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message, the point a projection meets
# it on).  Every table is read by every point, but the 본인부담상한제's, which only points
# inside 국민건강보험 read, each Data cell checking its whole table.  A value no point reads
# is refused too: the female rate at 100, past every point's cover, and the utilisation
# rows of the last band.
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", NAN, _mort("M", 50)),
     "mort_age_first", RATE + "[52]", 1),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _mort("M", 35)),
     "mort_age_first", RATE + "[37]", 1),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _mort("F", 100)),
     "mort_age_first", RATE + "[213]", 1),
    ("a negative mortality rate", MORT, _written("mort_rate", -0.001, _mort("F", 40)),
     "mort_age_first", RATE + "[153]", 1),
    # Past 1, Medical_KR_S's monthly rate 1 - (1 - q)^(1/12) has no real value, and its
    # counts go complex with every check True (§6.4, *Caps*): q = 1.2 at M 41.
    ("a mortality rate past 1", MORT, _written("mort_rate", 1.2, _mort("M", 41)),
     "mort_age_first", RATE + "[43]", 1),
    ("a mortality rate one float past 1", MORT,
     _written("mort_rate", math.nextafter(1.0, 2.0), _mort("M", 60)),
     "mort_age_first", RATE + "[62]", 1),
    ("a mortality rate one float below 0", MORT,
     _written("mort_rate", math.nextafter(0.0, -1.0), _mort("F", 40)),
     "mort_age_first", RATE + "[153]", 1),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", NAN, _mort("M", 19)),
        _written("mort_rate", NAN, _mort("F", 19))),
     "mort_age_first", RATE + "[21, 132]", 1),
    ("an age not whole", MORT, _written("age", 35.5, _mort("M", 35)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [37]", 1),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole, at the
    # bound itself.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _mort("M", 35)), "mort_age_first",
     f"{MORT}: age must be below 2**53 in size; it is not on line [37]", 1),
    # A whole age far past the rest is named at once, its span found from the ages each sex
    # holds rather than counted out, which at 10**15 would not end.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _mort("M", 110)),
     "mort_age_first",
     f"{MORT}: the ages of each sex must run from 0 to 1000000000000000, the table's "
     f"first and last, one row an age, none below 0; no line holds sex M, ages 110 to "
     f"999999999999999; no line holds sex F, ages 111 to 1000000000000000", 1),
    ("an age written as text", MORT, _written("age", "x", _mort("F", 19)),
     "mort_age_first", f"{MORT}: age must be a whole number; it is not on line [132]", 1),
    ("an unknown sex", MORT, _written("sex", "X", _mort("F", 20)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [133]", 1),
    ("an age missing", MORT, _dropped(_mort("M", 50)), "mort_age_first",
     _ages_apart("no line holds sex M, age 50"), 1),
    ("an age twice", MORT, _repeated(_mort("F", 40)), "mort_age_first",
     _ages_apart("sex F, age 40 repeats on lines [153, 224]"), 1),
    ("a sex missing", MORT, _dropped(lambda t: t["sex"] == "F"), "mort_age_first",
     _ages_apart("no line holds sex F, ages 0 to 110"), 1),
    ("a sex shorter", MORT, _dropped(_mort("F", 110)), "mort_age_first",
     _ages_apart("no line holds sex F, age 110"), 1),
    ("an age below 0", MORT, _written("age", -1, _mort("M", 0)), "mort_age_first",
     _ages_apart("age -1, below 0, is on lines [2]", "no line holds sex M, age 0"), 1),
    ("a blank lapse rate", LAPSE, _written("lapse_rate", NAN, _key_is("policy_year", 3)),
     "lapse_last_year", LAPSE_RATE + "[4]", 1),
    # A lapse rate of 1.2 in year 2 makes the counts complex, every check True (§6.4).
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", 1.2, _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("a lapse rate one float past 1", LAPSE,
     _written("lapse_rate", math.nextafter(1.0, 2.0), _key_is("policy_year", 10)),
     "lapse_last_year", LAPSE_RATE + "[11]", 1),
    ("a lapse rate one float below 0", LAPSE,
     _written("lapse_rate", math.nextafter(0.0, -1.0), _key_is("policy_year", 2)),
     "lapse_last_year", LAPSE_RATE + "[3]", 1),
    ("an infinite lapse rate", LAPSE,
     _written("lapse_rate", math.inf, _key_is("policy_year", 5)),
     "lapse_last_year", LAPSE_RATE + "[6]", 1),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "high", _key_is("policy_year", 4)),
     "lapse_last_year", LAPSE_RATE + "[5]", 1),
    ("a policy year not whole", LAPSE,
     _written("policy_year", 2.5, _key_is("policy_year", 2)), "lapse_last_year",
     f"{LAPSE}: policy_year must be a whole number; it is not on line [3]", 1),
    ("a policy year of 2**53", LAPSE,
     _written("policy_year", 2.0 ** 53, _key_is("policy_year", 2)), "lapse_last_year",
     f"{LAPSE}: policy_year must be below 2**53 in size; it is not on line [3]", 1),
    # A gap reads as pandas' KeyError only where a projection reaches it (§6.4).
    ("a policy year missing", LAPSE, _dropped(_key_is("policy_year", 5)),
     "lapse_last_year", YEARS + "no line holds policy year 5", 1),
    ("a policy year twice", LAPSE, _repeated(_key_is("policy_year", 3)), "lapse_last_year",
     YEARS + "policy_year 3 repeats on lines [4, 12]", 1),
    ("a policy year 0", LAPSE, _written("policy_year", 0, _key_is("policy_year", 1)),
     "lapse_last_year",
     YEARS + "policy_year 0, below 1, is on lines [2]; no line holds policy year 1", 1),
    ("an unknown sex in the utilisation table", UTIL, _written("sex", "X", _band("F", 0)),
     "util_band_last", f"{UTIL}: sex must be M or F; it is not on line [20]", 1),
    ("a band start not whole", UTIL, _written("age_start", 40.5, _band("M", 40)),
     "util_band_last", f"{UTIL}: age_start must be a whole number; it is not on line [10]",
     1),
    ("a band start of 2**53", UTIL, _written("age_start", 2.0 ** 53, _band("M", 40)),
     "util_band_last",
     f"{UTIL}: age_start must be below 2**53 in size; it is not on line [10]", 1),
    ("a band start off a band's edge", UTIL, _written("age_start", 42, _band("M", 40)),
     "util_band_last",
     BANDS + "age_start 42, not a band's edge 0, 5, 10, ..., is on lines [10]; no line "
     "holds sex M, age_start [40]", 1),
    ("a band twice", UTIL, _repeated(_band("F", 30)), "util_band_last",
     BANDS + "sex F, age_start 30 repeats on lines [26, 38]", 1),
    ("a band missing", UTIL, _dropped(_band("M", 85)), "util_band_last",
     BANDS + "no line holds sex M, age_start [85]", 1),
    ("a negative admission rate", UTIL, _written("adm_rate", -0.1, _band("M", 40)),
     "util_band_last", _util("adm_rate", 10), 1),
    ("a blank length of stay", UTIL, _written("los_days", NAN, _band("F", 50)),
     "util_band_last", _util("los_days", 30), 1),
    ("an infinite visit rate", UTIL, _written("visit_rate_np", math.inf, _band("M", 0)),
     "util_band_last", _util("visit_rate_np", 2), 1),
    ("a text act rate", UTIL, _written("act_rate_mri", "often", _band("F", 85)),
     "util_band_last", _util("act_rate_mri", 37), 1),
    ("an unknown stream", SEV, _written("stream", "np_mid", _sev("np_out", 3)),
     "sev_table", STREAMS + "lines [21] name no stream", 1),
    ("a stream missing", SEV, _dropped(lambda t: t["stream"] == "mri"), "sev_table",
     STREAMS + "no line holds stream ['mri']", 1),
    ("a severity point not whole", SEV, _written("point", 2.5, _sev("ge_in", 2)),
     "sev_table",
     f"{SEV}: point must be a whole number, 1 or more; it is not on line [3]", 1),
    ("a severity point of 0", SEV, _written("point", 0, _sev("ge_in", 1)), "sev_table",
     f"{SEV}: point must be a whole number, 1 or more; it is not on line [2]", 1),
    ("a severity point of 2**53", SEV, _written("point", 2.0 ** 53, _sev("ge_in", 2)),
     "sev_table", f"{SEV}: point must be below 2**53 in size; it is not on line [3]", 1),
    ("a severity point twice", SEV, _repeated(_sev("ge_out", 3)), "sev_table",
     f"{SEV}: each stream and point must have one row; stream ge_out, point 3 is on lines "
     f"[9, 35]", 1),
    # A negative severity cost passes every check in Medical_KR_S, +32.6% on point 1.
    ("a negative severity cost", SEV, _written("cost", -1.0, _sev("np_in", 1)),
     "sev_table", COST + "[12]", 1),
    ("an infinite severity cost", SEV, _written("cost", math.inf, _sev("mri", 3)),
     "sev_table", COST + "[34]", 1),
    ("a blank probability", SEV, _written("prob", NAN, _sev("physio", 2)), "sev_table",
     PROB + "[25]", 1),
    ("a probability past 1", SEV, _written("prob", 1.5, _sev("inject", 1)), "sev_table",
     PROB + "[28]", 1),
    ("a stream summing to 0.95", SEV, _written("prob", 0.25, _sev("ge_out", 1)),
     "sev_table",
     f"{SEV}: each stream's prob must sum to 1 within sev_prob_tol, 1e-12; stream ge_out "
     f"sums to {GE_OUT_95!r} on lines [7, 8, 9, 10, 11]", 1),
    ("a bucket not whole", SHAPE, _written("bucket", 3.5, _key_is("bucket", 3)),
     "shape_table", f"{SHAPE}: bucket must be a whole number; it is not on line [5]", 1),
    ("a bucket of 2**53", SHAPE, _written("bucket", 2.0 ** 53, _key_is("bucket", 3)),
     "shape_table", f"{SHAPE}: bucket must be below 2**53 in size; it is not on line [5]",
     1),
    ("a bucket twice", SHAPE, _repeated(_key_is("bucket", 4)), "shape_table",
     f"{SHAPE}: each bucket must have one row; bucket 4 is on lines [6, 12]", 1),
    # A negative amount would sit in 1단계 as no claim at all.
    ("a negative claim amount", SHAPE, _written("claim_amount", -1.0, _key_is("bucket", 7)),
     "shape_table", AMOUNT + "[9]", 1),
    ("an infinite claim amount", SHAPE,
     _written("claim_amount", math.inf, _key_is("bucket", 9)), "shape_table",
     AMOUNT + "[11]", 1),
    ("a share past 1", SHAPE, _written("share", 1.5, _key_is("bucket", 0)), "shape_table",
     SHARE + "[2]", 1),
    ("a negative share", SHAPE, _written("share", -0.01, _key_is("bucket", 5)),
     "shape_table", SHARE + "[7]", 1),
    ("a blank share", SHAPE, _written("share", NAN, _key_is("bucket", 8)), "shape_table",
     SHARE + "[10]", 1),
    ("a decile not whole", OOP, _written("decile", 3.5, _key_is("decile", 3)),
     "oop_ceilings", f"{OOP}: decile must be a whole number; it is not on line [4]", 1),
    ("a decile of 2**53", OOP, _written("decile", 2.0 ** 53, _key_is("decile", 3)),
     "oop_ceilings", f"{OOP}: decile must be below 2**53 in size; it is not on line [4]",
     1),
    ("a decile of 11", OOP, _written("decile", 11, _key_is("decile", 10)), "oop_ceilings",
     DECILES + "decile 11, outside 1 to 10, is on lines [11]; no line holds decile 10", 1),
    ("a decile twice", OOP, _repeated(_key_is("decile", 5)), "oop_ceilings",
     DECILES + "decile 5 repeats on lines [6, 12]", 1),
    # A decile the table lacks raises an unnamed KeyError in Medical_KR_S.
    ("a decile missing", OOP, _dropped(_key_is("decile", 6)), "oop_ceilings",
     DECILES + "no line holds decile 6", 1),
    # A negative 본인부담상한액 truncates the 급여 claim below nothing, every check passing
    # (§6.4: -33.7% on point 8).
    ("a ceiling of 0", OOP, _written("ceiling", 0, _key_is("decile", 1)), "oop_ceilings",
     CEILING + "[2]", 1),
    ("a negative ceiling", OOP, _written("ceiling", -900000, _key_is("decile", 1)),
     "oop_ceilings", CEILING + "[2]", 1),
    ("a blank ceiling", OOP, _written("ceiling", NAN, _key_is("decile", 6)),
     "oop_ceilings", CEILING + "[7]", 1),
    ("a text ceiling", OOP, _written("ceiling", "high", _key_is("decile", 9)),
     "oop_ceilings", CEILING + "[10]", 1),
]


@pytest.mark.parametrize("case, file, edit, cell, message, point", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message,
                                                                  point):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Medical_KR_S`` reads a blank rate as NaN, which every flow would carry; a rate past
    1 as a complex count; a severity distribution summing to 0.95, a negative cost or a
    negative 본인부담상한액 with every check passing; and a key that is not whole, gapped or
    repeated, as a ``KeyError`` only where a projection reaches it, or as a wrong row.  Here
    the cell the projection asks first refuses each, naming the file, the column and its
    lines (:data:`UNREADABLE`), and so does a projection of a point that reads the table.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(_point(model, point).result_cf, message)
    finally:
        _release_all(model)
        model.close()


# A table's value at either edge of its range, as (case, the file, its edit, the Data cell
# that reads it, the point that projects on it): each refused one float past the edge
# (UNREADABLE).  The male rate at 40, point 1's at issue, at 0 and at 1, where every policy
# in force dies in the year; the lapse rate of year 2 at 0 and of year 10 at 1; the male
# admission rate at 40 at 0; a severity cost of 0 and a stream all at one cost, its
# probabilities 1 and 0; a claim amount of 0 beside the no-claim mass, and a share of 0, its
# mass moved to the bucket below; and point 1's 본인부담상한액 one float above 0, the 급여
# claim truncated to nothing.  And a severity stream summing to 1 within half the
# tolerance.
TABLE_EDGES = [
    ("a mortality rate of 0", MORT, _written("mort_rate", 0.0, _mort("M", 40)),
     "mort_age_first", 1),
    ("a mortality rate of 1", MORT, _written("mort_rate", 1.0, _mort("M", 40)),
     "mort_age_first", 1),
    ("a lapse rate of 0", LAPSE, _written("lapse_rate", 0.0, _key_is("policy_year", 2)),
     "lapse_last_year", 1),
    ("a lapse rate of 1", LAPSE, _written("lapse_rate", 1.0, _key_is("policy_year", 10)),
     "lapse_last_year", 1),
    ("an admission rate of 0", UTIL, _written("adm_rate", 0.0, _band("M", 40)),
     "util_band_last", 1),
    ("a severity cost of 0", SEV, _written("cost", 0.0, _sev("ge_in", 1)), "sev_table", 1),
    ("a stream at one cost", SEV, _then(
        _written("prob", 1.0, _sev("np_out", 1)),
        _written("prob", 0.0, lambda t: (t["stream"] == "np_out") & (t["point"] > 1))),
     "sev_table", 1),
    ("a stream off 1 by half the tolerance", SEV,
     _written("prob", 0.30 + 5e-13, _sev("ge_out", 1)), "sev_table", 1),
    ("a claim amount of 0", SHAPE, _written("claim_amount", 0.0, _key_is("bucket", 1)),
     "shape_table", 1),
    ("a share of 0", SHAPE, _then(_written("share", 0.0, _key_is("bucket", 9)),
                                  _written("share", 0.010, _key_is("bucket", 8))),
     "shape_table", 1),
    ("a ceiling one float above 0", OOP,
     _written("ceiling", math.nextafter(0.0, 1.0), _key_is("decile", 6)), "oop_ceilings",
     1),
]


@pytest.mark.parametrize("case, file, edit, cell, point", TABLE_EDGES,
                         ids=[c[0] for c in TABLE_EDGES])
def test_a_table_value_at_the_edge_of_its_range_is_read(tmp_path, case, file, edit, cell,
                                                        point):
    """A value at the edge of its range is read, and a point projects on it (§4, *Settled
    by Medical's E step*).

    Each range :data:`UNREADABLE` refuses one float past its edge is held at the edge too:
    the cell that checks the table reads a copy of it holding the edge's value, and the
    point of :data:`TABLE_EDGES` that reads that row projects on it, every number finite
    and every check closing.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        model.Data.cells[cell]()
        p = _point(model, point)
        assert np.isfinite(p.result_cf().to_numpy(dtype=float)).all()
        failed = [check for check in CHECK_CELLS if p.cells[check]() is not True]
        assert not failed, failed
        del p
    finally:
        _release_all(model)
        model.close()


def test_a_read_beyond_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the mortality table's ages is refused by the cell that reads it, and
    one past its last age reads the last, as ``Medical_KR_S`` reads it.

    ``Medical_KR_S``'s lookup raises ``KeyError`` below the table, naming no point.  Here
    the mortality rate at an attained age below the table raises ``ValueError`` naming the
    point and the age: the table cut to ages 41 to 110 leaves the anchor cell issued at 40
    without its first rate, and the youngest point without its rate at 0.  Past the last
    age both models hold the last age's rate, which a frame of the shipped tables never
    reaches, the cover ending by 100 and the table running to 110: the table cut to ages 0
    to 50 is read by the oldest point, issued at 65, at 50's rate in every month, and the
    twin is ``Medical_KR_S``'s on the same table, in every cell.  The lapse table and the
    utilisation table hold their last row past it too, as ``Medical_KR_S`` does, and no
    read is below either.
    """
    cut = {MORT: _dropped(lambda t: t["age"] < 41)}
    model = _read_edited(tmp_path / "below", lambda t: t, edits=cut)
    try:
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 40")
        _refused(_point(model, 3).result_cf,
                 "point_id 3: mort_table.csv has no rate at attained age 0")
    finally:
        _release_all(model)
        model.close()
    short = {MORT: _dropped(lambda t: t["age"] > 50)}
    sec = _read_edited(tmp_path / "past", lambda t: t, edits=short)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=short),
                      name=_name("past_s"))
    try:
        p, sp = _row(sec, "twin", 4, 0), _point(s, 4)
        _sweep_s(sp)
        assert {p.mort_rate(t) for t in range(p.proj_len())} == {
            float(sec.Data.mort_table().loc[("F", 50), "mort_rate"])}
        assert _compare(sp, p, 0, TWIN_EXEMPT_DEFAULT | SPEC.exempt) == []
        del p, sp
    finally:
        for each in (s, sec):
            _release_all(each)
            each.close()


# The tables' last rows, which a point reads past once its frame outruns them, each held as
# Medical_KR_S holds it: the lapse table's tenth policy year, read for every year after it,
# and the utilisation table's band from 85, read for every attained age past 89.  No
# shipped point reads past either, every frame ending after ten years, by 75; the contract
# reaches them, reentry_cycles bounded by the cover alone (§6.4, *Decided* 4).  The oldest
# point, issued at 65, with seven re-entry cycles, 35 years, runs to 99, both cost trends at
# 0 in both models as in the splice; restated in its eleventh policy year, 125, past the
# lapse table; on the anniversary at 90, 300, the first band past the utilisation table's,
# and the month before it, 299; and in its last month, 419 (KRLIB-SEC-PLAN.md §6.1,
# *Review and rework*, finding 5: a table cell off the published grid that a point can
# read, reached by a row of its own).
PAST_GRID_REFS = {"reentry_cycles": 7.0, "med_trend_ge": 0.0, "med_trend_np": 0.0}
PAST_GRID_POINT = 4
PAST_GRID_MTHS = (125, 299, 300, 419)


def test_a_frame_past_the_tables_last_rows_continues_s(tmp_path):
    """A frame that outruns the lapse and utilisation tables reads their last rows, as
    ``Medical_KR_S`` does, and continues S there in every cell.

    ``Medical_KR_S`` holds the lapse rate past its table's last policy year and the
    utilisation band past its table's last band, ``min(y, last)`` and ``min(5 (x // 5),
    top)``, which this model keeps, reading the last of each from ``Data``, which checks the
    table first.  No row of the splice reaches either, every frame there ending after ten
    years; the contract's longest covers do.  So S's oldest point, issued at 65, is run to
    99 under :data:`PAST_GRID_REFS`, seven re-entry cycles, a frame of 420 months, and
    restated at :data:`PAST_GRID_MTHS` by the generator, each row read under the same
    References: each continues S from its month in every cell, as the splice compares
    (:func:`_compare`); in policy year 11 the lapse rate is year 10's, and at attained age
    90 the band is 85's, each the table's last.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().loc[[PAST_GRID_POINT]]),
                      name=_name("past_grid_s"))
    sec = None
    try:
        for ref, value in PAST_GRID_REFS.items():
            setattr(s.Projection, ref, value)
        sp = _point(s, PAST_GRID_POINT)
        _sweep_s(sp)
        assert (sp.proj_len(), sp.age(sp.proj_len() - 1)) == (420, 99)
        rows, _ = build_sec_table(_spec([(PAST_GRID_POINT, d) for d in PAST_GRID_MTHS]), s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows), name=_name("past_grid"))
        for ref, value in PAST_GRID_REFS.items():
            setattr(sec.Projection, ref, value)
        for d in PAST_GRID_MTHS:
            p = _row(sec, "derived", PAST_GRID_POINT, d)
            assert _compare(sp, p, d, SPLICE_EXEMPT) == [], d
            del p
        late = _row(sec, "derived", PAST_GRID_POINT, 125)
        last_year = sec.Data.lapse_last_year()
        assert (late.policy_year(0), last_year) == (11, 10)
        assert late.lapse_rate(0) == float(sec.Data.lapse_table().loc[last_year,
                                                                      "lapse_rate"])
        old = _row(sec, "derived", PAST_GRID_POINT, 300)
        y = old.policy_year(0)
        assert (old.age(0), sec.Data.util_band_last()) == (90, 85)
        assert old.util_band(y) == 85 and old.util_band(y - 1) == 85
        assert 5 * (old.age(0) // 5) > old.util_band(y)
        del late, old
    finally:
        for model in (sec, s):
            if model is not None:
                _release_all(model)
                model.close()


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_medical_kr_s_reads_it(sec_model, tmp_path,
                                                                 grid):
    """A key written ``35.0`` is the key 35, in every table and in every extent.

    ``Medical_KR_S``'s lookups match a float key to the int the projection asks, so a
    table written by a tool that writes every number with a decimal point reads the same.
    Each assumption table's numeric keys and the model point table's ``duration_mth`` are
    written as floats, and every committed point projects what the committed tables
    project, exactly: :data:`KEYED_POINTS` by default, and the others with the full grid.
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    edits = {MORT: as_float("age"), LAPSE: as_float("policy_year"),
             UTIL: as_float("age_start"), SEV: as_float("point"), SHAPE: as_float("bucket"),
             OOP: as_float("decile")}
    model = _read_edited(tmp_path, as_float("duration_mth"), edits=edits)
    try:
        for point_id in _committed().index:
            if not _on_grid(grid, point_id, KEYED_POINTS):
                continue
            for report in ("result_cf", "result_pols", "result_prem"):
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
    finally:
        _release_all(model)
        model.close()


# ---------------------------------------------------------------------------
# The floors and the maxes: S's order kept where the inputs are refused, value first
# where a NaN must reach a check


def _code_of(source):
    """``source``, a cell's formula, as its code alone: its docstring dropped, the rest as
    the parser reads it, so that two formulas that differ in their words alone compare
    equal."""
    func = ast.parse(textwrap.dedent(source)).body[0]
    body = func.body
    if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)):
        body = body[1:]
    return ast.dump(ast.Module(body, []))


# The floors and the clamp in the projection's cells that keep Medical_KR_S's order, bound
# first, a NaN input read as the bound (KRLIB-SEC-PLAN.md §6.4, *Bound first in projection
# cells*), each with the References and the model point columns that reach it: the
# inpatient top-up's floor, max(0.0, retained - cap); a visit's two floors, max(floor,
# retain x cost) and max(0.0, cost - ded); an act's two; the physiotherapy gate's floor; and
# the corridor's clamp on each unit's re-rate, max(-c, min(c, g k)).  A table value that
# reaches one, a cost, a frequency or a ceiling, is Data's, refused before it is read
# (UNREADABLE).
FLOORS = {
    "claims_ge_in_pp": (("cap_inpatient_retain", "retain_rate_ge_base", "retain_rate_nonhi",
                         "med_trend_ge"), ("trend_mult", "util_mult", "oop_decile")),
    "paid_out_per_visit": (("ded_clinic", "ded_hospital", "ded_np_out",
                            "retain_rate_ge_base", "retain_rate_np_base",
                            "retain_rate_nonhi", "med_trend_ge", "med_trend_np"),
                           ("visit_cap", "trend_mult")),
    "paid_per_act": (("ded_np_out", "retain_rate_np_base", "retain_rate_nonhi",
                      "med_trend_np"), ("trend_mult",)),
    "acts_physio_eff": (("act_limit_three", "physio_gate_acts", "physio_cont_prob"),
                        ("util_mult",)),
    "basis_incr_ge": (("renewal_corridor", "med_trend_ge"), ("trend_mult",)),
    "basis_incr_np": (("renewal_corridor", "med_trend_np"), ("trend_mult",)),
}


def test_each_floor_keeps_s_order_and_its_inputs_are_refused_not_finite(sec_model,
                                                                       tmp_path):
    """The floors and the clamp that keep ``Medical_KR_S``'s order, bound first, read no
    NaN, every input that reaches one refused unless a finite number (KRLIB-SEC-PLAN.md
    §4's M0 note; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A bound written first turns a NaN into the bound: a NaN ``cap_inpatient_retain`` loses
    the top-up, 9.4% on the heavy variant, a NaN ``ded_clinic`` pays nothing at the clinic
    tier, and a blank ``trend_mult`` reads as a re-rate of the corridor while the claims go
    NaN (§6.4).  S's order is kept, so that the twins stay S's to the bit, and what reaches
    each is refused instead: each cell of :data:`FLOORS` is ``Medical_KR_S``'s own code,
    word for word but its docstring; each of its References is held finite on every point
    (:data:`NONFINITE_DOMAINS`); and each of its model point columns, written blank on the
    anchor's twin, is refused by ``Data``, naming the column.
    """
    s = mx.read_model(model_path(TWIN), name=_name("floors_s"))
    try:
        for name, (refs, _) in FLOORS.items():
            mine = sec_model.Projection.cells[name].formula.source
            theirs = s.Projection.cells[name].formula.source
            assert _code_of(mine) == _code_of(theirs), name
            unrefused = [ref for ref in refs if ref not in _FINITE]
            assert not unrefused, (name, unrefused)
    finally:
        _release_all(s)
        s.close()
    columns = sorted({column for _, cs in FLOORS.values() for column in cs})
    files = {column: f"floor_{column}_sec.csv" for column in columns}
    for column, file in files.items():
        temp_inputs(tmp_path, model_path(SEC),
                    model_points=_set(column, [1], NAN)(_committed()),
                    model_point_file=file)
    model = mx.read_model(tmp_path / SEC, name=_name("floors"))
    try:
        for column, file in files.items():
            model.Data.model_point_file = file
            _refused(model.Data.model_point_table, f"{file}: {column} must be")
    finally:
        model.close()


def _nan_at_year_5(y):
    """NaN in policy year 5 and 0 in every other: a formula put in place of a cell's."""
    return float("nan") if y == 5 else 0.0


def _zero(y):
    """0 in every policy year: a formula put in place of a cell's, so that a NaN reaches a
    check's term through no other."""
    return 0.0


def _nan_relativity_at_year_5(y):
    """An average relativity of NaN in policy year 5, the first in which the discount cap
    binds on the anchor, and 1 in every other: a formula put in place of ``reld_avg``'s."""
    return float("nan") if y == 5 else 1.0


def _nan_solved_at_year_5(y):
    """A solved band-1 relativity of NaN in policy year 5 and 1 in every other: a formula
    put in place of ``reld_solved``'s."""
    return float("nan") if y == 5 else 1.0


def _nan_base_at_year_5(y):
    """A 급여 base premium of NaN in policy year 5 and, in every other, the anchor's issue
    split re-rated at the shipped age loading and trend, ``4,792.8 x (1.04 x 1.01)^(y -
    1)``: a formula put in place of ``prem_ge_base``'s, inside the corridor."""
    return float("nan") if y == 5 else 4792.8 * (1.04 * 1.01) ** (y - 1)


def _nan_rider_base_at_year_5(y):
    """The rider's base premium of NaN in policy year 5 and, in every other, the anchor's
    issue split re-rated at the shipped age loading and trend, ``7,189.2 x (1.04 x
    1.081)^(y - 1)``: a formula put in place of ``prem_np_base``'s."""
    return float("nan") if y == 5 else 7189.2 * (1.04 * 1.081) ** (y - 1)


def _nan_loss(y):
    """A covered loss of NaN in every policy year: a formula put in place of
    ``loss_incurred_pp``'s, which only the indemnity check reads."""
    return float("nan")


def _nan_clinic_visit(stream, floor, retain, trend):
    """A 급여 visit's payment of NaN at the clinic tier and 0 at every other: a formula put
    in place of ``paid_out_per_visit``'s."""
    return float("nan") if stream == "ge_out" and floor == ded_clinic else 0.0  # noqa: F821


def _nan_hospital_visit(stream, floor, retain, trend):
    """A 급여 visit's payment of NaN at the hospital tier and 0 at every other."""
    hospital = floor == ded_hospital                                  # noqa: F821
    return float("nan") if stream == "ge_out" and hospital else 0.0


def _nan_rider_visit(stream, floor, retain, trend):
    """A 비급여 visit's payment of NaN and 0 on the 급여 streams."""
    return float("nan") if stream == "np_out" else 0.0


# Each max written value first, max(x, 0.0), so that a NaN in x reaches its check, as
# (the max, the formulas put in place of cells', the S point whose twin reads them, the
# calls that must give the float NaN, and the check that must then fail): every term of
# the residuals a NaN can reach alone, and the discount cap's floor.  A bound written
# first, max(0.0, x), would turn each NaN into 0, and a check that compares its residual
# with no abs, as four do, would pass it (§6.4, *Residuals*).  The annual limits' eleven
# terms read the two aggregates, the three sub-limits, the visit count, the two act
# counters and the per-visit cap at the clinic, at the hospital and on the rider, each
# made NaN in policy year 5 with whatever else reads it zeroed, so that the NaN reaches the
# residual through the one term; the indemnity's reads the covered loss, the
# 본인부담상한제's the 급여 loss incurred, the relativity's shortfall the average
# relativity in a year the cap binds, the corridor's each unit's base, and the cap's floor
# the solved relativity.  The year is the anchor's fifth, the first in which its discount
# cap binds.
_LIMITS = [("check_annual_limits_resid", (5,))]
NAN_MAXES = [
    ("the 급여 aggregate's term", {"claims_ge_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the 비급여 aggregate's term", {"claims_np_main_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the physiotherapy sub-limit's term", {"claims_physio_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the injection sub-limit's term", {"claims_inject_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the MRI sub-limit's term", {"claims_mri_pp": _nan_at_year_5}, _LIMITS,
     "check_annual_limits"),
    ("the visit count's term",
     {"visits_np_eff": _nan_at_year_5, "claims_np_main_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the physiotherapy counter's term",
     {"acts_physio_eff": _nan_at_year_5, "claims_physio_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the injection counter's term",
     {"acts_inject_eff": _nan_at_year_5, "claims_inject_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the clinic's per-visit cap term",
     {"paid_out_per_visit": _nan_clinic_visit, "claims_ge_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the hospital's per-visit cap term",
     {"paid_out_per_visit": _nan_hospital_visit, "claims_ge_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("the rider's per-visit cap term",
     {"paid_out_per_visit": _nan_rider_visit, "claims_np_main_pp": _zero}, _LIMITS,
     "check_annual_limits"),
    ("check_indemnity_resid's max", {"loss_incurred_pp": _nan_loss},
     [("check_indemnity_resid", (1,))], "check_indemnity"),
    ("check_oop_ceiling_resid's max", {"oop_incurred_ge": _nan_at_year_5},
     [("check_oop_ceiling_resid", (5,))], "check_oop_ceiling"),
    ("check_relativity_neutral_resid's shortfall, the cap binding",
     {"reld_avg": _nan_relativity_at_year_5}, [("check_relativity_neutral_resid", (5,))],
     "check_relativity_neutral"),
    ("check_renewal_corridor_resid's 급여 term", {"prem_ge_base": _nan_base_at_year_5},
     [("check_renewal_corridor_resid", (5,))], "check_renewal_corridor"),
    ("check_renewal_corridor_resid's 비급여 term",
     {"prem_np_base": _nan_rider_base_at_year_5}, [("check_renewal_corridor_resid", (5,))],
     "check_renewal_corridor"),
    ("reld_one's floor, max(reld_solved(y), 1 - reld_disc_cap)",
     {"reld_solved": _nan_solved_at_year_5},
     [("reld_one", (5,)), ("reld_avg", (5,)), ("prem_gross_mth", (5,))],
     "check_relativity_neutral"),
]


@pytest.mark.parametrize("bound, formulas, calls, check", NAN_MAXES,
                         ids=[c[0] for c in NAN_MAXES])
def test_a_nan_that_reaches_a_value_first_max_stays_nan(bound, formulas, calls, check):
    """A NaN that reaches a ``max`` written value first stays NaN, and fails its check.

    ``max`` keeps its first argument unless a later one compares larger, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first each would
    turn a NaN into the bound.  ``Medical_KR_S`` writes its residuals' 18 ``max`` terms
    bound first, and four of its checks compare a residual with no ``abs``, so a NaN term
    read as 0 passes them (KRLIB-SEC-PLAN.md §6.4, *Residuals*); this model writes them
    value first (:data:`NAN_MAXES`).  On a model read for the test, on the anchor's twin,
    the cells that feed a ``max`` have their formulas replaced, so that a NaN reaches it
    and through no other term, and every call must give the float NaN, and the check the
    bool False, where the shipped model's is True: the year is the anchor's fifth, the
    first in which its discount cap binds.  A term of the band shares' and the claim
    shape's residuals reads the shares their sums read, so a NaN reaches them through the
    sum whichever way the ``max`` is written, and is held by the residuals' own NaN test.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_max"))
    try:
        p = _row(model, "twin", 1, 0)
        assert p.cells[check]() is True
        assert p.reld_one(5) > p.reld_solved(5), "the cap binds in year 5"
        del p
        _release_all(model)
        for cell, formula in formulas.items():
            model.Projection.cells[cell].formula = formula
        p = _row(model, "twin", 1, 0)
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
        assert p.cells[check]() is False, check
        del p
    finally:
        _release_all(model)
        model.close()


# Inputs the frame accepts that make a residual NaN, as (case, the References, the S point
# whose twin is read, the checks whose residual is then NaN somewhere in its range): the
# expense and commission rates, held rather than refused (HELD_NONFINITE), each NaN in the
# expense split's residual, and, but for the aggregate, which no flow reads, in the cash
# flow statement's, where it reaches every flow on premium or claims.  No input the frame
# accepts reaches the other eight checks' residuals: Data and proj_len() refuse every other
# value not a number.  The default run asks the commission's and the aggregate's, and the
# full grid the other two (KR6).
NAN_INPUTS = [
    ("a NaN commission rate", {"comm_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN maintenance rate", {"expense_maint_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN claim expense rate", {"expense_claim_rate": math.nan}, 1,
     ("check_net_cf", "check_expense_split")),
    ("a NaN expense aggregate", {"expense_total_rate": math.nan}, 1,
     ("check_expense_split",)),
]
NAN_INPUTS_FULL = frozenset({"a NaN maintenance rate", "a NaN claim expense rate"})

# Each check, its residual, and the kind of index it reads its residual at: "t" every month
# of the frame, t = 0 to proj_len() - 1; "y" every policy year from entry_year() to the
# frame's last; and "one" a residual of no argument, read once.
CHECKS = (("check_pols_roll_fwd", "check_pols_roll_fwd_resid", "t"),
          ("check_net_cf", "check_net_cf_resid", "t"),
          ("check_claim_shape", "check_claim_shape_resid", "one"),
          ("check_band_shares", "check_band_shares_resid", "y"),
          ("check_relativity_neutral", "check_relativity_neutral_resid", "y"),
          ("check_renewal_corridor", "check_renewal_corridor_resid", "y"),
          ("check_annual_limits", "check_annual_limits_resid", "y"),
          ("check_indemnity", "check_indemnity_resid", "y"),
          ("check_oop_ceiling", "check_oop_ceiling_resid", "y"),
          ("check_expense_split", "check_expense_split_resid", "one"))
assert [c[0] for c in CHECKS] == list(CHECK_CELLS)


def _check_args(p, kind):
    """The arguments a check of ``kind`` reads its residual at on ``p``
    (:data:`CHECKS`)."""
    if kind == "t":
        return [(t,) for t in range(p.proj_len())]
    if kind == "y":
        return [(y,) for y in range(p.entry_year(), p.policy_year(p.proj_len() - 1) + 1)]
    return [()]


@pytest.mark.parametrize(
    "case, refs, s_point, failing",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in NAN_INPUTS_FULL else ())
     for c in NAN_INPUTS])
def test_no_check_passes_a_residual_that_is_not_a_number(case, refs, s_point, failing):
    """No check passes a residual that is NaN (USLIB-SEC-PLAN.md §7.1, *Precised at M3*,
    item 11; JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance`` over its range, or ``resid <= tolerance`` where
    the residual is a sum of value-first ``max`` terms, and no comparison with NaN holds,
    so a NaN residual fails it.  The inputs the frame accepts that make a residual NaN are
    the expense and commission rates (:data:`NAN_INPUTS`), each set on a model read for the
    test before it computes anything.  On the twin of S's point, each check named there
    finds its residual NaN at some index it reads (:func:`_check_args`) and is the bool
    False; every other check, whose residual the input does not reach, stays the bool True,
    and so does every check on the shipped References.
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
        for check, resid, kind in CHECKS:
            assert q.cells[check]() is True, check
            nan = any(math.isnan(p.cells[resid](*args)) for args in _check_args(p, kind))
            assert nan == (check in failing), (case, check)
            assert p.cells[check]() is (check not in failing), (case, check)
        del p, q
    finally:
        for each in (shipped, model):
            _release_all(each)
            each.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check's range, and 0 at every
    other: one of the formulas a test puts in place of a residual's, each read in the
    Space's namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_year(y):
    """A residual NaN at the first policy year of a check's range, ``entry_year()``, and 0
    at every other."""
    return float("nan") if y == entry_year() else 0.0                # noqa: F821


def _nan_in_the_last_year(y):
    """A residual NaN in the frame's last policy year, ``policy_year(proj_len() - 1)``,
    and 0 elsewhere."""
    return float("nan") if y == policy_year(proj_len() - 1) else 0.0  # noqa: F821


def _nan_once():
    """A residual of no argument, NaN."""
    return float("nan")


# The formulas that make each kind of residual NaN at the first and at the last index of
# its check's range, or at its one value.
NAN_RESIDUALS = {"t": (_nan_at_the_first_month, _nan_in_the_last_month),
                 "y": (_nan_at_the_first_year, _nan_in_the_last_year),
                 "one": (_nan_once,)}


@pytest.mark.parametrize("check, resid, kind", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, kind):
    """Each check returns False where its residual is NaN at one index of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    A check is ``abs(resid) <= tolerance``, or ``resid <= tolerance`` over value-first
    ``max`` terms, over its range, which no NaN passes; but no input the frame accepts
    gives most residuals a NaN, so each residual's formula is replaced, on a model read for
    the test, by one that is NaN at one index and 0 at every other (:data:`NAN_RESIDUALS`):
    the first of the check's own range, ``t = 0`` or the year the books open at,
    ``entry_year()``, then its last, the frame's last month or policy year (the range
    :func:`_check_args`'s); or a residual of no argument NaN.  On every committed point the
    residual is NaN at that index and at no other of the range, and the check is the bool
    False each time, where with its own formula it is True.  A check that asked whether any
    residual was past its tolerance, ``not abs(r) > tol``, would pass NaN, and a loop that
    stopped a month or a year short, or started one late, would pass the index it skips:
    a year range from policy year 1 would read the years before the books, and one from
    the year in force on a point renewing at ``t = 0`` a year it does not price.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        for formula in NAN_RESIDUALS[kind]:
            model.Projection.cells[resid].formula = formula
            for key in point_keys(model):
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, kind)
                index = args[-1] if formula.__name__.startswith("_nan_in_") else args[0]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                del p, shipped
                _release(model, key)
    finally:
        _release_all(model)
        model.close()


# The labels an extract carries in the tests below: the committed points' in reverse, from
# 130 down, so that a label is neither a position plus one nor in the order of the rows.
EXTRACT_LABELS = tuple(range(130, 100, -1))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# ---------------------------------------------------------------------------
# The product's own facts on the committed model


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The anchor cell valued at 65 is in policy year 6, mid-year, at attained
    만나이 45 at ``t = 0``, the year it carries the ledger of, ``policy_year_init()``, and
    the year its books open at, ``entry_year()``, both 6; it has 55 months of cover left
    and is on the books from ``t = 0`` with no new business; its next renewal falls at
    ``t = 7``, policy month 72, and its decline at the end of ``t = 6``.  Valued at 60, on
    its fifth anniversary, it carries year 5's ledger and opens its books at year 6, the
    renewal at ``t = 0``.  The same cell issued 13 months on has nothing in force and
    nothing to do before ``t = 13``, and a frame of 133 months.  In its last covered month
    it has a one-month frame, at whose end every survivor matures, so that nothing is
    carried into ``t = 1``, as S carries nothing into its ``pols_if(120)``.  A timing the
    model does not know is refused rather than answered with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 119)] == [0, 1, 119]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (120, 120)
    assert (twin.entry_year(), twin.policy_year_init()) == (1, 0)
    mid = _row(sec_model, "derived", 1, 65)
    assert (mid.duration_mth(0), mid.policy_year(0), mid.age(0)) == (65, 6, 45)
    assert (mid.policy_year_init(), mid.entry_year()) == (6, 6) and mid.prem_gross_held(6)
    assert (mid.proj_len(), mid.t_entry(), mid.pols_new_biz(0)) == (55, 0, 0.0)
    assert mid.is_active(54) and not mid.is_active(55)
    assert (mid.policy_year(6), mid.policy_year(7)) == (6, 7)
    assert mid.renewal_decline(6) == mid.renewal_decline_rate > 0.0
    assert mid.renewal_decline(7) == 0.0
    assert mid.pols_if(0) == mid.pols_if_init() == mid.policy_count()
    renewing = _row(sec_model, "derived", 1, 60)
    assert (renewing.policy_year_init(), renewing.entry_year()) == (5, 6)
    assert renewing.policy_year(0) == 6
    assert not renewing.prem_gross_held(6) and math.isnan(renewing.prem_gross_mth_init())
    fut = _row(sec_model, "future", 1, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 133)
    assert (fut.entry_year(), fut.policy_year_init()) == (1, 0)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 1, 119)
    assert (last.proj_len(), last.age(0), last.policy_year(0)) == (1, 49, 10)
    bef_nb, aft = _code(last, "BEF_NB"), _code(last, "AFT_DECR")
    assert last.pols_if_at(0, aft) == 0.0 < last.pols_maturity(0)
    assert last.pols_if_at(1, bef_nb) == 0.0 == last.pols_if(1)
    assert last.pols_if_at(2, bef_nb) == 0.0
    _refused(lambda: mid.pols_if_at(0, "BEF_NOTHING"), "invalid timing")
    _refused(lambda: mid.claims(0, "DEATH"), "invalid kind")


def test_the_renewal_and_its_ledger_run_on_the_policy_clock(sec_model):
    """The renewal, its decline, the relativity's deferral and the 무사고 lookback fall on
    policy months and policy years, wherever the frame opens.

    ``Medical_KR_S`` tests ``(t + 1) % 12`` for the decline and reads ``y = t // 12 + 1``,
    which are the policy's only on a point issued at ``t = 0``.  On the anchor issued 13
    months on, the decline falls at the end of ``t = 24``, its twelfth policy month, and not
    at ``t = 11`` or ``t = 23``, the valuation year's; its premium is level through its
    first policy year, ``t = 13 .. 24``, and renews at ``t = 25``; it earns no 무사고 할인 in its
    first two policy years and some from its third, from ``t = 37``; and its relativity runs
    from its fourth, ``reld_start_year``, from ``t = 49``, not from the valuation date's
    fourth year.  On the anchor valued at 65, the year under way's office premium is level
    to ``t = 6`` and renews at ``t = 7``, policy month 72, from the bases the row carries.
    """
    fut = _row(sec_model, "future", 1, -13)
    declines = [t for t in range(fut.proj_len()) if fut.renewal_decline(t) > 0.0]
    assert declines[:3] == [24, 36, 48] and 11 not in declines and 23 not in declines
    per_policy = [fut.premiums(t) / fut.pols_if(t) for t in range(13, 26)]
    assert len(set(per_policy[:12])) == 1 and per_policy[12] != per_policy[11]
    assert [fut.noclaim_share(fut.policy_year(t)) > 0.0 for t in (36, 37)] == [False, True]
    assert [fut.reld_active(fut.policy_year(t)) for t in (48, 49)] == [False, True]
    assert fut.policy_year(49) == fut.reld_start_year == 4.0
    mid = _row(sec_model, "derived", 1, 65)
    gross = mid.prem_gross_mth_init()
    assert all(mid.premiums(t) == pytest.approx(gross * mid.pols_if(t), rel=1e-15)
               for t in range(7))
    renewed = mid.prem_gross_mth(7)
    assert renewed != gross
    assert mid.premiums(7) == pytest.approx(renewed * mid.pols_if(7), rel=1e-15)
    assert mid.prem_ge_base(7) == pytest.approx(
        mid.prem_ge_base_init() * (1.0 + mid.age_load) * (1.0 + mid.basis_incr_ge(7)),
        rel=1e-15)


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, man nai {p.age(0)}, "
            f"{p.pols_if(0):.6f} in force")


HEADER = ("Medical_KR_SEC - silson uiryo boheom (4th-generation indemnity medical), KRW, "
          "monthly grid, man nai, t = 0 the valuation date")
COVERS = ("annual limit 50,000,000 KRW per bojang jongmok, per-visit cap 200,000 KRW, "
          "bigeubyeo rider, 3-dae bigeubyeo")
ANCHOR = (f"M40 (man nai), inside National Health Insurance, {COVERS}, yoyul sangdaedo "
          f"(relativity), musago halin (no-claim discount)")
OUTSIDE = (f"M35 (man nai), outside National Health Insurance (40 pct reimbursement), "
           f"{COVERS}, yoyul sangdaedo (relativity), musago halin (no-claim discount)")


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, every point projects what the
    committed table projects, in ``result_cf``, ``result_pols`` and ``result_prem``, to
    1e-12, and ``run_sec.py``, run beside that extract, prints the point without saying
    where it came from.  On every shipped row in force ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth", "source_refs")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key in zip(point_keys(model), point_keys(sec_model)):
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in ("result_cf", "result_pols", "result_prem"):
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            del mine, base
            _release(model, key)
    finally:
        _release_all(model)
        model.close()
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "KR-MED-0001-M65"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 1, 65).pols_if(0)
    assert out.splitlines()[:3] == [
        HEADER,
        f"model point {label}: KR-MED-0001-M65 - {ANCHOR}",
        f"at the valuation date: in force 65 months: policy year 6, man nai 45, "
        f"{count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "KR-MED-0001-M119"][0]
    moved = _then(_set("duration_mth", [last], 121))(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 121 is at or past the end of cover, "
                 f"policy month 120")
    finally:
        _release_all(model)
        model.close()


# The columns no cell or check reads (JPLIB-SEC-PLAN.md §4, *Decided at the review of the
# Close's first part*, its first item: a column nothing reads is accepted, and the page
# names it).  ``Data`` refuses by name a table without any column a formula or a check
# reads, as the malformed cases hold, and accepts one without any other; and the page says
# which of those it names ``run_sec.py``'s report reads.

# The count words that number a page's list, "five" before five names, "the three" before
# the generator's three.
COUNT_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
               "eight": 8, "nine": 9}

# The words before the generator's columns in a page's list, which its sentences on
# run_sec.py's report then call "them", "those three" or "the first three of those".
GENERATOR_WORDS = "that record where the generator took each shipped row from"


def _page_paragraph():
    """``model-sec.md``'s paragraph that opens "The model reads every column", its lines
    joined."""
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    (paragraph,) = [p for p in page.split("\n\n")
                    if p.startswith("The model reads every column")]
    return " ".join(paragraph.split())


def _page_lists():
    """Each "every column" of the paragraph, as ``(file, list)``: the file named after it,
    or :data:`TABLE` where it names none, and the text between the "but" that follows it
    and the next colon, empty where no "but" follows."""
    return [(found.group(1) or TABLE, found.group(2) or "")
            for found in re.finditer(r"every column(?: of `([^`]+)`)?(?: but ([^:]*):)?",
                                     _page_paragraph())]


def _page_unread():
    """The columns ``model-sec.md`` names as read by no cell or check, ``{file: [column]}``,
    each list's names in backticks, in the page's order (:func:`_page_lists`)."""
    return {file: re.findall(r"`([^`]+)`", listed) for file, listed in _page_lists()}


def _page_miscounts():
    """Each count word of a list that does not number the names after it there, as
    ``(file, word, names)``."""
    wrong = []
    for file, listed in _page_lists():
        for word in re.finditer(r"\b(" + "|".join(COUNT_WORDS) + r")\b", listed):
            names = re.findall(r"`([^`]+)`", listed[word.end():])
            if len(names) != COUNT_WORDS[word.group(1)]:
                wrong.append((file, word.group(1), names))
    return wrong


def _page_report(listed):
    """What the paragraph says ``run_sec.py``'s report does with each of ``listed``:
    ``(origin, names, not read, needed)``.

    Each clause of it, a full stop or a semicolon ending one, may say one of three things.
    That the report reads "them", "those three" or "the first three of those" "where the
    table has" a column, ``needed``: so many of the generator's columns, the names after
    :data:`GENERATOR_WORDS` in a list, from the first, ``origin``.  That the report names
    each point by a column: the listed columns it names, ``names``.  Or that the report
    "does not read" them, or "nor does the report": the listed columns it names.
    """
    generator = []
    for _, text in _page_lists():
        if GENERATOR_WORDS in text:
            generator = re.findall(r"`([^`]+)`", text.split(GENERATOR_WORDS, 1)[1])
    origin, names, unread, needed = [], [], [], None
    for clause in re.split(r"(?<=\.) |; ", _page_paragraph()):
        named = [column for column in re.findall(r"`([^`]+)`", clause) if column in listed]
        said = re.search(r"report reads (them|those (\w+)|the first (\w+) of those) "
                         r"where the table has `([^`]+)`", clause)
        if said is not None:
            count = said.group(2) or said.group(3)
            origin += generator[:COUNT_WORDS[count] if count else len(generator)]
            needed = said.group(4)
        elif "report names each point by" in clause:
            names += named
        elif "does not read" in clause or "nor does the report" in clause:
            unread += named
    return origin, names, unread, needed


def _named_in(source, columns):
    """Which of ``columns`` the Python ``source`` names as a string constant, sorted."""
    tree = ast.parse(textwrap.dedent(source))
    return sorted({node.value for node in ast.walk(tree)
                   if isinstance(node, ast.Constant) and isinstance(node.value, str)
                   and node.value in columns})


def _formulas_naming(model, columns):
    """``{"Space.cells": [column]}``: each formula of ``model`` that names one of
    ``columns`` as a string constant (:func:`_named_in`), every cells' of every space, the
    checks among them, and each space's own."""
    found, spaces = {}, list(model.spaces.values())
    while spaces:
        space = spaces.pop()
        spaces += space.spaces.values()
        formulas = {name: cells.formula for name, cells in space.cells.items()}
        formulas["its formula"] = space.formula
        for name, formula in formulas.items():
            named = [] if formula is None else _named_in(formula.source, columns)
            if named:
                found[f"{space.name}.{name}"] = named
    return found


def _columns(table):
    """A table's columns as its file holds them, a named index first."""
    return [*(name for name in table.index.names if name is not None), *table.columns]


def _refused_without(file, committed, cases):
    """The columns of ``file`` that ``cases`` hold a table refused without, by name.

    A case holds one where its message is that the file has no such column, the file
    named by ``{file}`` or by its own name; its edit, applied to the ``committed`` file,
    must take out that column and no other; and no column is held twice.
    """
    refused = []
    for case, edit, message in cases:
        found = re.fullmatch(r"(?:\{file\}|" + re.escape(file) + r") has no (\w+) column",
                             message)
        if found is not None:
            gone = set(_columns(committed)) - set(_columns(edit(committed.copy())))
            assert gone == {found.group(1)}, (case, gone)
            refused.append(found.group(1))
    assert len(refused) == len(set(refused)), refused
    return refused


def _page_folder(tmp_path, table, drop):
    """A copy of the product directory whose model point table is the committed one
    without the columns ``drop`` names, ``run_sec.py`` beside the model; its SEC folder."""
    folder = _sec_inputs(tmp_path, table.drop(columns=drop))
    shutil.copy(model_path(SEC).parent / "run_sec.py", folder.parent / "run_sec.py")
    return folder


@pytest.mark.parametrize("grid", GRIDS)
def test_the_page_names_every_column_no_cell_or_check_reads(tmp_path, grid):
    """``model-sec.md`` names each column of the model's own table that no cell or check
    reads, and no other, and says truly which of them ``run_sec.py``'s report reads.

    The columns ``Data`` accepts a table without are its committed columns less those
    :data:`MALFORMED` holds it refused without, by name, each case's edit taking its column
    out of the committed file.  They are the columns the page names, in the file's order,
    and each count word of a list numbers the names after it there.  No formula of the
    model, the checks' among them, names one of them as a string constant, and
    ``run_sec.py`` names, of them, those the page says its report reads and no other, the
    page saying of each once whether the report reads it.  Read on the committed table
    without every column the page names, the model answers every ``Data`` cell that takes
    no argument and projects its first point in force.

    The full grid, on that table, projects every committed point with its checks, each
    passing, and runs ``run_sec.py`` as the page says it runs: on the table without every
    column the page names but those the report names a point by, for the first point in
    force and ``--block``, which it prints without saying where a row came from; on the
    table without every column the page names, meeting ``KeyError`` where the report names
    a point by one; and on the committed table without each column the report reads, alone,
    meeting ``KeyError`` naming it, but for the column the report reads the generator's
    others only where the table has, without which the point prints without saying where
    its row came from.
    """
    committed = _committed()
    refused = _refused_without(TABLE, committed, MALFORMED)
    unread = [column for column in _columns(committed) if column not in refused]
    assert _page_unread() == {TABLE: unread}, (_page_unread(), unread)
    assert _page_miscounts() == [], _page_miscounts()
    origin, names, not_read, needed = _page_report(unread)
    assert sorted(origin + names + not_read) == sorted(unread), (origin, names, not_read)
    runner = (model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8")
    assert _named_in(runner, unread) == sorted(origin + names), _named_in(runner, unread)
    model = mx.read_model(_page_folder(tmp_path / "unread", committed, unread),
                          name=_name("unread"))
    try:
        assert _formulas_naming(model, unread) == {}
        for cell in model.Data.cells.values():
            if not cell.parameters:
                cell()
        table = model.Data.model_point_table()
        first = table.index[table["duration_mth"] > 0][0]
        if grid == "core":
            _point(model, first).result_cf()
        else:
            for key, label in zip(point_keys(model), table.index):
                found = sweep(projection(model, key))
                failed = [name for name, value in found.items()
                          if name.startswith("check_") and value is not True]
                assert not failed, (label, failed)
                _release(model, key)
    finally:
        _release_all(model)
        model.close()
    if grid == "core":
        return
    runs = [("named", [column for column in unread if column not in names],
             (str(first), "--block"), None)]
    if names:
        runs.append(("unread", unread, (str(first), "--block"), names))
    for column in origin + names:
        runs.append((column, [column], (str(first),),
                     None if column == needed else [column]))
    for tag, drop, modes, missing in runs:
        script = _page_folder(tmp_path / tag, committed, drop).parent / "run_sec.py"
        for mode in modes:
            done = _run_sec(script, mode, check=False)
            said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
            if missing is None:
                assert done.returncode == 0, (tag, mode, said)
                head = done.stdout.decode(errors="replace").splitlines()[1]
                assert "(S's " not in head, (tag, mode, head)
            else:
                assert done.returncode != 0, (tag, mode)
                assert said[0] in [f"KeyError: '{c}'" for c in missing], (tag, mode, said)


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page: the product
    romanized "silson uiryo boheom", the two units "geubyeo" and "bigeubyeo", the age basis
    "man nai", amounts in KRW, as ``run.py`` prints ``Medical_KR_S``.  The numbers are the
    model's.  The anchor cell, the runner's default, with its lines at the valuation date,
    each asserted whole, so that a longer number cannot pass for the one asserted, and its
    first twelve rows of cash flows and counts, and its renewal ledger.  Point 10, the cell
    outside 국민건강보험; point 17, the anchor restated in force at S's month 65, with its
    office premium carried; point 16, at its fifth anniversary, renewed at ``t = 0``; and
    point 27, to be issued 13 months on: each with the lines that say where its row came
    from and where it stands, which only the committed table's generator columns can say.
    And the block: a line for each of the 30 points, in table order, its first twelve rows,
    which must be the committed points' frames summed row by row, as this test sums them,
    and those frames summed into projection years, each year's count the one in force in
    its first month.  Nothing else runs the runner on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    assert out.splitlines()[:4] == [
        HEADER,
        f"model point 1: KR-MED-0001 (S's KR-MED-0001) - {ANCHOR}",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 120 months from the valuation date (t = 0..119); cover ends at policy "
        "month 120"]
    anchor = _row(sec_model, "twin", 1, 0)
    assert anchor.result_cf().head(12).round(2).to_string() in out
    assert anchor.result_pols().head(12).round(6).to_string() in out
    assert anchor.result_prem().round(6).to_string() in out
    mid, renewed = _row(sec_model, "derived", 1, 65), _row(sec_model, "derived", 1, 60)
    for point_id, lines in (
            ("10", [HEADER, f"model point 10: KR-MED-0010 (S's KR-MED-0010) - {OUTSIDE}",
                    "at the valuation date: issued at the valuation date, t = 0"]),
            ("17", [HEADER,
                    f"model point 17: KR-MED-0001-M65 (S's KR-MED-0001 at its month 65) - "
                    f"{ANCHOR}",
                    f"at the valuation date: {_standing(mid)}",
                    "proj_len = 55 months from the valuation date (t = 0..54); cover ends "
                    "at policy month 120",
                    f"premium at t = 0: {mid.prem_gross_mth_init():,.2f} KRW/month, the "
                    f"year under way's, carried"]),
            ("16", [HEADER,
                    f"model point 16: KR-MED-0001-M60 (S's KR-MED-0001 at its month 60) - "
                    f"{ANCHOR}",
                    f"at the valuation date: {_standing(renewed)}",
                    "proj_len = 60 months from the valuation date (t = 0..59); cover ends "
                    "at policy month 120",
                    f"premium at t = 0: {renewed.prem_gross_mth(6):,.2f} KRW/month, "
                    f"renewed at t = 0 at the valuation date's References"]),
            ("27", [HEADER,
                    f"model point 27: KR-MED-0001-F13 (S's KR-MED-0001, issued 13 months "
                    f"on) - {ANCHOR}",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"])):
        assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [projection(sec_model, key) for key in point_keys(sec_model)]
    assert out.splitlines()[:len(points) + 2] == [
        HEADER, "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<16} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", [block.at[12 * (y - 1), "pols_if"] for y in annual.index])
    assert annual.head(12).round(2).to_string() in out


# run_sec.py run as though it sat at /m/products/indemnity_medical, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/indemnity_medical/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_a_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` stops, saying it cannot build, outside a library, and at
    stage ``"E"`` inside one, saying the model has no ``sample_sec.py``.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (KRLIB-SEC-PLAN.md §6.1, *Record — M1*), so that the C step changes nothing in it.
    ``--cython`` builds with the ``build_sec_cy.py`` the library carries at its root,
    beside ``products/``, so that lifelib and every ``lifelib.create()`` copy of the library
    build as the source repository does; at stage ``"E"`` the tool stops there, the model
    having no ``sample_sec.py`` until its C step brings one, and the runner exits nonzero,
    naming the tool.  A product directory taken out of its library has no tool above it,
    wherever it is put: beside a copy of the model and its inputs, and in a ``products/``
    folder whose parent carries no tool.  Each must exit nonzero having printed nothing,
    and say why.  None needs modelx-cython, since none gets as far as building.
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
    outside the parentheses of the column, ``oop_incurred_ge`` of ``oop_incurred_ge(y)``.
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


# What only Medical_KR_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month, the policy year read off t; and its cells' months named as
# policy months t.
STALE = re.compile(r"~\.Medical_KR_S\.|``t`` counts \*\*policy months\*\*"
                   r"|``t = 0`` is the first policy month|``t`` is the policy month"
                   r"|policy month t\b|= t // 12 \+ 1``|``t == 0``")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``KRLIB_REQUIRE_DOCUTILS=1``; the column check in the docstrings' test runs
    everywhere.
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


# ---------------------------------------------------------------------------
# Beside S: T6, result_pols, the committed rows, K14's history tests and the cost trend's
# clock.  Every test that reads S as shipped, swept, is in this class, whose fixture it
# is, so that S is closed as it ends (s_model).

# The S point and month restated by the count-issued test: the anchor cell mid-year 6,
# committed point 17, every state column but the rated claim held.
ISSUED_TWICE = (1, 65)

# The rows of the two-clocks test, as (S point, month), each restated from S re-based to
# its own valuation date's year, and the variant it adds: the anchor at 13, a year and a
# month on; the top-decile cell mid-year 3, its truncation binding; the anchor on its
# fifth anniversary, 48, its renewal at t = 0; the anchor mid-year 6; the cell outside
# 국민건강보험 at 61, its rider's re-rate clipped above at 25%; and the anchor with its
# trend multiplier at -4, mid-year 3, its rider's re-rate clipped below at -25%
# (KRLIB-SEC-PLAN.md §6.4, *Splice months*, variant 105).
CLOCK_ROWS = ((1, 13), (8, 30), (1, 48), (1, 66), (10, 61), (11, 30))
CLOCK_VARIANT = {11: (1, {"policy_id": "KR-MED-9105", "trend_mult": -4.0})}


def _trend_from(base):
    """The trend formulas of ``Medical_KR_S`` re-based to a valuation date's policy year,
    ``trend_year0``, a Reference the test sets: ``(1 + g k)^(y - trend_year0)`` in place of
    S's ``(1 + g k)^(y - 1)``, each read in the Space's namespace.  ``base`` names the
    trend's Reference."""
    if base == "med_trend_ge":
        def trend_ge(y):
            return (1.0 + med_trend_ge * trend_mult()) ** (y - trend_year0)  # noqa: F821
        return trend_ge

    def trend_np(y):
        return (1.0 + med_trend_np * trend_mult()) ** (y - trend_year0)      # noqa: F821
    return trend_np


def _rebased_s(tmp_path, year0):
    """Medical_KR_S on its table with :data:`CLOCK_VARIANT` appended, its cost trends
    re-based to policy year ``year0`` (:func:`_trend_from`), read from a copy of S's
    inputs; the caller closes it."""
    table = _s_table()
    rows = [table]
    for point_id, (base, changes) in CLOCK_VARIANT.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN),
                                  model_points=pd.concat(rows)), name=_name("rebased_s"))
    s.Projection.trend_year0 = year0
    for base, cell in (("med_trend_ge", "trend_ge"), ("med_trend_np", "trend_np")):
        s.Projection.cells[cell].formula = _trend_from(base)
    return s


class TestBesideS:
    """``result_pols``, the committed rows against S, K14's history tests, the cost trend's
    clock and T6: the tests that read ``s_model``.  T6 runs last, since it reads the K14
    rows under their References, which drops S's swept points (:func:`_spec`)."""

    def test_the_generator_counts_as_s_counts(self, s_model, tmp_path):
        """Generated from S counting 2 policies issued on a point, the count is twice S's
        at 1, and the renewal ledger the same.

        S counts 1.0 issued on every shipped point, so a generator that wrote a count read
        per policy, or a base, a share, a rated claim or an office premium scaled by the
        count, would match every committed row.  Here S's point of :data:`ISSUED_TWICE`
        counts 2.0 issued, in a copy of S's table, and its row restated at the same month
        is generated from it and from the committed S: its ``policy_count`` is twice the
        committed S's, and every opening-state column the same, bit for bit, a count of 2
        scaling S's numbers exactly.
        """
        point, month = ISSUED_TWICE
        table = _s_table().loc[[point]].assign(pols_if_init=2.0)
        twice = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                              name=_name("issued_twice"))
        try:
            rows = {}
            for key, s in (("one", s_model), ("two", twice)):
                built, _ = build_sec_table(_spec(((point, month),)), s)
                rows[key] = built[built["source_mth"] == month].iloc[0]
        finally:
            _release_all(twice)
            twice.close()
        one, two = rows["one"], rows["two"]
        assert two["policy_count"] == 2.0 * one["policy_count"]
        held = [c for c in STATE if not pd.isna(one[c])]
        assert held == [c for c in STATE if c != "claims_np_rated_init"], held
        for column in STATE:
            assert (two[column] == one[column]) or (pd.isna(two[column])
                                                    and pd.isna(one[column])), column
        assert one["prem_gross_mth_init"] == _point(s_model, point).prem_gross_mth(6)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the
        spec's exempt), so it is compared here, on every twin, issued at the valuation
        date.  Every column S's report has agrees, to 1e-9 with no absolute floor, frames
        ending together, and ``pols_new_biz`` holds the count in the issue month and 0 in
        every other.  The counts and rates read no cost trend, so the shipped assumptions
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
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of
        itself, so each committed row is compared with its S point frame by frame and cell
        by cell, at the shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item
        11): the sixteen derived rows from their months, every cell but those the cost
        trend moves (:func:`_continues_s`), which the two-clocks test holds; and the two
        rows issued later from S's issue month, every cell, the trend's among them, their
        first year being at the tables' level on either clock.  All to 1e-9 relative with
        no absolute floor but on the residuals.  The K14 rows are read from S under
        References of their own, and their tests hold them.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, seen = [], {"derived": 0, "future": 0}
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            if kind == "twin" or not pd.isna(table.at[point_id, "source_refs"]):
                continue
            month = int(table.at[point_id, "source_mth"])
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            s_proj, sec_proj = _point(s_model, s_point), _point(sec_model, point_id)
            if kind == "derived":
                lines = _continues_s(s_proj, sec_proj, month)
            else:
                lines = _compare(s_proj, sec_proj, month, FUTURE_EXEMPT)
            found += [f"point {point_id}: {line}" for line in lines]
            seen[kind] += 1
        assert seen == {"derived": 16, "future": 2}, seen
        assert not found, found[:20]

    # ---------------------------------------------------------------------------
    # K14 -- history, read and not recomputed

    def test_the_renewal_ledger_is_read_from_the_model_point(self, sec_model, s_model):
        """The renewal ledger of the year in force is history, read and not recomputed
        (UKLIB-SEC-PLAN.md K14; KRLIB-SEC-PLAN.md §6.4, *E — the opening state*).

        ``Medical_KR_S`` rebuilds every year's bases, band mix, 무사고 share and office
        premium from the issue premium and today's tables and References, so a model that
        dropped the columns and did the same would pass the splice, since S and the splice
        recompute alike.  But each was set at a renewal, at the References then in force.
        So the K14 rows, read from S run at a 15% 비급여 trend, a 3% 급여 trend and a 6% age
        loading (:data:`K14_REFS`), are projected at the shipped References, the figures
        worked by hand:

        * the anchor mid-year 6, at 66: its bases, 21.3% and 49.9% above S's, its band
          mix, bands 4 and 5 at 0.008 and 0.010 against S's 0.015 and 0.003, and its
          office premium, 25,537.61 won against S's 18,059.36, 41.4% higher, are the
          columns', and every month of the year under way, ``t = 0 .. 5``, collects the
          column's premium and pays the commission and the maintenance expense on it,
          each reader of the column held (KRLIB-SEC-PLAN.md §4, *Settled by Term's E
          step*), and the ledger reports it; the renewal into year 7 re-rates the
          columns' bases at today's age loading and clipped trend, ``x 1.04 x 1.01`` and
          ``x 1.04 x 1.081``;
        * the anchor on its fifth anniversary, at 48: the renewal at ``t = 0`` re-rates the
          columns' bases at today's References, ``x 1.04 x 1.01``, and draws its band mix
          from the rated claim of the year just closed, 80,441.86 won against S's
          67,434.77, so the year renewed costs 20,198.41 won a month against S's 16,426.46,
          22.96% more (§6.4).
        """
        table = sec_model.Data.model_point_table()
        mid = _point(sec_model, _k14_label(table, 1, 66))
        s = _point(s_model, 1)
        assert mid.prem_ge_base(6) == mid.prem_ge_base_init()
        assert mid.prem_np_base(6) == mid.prem_np_base_init()
        above = (mid.prem_ge_base(6) / s.prem_ge_base(6) - 1.0,
                 mid.prem_np_base(6) / s.prem_np_base(6) - 1.0)
        assert above == pytest.approx((0.2132, 0.4987), abs=5e-5)
        bands = [mid.band_share(6, b) for b in range(1, 6)]
        assert bands == [mid.cells[f"band_share_{b}_init"]() for b in range(1, 6)]
        assert bands[3:] == pytest.approx([0.008, 0.010], abs=1e-15)
        assert [s.band_share(6, b) for b in (4, 5)] == pytest.approx([0.015, 0.003],
                                                                    abs=1e-15)
        assert mid.noclaim_share(6) == mid.noclaim_share_init()
        assert mid.prem_gross_mth(6) == mid.prem_gross_mth_init() == pytest.approx(
            25537.61, abs=0.005)
        assert s.prem_gross_mth(6) == pytest.approx(18059.36, abs=0.005)
        for t in range(6):
            assert mid.premiums(t) == pytest.approx(
                mid.prem_gross_mth_init() * mid.pols_if(t), rel=1e-15), t
            assert mid.commissions(t) == mid.comm_rate * mid.premiums(t), t
            assert mid.expenses(t) == mid.expense_maint_rate * mid.premiums(t), t
        assert mid.result_prem().at[6, "prem_gross_mth"] == mid.prem_gross_mth_init()
        assert mid.prem_ge_base(7) == pytest.approx(
            mid.prem_ge_base_init() * 1.04 * 1.01, rel=1e-15)
        assert mid.prem_np_base(7) == pytest.approx(
            mid.prem_np_base_init() * 1.04 * 1.081, rel=1e-15)
        renewed = _point(sec_model, _k14_label(table, 1, 48))
        assert renewed.prem_ge_base(5) == pytest.approx(
            renewed.prem_ge_base_init() * 1.04 * 1.01, rel=1e-15)
        assert renewed.claims_np_rated_pp(4) == renewed.claims_np_rated_init()
        assert renewed.claims_np_rated_init() == pytest.approx(80441.86, abs=0.005)
        assert s.claims_np_rated_pp(4) == pytest.approx(67434.77, abs=0.005)
        drawn = [sum(renewed.shape_share(k) for k in renewed.shape_buckets()
                     if renewed.band_of(renewed.shape_rel(k)
                                        * renewed.claims_np_rated_init()) == b)
                 for b in range(1, 6)]
        assert [renewed.band_share(5, b) for b in range(1, 6)] == drawn
        assert renewed.prem_gross_mth(5) == pytest.approx(20198.41, abs=0.005)
        assert s.prem_gross_mth(5) == pytest.approx(16426.46, abs=0.005)
        assert renewed.prem_gross_mth(5) / s.prem_gross_mth(5) - 1.0 == pytest.approx(
            0.2296, abs=5e-5)

    # Each Reference the history test moves at the valuation date, which the year under way
    # must not read and the year renewed after it must: the 무사고 할인; the discount cap,
    # at 1%, which binds on the next renewal's mix at the valuation date's cost level, where
    # the shipped 5% does not; band 2's relativity, the one band every year's mix holds
    # beside the no-claim mass; the age loading; and the 비급여 trend.
    MOVED = (("noclaim_disc", 0.05), ("reld_disc_cap", 0.01), ("reld_r2", 1.5),
             ("age_load", 0.10), ("med_trend_np", 0.15))

    @pytest.mark.parametrize("ref, value", MOVED, ids=[m[0] for m in MOVED])
    def test_a_reference_moved_at_the_valuation_date_reprices_no_renewal_already_made(
            self, sec_model, ref, value):
        """A Reference moved at the valuation date reprices the renewals from it on alone
        (K14; KRLIB-SEC-PLAN.md §6.4, *Decided* 2).

        The year under way on the anchor valued at 65 was renewed before the valuation
        date, at the References then in force, and its office premium is the column's.  So
        with :data:`MOVED`'s Reference moved at the valuation date, every month of it,
        ``t = 0 .. 6``, still collects the column's premium, and its bases, its band mix and
        its 무사고 share are the columns', where ``Medical_KR_S``'s form, recomputing the
        year from the carried ledger at today's References, would reprice it: by 2.8% for a
        무사고 할인 of 5% (§6.4).  The renewal into year 7, at ``t = 7``, is made at the
        moved value, and so differs from the shipped model's.
        """
        model = mx.read_model(model_path(SEC), name=_name("moved"))
        try:
            setattr(model.Projection, ref, value)
            label = _label(sec_model.Data.model_point_table(), "derived", 1, 65)
            p, q = _point(model, label), _point(sec_model, label)
            assert p.prem_gross_mth(6) == p.prem_gross_mth_init() == q.prem_gross_mth(6)
            for t in range(7):
                assert p.premiums(t) == q.premiums(t), t
            for cell in ("prem_ge_base", "prem_np_base", "noclaim_share"):
                assert p.cells[cell](6) == q.cells[cell](6), cell
            assert [p.band_share(6, b) for b in range(1, 6)] == [
                q.band_share(6, b) for b in range(1, 6)]
            assert p.prem_gross_mth(7) != q.prem_gross_mth(7)
            if ref == "noclaim_disc":
                recomputed = ((p.prem_ge_base(6) + p.prem_np_base(6) * p.reld_avg(6))
                              * (1.0 - value * p.noclaim_share(6)))
                assert recomputed / p.prem_gross_mth(6) - 1.0 == pytest.approx(0.0281,
                                                                              abs=5e-5)
            del p, q
        finally:
            _release_all(model)
            model.close()

    def test_a_renewal_at_the_valuation_date_is_made_at_today_s_references(self, sec_model,
                                                                          s_model):
        """A renewal in the valuation month is the projection's first event (D6).

        The anchor valued at 60, its fifth anniversary: the opening state is measured
        before any month-0 event, and the renewal is one, made at today's References, as on
        a point issued then (USLIB-SEC-PLAN.md D6, precised at its M7;
        UKLIB-SEC-PLAN.md §6.1, *Record — the anniversary at the valuation date*).  So its
        count is S's at month 60, after the decline of month 59; it carries no office
        premium, year 5's ledger instead, and the rated claim of year 5, S's; and at the
        shipped References the year it renews into is S's year 6, its bases, band mix and
        office premium S's to the bit.  With the 무사고 할인 moved to 5% at the valuation
        date, the year renewed at ``t = 0`` is priced at it, where the point valued at 65,
        mid-year 6, keeps the column's premium; and with the rated claim of the year just
        closed written 0, every contract renews into 1단계.
        """
        p, s = _row(sec_model, "derived", 1, 60), _point(s_model, 1)
        assert p.policy_count() == s.pols_if(60)
        assert math.isnan(p.prem_gross_mth_init()) and not p.prem_gross_held(6)
        assert p.claims_np_rated_init() == s.claims_np_rated_pp(5)
        assert p.claims_np_rated_pp(5) == p.claims_np_rated_init()
        for cell in ("prem_ge_base", "prem_np_base", "noclaim_share", "reld_avg",
                     "prem_gross_mth"):
            assert p.cells[cell](6) == s.cells[cell](6), cell
        assert [p.band_share(6, b) for b in range(1, 6)] == [
            s.band_share(6, b) for b in range(1, 6)]
        label = _label(sec_model.Data.model_point_table(), "derived", 1, 60)
        model = mx.read_model(model_path(SEC), name=_name("renewal"))
        try:
            model.Projection.noclaim_disc = 0.05
            q = _point(model, label)
            assert q.prem_gross_mth(6) == pytest.approx(
                (q.prem_ge_base(6) + q.prem_np_base(6) * q.reld_avg(6))
                * (1.0 - 0.05 * q.noclaim_share(6)), rel=1e-15)
            assert q.prem_gross_mth(6) > p.prem_gross_mth(6)
            del q
        finally:
            _release_all(model)
            model.close()

    def test_the_rated_claim_of_the_year_closed_is_read_from_the_model_point(
            self, sec_model, tmp_path):
        """The renewal at ``t = 0`` draws its band mix from the rated claim the point
        carries, and a year under way expects its own from the tables (K14; §6.4).

        The band mix of a renewal is memoryless: it is drawn from the rated 비급여 claim of
        the year before alone.  On an anniversary that year closed before the valuation
        date, and its claim is history, read from the column, where ``Medical_KR_S``
        expects it from today's tables.  On the anchor valued at 60, the column written 0,
        a year with no rated claim, every contract renews into 1단계: band 1's share is 1,
        the 무사고 share of year 6 is year 5's band 1 alone, and the renewed premium moves,
        2.2 to 13.9% across §6.4's rows.  On the anchor valued at 65, mid-year, the column
        is blank and no formula reads it: the claim of the year under way, from which the
        renewal into year 7 draws its mix, is expected from the tables, at the valuation
        date's cost level.
        """
        label = _label(_committed(), "derived", 1, 60)
        model = _read_edited(tmp_path, _set("claims_np_rated_init", [label], 0.0))
        try:
            p, q = _point(model, label), _point(sec_model, label)
            assert p.claims_np_rated_pp(5) == 0.0
            assert [p.band_share(6, b) for b in range(1, 6)] == [1.0, 0.0, 0.0, 0.0, 0.0]
            assert p.noclaim_share(6) == p.band_share_1_init()
            assert p.prem_ge_base(6) == q.prem_ge_base(6)
            assert p.prem_gross_mth(6) != q.prem_gross_mth(6)
            del p, q
        finally:
            _release_all(model)
            model.close()
        mid = _row(sec_model, "derived", 1, 65)
        assert math.isnan(mid.claims_np_rated_init())
        assert mid.claims_np_rated_pp(6) == pytest.approx(
            (1.0 - mid.reld_exempt_share) * mid.claims_np_pp(6), rel=1e-15)
        assert mid.trend_np(6) == 1.0

    def test_the_noclaim_share_of_the_year_under_way_is_read_from_the_model_point(
            self, sec_model, s_model, tmp_path):
        """The 무사고 share of the year under way is the point's, read and not recomputed
        (K14; KRLIB-SEC-PLAN.md §4, *Settled by Term's E step*: each reader of a history
        column held by a K14 test).

        ``Medical_KR_S`` rebuilds each year's share from the two years' band-1 shares, the
        no-claim mass of its claim-shape table, which no Reference moves, so the column on
        every committed row is the share ``Medical_KR_S`` gives, 0.531458 from year 3, and
        a model that rebuilt it would pass every test that reads it as written.  Written
        0.3 on the anchor valued at 65, mid-year 6, the year under way reports 0.3 in
        ``result_prem``, where ``Medical_KR_S``'s year 6 holds 0.531458; its office premium
        is the column's, fixed at the renewal that opened the year, which no share moves;
        and the next year's share is drawn from the band-1 shares, the column's year 6 and
        year 7's, as ``Medical_KR_S`` draws it, unmoved.
        """
        label = _label(_committed(), "derived", 1, 65)
        model = _read_edited(tmp_path, _set("noclaim_share_init", [label], 0.3))
        try:
            p, q = _point(model, label), _point(sec_model, label)
            assert p.noclaim_share(6) == 0.3 == p.result_prem().at[6, "noclaim_share"]
            assert q.noclaim_share(6) == _point(s_model, 1).noclaim_share(6) != 0.3
            assert p.prem_gross_mth(6) == q.prem_gross_mth(6) == p.prem_gross_mth_init()
            assert p.noclaim_share(7) == q.noclaim_share(7) == (
                p.band_share_1_init() * p.band_share(7, 1))
            del p, q
        finally:
            _release_all(model)
            model.close()

    # ---------------------------------------------------------------------------
    # The cost trend's clock

    def test_the_cost_trend_runs_on_the_valuation_clock(self, sec_model, s_model,
                                                        tmp_path):
        """The tables are the valuation date's cost level, for every point alike (D7;
        KRLIB-SEC-PLAN.md §6.4, *Decided* 1).

        ``trend_ge(y)`` and ``trend_np(y)`` are ``(1 + g k)^(y - entry_year())`` on every
        committed point and in every year of its frame, 1 in the year its books open at,
        the year under way or renewing at the valuation date, where ``Medical_KR_S``'s is
        ``(1 + g k)^(y - 1)``, its tables each contract's first-year level.  So a row
        restated in force departs from S by design: the anchor valued at 65 claims 21.4%
        less over its remaining frame than S from month 65, and collects 0.35% less in
        premium, through the band mix alone (§6.4, *D7*).

        The identity that holds it is S re-based: ``Medical_KR_S`` with its trends'
        exponents counted from the policy year the row's books open at (:func:`_rebased_s`)
        is what this model computes at the shipped trends.  Each of :data:`CLOCK_ROWS` is
        restated by the generator from S so re-based, opened with the state that run
        carries into its month, and read here at the shipped References: it continues the
        re-based S from its month in every cell, the trends', the claims', the band mix's
        and the office premium's among them, frame by frame and cell by cell, as the splice
        compares (:func:`_compare`).  Among them the corridor's two clips: the cell outside
        국민건강보험 re-rates its rider by 25%, its trend of 36.45% clipped above, and the
        anchor at a trend multiplier of -4 by -25%, its -32.4% clipped below.  A future row
        is ``Medical_KR_S`` itself at the shipped trend, which the committed rows' test
        holds.
        """
        for p in (projection(sec_model, key) for key in point_keys(sec_model)):
            e = p.entry_year()
            for y in range(e, p.policy_year(p.proj_len() - 1) + 1):
                for cell, g in (("trend_ge", p.med_trend_ge), ("trend_np", p.med_trend_np)):
                    assert p.cells[cell](y) == (1.0 + g * p.trend_mult()) ** (y - e), (
                        p.point_id, cell, y)
            assert p.trend_ge(e) == 1.0 == p.trend_np(e)
        mid, s = _row(sec_model, "derived", 1, 65), _point(s_model, 1)
        frame = range(mid.proj_len())
        claims = sum(mid.claims(t) for t in frame) / sum(s.claims(65 + t) for t in frame)
        premiums = (sum(mid.premiums(t) for t in frame)
                    / sum(s.premiums(65 + t) for t in frame))
        assert claims - 1.0 == pytest.approx(-0.21435, abs=5e-6)
        assert premiums - 1.0 == pytest.approx(-0.00353, abs=5e-6)
        by_year = {}
        for p, d in CLOCK_ROWS:
            by_year.setdefault(d // 12 + 1, []).append((p, d))
        clipped = set()
        for year0, rows in sorted(by_year.items()):
            s = _rebased_s(tmp_path / f"s{year0}", year0)
            sec = None
            try:
                built, _ = build_sec_table(_spec(rows), s)
                sec = mx.read_model(_sec_inputs(tmp_path / f"sec{year0}", built),
                                    name=_name("clock"))
                for p, d in rows:
                    sp = projection(s, _key(s, p))
                    _sweep_s(sp)
                    q = _row(sec, "derived", p, d)
                    assert q.entry_year() == year0, (p, d)
                    assert _compare(sp, q, d, SPLICE_EXEMPT) == [], (p, d)
                    clipped.add(q.basis_incr_np(year0 + 1))
                    del sp, q
            finally:
                for model in (sec, s):
                    if model is not None:
                        _release_all(model)
                        model.close()
        assert {0.25, -0.25} <= clipped, clipped

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Medical_KR_S is.

        Whitespace is collapsed first, as ``test_model_conventions_kr`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock, the SEC table, the
        계약해당일 (policy anniversary) and the year the books open at.  The symbol map in
        it maps every cell running in force adds, which are exactly the cells
        ``Medical_KR_S`` lacks, and names nothing the model lacks: every name in it is a
        cell or a Reference.  No row of a simple table in any docstring puts text between
        two of its columns (:func:`_table_overruns`), which would drop the table from the
        rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, "계약해당일",
                       "entry_year"):
            assert phrase in flat["Projection"], phrase
        for phrase in ("mechanics demonstration", "external", "once per model"):
            assert phrase in flat["model"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s_model.Projection.cells))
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
        assert not stale, f"docstrings that describe Medical_KR_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a
        table reaches both models, and the two can never drift apart.  There is no
        companion.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}

    # ---------------------------------------------------------------------------
    # T6 -- regeneration, last: the K14 rows are read under their References

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Medical_KR_S and its table generate today.

        Every row and column, the text cells and the ten opening-state columns included,
        the K14 rows read under their References among them: an edit to an S row the table
        copies or derives from, or to an S formula a row's state is read from, fails here
        until ``python tools/gen_sec_points.py Medical_KR_SEC`` regenerates it, in the same
        commit.  Text and integers compare exactly, and a float by its value, to 1e-12,
        because the text the writer picks for a computed float depends on the platform's
        parser (§5).  It runs last in its class: reading the K14 rows sets their References
        on S, which drops every point S had swept.
        """
        assert check_generated(SEC, s_model=s_model) == []


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (KRLIB-SEC-PLAN.md KR2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M9 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``kr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Medical_KR_SEC --check`` runs the same comparison from the command line.  Until the
    freeze, the block below is empty, and the test says so.
    """
    if not FINGERPRINT:
        pytest.fail("Medical_KR_SEC's fingerprint is not frozen: run python "
                    "tools/gen_sec_fingerprint.py Medical_KR_SEC in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Medical_KR_SEC's fingerprint, frozen from the model as M9 commits it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Medical_KR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Medical_KR_SEC
