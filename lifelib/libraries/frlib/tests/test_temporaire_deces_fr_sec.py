"""In-force tests for TD_FR_SEC: the splice, future business, counts, regeneration.

``TD_FR_SEC`` is ``TD_FR_S`` taught to run in force at a valuation date
(FRLIB-SEC-PLAN.md §6.1, milestone M1, after USLIB-SEC-PLAN.md's Phase 1 and uklib's), and
represented so that it compiles under modelx-cython (milestone M2, the C step, after their
Phase 2).  It runs on two clocks: ``t`` counts months from the valuation date, the same
month for every model point, and ``duration_mth(t)`` counts the months the policy has been
in force, ``duration_mth_init() + t``.  A model point may be a policy already in force at
the valuation date, in any month of its policy year, one issued at it, or one to be issued
after it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with seven columns of
state beside its count, and on the ``constante`` form with its ``level_premium``: the share
of its cohort that has lapsed, then and at the anniversary that opened its policy year, and
the share still in force; the re-ratings given since issue that the rate card's file does
not hold; the annual cotisation of the policy year under way, and of the year before it
where the last renewal's rise is history; and the cotisations collected since issue.  What
each holds is measured at the valuation instant, before month 0's own event, or, on the two
that look back, at the anniversary and the year before it.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``TD_FR_S``, and ``test_model_conventions_fr.py`` asserts
that cell by cell on the twins of S's twelve points (T1), so every golden of
``test_temporaire_deces_fr.py`` holds on this model with no number copied.  The conventions
also hold the SEC family's other rules: every frame opens at ``t = 0``, ``pols_if`` is the
``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new business, new business
enters once, and nothing happens before issue.  This module holds the rest of the plan's
tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  its three reports.  The months straddle the product's events: the instalments, the first
  renewal, with the suicide year, the first year's commission and the *délai d'attente*
  ending there, the renewal at age 60, where the card steps 38 %, the lapse ratio's
  crossing, the PTIA gate, the final year without lapse and the last covered month.  Every
  switch that ships off is on, the benefit schedule steps every year, and four variants of
  S's points, in a copy of S's table, add a two-year window on a monthly payer, the
  ``constante`` form fractionated, a second rate card and a point that stands for two and a
  half policies.  The comparison itself is held: it sees an error that an absolute floor
  would pass, and leaves out no cell that agrees.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest cover; and no cell a chain recurses through
  builds text, whose code a compiled frame would hold at every level of the chain.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every switch that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, a point restated a
  month on continues its own flows, and the checks, whose tolerances scale with the count,
  close on ten million policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, on an extract's labels too; each assumption table, malformed or holding a value
  that is not a number in its range, is refused before a value of it is read, naming its
  lines, whichever cell of ``Data`` is asked first, and a read beyond one is refused naming
  the point; the future horizon is a Reference that bounds future business; a point past its
  cover, one the contract does not issue and any point under a Reference off its domain are
  refused by the frame, each bound just inside it; and a decrement past 1, and a cash flow
  that is not a finite number, are refused in the month they are met.  The edges of the
  interface, of each table and of each bound are accepted, and so is every state ``TD_FR_S``
  reaches, on each set of inputs on which those states differ, and as an extract holds it,
  every share to six decimals, every amount to the cent and every instalment billed to it.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``TD_FR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each history column read rather than recomputed, and the
  product written out month by month in this module, with every assumption changed at the
  valuation date in turn, which the model must agree with (FRLIB-SEC-PLAN.md H3, K14); the
  anniversary at the valuation date repriced at today's card, and made twice on an extract
  written after it; the card and its factor, which together hold each re-rating once; the
  checks, each failing where what it guards is broken; expense inflation on the
  valuation clock; acquisition on new business and the two commission rates on the policy
  clock; a fractionated payer, the waiting period and the PTIA gate valued inside their
  years; the caps and a NaN that reaches a bound; the values outside cover; the block; an
  in-force extract, a table without the columns a label alone reads, and those and the
  columns no cell or check reads, which ``model-sec.md`` names; the runner; the cells'
  defaulted parameters; the docstrings; the shared input tables; and what the default grid
  reaches.
* The C step's representation, in modelx: the claims total, a code of its own, is S's total
  to the last bit; the three sums S takes with ``sum``, the tariff's annuity, its premiums'
  value and the closure's exits, are S's bits too, written out as ``sum`` compensates from
  Python 3.12: Python 3.11's ``sum`` adds left to right, and there S's sums part from these,
  so their bits skip, naming 3.11, and the rest is held; each decode is S's reading of its
  text, on every value a column can hold and whatever the order of a file's keys; each array
  holds NaN where no file does, and its one reader refuses a key outside it at both ends;
  each ``Data`` vector is the int64 or float64 its docstring states, of the shape and from
  the source it states, and each code the value the *Codes* table states; each parameterless
  cell returns a Python number, and a float Reference set to an int leaves every cell its
  type; the spec's sizes, which ``model-sec.md`` states, and the sample's recursion limit
  are what their comments derive; the runner rebuilds exactly when a source is newer, stops
  where its build fails or its package is not compiled, and collects each point it releases,
  in both its passes; what the vectors cannot hold, or a cell cannot take, is refused; and a
  zero divisor and a power past the largest float raise Python's own error.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module, in a commit of its own, before its C step
  changed anything (USLIB-SEC-PLAN.md §5.4).
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, at
  the contract's longest covers, where the caps bind and on keys written as floats, each
  with the model's ``also``, every code no swept cell reads, which a test holds to the codes
  each cell takes in modelx, row by row; each label on a key that is a number, and where
  its column is missing; the refusals, message for message, and where the engines part; the
  deepest cold call of each chain on a 1 MiB stack and on the main thread; a Reference set
  late; and the runner.  ``test_compiled_conventions_fr.py`` holds C3, C4 on the committed
  points, with the same ``also``, and the release, and, without a compiler, each cell to one
  Python type, the computed cells to no text, and the sample to a value of every cell.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``fr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (FRLIB-SEC-PLAN.md V6).  T2 and T3 over every S point at
every month, about 360 cases, run by default on a core, chosen so that between them they
reach every branch, every opening-state column, every kind of valuation month and both
sides of every ``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules
test's scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason
shown, unless ``FRLIB_SEC_FULL=1`` is set.  They are never dropped: one leg of the CI
matrix sets it, and ``FRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/frlib/tests/test_temporaire_deces_fr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own, and its points
released as it is closed (``_close``): ``conftest.py`` reads S under its default name, and
reading a model under a name in use renames the open one; and a model closed alone keeps
what its points hold until the collector's next full pass.  No test writes inside the
library tree: every changed input goes through ``fr_sec_support.temp_inputs`` into a
temporary directory, because a CSV added beside the models, even briefly, would fail a
concurrent ``test_every_csv_beside_the_model_is_actually_read``.  No test indexes
``Projection`` by hand: the keys come from ``fr_registry.point_keys`` and the ItemSpaces
from ``fr_registry.projection``, and a generated row is found by what it is, its kind, its
S policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it does, and the string at stage ``"E"``; every comparison with S passes
``fr_sec_support.codes``, ``{}`` at stage ``"E"``, and the spec's ``twin_arg_map``, which
turns S's ``claims(t, None)``, its total, into ``claims(t, ALL)``.
"""
import ast
import collections
import dataclasses
import errno
import importlib.machinery
import inspect
import io
import itertools
import json
import math
import os
import pathlib
import pickle
import re
import shutil
import subprocess
import sys
import types
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from fr_registry import meta, model_path, point_keys, projection
from fr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, _TD_CODED, _td_c4_also, block_sum_faults,
    build_sec_table, check_generated, codes, compiled_case, compiled_mismatches, exact_here,
    fingerprint_mismatches, frame_mismatches, full_sweep, label_mismatches, reporting_cells,
    run_compiled, runner_add, sweep, temp_inputs, twin_mismatches)

SEC, TWIN = "TD_FR_SEC", "TD_FR_S"
TABLE = "model_point_table_sec.csv"
SPEC = SEC_SPECS[SEC]

# S's twelve points, every one new business: the worked example's anchor cell, revisable,
# issued at 58 with cover to 75 (1); the same on the constante form, its level cotisation
# derived (2) and supplied (3); a monthly payer from 45 (4); a rating of 1.5 (5); an
# accidental capital (6); issued at 40 with cover and PTIA both to 65 (7); a quarterly
# payer (8); a délai d'attente of a year, from 52 (9); a half-yearly payer from 30 to 65,
# the longest frame (10); issued at 65, PTIA's end (11); and a small capital (12).
S_POINTS = tuple(range(1, 13))

# T2's months (FRLIB-SEC-PLAN.md §6.1).  On every point: 1, 3 and 6, on and between the
# instalments; 11, 12 and 13 about the first renewal, where the suicide year, the first
# year's commission and a one-year window end; 24; 30, mid-year, reading two cotisations
# already struck; 36, the lapse table's last year; 47, 48 and 49, where the lapse ratio
# passes its reference, and 54, mid-year past it.  Then each point's own (_splice_mths):
# the renewal at attained age 60, where the card steps 38 %, the month its PTIA cover ends
# and those beside it, the opening of its final policy year and the months beside it, and
# its last covered month; and the renewals where a young card steps, point 7's to 60 and
# point 10's from 60 to 168.  A month at or past a point's cover is left out.
SPLICE_MTHS = (1, 3, 6, 11, 12, 13, 24, 30, 36, 47, 48, 49, 54)
YOUNG_CARD = {7: range(12, 61, 12), 10: range(60, 169, 12)}

# T3's: issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; and more than a year and more than two years
# after the valuation date (USLIB-SEC-PLAN.md §7.1, Record — M14, Splice grid), where the
# months before issue read policy years below 0 and policy month -12 is an anniversary to
# Python's remainder.
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((9, 13), (2, 25), (13, 13))

# Four more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed so as to reach what S's own points cannot:
#
# 13, S point 4, the monthly payer, under a two-year délai d'attente: a window that spans a
#   renewal, whose refund adds instalments of two policy years;
# 14, S point 2, the constante point whose level S derives, paying quarterly: the form
#   fractionated, its fee no longer 0;
# 15, S point 9, with a window of a year, on a second rate card, half-yearly, with an
#   accidental capital: the card read by its key, and an accident paid inside the window;
# 16, S point 5, standing for two and a half policies: a count apart from the cohort's
#   share in force, which S's points, each one policy, hold equal.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps
# the generated ids apart.
VARIANTS = {
    13: (4, {"policy_id": "TD-900013", "waiting_period_y": 2}),
    14: (2, {"policy_id": "TD-900014", "prem_freq": "quarterly"}),
    15: (9, {"policy_id": "TD-900015", "premium_rate_id": "second",
             "prem_freq": "half_yearly", "accident_multiplier": 3.0}),
    16: (5, {"policy_id": "TD-900016", "pols_if_init": 2.5}),
}
VARIANT_MTHS = {13: (23, 25)}       # inside the two-year window's second year and past it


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


# The months of cover from issue of each S point and variant, 12 times its years.
COVER = {p: 12 * int(r.cover_end_age - r.issue_age)
         for p, r in _s_table_with_variants().iterrows()}


def _splice_mths(point_id, row):
    """The S months ``point_id`` is restated at: :data:`SPLICE_MTHS` and its own."""
    n, gate = COVER[point_id], 12 * int(row["ptia_end_age"] - row["issue_age"])
    months = {*SPLICE_MTHS, 12 * int(60 - row["issue_age"]), gate - 1, gate, gate + 1,
              n - 13, n - 12, n - 11, n - 1, *YOUNG_CARD.get(point_id, ()),
              *VARIANT_MTHS.get(point_id, ())}
    return sorted(m for m in months if 0 < m < n)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months.  T3's cases, as (S point, k).
SPLICES = tuple(("derived", p, d) for p, row in _s_table_with_variants().iterrows()
                for d in _splice_mths(p, row))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with FRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "the anchor cell in its second month",
    ("derived", 1, 11): "the anchor cell in the month before its first renewal",
    ("derived", 1, 12): "the first renewal at t = 0: the year closing is history",
    ("derived", 1, 13): "a month past it: two cotisations of history",
    ("derived", 1, 24): "the renewal at age 60 at t = 0: the shock against history",
    ("derived", 1, 30): "inside the shocked year: both sides of the rise are history",
    ("derived", 1, 48): "the lapse ratio past its reference on an anniversary",
    ("derived", 1, 54): "mid-year, the loading struck before the valuation date",
    ("derived", 1, 83): "the last month of PTIA cover",
    ("derived", 1, 84): "the PTIA gate closing at t = 0",
    ("derived", 1, 191): "the month before the final policy year",
    ("derived", 1, 192): "the final policy year, without lapse, from t = 0",
    ("derived", 1, 203): "the anchor cell in its last covered month",
    ("derived", 2, 30): "constante mid-year, its level struck by equivalence at issue",
    ("derived", 2, 48): "constante on an anniversary",
    ("derived", 3, 13): "constante, its level supplied",
    ("derived", 4, 3): "a monthly payer inside its first policy year",
    ("derived", 4, 30): "a monthly payer mid-year",
    ("derived", 4, 180): "a monthly payer's renewal at age 60",
    ("derived", 5, 36): "a rating, at the lapse table's last year",
    ("derived", 6, 47): "an accidental capital, the lapse ratio about to cross",
    ("derived", 7, 49): "PTIA cover to the end of cover, no gate in the frame",
    ("derived", 7, 299): "its last covered month, PTIA cover still on",
    ("derived", 8, 6): "a quarterly payer on an instalment mid-year",
    ("derived", 8, 85): "a quarterly payer past the PTIA gate",
    ("derived", 9, 6): "inside the délai d'attente",
    ("derived", 9, 11): "its last month",
    ("derived", 9, 12): "the window's end at t = 0",
    ("derived", 10, 72): "a half-yearly payer on an anniversary",
    ("derived", 10, 409): "past the stepping schedule's last year",
    ("derived", 11, 1): "issued at PTIA's end: no PTIA cover at all",
    ("derived", 13, 13): "a two-year window in its second year",
    ("derived", 13, 23): "the window's last month, instalments of two years refunded",
    ("derived", 14, 30): "constante fractionated, its fee apart from its level",
    ("derived", 15, 6): "a second card, an accident paid inside the window",
    ("derived", 15, 54): "a second card mid-year, half-yearly",
    ("derived", 16, 54): "two and a half policies, a count apart from the cohort's share",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (2, 25): "constante, more than two years on: the level struck at issue",
    (8, 1): "a quarterly payer",
    (9, 13): "the délai d'attente, more than a year on",
    (11, 1): "no PTIA cover",
    (13, 13): "a two-year window on a monthly payer",
    (16, 1): "two and a half policies issued later",
}

SEC_FULL = os.environ.get("FRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "FRLIB_SEC_FULL=1 (FRLIB-SEC-PLAN.md V6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input TD reads on the valuation clock (D7): S inflates by
# the policy year and SEC by the years since the valuation date, so at the shipped 2 % the
# expenses of a point opened at d differ by 1.02^(d // 12), by design, and at 0 both
# factors are 1.  The clock itself is then asserted on its own, at the shipped rate.  The
# rest are the four switches that ship off, each of which hides some of the state from any
# comparison:
#   sel_lapse_lambda, the selective-lapsation loading, without which the lapse ratios and
#     the cohort's share in force reach no number;
#   shock_lapse_beta, the premium shock, without which no formula reads the cotisation of
#     the year before;
#   tariff_drift, without which the card's factor is 1 on every point;
#   acc_share, without which an accidental capital pays nothing.  The plan's 0.1 is
#     shock_lapse_g0's shipped value, so a formula that read the one for the other would
#     pass: 0.12 is neither it nor any other Reference's.
# The identity does not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"expense_infl": 0.0, "sel_lapse_lambda": 0.25, "shock_lapse_beta": 1.5,
                "tariff_drift": 0.02, "acc_share": 0.12}

# The splice's switches, for T4, at the shipped inflation.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "expense_infl"}


def _stepping(schedule):
    """*benefit_schedule.csv* with a schedule whose factor falls a point a year, over 30.

    The one schedule shipped is 1.0 in every year, on which a schedule read a policy year
    off is the same number.  Every point of the splice takes this one, whose thirty years
    end inside the frames of S points 4 and 10, so that its last year is read past it too.
    It is written ahead of the shipped one, which sorts before it, so that a code numbering
    the schedules in any order but the file's gives a point the other's factors.
    """
    steps = pd.DataFrame({"schedule_id": "steps", "policy_year": range(1, 31),
                          "benefit_factor": [1.0 - 0.01 * y for y in range(30)]})
    return pd.concat([steps, schedule], ignore_index=True)


def _second_card(cards):
    """*premium_rate_table.csv* with a second card, from age 45, 1.3 times the shipped one,
    written ahead of it for the reason :func:`_stepping`'s schedule is."""
    second = cards[cards["age"] >= 45].assign(rate_id="second")
    second["prem_rate"] = (second["prem_rate"] * 1.3).round(6)
    return pd.concat([second, cards], ignore_index=True)


SPLICED_TABLES = {"benefit_schedule.csv": _stepping, "premium_rate_table.csv": _second_card}

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole (the
# spec's exempt).  proj_len counts from the valuation date on SEC and from issue on S, so it
# differs by d, or by -k, by design; frame_mismatches asserts what it must get right, that
# both frames end at the same instant.  result_cf_annual's first row is the rest of the
# policy year under way where S's is the whole year.  _compare holds both reports to S's
# months instead, column by column.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len", "result_cf_annual"}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 2 %, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf", "liability_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "liability_cf",
                             "result_cf"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# count's two residuals: a comparison with S holds them at the harness's absolute floor of
# 1e-9, and every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_decrement_closure_resid"})

# The reads keyed by a policy year or an attained age, and the rates made of them, none of
# which may be evaluated at a month before issue (R1, D4) but the rates result_pols shows,
# which answer 0.0 there without a table read.
KEYED_READS = ("age", "duration", "policy_year")

# The cells keyed by the policy year, each read inside cover alone.
BY_YEAR = ("prem_rate_py", "prem_tariff_pp_py", "prem_pp_py", "mort_rate_base_py",
           "ptia_rate_base_py", "pols_tariff", "disc_factor")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a ratio, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz", "pols_death",
    "pols_ptia", "pols_lapse", "premiums", "claims", "claim_expenses", "expenses",
    "commissions", "net_cf", "liability_cf", "check_pols_roll_fwd_resid",
    "check_decrement_closure_resid", "result_cf", "result_cf_annual", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths, PTIA claims and lapses in processing order, then the rates and the per-policy
# amounts, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_ptia", "pols_lapse",
               "mort_rate", "mort_rate_mth", "ptia_rate", "ptia_rate_mth", "lapse_rate",
               "lapse_rate_mth", "prem_rate", "prem_pp", "prem_inst_pp", "benefit_pp"]
OUTFLOWS = RESULT_POLS[2:5]
PER_POLICY = RESULT_POLS[5:]

# The three reports; S's three timings with BEF_NB, the one running in force adds, and the
# kinds of claim with ALL, their total, each in the order of its code.
REPORTS = ("result_cf", "result_cf_annual", "result_pols")
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("DEATH", "PTIA", "LAPSE", "ALL")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no cotisation, no benefit, no rate, no ratio and no flow.  The type is
# part of the value.  An amount is a float in every branch and a flag a bool, because the
# compiled model types a cell by the values it returns (USLIB-SEC-PLAN.md F3).  The guard
# test calls claims at each kind and for their total, and the count, pols_if_at at each
# timing, too; the count alone runs on a month, to the expiring cohort at t = proj_len().
OUTSIDE_COVER = {
    "is_active": False, "prem_due": False, "in_waiting": False,
    **dict.fromkeys((
        "prem_rate", "prem_tariff_pp", "prem_pp", "prem_inst_pp", "mort_rate_base",
        "sel_lapse_factor", "mort_rate", "ptia_rate_base", "ptia_rate", "decr_rate",
        "decr_rate_mth", "mort_rate_mth", "ptia_rate_mth", "lapse_rate_base",
        "shock_lapse_factor", "lapse_rate", "lapse_rate_mth", "lapse_cum",
        "lapse_cum_prev_anniv", "cohort_frac", "pols_new_biz", "pols_death", "pols_ptia",
        "pols_lapse", "benefit_factor", "benefit_pp", "prem_refund_pp", "benefit_death_pp",
        "benefit_ptia_pp", "accident_extra_pp", "suicide_factor", "claims", "premiums",
        "claim_expenses", "commissions", "expenses", "net_cf", "liability_cf",
        "check_pols_roll_fwd_resid", "check_decrement_closure_resid",
        "check_ptia_gate_resid", "check_no_cash_value_resid"), 0.0)}

# The opening state, in the table's order, with level_premium, history on a constante point
# in force; and the cells this model adds to TD_FR_S's, those running in force adds and the
# row's label and the decodes the C step adds, each of which the symbol map must name.
OPENING = ("lapse_cum_init", "lapse_cum_prev_anniv_init", "cohort_frac_init",
           "tariff_factor_init", "prem_pp_init", "prem_pp_prev_init", "prem_refund_pp_init")
STATE = (*OPENING, "level_premium")
NEW_CELLS = ("policy_count", "duration_mth_init", *OPENING, "expiry_mth", "t_entry",
             "is_active", "duration_init", "prem_rate_py", "prem_tariff_pp_py",
             "prem_pp_py", "mort_rate_base_py", "ptia_rate_base_py", "lapse_cum_prev_anniv",
             "cohort_frac", "pols_new_biz", "point_id", "is_constante", "has_level_premium",
             "premium_rate_code", "benefit_schedule_code")

INFLATION = 0.02        # the shipped expense_infl, which the inflation test reads

# The edges the domains are tried at: the largest float and the first whole number a double
# does not hold exactly, and the floats next to 0 and to 1.
BIG = 1.7976931348623157e308
WHOLE = 2.0 ** 53
BELOW_0 = math.nextafter(0.0, -1.0)
ABOVE_1 = math.nextafter(1.0, 2.0)

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and the shortest
# committed frame longer than a month is 114.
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
    """The registry's key for the row labelled ``point_id`` (``fr_registry.point_keys``)."""
    return dict(zip(model.Data.model_point_table().index, point_keys(model)))[point_id]


def _point(model, point_id):
    """The ItemSpace of the row labelled ``point_id``, through the registry's keys."""
    return projection(model, _key(model, point_id))


def _label(table, kind, s_point, month):
    """The ``point_id`` of the one ``kind`` row generated from S point ``s_point``.

    ``month`` is the row's ``source_mth``: 0 for a twin, ``d`` for a derived row, ``-k`` for
    a future one.  The twins keep S's ``point_id`` and ``policy_id``, so the S policy is the
    twin's.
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


def _close(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`), then close it.

    Closed alone, a model leaves what its points have cached to the cyclic collector, whose
    next full pass may be many tests away, and a module that reads a model for most of its
    tests holds several at once.  The keys are the ItemSpaces' own, not the table's, so that
    a model whose ``Data`` refused its table is released too.
    """
    for key in list(model.Projection.itemspaces):
        _release(model, key)
    model.close()


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed by
    ``edits``, as :func:`fr_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None):
    """TD_FR_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    return mx.read_model(_sec_inputs(tmp_path, edit(_committed()), edits),
                         name=_name("edited"))


def _set_refs(model, refs):
    """Set each of ``refs`` on ``model``'s Projection, before it computes anything (K7)."""
    for ref, value in refs.items():
        setattr(model.Projection, ref, value)
    return model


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


def _raised(err):
    """The line that names an error: modelx's ``FormulaError`` puts it second."""
    lines = [line for line in str(err).splitlines() if line.strip()]
    if type(err).__name__ == "FormulaError" and len(lines) > 1:
        return lines[1]
    return f"{type(err).__name__}: {lines[0] if lines else ''}"


def _raises(call):
    """The line that names what ``call()`` raises, its type and its whole message.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message on the second line of its text and the formula's source after them, which
    holds the text of every other refusal of the cell: so that line alone is read
    (:func:`_raised`).
    """
    with pytest.raises(Exception) as excinfo:
        call()
    return _raised(excinfo.value)


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome, compared or asserted by the caller
        return ("raised", _raised(err))


def _refused(call, message):
    """``call()`` raises ``ValueError`` with exactly ``message`` (:func:`_raises`)."""
    line = _raises(call)
    assert line == f"ValueError: {message}", line


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the cells it leaves.

    :func:`fr_sec_support.sweep` reaches S's lapse ratio only under the loading, its total
    of cotisations only inside a waiting window, its tariff cotisation only on the
    ``revisable`` form, its level cotisation and the equivalence only on the ``constante``
    one, its PTIA rate on the tariff basis inside the equivalence alone, and
    ``pols_if_at(t, "BEF_DECR")`` nowhere, since S's ``pols_if`` is a recursion of its own;
    and a cell S never evaluates is compared nowhere.  They are evaluated here over the
    frame, so the splice and the future comparison see them too.
    """
    sweep(proj)
    for t in range(proj.proj_len()):
        proj.pols_if_at(t, "BEF_DECR")
        for name in ("lapse_cum", "prem_refund_pp", "prem_tariff_pp", "ptia_rate_base",
                     "duration_mth", "policy_year"):
            proj.cells[name](t)
    proj.prem_level_pp()
    proj.benefit_shape()


def _struck(s_proj, sec_proj):
    """Whether ``level_premium`` departs from S's column by design: on a ``constante`` point
    in force whose level S derives, its column 0 where the row carries the level struck at
    issue."""
    return (sec_proj.duration_mth_init() > 0 and s_proj.premium_form() == "constante"
            and s_proj.level_premium() == 0.0)


def _annual_from(s_proj, month):
    """S's monthly frame from S month ``month`` on, summed into policy years as
    ``result_cf_annual()`` sums it: a first row of part of a year mid-year."""
    df = s_proj.result_cf()
    df = df[df.index >= month]
    years = pd.Index(df.index // 12 + 1, name="policy_year")
    annual = df.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", df["pols_if"].groupby(years).first())
    return annual


def _compare(s_proj, sec_proj, month, exempt=frozenset(), inflated=()):
    """Where SEC's row departs from S's point from S month ``month`` on, in three passes.

    First the reports: ``result_cf`` and ``result_pols``, SEC row ``t`` against S row
    ``t + month``, frames ending together, and ``result_cf_annual`` against S's months from
    ``month`` on summed into policy years (:func:`_annual_from`), row for row; every column
    but ``inflated``.  Then every cell of S's but :data:`SPLICE_EXEMPT`, ``exempt`` and
    :data:`RESIDUALS`, at every argument S cached inside its frame from ``month`` on, moved
    onto SEC's clock, S's timing and kind strings mapped onto SEC's codes
    (``fr_sec_support.codes``) and its ``claims(t, None)``, the total, onto
    ``claims(t, ALL)`` (the spec's ``twin_arg_map``).  Both to 1e-9 relative with no
    absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an
    error of 1 % in any value below 1e-7, and the monthly PTIA claims of a small count are
    near it.  Then the cells of :data:`RESIDUALS` alone, at the floor of 1e-9: their exact
    value is 0, and the computed one moves by an ulp of what it closes when an opening state
    comes back from the CSV one ulp off.  ``level_premium``, where SEC's row carries the
    level S derives (:func:`_struck`), is held to S's ``prem_level_pp()`` instead of S's
    column.  Returns the mismatch lines, empty when the row is S's.
    """
    assert len(s_proj.cells["lapse_cum"]) >= s_proj.proj_len(), "S has not been swept"
    found = []
    for report in ("result_cf", "result_pols"):
        theirs, mine = s_proj.cells[report](), sec_proj.cells[report]()
        keep = [c for c in theirs.columns if c not in inflated]
        found += [f"{report}: {line}" for line in frame_mismatches(
            theirs, mine, t_offset=month, columns=keep, atol=0.0)]
    want, got = _annual_from(s_proj, month), sec_proj.result_cf_annual()
    if list(got.index) != list(want.index) or list(got.columns) != list(want.columns):
        found.append(f"result_cf_annual: policy years {list(got.index)}, columns "
                     f"{list(got.columns)}, not {list(want.index)} and "
                     f"{list(want.columns)}")
    found += [f"result_cf_annual: {line}" for line in frame_mismatches(
        want, got, columns=[c for c in want.columns if c not in inflated], atol=0.0)]
    if _struck(s_proj, sec_proj):
        exempt = exempt | {"level_premium"}
        level, struck = sec_proj.level_premium(), s_proj.prem_level_pp()
        if not abs(level - struck) <= 1e-12 * struck:
            found.append(f"level_premium(): {level}, not S's level struck at issue, "
                         f"{struck}")
    skip, mapped = SPLICE_EXEMPT | exempt, dict(codes=codes(sec_proj),
                                                arg_map=SPEC.twin_arg_map)
    found += twin_mismatches(s_proj, sec_proj, t_offset=month, exempt=skip | RESIDUALS,
                             atol=0.0, **mapped)
    return found + twin_mismatches(s_proj, sec_proj, t_offset=month,
                                   exempt=skip | (set(s_proj.cells) - RESIDUALS), **mapped)


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 2 % expense inflation steps by the policy year in S and by the
    year since the valuation date here (D7), so :data:`INFLATED`'s three columns, and
    :data:`INFLATION_CELLS`, differ by design and are left out; the inflation test holds
    them.  Every other column and cell must agree, to 1e-9 relative, with no absolute floor
    but on the residuals.
    """
    return _compare(s_proj, sec_proj, month, INFLATION_CELLS, INFLATED)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if issued later."""
    return f"point{s_point}-k{-month}" if kind == "future" else f"point{s_point}-d{month}"


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under FRLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


@pytest.fixture(scope="module")
def sec_read():
    """TD_FR_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and the
    keys that call leaves in ``duration_mth`` are kept.  Then every committed point is
    swept (:func:`fr_sec_support.sweep`: ``result_cf``, the other reports and the checks),
    in table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(500)": first.duration_mth(500),
              "keys": list(first.cells["duration_mth"].keys()), "deep": [], "swept": 0}
    labels = model.Data.model_point_table().index
    limit = mx.get_recursion()
    mx.set_recursion(CALL_DEPTH)
    try:
        for key, point_id in zip(point_keys(model), labels):
            try:
                sweep(projection(model, key))
                record["swept"] += 1
            except Exception as err:            # kept, so every point is swept
                record["deep"].append(f"point {point_id}: the sweep raised {_raised(err)}")
    finally:
        mx.set_recursion(limit)
    yield model, record
    _close(model)


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """TD_FR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """TD_FR_S read in place, as committed, with every point swept.

    The in-force tests read S's months off it (USLIB-SEC-PLAN.md §4, *Carried into Phase
    1*).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    yield model
    _close(model)


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both.

    S is read from a copy of the product directory whose table has the variants appended,
    every point on the stepping schedule, and whose rate cards and schedules are
    :data:`SPLICED_TABLES`'.  SEC runs on the same assumption tables, and on a model point
    table of its own, built by the generator from the registered spec with its rows replaced
    by the cases this run selects, the core or the full grid (:func:`_selected`), out of
    this S model, so each row opens with the state of the very run it is compared with.  No
    input table moves with ``d``: TD's one valuation-clock input is the ``expense_infl``
    Reference.  Every S point is then swept (:func:`_sweep_s`), and stays swept; each SEC
    row is projected by the case that compares it and released once compared
    (:func:`_settle`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s_folder = temp_inputs(
        root / "s", model_path(TWIN), edits=SPLICED_TABLES,
        model_points=_s_table_with_variants().assign(benefit_schedule_id="steps"))
    s = _set_refs(mx.read_model(s_folder, name=_name("s_spliced")), SPLICED_REFS)
    spec = dataclasses.replace(
        SPEC, derived=tuple((p, d) for _, p, d in _selected(SPLICES, CORE_SPLICES)),
        future=tuple(_selected(FUTURES, CORE_FUTURES)), derived_refs={})
    table, companions = build_sec_table(spec, s)
    assert companions == {}
    sec = _set_refs(mx.read_model(_sec_inputs(root / "sec", table, SPLICED_TABLES),
                                  name=_name("sec_spliced")), SPLICED_REFS)
    for key in point_keys(s):
        _sweep_s(projection(s, key))
    yield s, sec
    _close(sec)
    _close(s)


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
    """The argument tuple of every key ``cells`` has cached (fr_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _month(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`fr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as the C step's sweep
    runs them (:func:`fr_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...], "calls": n}``: every cached call with a negative
    argument, a month or a policy year; every precedent keyed by a month before
    ``t_entry()`` of a call keyed by a month at or after it; every precedent keyed by a
    month beyond ``t + 1`` of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which is
    empty; every call the full sweep found raising; and how many calls keyed by a month
    were read.  A precedent is a call's as modelx's dependency graph records it.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    entry = proj.t_entry()
    negative, early, ahead, calls = [], [], [], 0
    for name, cells in proj.cells.items():
        t_pos = cells.parameters.index("t") if "t" in cells.parameters else None
        for args in _cached_args(cells):
            if any(_month(a) and a < 0 for a in args):
                negative.append(f"{name}{args}")
            if t_pos is None:
                continue
            t, calls = args[t_pos], calls + 1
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
    return {"negative": negative, "early": early, "ahead": ahead, "raised": raised,
            "calls": calls}


def _mid_year(x):
    return x.duration_mth_init() > 0 and x.duration_mth_init() % 12 != 0


def _renewing(x):
    """Whether row ``x`` is valued on an anniversary, its renewal month 0's own event."""
    return x.duration_mth_init() > 0 and x.duration_mth_init() % 12 == 0


def _card(x, rate_id, t):
    """The rate card ``rate_id`` holds at row ``x``'s attained age in month ``t``."""
    return x.data.premium_rate_table().at[(rate_id, x.age(t)), "prem_rate"]


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use,
# apart from its issue value and from the column it could be mistaken for, and the windows
# and the gate each open and shut there.  Later in the frame, every branch and both sides
# of each min and max the full grid reaches: the instalments, the suicide year, the two
# table extents, the selective-lapsation excess's max, the premium shock's max, the PTIA
# gate, the final year, the accidental capital, the window's two claims, the two premium
# forms and the two commission rates.  And what the splice's own tables and variants are
# there for, each of which the splice could lose without a word: the schedule stepping from
# one year to the next, the second card's own rates, a window into its second policy year
# and the constante form with a fee beside its level.  The caps' other sides, which no row
# of the grid reaches, are the cap tests'.
AT_VALUATION = {
    "lapse_cum_init non-zero": lambda x: x.lapse_cum_init() > 0.0,
    "lapse_cum_prev_anniv_init below it": lambda x: (
        0.0 < x.lapse_cum_prev_anniv_init() < x.lapse_cum_init()),
    "cohort_frac_init below 1": lambda x: x.cohort_frac_init() < 1.0,
    "cohort_frac_init apart from the count": lambda x: (
        x.pols_if_init() > 0.0 and x.cohort_frac_init() != x.pols_if_init()),
    "tariff_factor_init apart from 1": lambda x: x.tariff_factor_init() != 1.0,
    "prem_pp_init a closing year's, at a renewal": lambda x: (
        _renewing(x) and x.prem_pp_init() != x.prem_pp(0)),
    "prem_pp_init the year under way's": lambda x: (
        _mid_year(x) and x.prem_pp(0) == x.prem_pp_init() > 0.0),
    "prem_pp_prev_init in the shock": lambda x: (
        _mid_year(x) and x.duration(0) >= 1 and x.shock_lapse_factor(0) > 1.0),
    "prem_pp_init in the shock at t = 0": lambda x: (
        _renewing(x) and x.shock_lapse_factor(0) > 1.0),
    "prem_refund_pp_init inside the window": lambda x: (
        x.in_waiting(0) and x.prem_refund_pp_init() > 0.0),
    "the window closed at the valuation date": lambda x: (
        x.waiting_period_y() > 0 and x.duration_mth_init() > 0 and not x.in_waiting(0)),
    "level_premium struck at issue": lambda x: (
        x.duration_mth_init() > 0 and x.premium_form() == "constante"),
    "the loading struck before the valuation date": lambda x: (
        _mid_year(x) and x.lapse_cum_prev_anniv_init() > x.sel_lapse_ref),
    "the loading struck at it": lambda x: (
        _renewing(x) and x.lapse_cum_init() > x.sel_lapse_ref),
    "the PTIA cover closed at the valuation date": lambda x: (
        x.duration_mth_init() > 0 and x.age(0) >= x.ptia_end_age()),
    "the final policy year under way": lambda x: (
        x.duration_mth_init() > 0 and x.duration(0) == x.proj_len_y() - 1),
    "a month of cover left": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "an instalment due": lambda x, t: x.prem_inst_pp(t) > 0.0,
    "an annual payer between instalments": lambda x, t: (
        x.prem_instalments() == 1 and not x.prem_due(t)),
    "a fractionated payer between instalments": lambda x, t: (
        x.prem_instalments() in (2, 4) and not x.prem_due(t)),
    "a monthly payer": lambda x, t: x.prem_instalments() == 12 and x.prem_due(t),
    "the suicide year": lambda x, t: x.suicide_factor(t) == x.suicide_year1_factor,
    "past the suicide year": lambda x, t: x.suicide_factor(t) == 1.0,
    "the first year's commission": lambda x, t: (
        x.duration(t) == 0 and x.commissions(t) > 0.0),
    "a renewal commission": lambda x, t: x.duration(t) > 0 and x.commissions(t) > 0.0,
    "inside the lapse table": lambda x, t: x.policy_year(t) < x.data.lapse_last_year(),
    "past the lapse table's last year": lambda x, t: (
        x.policy_year(t) > x.data.lapse_last_year()),
    "a benefit schedule stepping to the next year": lambda x, t: (
        x.is_active(t + 12) and 0.0 < x.benefit_factor(t + 12) < x.benefit_factor(t)),
    "past the benefit schedule's last year": lambda x, t: (
        x.policy_year(t) > x.data.schedule_last_year()[x.benefit_schedule_code()]),
    "the lapse ratio below its reference": lambda x, t: (
        x.lapse_cum_prev_anniv(t) < x.sel_lapse_ref and x.sel_lapse_factor(t) == 1.0),
    "the lapse ratio past its reference": lambda x, t: x.sel_lapse_factor(t) > 1.0,
    "a renewal below the shock's threshold": lambda x, t: (
        x.duration(t) > 0 and x.prem_pp(t) > x.prem_pp_py(x.duration(t) - 1)
        and x.shock_lapse_factor(t) == 1.0),
    "the shock of a renewal inside the frame": lambda x, t: (
        x.shock_lapse_factor(t) > 1.0 and x.duration(t) > x.duration_init() + 1),
    "a re-rating inside the frame": lambda x, t: (
        x.premium_form() == "revisable" and x.duration(t) > x.duration(x.t_entry())
        and x.prem_rate(t) > 0.0),
    "constante, level through a renewal": lambda x, t: (
        x.premium_form() == "constante" and x.duration(t) > 0
        and x.prem_pp(t) == x.prem_pp_py(x.duration(t) - 1)),
    "a level struck by equivalence in the frame": lambda x, t: (
        x.premium_form() == "constante" and x.level_premium() == 0.0),
    "a fee beside the cotisation": lambda x, t: x.prem_freq_fee() > 0.0,
    "a fee beside the constante level": lambda x, t: (
        x.premium_form() == "constante" and x.prem_pp(t) > x.prem_level_pp()),
    "PTIA cover on": lambda x, t: x.pols_ptia(t) > 0.0,
    "PTIA cover closed": lambda x, t: x.age(t) >= x.ptia_end_age() and x.mort_rate(t) > 0.0,
    "a lapse": lambda x, t: x.pols_lapse(t) > 0.0,
    "the final year without lapse": lambda x, t: (
        x.duration(t) == x.proj_len_y() - 1 and x.pols_lapse(t) == 0.0),
    "a refund inside the window": lambda x, t: (
        x.in_waiting(t) and x.benefit_death_pp(t) == x.prem_refund_pp(t) > 0.0),
    "a window in its second policy year": lambda x, t: (
        x.in_waiting(t) and x.duration(t) == 1
        and x.benefit_death_pp(t) > x.prem_pp_py(0)),
    "no PTIA benefit inside the window": lambda x, t: (
        x.in_waiting(t) and x.pols_ptia(t) > 0.0 and x.benefit_ptia_pp(t) == 0.0),
    "an accidental capital inside the window": lambda x, t: (
        x.in_waiting(t) and x.accident_extra_pp(t) > 0.0),
    "an accidental capital outside one": lambda x, t: (
        not x.in_waiting(t) and x.accident_extra_pp(t) > 0.0),
    "a second card, its rate its own": lambda x, t: (
        x.premium_rate_id() == "second"
        and _card(x, "second", t) != _card(x, "s3_2019", t)),
    "new business": lambda x, t: x.pols_new_biz(t) > 0.0,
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
        record = {"negative": [], "early": [], "ahead": [], "raised": [], "calls": 0,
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
    ``result_cf`` and every column of ``result_pols`` both reports hold, and S's months
    from ``d`` on summed by policy year against ``result_cf_annual``, and fail frames
    that end apart.  The cell comparison then evaluates every cell of S's but
    :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
    on, moved onto SEC's clock: the counts, the lapse ratio and its loading, the cotisations
    and their total, the decrements and the claims among them.  Each compares to 1e-9
    relative with no absolute floor, but the residuals, which keep the floor of 1e-9
    (:func:`_compare`).  An S cell this model lacked would fail it.

    The row is then recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced
    key = _row_key(sec, kind, s_point, month)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
    try:
        assert sec_proj.proj_len() == COVER[s_point] - month
        assert _compare(s_proj, sec_proj, month) == []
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

    SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
    ``result_cf`` and in every column of ``result_pols`` S's has; ``result_cf_annual`` is
    S's own, whole, the months before issue being in no policy year; and every cell of S's
    but :data:`SPLICE_EXEMPT` agrees at every argument S cached inside its own frame, moved
    ``k`` later.  Each compares as the splice compares, with no absolute floor but on the
    residuals (:func:`_compare`).  An S cell this model lacked would fail it.  Before issue
    every column of ``result_cf`` and ``result_pols`` is an exact zero, and the policies
    arrive in month ``k`` as new business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no read
    keyed by a policy year or an attained age (:data:`KEYED_READS`) has been evaluated at a
    month before issue, and no cell keyed by the policy year (:data:`BY_YEAR`) at a year
    outside the policy's own.  A count recursion based at ``t == 0`` rather than at
    ``t_entry()``, or a rate that reads its table before asking whether the month is in
    cover, still gives the right numbers.  This is the only test that sees the first, and
    the guard test sees the second too.

    The pre-issue rows are asserted present before they are asserted zero, in both reports:
    a frame that opened at issue would have none, its zeros would hold of nothing, and the
    comparisons with S, which start at issue, would not see it.  The row is then recorded
    for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced
    key = _row_key(sec, "future", s_point, -k)
    s_proj, sec_proj = _point(s, s_point), projection(sec, key)
    try:
        assert _compare(s_proj, sec_proj, -k) == []
        assert sec_proj.proj_len() == COVER[s_point] + k
        for report in ("result_cf", "result_pols"):
            frame = sec_proj.cells[report]()
            assert list(frame.index[:k]) == list(range(k)), report
            assert (frame.loc[:k - 1] == 0.0).all().all(), report
        assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == s_proj.pols_if_init()
        early = {name: sorted(args[0] for args in _cached_args(sec_proj.cells[name])
                              if args[0] < k) for name in KEYED_READS}
        early.update({name: sorted(y for y in sec_proj.cells[name].keys()
                                   if not 0 <= y < sec_proj.proj_len_y())
                      for name in BY_YEAR})
        assert not any(early.values()), f"read before issue, or past cover: {early}"
        assert all(len(sec_proj.cells[name]) for name in (*KEYED_READS, "prem_pp_py"))
    finally:
        _settle(splice_records, ("future", s_point, -k), sec, key)


# ---------------------------------------------------------------------------
# The comparison itself


def test_the_comparison_sees_an_error_an_absolute_floor_would_pass(tmp_path):
    """T2 and T3 compare with no absolute floor, in the three reports and cell by cell.

    The half-yearly payer restated at 72 stands for a millionth of a policy in S, so that
    every count and every flow of it is small: the PTIA claims of a month are near 1e-6 of a
    euro.  With the splice's References in both models the row is S's; and with the monthly
    PTIA rate one part in a million too high, an error of 1e-11 in the rate and less in what
    it makes, :func:`_compare` names it in each report and cell by cell.  At the harness's
    default floor of 1e-9 not one of the four would show it (USLIB-SEC-PLAN.md §5.2, T2,
    precised at M11).
    """
    points = _set("pols_if_init", [10], 1e-6)(_s_table())
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                            model_points=points), name=_name("small_s")),
                  SPLICED_REFS)
    sec = None
    try:
        spec = dataclasses.replace(SPEC, derived=((10, 72),), future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table),
                                      name=_name("small")), SPLICED_REFS)
        sp = _point(s, 10)
        _sweep_s(sp)
        assert _compare(sp, _row(sec, "derived", 10, 72), 72) == []
        _release(sec, _row_key(sec, "derived", 10, 72))
        rate = sec.Projection.cells["ptia_rate_mth"].formula.source
        assert rate.count("else decr_rate_mth(t)") == 1, rate
        sec.Projection.cells["ptia_rate_mth"].formula = rate.replace(
            "else decr_rate_mth(t)", "else (1.0 + 1e-6) * decr_rate_mth(t)")
        p = _row(sec, "derived", 10, 72)
        assert 0.0 < p.ptia_rate_mth(0) - sp.ptia_rate_mth(72) < 1e-10
        found = _compare(sp, p, 72)
        named = (*(f"{report}: " for report in REPORTS), "ptia_rate_mth(")
        unseen = [where for where in named
                  if not any(line.startswith(where) for line in found)]
        assert not unseen, (unseen, found[:5])
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def test_every_cell_a_comparison_leaves_out_departs_from_s(spliced, sec_model, s_model):
    """Each cell T2 and the committed rows' comparison leave out is one they must.

    A cell exempted without need is compared nowhere, and an error in it passes.  So each
    S cell of :data:`SPLICE_EXEMPT` departs from S on the anchor cell restated mid-year, on
    the splice's inputs; and each of :data:`INFLATION_CELLS`, which :func:`_continues_s`
    leaves out, on the committed ``constante`` row at 60, at the shipped inflation.  The
    conventions hold the spec's own exemptions so on the twins (T1).
    """
    s, sec = spliced
    key = _row_key(sec, "derived", 1, 54)
    try:
        for s_proj, row, month, left_out in (
                (_point(s, 1), projection(sec, key), 54, SPLICE_EXEMPT),
                (_point(s_model, 2), _row(sec_model, "derived", 2, 60), 60,
                 INFLATION_CELLS)):
            names = sorted(left_out & set(s_proj.cells))
            assert len(names) >= 5, names
            needless = [name for name in names if not twin_mismatches(
                s_proj, row, t_offset=month, exempt=set(s_proj.cells) - {name}, atol=0.0,
                codes=codes(row), arg_map=SPEC.twin_arg_map, limit=1)]
            assert not needless, f"left out, and S's: {needless}"
    finally:
        _release(sec, key)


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
      month turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative
      on a point in force past it, as the anniversary that opened the policy year does read
      without the opening state's branch.  The policy years are held to it too.
    * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from ``t_entry()``
      on read a month before it.  On a point issued later a recursion based at ``t == 0``
      reads the pre-issue zeros, so no number shows it and no argument goes negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
      model admits none (:data:`LOOK_AHEAD`).
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``FRLIB_SEC_FULL=1``.  The twins in the
    splice's table are no case's, and are left out: on them the clocks coincide, and T1
    compares them with S cell by cell.  The closed-form clock and the recursion depth are
    asserted on the committed model, in the tests after this one.
    """
    cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
    negative, early, ahead, raised, failed, idle = [], [], [], [], [], []
    for case in cases:
        record, where = _record_of(spliced, splice_records, case), _case_id(*case)
        negative += [f"{where}: {call}" for call in record["negative"]]
        early += [f"{where}: {read}" for read in record["early"]]
        ahead += [f"{where}: {read}" for read in record["ahead"]]
        raised += [f"{where}: {call}" for call in record["raised"]]
        if record["failed"]:
            failed.append(f"{where}: {record['failed']}")
        elif record["calls"] < 60:              # every monthly cell, at one month at least
            idle.append(f"{where}: {record['calls']} calls read")
    assert cases, f"the {grid} grid has no rows"
    assert not failed, f"rows that raised: {failed[:10]}"
    assert not idle, f"rows the scan read nothing of: {idle[:10]}"
    assert not raised, f"calls the full sweep found raising: {raised[:10]}"
    assert not negative, f"called before the valuation date: {negative[:10]}"
    assert not early, f"read before issue from the books: {early[:10]}"
    assert not ahead, f"read beyond t + 1: {ahead[:10]}"


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.  A
      forward recursion, through ``t - 1``, finds the month before already cached and stays
      shallow, which is why D3 is asserted on its own.  A backward recursion over the frame,
      through ``t + 1``, keeps every step within the look-ahead but opens a chain as long as
      the frame, which a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"
    assert record["swept"] == len(_committed())


# The contract's longest cover (product-spec.md, held by proj_len()): issued at
# issue_age_min, 18, with cover to cover_end_age_max, 75, 57 years.
YOUNGEST, OLDEST = 18, 75
LONGEST = 12 * (OLDEST - YOUNGEST)

# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates,
# the level-premium equivalence, Data's vectors and its first reads of its tables.  At the
# contract's longest cover a cold net_cf in the last month runs 11 cells beyond the count's
# chain, or 12 and, where a level is struck, 14 with the switches off; the count and the
# cohort's share 7, the lapse ratio 6, and the cotisations collected 8, or 10 where a level
# is struck.  16, as for uklib's Term (UKLIB-SEC-PLAN.md §6.1).  Any chain of two cells a
# month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The count, the
# lapse ratio, which the loading reads at each anniversary, and with it the cohort's share
# in force, and the cotisations collected, under a window as long as cover.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("lapse_cum", None),
               ("cohort_frac", None), ("prem_refund_pp", None))


def _cold_stack(proj, cell, args):
    """How many cells deep ``cell(*args)`` runs on ``proj``, by modelx's stack trace, and
    the cells of ``Projection`` the stack held twice or more at any point of the call, by
    name, which are those a chain recurses through: ``(deepest, recursed)``."""
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, held, deepest, recursed = [], collections.Counter(), 0, set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            space, name = re.search(r"\.(\w+)(?:\[[^]]*\])?\.(\w+)\(", text).groups()
            stack.append((space, name))
            held[space, name] += 1
            deepest = max(deepest, len(stack))
            if held[space, name] > 1 and space == "Projection":
                recursed.add(name)
        else:
            held[stack.pop()] -= 1
    return deepest, frozenset(recursed)


def _longest_rows():
    """Each premium form at the contract's longest cover, issued now and 120 months on, the
    shipped ``future_horizon_mth``: the rows, and each one's frame and ``t_entry()``.

    S point 1's twin, revisable, and S point 2's, constante, its level struck by an
    equivalence over all 57 policy years, each issued at 18 with cover to 75: frames of 684
    and 804 months.  A window as long as cover keeps the cotisations collected read in every
    month.  The shipped tables serve both, from age 18 to 74.
    """
    committed = _committed()
    rows = committed.loc[[1, 1, 2, 2]].assign(
        issue_age=YOUNGEST, cover_end_age=OLDEST, waiting_period_y=OLDEST - YOUNGEST,
        duration_mth=[0, -120, 0, -120]).set_axis([1, 2, 3, 4]).rename_axis("point_id")
    return rows, {1: (LONGEST, 0), 2: (LONGEST + 120, 120), 3: (LONGEST, 0),
                  4: (LONGEST + 120, 120)}


@pytest.fixture(scope="module")
def cold_calls(tmp_path_factory):
    """Each chain called cold, at the contract's longest cover: ``{(label, switched on,
    cell): (proj_len, t_entry, args, deepest, recursed)}``, the last two as
    :func:`_cold_stack` gives them.

    Each of :data:`CHAIN_HEADS` is called in the last month of each row of
    :func:`_longest_rows`, with :data:`SWITCHED_ON` set, so that the lapse ratio loads
    mortality and the shock reads the cotisations, and ``net_cf`` again at the shipped
    References, where it runs deepest.  Each is on a read of its own, on which nothing is
    cached, with modelx's recursion limit where the module leaves it.
    """
    rows, frames = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    cases = [(label, True, head) for label in frames for head in CHAIN_HEADS]
    cases += [(label, False, CHAIN_HEADS[0]) for label in frames]
    calls = {}
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        for label, switched, (cell, timing) in cases:
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(_set_refs(fresh, SWITCHED_ON if switched else {}), label)
                last = p.proj_len() - 1
                args = (last,) if timing is None else (last, _code(p, timing))
                calls[label, switched, cell] = (p.proj_len(), p.t_entry(), args,
                                                *_cold_stack(p, cell, args))
            finally:
                _close(fresh)
    return calls


def test_every_chain_runs_one_cell_a_month_from_a_cold_start(cold_calls):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so a
    chain of two cells a month, which gives the same numbers, needs twice the stack on every
    platform (F7); ``TD_FR_S``'s count chain runs three cells a month.  On a model just
    read, nothing is cached, so modelx's stack trace counts how deep a call runs, against
    one cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more: each of
    :data:`CHAIN_HEADS` in the last month of the frame, ``net_cf``, the deepest call a
    projection makes, among them (:func:`cold_calls`).  At the contract's longest cover, 57
    years from issue age 18, on each premium form, issued now and 120 months on, whose
    chains stop at ``t_entry()`` (:func:`_longest_rows`), each row's frame asserted first
    (UKLIB-SEC-PLAN.md §6.1, *Record — M1*, *Carried into M2 and after*).
    """
    _, frames = _longest_rows()
    found = []
    for (label, switched, cell), (months, entry, args, deepest, _) in cold_calls.items():
        assert (months, entry) == frames[label], label
        chain = args[0] - entry
        assert args[0] == months - 1, (label, cell, args)
        if not chain <= deepest <= chain + CHAIN_OVERHEAD:
            found.append(f"point {label}, switched on {switched}: {cell}{args} cold runs "
                         f"{deepest} cells deep, where one cell a month back to t_entry() "
                         f"{entry} is {chain} and {CHAIN_OVERHEAD} more are allowed")
    assert not found, found
    assert len(cold_calls) == len(frames) * (len(CHAIN_HEADS) + 1)


# The builtins that make text of what they are given, and the methods that make text of
# what they are called on, or join or format it (_text_faults), as uklib's and jplib's have
# them (UKLIB-SEC-PLAN.md, M10).
TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})

# The cells the chains recurse through, one a chain: the count, the lapse ratio, the
# cohort's share and the cotisations collected.  Each must be among those the test below
# checks.
CHAIN_CELLS = frozenset({"pols_if_at", "lapse_cum", "cohort_frac", "prem_refund_pp"})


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


def _text_faults(formula):
    """Each place a cell's ``formula``, its source, builds text, or raises other than a
    constant, as ``(line, what)``.

    Every ``raise`` must call one exception on one string constant, ``raise
    ValueError("invalid timing")``, nothing else: a message built anywhere, at the raise or
    into a local before it, is code in the cell's frame.  And nothing else in the formula
    may build text, the docstring and those constants apart: no f-string, no other string
    constant, no call of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and no name of the
    first, and no ``+`` or ``%`` with text either side (:func:`_is_text`).  A ``%`` on
    numbers, ``duration_mth(t) % 12``, builds none.
    """
    func = ast.parse(formula).body[0]
    body = func.body
    doc = (body[0].value if isinstance(body[0], ast.Expr)
           and isinstance(body[0].value, ast.Constant)
           and isinstance(body[0].value.value, str) else None)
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
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            faults.append((node.lineno, f"the text {node.value!r}"))
        elif isinstance(node, ast.Name) and node.id in TEXT_CALLS:
            faults.append((node.lineno, f"{node.id}, which makes text"))
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in TEXT_METHODS):
            faults.append((node.lineno, f".{node.func.attr}(), which makes text"))
        elif (isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mod))
                and (_is_text(node.left) or _is_text(node.right))):
            faults.append((node.lineno, "a + or % on text"))
    return sorted(set(faults))


def test_no_cell_a_chain_recurses_through_builds_text(cold_calls, sec_model):
    """No cell a cold call holds more than once builds text (JPLIB-SEC-PLAN.md §4, after
    UKLIB-SEC-PLAN.md's M10).

    A compiled cell's C frame holds the code that formats each of its messages, whether a
    run reaches it or not, and a chain holds a frame of each cell it recurses through at
    each level: a refusal formatted inside ``Term_UK_SEC``'s recursive waiver cell had its
    cold call at the longest cover need 512 KiB to 1 MiB of C stack on CI's Ubuntu runner,
    and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So every refusal of
    this model whose message is formatted sits in a cell no chain recurses through:
    ``proj_len()``, which every report reads first; ``net_cf``, which heads the count's
    chain; and ``decr_rate``, ``shock_lapse_factor``, ``prem_rate_py``, ``prem_pp_py`` and
    ``mort_rate_base_py``, which a month reads at a chain's foot.  A cell the stack held
    twice or more at any point of the calls of :func:`cold_calls` is one a chain recurses
    through, or ``claims``, whose total calls it; none of them may raise other than one
    exception on one string constant, nor build text anywhere in its formula
    (:func:`_text_faults`).  :data:`CHAIN_CELLS` must be among them, or the test would check
    less than it says.
    """
    recursed = frozenset().union(*(held for *_, held in cold_calls.values()))
    assert CHAIN_CELLS <= recursed, sorted(recursed)
    found = {name: faults for name in sorted(recursed)
             if (faults := _text_faults(sec_model.Projection.cells[name].formula.source))}
    assert not found, found
    assert _text_faults(sec_model.Projection.cells["decr_rate"].formula.source), (
        "the scan finds no text in decr_rate, whose refusal is formatted")


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, PTIA claims and lapses alone.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, BEF_DECR)``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, BEF_NB)``, is the three outflows of month ``t``, to 1e-12, and the
    count after the two insured decrements, ``BEF_LAPSE``, is the first less the first two.
    And the notes' end-of-month count, ``pols_if_at(t, AFT_DECR)``, is exactly the count
    carried into the next month before its new business, in every month: the two are one
    product in one order.  What the last month leaves is the expiring cohort, above 0 and
    ``pols_if(proj_len())``, and a month later nothing is in force.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, bef_lapse, aft = (_code(p, c) for c in TIMINGS)
        for t in range(p.proj_len()):
            claimed = p.pols_death(t) + p.pols_ptia(t)
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(claimed + p.pols_lapse(t), abs=1e-12), (
                point_id, t)
            if p.is_active(t):
                assert p.pols_if_at(t, bef_lapse) == pytest.approx(
                    p.pols_if_at(t, bef_decr) - claimed, abs=1e-12), (point_id, t)
                assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        end = p.proj_len()
        assert p.pols_if(end) == p.pols_if_at(end, bef_nb) > 0.0, point_id
        assert p.pols_if(end + 1) == p.pols_if_at(end + 1, bef_nb) == 0.0, point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end)), point_id
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


def test_result_pols_is_s_report_with_the_new_business_beside_it(sec_model, s_model):
    """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

    T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
    exempt), so it is compared here, on every twin: every column S's report has agrees
    exactly, frames ending together, and ``pols_new_biz`` holds the count in the issue
    month, ``t = 0``, and 0 in every other.  The cotisation of the point whose level is
    struck from the tariff's two sums (:func:`_level_struck`) agrees to 1e-12, and exactly
    where ``sum()`` compensates (:func:`_hold_the_sums_bits`).
    """
    table = sec_model.Data.model_point_table()
    twins = table.index[table["row_kind"] == "twin"].tolist()
    assert twins == list(S_POINTS) == sorted(s_model.Data.model_point_table().index)
    struck = {}
    for point_id in twins:
        p, sp = _point(sec_model, point_id), _point(s_model, point_id)
        mine, theirs = p.result_pols(), sp.result_pols()
        assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                      *theirs.columns[1:]] == RESULT_POLS, point_id
        assert list(mine["pols_new_biz"]) == [
            p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id
        rtol = 1e-12 if _level_struck(sp) else 0.0
        assert frame_mismatches(theirs, mine, rtol=rtol, atol=0.0) == [], point_id
        if rtol:
            struck[point_id] = (theirs, mine)
    assert list(struck) == [2]
    _hold_the_sums_bits()
    for point_id, (theirs, mine) in struck.items():
        assert frame_mismatches(theirs, mine, rtol=0.0, atol=0.0) == [], point_id


def test_result_cf_annual_is_the_frame_by_policy_year(sec_model):
    """``result_cf_annual()`` sums the projected months of each policy year (D3).

    On every committed point, its rows are the contract's policy years from the one under
    way at ``t_entry()`` to the last, each the sum of the year's months in the frame, its
    ``pols_if`` the count in the first of them.  On a point valued mid-year the first row is
    the rest of the year under way, six months of model point 13's, and the count there is
    the one at the valuation date; and the months before model point 19's issue are in no
    row, though ``duration`` would put them in policy years 0 and -1.
    """
    seen = set()
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        df, annual = p.result_cf(), p.result_cf_annual()
        first = p.policy_year(p.t_entry())
        assert annual.index.name == "policy_year", point_id
        assert list(annual.index) == list(range(first, p.proj_len_y() + 1)), point_id
        assert list(annual.columns) == list(df.columns), point_id
        for year in annual.index:
            opens = 12 * (year - 1) - p.duration_mth_init()
            months = df.loc[max(opens, p.t_entry()):opens + 11]
            seen.add(len(months))
            assert annual.at[year, "pols_if"] == months["pols_if"].iloc[0], (point_id, year)
            flows = months.drop(columns="pols_if").sum()
            assert ((annual.loc[year, flows.index] - flows).abs()
                    <= 1e-12 * flows.abs()).all(), (point_id, year)
    assert {1, 6, 12} <= seen, seen
    later = _row(sec_model, "future", 9, -13)
    assert list(later.result_cf_annual().index)[:2] == [1, 2]


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5


def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`, are
    each read with :data:`SWITCHED_ON` set before either computes anything: the switches
    that ship off, at the splice's values, so that the accidental capital, the premium
    shock, the drift and the selective-lapsation loading reach every count.  On every point
    the cash flows of ``result_cf`` and ``result_cf_annual`` and the counts of
    ``result_pols`` are 2.5 times the committed table's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``fr_sec_support``'s module docstring).  ``result_pols``'s rates and
    per-policy amounts are the committed table's exactly.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the committed table's point cached: the
    count at each timing and the claims of each kind, which no report shows, among them, and
    the two residuals, a rounding about 0 on that many policies, to the residuals' floor of
    1e-9.  And every cell outside :data:`COUNTED` (the cotisations and their total, the
    benefits, the lapse ratio and the cohort's share in force, which the mortality loading
    reads, the factors, the rates, both clocks, the flags) agrees bit for bit at every
    argument that sweep cached.  So a flow that dropped the count, or read it as whole
    policies, which a table of counts of 1 hides from every comparison with S and a count
    doubled hides here, fails, and so does a lapse ratio that divided the lapses by the
    count, as S's does, which moves the mortality it loads by an ulp (USLIB-SEC-PLAN.md
    §5.2, T4, precised at M11).  Each counted cell but the residuals is nonzero on some
    point.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted = sorted(COUNTED - set(REPORTS))
    nonzero = set()
    try:
        for model in (base, scaled):
            _set_refs(model, SWITCHED_ON)
        for key, scaled_key in zip(point_keys(base), point_keys(scaled)):
            one, many = projection(base, key), projection(scaled, scaled_key)
            sweep(one)
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_POLICY]
                want = COUNT_FACTOR * b[flows]
                bad = ((d[flows] - want).abs() > 1e-12 * want.abs()).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                held = [c for c in b.columns if c in PER_POLICY]
                assert len(held) == (len(PER_POLICY) if report == "result_pols" else 0)
                assert d[held].equals(b[held]), (key, report)
            for name in counted:
                floor = 1e-9 if name in RESIDUALS else 0.0
                for args in _cached_args(one.cells[name]):
                    want = COUNT_FACTOR * one.cells[name](*args)
                    got = many.cells[name](*args)
                    assert abs(got - want) <= floor + 1e-12 * abs(want), (
                        key, name, args, got, want)
                    if want != 0.0 and name not in RESIDUALS:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        _close(scaled)
        _close(base)
    want = set(counted) - RESIDUALS
    assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


def _month_on(p):
    """The columns that restate ``p``, a point on the books at ``t = 0``, a month on: what
    this model carries into its month 1, before that month's own event (D6)."""
    d = p.duration_mth(1)
    year = p.duration(0)
    return dict(
        duration_mth=d, policy_count=p.pols_if_at(1, _code(p, "BEF_NB")),
        lapse_cum_init=p.lapse_cum(1), lapse_cum_prev_anniv_init=p.lapse_cum_prev_anniv(1),
        cohort_frac_init=p.cohort_frac(1),
        tariff_factor_init=(p.tariff_factor_init()
                            * (1.0 + p.tariff_drift) ** (year - p.duration_init())),
        prem_pp_init=p.prem_pp(0),
        prem_pp_prev_init=(p.prem_pp_py(year - 1) if d > 12 and d % 12 != 0
                           else float("nan")),
        prem_refund_pp_init=p.prem_refund_pp(0),
        level_premium=(p.prem_level_pp() if p.premium_form() == "constante"
                       else p.level_premium()))


def test_a_point_restated_a_month_on_continues_its_own_flows(tmp_path):
    """The state a point carries into a month is the state its month opens with (T4, D6).

    Each committed point on the books at ``t = 0`` with more than a month of cover is
    restated a month on, opened with what this model carries into its month 1
    (:func:`_month_on`): its count, ``pols_if_at(1, "BEF_NB")``; the lapse ratio, its
    year-opening value and the cohort's share there; the drift given by the policy year of
    month 0, that year's cotisation, and, mid-year from the second policy year on, the year
    before's; the cotisations collected, month 0's among them; and on the ``constante`` form
    the level.  The restatement must continue the point's own frames, its row ``t`` the
    point's row ``t + 1``, in ``result_cf`` and ``result_pols``, to 1e-9 relative with no
    absolute floor.  Scaling every count alike cannot see a flow weighted by the count a
    point opened with rather than the one in force in its month, and the splice sees only
    S's states: this sees both, on this model's own.  It runs with :data:`SPLICED_REFS`,
    every switch on and inflation at 0, set on each model as it is read (K7): the
    restatement moves the valuation date a month on, and expense inflation, on the valuation
    clock, would step a month apart by design (D7).  Among the points are one valued on an
    anniversary, whose renewal is month 0's and in the state it carries on; one whose month
    1 is the first of its year; and the twins, issued at ``t = 0``.
    """
    table = _committed()
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path / "base", table),
                                    name=_name("month_on")), SPLICED_REFS)
    rows, pairs, frames = [], [], {}
    try:
        top = table.index.max()
        for label in table.index[table["duration_mth"] >= 0]:
            p = _point(model, label)
            if p.proj_len() < 2:
                continue
            top += 1
            row = table.loc[[label]].assign(**_month_on(p))
            row.index = pd.Index([top], name="point_id")
            rows.append(row)
            pairs.append((label, top))
            frames[label] = {r: p.cells[r]() for r in ("result_cf", "result_pols")}
            _release(model, _key(model, label))
    finally:
        _close(model)
    assert len(pairs) == 19, pairs
    assert {table.at[label, "duration_mth"] % 12 for label, _ in pairs} >= {0, 6}
    restated = _set_refs(mx.read_model(
        _sec_inputs(tmp_path / "on", pd.concat([table, *rows])), name=_name("month_on")),
        SPLICED_REFS)
    found = []
    try:
        for label, moved in pairs:
            p = _point(restated, moved)
            for report, frame in frames[label].items():
                found += [f"point {label} restated as {moved}, {report}: {line}"
                          for line in frame_mismatches(
                              frame, p.cells[report](), t_offset=1, atol=0.0,
                              columns=[c for c in frame if c != "pols_new_biz"])]
            _release(restated, _key(restated, moved))
    finally:
        _close(restated)
    assert not found, found[:20]


def test_the_checks_close_on_ten_million_policies(tmp_path):
    """``check_pols_roll_fwd`` and ``check_decrement_closure`` scale their tolerances with
    the count, and close at 1e7.

    A residual is rounding on that many policies, so each check holds it to 1e-10 times
    ``max(policy_count(), 1)``, where its tolerance unscaled would be 1e-10: at the counts
    the other tests use, one policy or less, the two are one.  ``TD_FR_S`` scales by
    ``pols_if_init()``, which here is 0 on a point issued at the valuation date, the count
    entering as new business.  So every committed point is projected from a copy where
    each counts ten million policies: both checks close on each, and on some point the
    largest residual of each exceeds the unscaled 1e-10, so the scaling is what closes it
    (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            p = projection(model, key)
            assert p.policy_count() == 1e7
            assert p.check_pols_roll_fwd() is True, point_id
            assert p.check_decrement_closure() is True, point_id
            for check in RESIDUALS:
                worst = max(abs(p.cells[check](t)) for t in range(p.proj_len()))
                if worst > 1e-10:
                    past.add(check)
            _release(model, key)
    finally:
        _close(model)
    assert past == RESIDUALS, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 12 the twins of S's points; 13, the anchor cell
# at 54; 14, the constante point on its fifth anniversary; 15, the monthly payer at 30; 16,
# inside the délai d'attente at 6; 17, the quarterly payer at 90; 18, the anchor cell in its
# last month; 19, issued 13 months on; 20 and 21, read under a drift, at 66 and 72.  A
# {file} in a message is the table's filename: every case is read by one model, from a file
# of its own (the malformed fixture).


def _drop(column):
    return lambda table: table.drop(columns=column)


def _relabel(old, new):
    return lambda table: table.rename(index={old: new})


def _plus(column, point, by):
    """An edit that adds ``by`` to ``column`` at ``point``."""
    return lambda table: _set(column, [point], table.at[point, column] + by)(table)


def _restate(point, columns):
    """An edit that writes each of ``columns``, ``{column: value}``, at ``point``."""
    return _then(*(_set(column, [point], value) for column, value in columns.items()))


_BLANK = float("nan")
_COUNT = "{file}: policy_count must be a number, 0 or more; it is not at point_id "
_MONTHS = ("{file}: duration_mth must be a whole number of months below 2**53; it is not "
           "at point_id ")
_SHARE = "a number from 0 to 1, a share of the issued cohort; it is not at point_id "
_NOT_YET = " on a policy not yet in force, duration_mth 0 or less; it is not at point_id "
_PREV = ("{file}: prem_pp_prev_init must be a number above 0 on a policy valued mid-year "
         "from its second policy year on; it is not at point_id ")
_NO_PREV = ("{file}: prem_pp_prev_init must be blank but on a policy valued mid-year from "
            "its second policy year on, the only one whose last renewal's rise is history; "
            "it is not at point_id ")
_WHOLE = "must be a whole number below 2**53, 0 or more; it is not at point_id "
_LEVEL = ("must be at least level_premium, to a cent, on a constante policy in force, its "
          "annual cotisation the level one and the fee; it is not at point_id ")
_PAID = ("{file}: prem_refund_pp_init must be the cotisations collected since issue: "
         "prem_pp_prev_init where it is given, and the instalments of prem_pp_init due "
         "before month 0, exactly up to 23 months in force and at least from 24, to a cent "
         "and a half and half a cent for each instalment; it is not at point_id ")

# The monthly payer of the committed table, 15, restated at 23 months and at 7, and what its
# own cotisations make its total there: a year's 12 instalments and 11 of the next, 23 that
# rule 16 allows 13 cents for, and 7 of the first year, that it allows 5 for.
_AT_23 = {"duration_mth": 23}, 1016.4 + 1099.6 * 11 / 12
_AT_7 = {"duration_mth": 7, "prem_pp_prev_init": float("nan"),
         "lapse_cum_prev_anniv_init": 0.0}, 1099.6 * 7 / 12

# The columns a formula or a check reads, after point_id, in the order Data asks for them:
# the count and the clock, the opening state, and the contract's.  And the two a label alone
# returns, which Data does not ask for.
READ_COLUMNS = ("policy_count", "duration_mth", *OPENING, "level_premium", "premium_form",
                "benefit_shape", "sex", "smoker", "premium_rate_id", "benefit_schedule_id",
                "prem_freq", "issue_age", "cover_end_age", "ptia_end_age",
                "waiting_period_y", "sum_assured", "rating_factor", "accident_multiplier")
LABEL_COLUMNS = ("policy_id", "issue_date")

MALFORMED = [
    ("no point_id column", lambda t: t.reset_index(drop=True),
     "{file} has no point_id column"),
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in READ_COLUMNS],
    ("a repeated point_id", _relabel(13, 12),
     "{file}: point_id [12] appears more than once"),
    ("a blank count", _set("policy_count", [14], _BLANK), _COUNT + "[14]"),
    ("a text count", _set("policy_count", [1, 15], "two"), _COUNT + "[1, 15]"),
    ("a negative count", _set("policy_count", [19], BELOW_0), _COUNT + "[19]"),
    ("an infinite count", _set("policy_count", [13], math.inf), _COUNT + "[13]"),
    ("a fraction of a month", _set("duration_mth", [13], 54.5), _MONTHS + "[13]"),
    ("a blank duration", _set("duration_mth", [13, 17], _BLANK), _MONTHS + "[13, 17]"),
    ("a text duration", _set("duration_mth", [16], "six"), _MONTHS + "[16]"),
    ("an infinite duration", _set("duration_mth", [16], math.inf), _MONTHS + "[16]"),
    ("a duration of 2**53", _set("duration_mth", [18], WHOLE), _MONTHS + "[18]"),
    ("issued past the horizon", _set("duration_mth", [12, 19], -121),
     "{file}: duration_mth must be -120 or more, a policy issued at most 120 months after "
     "the valuation date; it is not at point_id [12, 19]"),

    ("a lapse ratio above 1", _set("lapse_cum_init", [13], ABOVE_1),
     "{file}: lapse_cum_init must be " + _SHARE + "[13]"),
    ("a lapse ratio below 0", _set("lapse_cum_init", [15], BELOW_0),
     "{file}: lapse_cum_init must be " + _SHARE + "[15]"),
    ("a blank lapse ratio", _set("lapse_cum_init", [1, 17], _BLANK),
     "{file}: lapse_cum_init must be " + _SHARE + "[1, 17]"),
    ("a year-opening ratio above 1", _set("lapse_cum_prev_anniv_init", [17], ABOVE_1),
     "{file}: lapse_cum_prev_anniv_init must be " + _SHARE + "[17]"),
    ("a text year-opening ratio, and one below 0", _then(
        _set("lapse_cum_prev_anniv_init", [13], "some"),
        _set("lapse_cum_prev_anniv_init", [17], BELOW_0)),
     "{file}: lapse_cum_prev_anniv_init must be " + _SHARE + "[13, 17]"),
    ("a cohort's share above 1", _set("cohort_frac_init", [16], ABOVE_1),
     "{file}: cohort_frac_init must be " + _SHARE + "[16]"),
    ("a negative cohort's share", _set("cohort_frac_init", [16], BELOW_0),
     "{file}: cohort_frac_init must be " + _SHARE + "[16]"),
    ("a blank cohort's share", _set("cohort_frac_init", [18], _BLANK),
     "{file}: cohort_frac_init must be " + _SHARE + "[18]"),
    ("a card's factor of 0", _set("tariff_factor_init", [20], 0.0),
     "{file}: tariff_factor_init must be a number above 0; it is not at point_id [20]"),
    ("an infinite card's factor", _set("tariff_factor_init", [21], math.inf),
     "{file}: tariff_factor_init must be a number above 0; it is not at point_id [21]"),
    ("a blank card's factor", _set("tariff_factor_init", [1, 21], _BLANK),
     "{file}: tariff_factor_init must be a number above 0; it is not at point_id [1, 21]"),
    ("a negative cotisation", _set("prem_pp_init", [13], BELOW_0),
     "{file}: prem_pp_init must be a number, 0 or more; it is not at point_id [13]"),
    ("an infinite cotisation", _set("prem_pp_init", [13], math.inf),
     "{file}: prem_pp_init must be a number, 0 or more; it is not at point_id [13]"),
    ("a text cotisation", _set("prem_pp_init", [14], "level"),
     "{file}: prem_pp_init must be a number, 0 or more; it is not at point_id [14]"),
    ("a negative total collected", _set("prem_refund_pp_init", [16], BELOW_0),
     "{file}: prem_refund_pp_init must be a number, 0 or more; it is not at point_id [16]"),
    ("a blank total collected", _set("prem_refund_pp_init", [17], _BLANK),
     "{file}: prem_refund_pp_init must be a number, 0 or more; it is not at point_id [17]"),
    ("an infinite total collected", _set("prem_refund_pp_init", [17], math.inf),
     "{file}: prem_refund_pp_init must be a number, 0 or more; it is not at point_id [17]"),

    *[(f"{column} {value} before issue", _set(column, [1, 19], value),
       f"{{file}}: {column} must be {held}" + _NOT_YET + "[1, 19]")
      for column, value, held in (
          ("lapse_cum_init", 0.1, 0), ("lapse_cum_prev_anniv_init", 0.1, 0),
          ("cohort_frac_init", 0.9, 1), ("tariff_factor_init", 1.02, 1),
          ("prem_pp_init", 296.0, 0), ("prem_refund_pp_init", 296.0, 0))],
    ("no cotisation in force", _set("prem_pp_init", [13, 16], 0.0),
     "{file}: prem_pp_init must be above 0 on a policy in force, whose first instalment "
     "fell due at issue; it is not at point_id [13, 16]"),
    ("nothing collected in force", _set("prem_refund_pp_init", [17], 0.0),
     "{file}: prem_refund_pp_init must be above 0 on a policy in force, whose first "
     "instalment fell due at issue; it is not at point_id [17]"),
    ("a policy in force of a cohort of none", _set("cohort_frac_init", [14], 0.0),
     "{file}: cohort_frac_init must be above 0 where policy_count is, a point with a "
     "policy in force having some of its cohort in force; it is not at point_id [14]"),
    ("more than the cohort, lapsed and in force",
     _set("cohort_frac_init", [13], 1.0000016 - 0.332822926626222),
     "{file}: lapse_cum_init and cohort_frac_init must come to at most 1, the shares of "
     "the issued cohort lapsed and still in force, to 1.5e-6; they do not at point_id "
     "[13]"),
    ("a lapse ratio at an anniversary before any",
     _set("lapse_cum_prev_anniv_init", [16], 0.01),
     "{file}: lapse_cum_prev_anniv_init must be 0 on a policy in force fewer than 12 "
     "months, whose policy year opened at issue; it is not at point_id [16]"),
    ("two ratios at one anniversary",
     _set("lapse_cum_prev_anniv_init", [14, 21], 0.3525),
     "{file}: lapse_cum_prev_anniv_init must be lapse_cum_init on a policy valued on an "
     "anniversary, whose policy year opens at the valuation date; it is not at point_id "
     "[14, 21]"),
    ("a lapse ratio that fell", _set("lapse_cum_prev_anniv_init", [13], 0.332823),
     "{file}: lapse_cum_prev_anniv_init must be at most lapse_cum_init, the share lapsed "
     "since issue never falling; it is not at point_id [13]"),
    ("a re-rating in the first policy year", _set("tariff_factor_init", [16], 1.02),
     "{file}: tariff_factor_init must be 1 on a policy in force 12 months or fewer, whose "
     "first anniversary falls in month 0 or later; it is not at point_id [16]"),
    ("a re-rating at the first anniversary, month 0's own",
     _then(_set("duration_mth", [14], 12), _set("tariff_factor_init", [14], 1.02)),
     "{file}: tariff_factor_init must be 1 on a policy in force 12 months or fewer, whose "
     "first anniversary falls in month 0 or later; it is not at point_id [14]"),
    ("no cotisation of the year before", _set("prem_pp_prev_init", [13, 15], _BLANK),
     _PREV + "[13, 15]"),
    ("a cotisation of the year before of 0", _set("prem_pp_prev_init", [17], 0.0),
     _PREV + "[17]"),
    ("an infinite cotisation of the year before",
     _set("prem_pp_prev_init", [17], math.inf), _PREV + "[17]"),
    ("a text cotisation of the year before", _set("prem_pp_prev_init", [13], "less"),
     _PREV + "[13]"),
    ("a cotisation of the year before at an anniversary",
     _set("prem_pp_prev_init", [14], 3914.39), _NO_PREV + "[14]"),
    ("a cotisation of the year before in the first year",
     _set("prem_pp_prev_init", [16], 296.0), _NO_PREV + "[16]"),
    ("a cotisation of the year before on new business",
     _set("prem_pp_prev_init", [2, 19], 0.0), _NO_PREV + "[2, 19]"),
    ("a text where none is read", _set("prem_pp_prev_init", [16], "none"),
     _NO_PREV + "[16]"),

    ("an unknown premium form", _set("premium_form", [3, 13], "level"),
     "{file}: premium_form must be revisable or constante; it is not at point_id [3, 13]"),
    ("a blank premium form", _set("premium_form", [1], _BLANK),
     "{file}: premium_form must be revisable or constante; it is not at point_id [1]"),
    ("a decreasing capital", _set("benefit_shape", [13], "decreasing"),
     "{file}: benefit_shape must be constant; it is not at point_id [13]"),
    ("an unknown sex", _set("sex", [8], "X"),
     "{file}: sex must be M or F; it is not at point_id [8]"),
    ("an unknown smoker status", _set("smoker", [5, 17], "Y"),
     "{file}: smoker must be N or S; it is not at point_id [5, 17]"),
    ("a card the file lacks", _set("premium_rate_id", [13], "s3_2021"),
     "{file}: premium_rate_id must be a rate_id of premium_rate_table.csv; it is not at "
     "point_id [13]"),
    ("a schedule the file lacks", _set("benefit_schedule_id", [1, 13], "falling"),
     "{file}: benefit_schedule_id must be a schedule_id of benefit_schedule.csv; it is not "
     "at point_id [1, 13]"),
    ("a mode the file lacks", _set("prem_freq", [4], "weekly"),
     "{file}: prem_freq must be a prem_freq of freq_loading_table.csv; it is not at "
     "point_id [4]"),
    ("half a year of age", _set("issue_age", [7], 40.5),
     "{file}: issue_age " + _WHOLE + "[7]"),
    ("an issue age of 2**53", _set("issue_age", [7], WHOLE),
     "{file}: issue_age " + _WHOLE + "[7]"),
    ("a blank end of cover", _set("cover_end_age", [13], _BLANK),
     "{file}: cover_end_age " + _WHOLE + "[13]"),
    ("an end of cover of 2**53", _set("cover_end_age", [13], WHOLE),
     "{file}: cover_end_age " + _WHOLE + "[13]"),
    ("a negative end of PTIA cover", _set("ptia_end_age", [13], -1),
     "{file}: ptia_end_age " + _WHOLE + "[13]"),
    ("an end of PTIA cover of 2**53", _set("ptia_end_age", [13], WHOLE),
     "{file}: ptia_end_age " + _WHOLE + "[13]"),
    ("a window of half a year", _set("waiting_period_y", [9, 16], 0.5),
     "{file}: waiting_period_y " + _WHOLE + "[9, 16]"),
    ("a window of 2**53 years", _set("waiting_period_y", [9], WHOLE),
     "{file}: waiting_period_y " + _WHOLE + "[9]"),
    ("a text window", _set("waiting_period_y", [9], "one"),
     "{file}: waiting_period_y " + _WHOLE + "[9]"),
    ("no capital", _set("sum_assured", [12], 0.0),
     "{file}: sum_assured must be a number above 0; it is not at point_id [12]"),
    ("an infinite capital", _set("sum_assured", [12], math.inf),
     "{file}: sum_assured must be a number above 0; it is not at point_id [12]"),
    ("a rating of 0", _set("rating_factor", [5], 0.0),
     "{file}: rating_factor must be a number above 0; it is not at point_id [5]"),
    ("a blank rating", _set("rating_factor", [5], _BLANK),
     "{file}: rating_factor must be a number above 0; it is not at point_id [5]"),
    ("a negative level cotisation", _set("level_premium", [1, 3], -1.0),
     "{file}: level_premium must be a number, 0 or more; it is not at point_id [1, 3]"),
    ("a blank level cotisation", _set("level_premium", [2], _BLANK),
     "{file}: level_premium must be a number, 0 or more; it is not at point_id [2]"),
    ("an accidental capital below the capital", _set("accident_multiplier", [6], 0.99),
     "{file}: accident_multiplier must be a number, 1 or more; it is not at point_id [6]"),
    ("no level on a constante policy in force", _set("level_premium", [14], 0.0),
     "{file}: level_premium must be above 0 on a constante policy in force, the cotisation "
     "struck when it was written; it is not at point_id [14]"),
    ("a constante cotisation two cents below its level", _plus("prem_pp_init", 14, -0.02),
     "{file}: prem_pp_init " + _LEVEL + "[14]"),
    ("a constante year before two cents below its level",
     _then(_set("duration_mth", [14], 61), _set("prem_pp_prev_init", [14], 3914.37)),
     "{file}: prem_pp_prev_init " + _LEVEL + "[14]"),
    ("three cents too little collected mid-year",
     _set("prem_refund_pp_init", [13], 5234.97), _PAID + "[13]"),
    ("three cents too little collected in the first year",
     _plus("prem_refund_pp_init", 16, -0.03), _PAID + "[16]"),
    ("three cents too much collected in the first year",
     _plus("prem_refund_pp_init", 16, 0.03), _PAID + "[16]"),
    *[(f"13.5 cents too {what} collected on 23 monthly instalments",
       _restate(15, {**_AT_23[0], "prem_refund_pp_init": _AT_23[1] + by}), _PAID + "[15]")
      for what, by in (("much", 0.135), ("little", -0.135))],
    ("5.5 cents too much collected on 7 monthly instalments",
     _restate(15, {**_AT_7[0], "prem_refund_pp_init": _AT_7[1] + 0.055}), _PAID + "[15]"),
    ("5 cents too little collected on 6 quarterly instalments",
     _set("prem_refund_pp_init", [17], 3344.4 + 3640.8 / 2 - 0.05), _PAID + "[17]"),
    ("the renewal at 12 months already in the extract",
     lambda table: _restate(13, {
         "duration_mth": 12, "prem_pp_init": 1695.0, "prem_pp_prev_init": _BLANK,
         "lapse_cum_prev_anniv_init": table.at[13, "lapse_cum_init"],
         "prem_refund_pp_init": 1575.0})(table), _PAID + "[13]"),
    ("the closing year not collected at an anniversary",
     _set("prem_refund_pp_init", [14, 21], 483.94), _PAID + "[14, 21]"),
    ("an instalment too few on a quarterly payer",
     _set("prem_refund_pp_init", [17], 3344.4 + 3640.8 / 4), _PAID + "[17]"),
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
        files[case] = f"malformed_{number:03d}_sec.csv"
        temp_inputs(root, model_path(SEC), model_points=edit(_committed()),
                    model_point_file=files[case])
    assert len(files) == len(MALFORMED), "two cases under one name"
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    _close(model)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

    Every column a formula or a check reads is asked for by name, its labels first; every
    column's values are held to their rule, a whole number below ``2**53`` at exactly
    ``2**53`` too; and the message is held whole (:data:`MALFORMED`).
    """
    model, files = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table, message.format(file=files[case]))


# An extract's labels: none is its position plus one, as every committed label is.
EXTRACT_LABELS = tuple(range(100 + len(_committed()), 100, -1))


def _relabelled(message, relabel):
    """``message`` with every ``point_id [...]`` list it holds relabelled by ``relabel``."""
    def labels(match):
        return "point_id [" + ", ".join(str(relabel[int(p)]) for p in
                                        match.group(1).split(", ")) + "]"
    return re.sub(r"point_id \[(\d+(?:, \d+)*)\]", labels, message)


@pytest.fixture(scope="module")
def malformed_extract(tmp_path_factory):
    """:data:`MALFORMED`'s tables as an extract labels its rows, each a file of its own.

    Each case's table is the committed one with its fault, made by its own labels, and
    then relabelled :data:`EXTRACT_LABELS`, in order, so that no label is its position
    plus one.  One model reads them all, as :func:`malformed` reads its files.  Returns
    ``(model, {case: filename}, {committed label: extract label})``.
    """
    root = tmp_path_factory.mktemp("malformed_extract")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"extract_{number:03d}_sec.csv"
        table = edit(_committed()).rename(index=relabel)
        temp_inputs(root, model_path(SEC), model_points=table, model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed_extract"))
    yield model, files, relabel
    _close(model)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_row_of_an_extract_is_refused_naming_its_label(malformed_extract, case,
                                                                    edit, message):
    """Each refusal names the extract's labels, never the rows' positions (T5).

    The committed labels are their positions plus one, so a check that named a row by its
    place in the table, ``idx + 1``, would pass every case of :data:`MALFORMED`.  On the
    extract each label is another, and each case's message names the extract's.
    """
    model, files, relabel = malformed_extract
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message, relabel).format(file=files[case]))


# Data.future_horizon_mth's values, and what the committed table, whose one future point is
# issued 13 months on, does at each: None where it reads, or the refusal's kind, a policy
# issued "later" than the horizon, "none" at all to be issued, or the horizon "off" its
# domain, a whole number of months, 0 or more, below 2**53, whichever type it is written in.
HORIZONS = [(13, None), (12, "later"), (0, "none"), (13.0, None), (-1, "off"),
            (12.5, "off"), (math.nan, "off"), (math.inf, "off"), (-math.inf, "off"),
            (WHOLE, "off"), (WHOLE - 1, None), (120, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is the waiting-period point issued 13 months on.
    It reads at the shipped 120 months and at 13, the shortest horizon that admits it, and
    is refused at 12, by name.  At 0 the model takes no future new business, D4's fallback
    for a product that cannot support it, and the message says so.  A horizon that is not a
    whole number of months, 0 or more, below ``2**53``, is itself refused, a NaN and an
    infinity among them: either would admit every policy.  A whole number written as a
    float, ``13.0``, reads as 13 does, and ``2**53 - 1``, the largest whole number the
    compiled model holds exactly, reads; ``2**53`` does not.  Setting the Reference clears
    the table, so each value is read afresh.
    """
    future = _label(_committed(), "future", 9, -13)
    refusals = {
        "later": f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 "
                 f"months after the valuation date; it is not at point_id [{future}]",
        "none": f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                f"business; it is not at point_id [{future}]",
        "off": "future_horizon_mth must be a whole number of months, 0 or more, below "
               "2**53, not {}"}
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
            else:
                _refused(model.Data.model_point_table,
                         refusals[kind].format(float(horizon)))
    finally:
        _close(model)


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


CHECKS = ("check_pols_roll_fwd", "check_decrement_closure", "check_ptia_gate",
          "check_no_cash_value")


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point at or past the end of its cover has no frame, and ``proj_len()`` refuses it.

    The anchor cell's committed row in its last covered month, 203, is moved on a month, to
    the policy month cover ends, 204, and a month past it.  That is a rule of the product,
    not of the table: it needs the cover's years, read where the frame is defined, so the
    table reads, and the point is refused on its first projection, every report and check
    with it, rather than projecting nothing while every check passes.  A loop over the block
    would meet the point only when it reached it, after projecting the points before it, so
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing before.  The month before, the committed row,
    projects one month.
    """
    last = _label(_committed(), "derived", 1, 203)
    message = ("point_id {}: duration_mth {} is at or past the end of cover, policy month "
               "204")
    for month, before in ((204, _BLANK), (205, 6690.0)):
        model = _read_edited(tmp_path / str(month), _then(
            _set("duration_mth", [last], month), _set("prem_pp_prev_init", [last], before)))
        try:
            assert len(model.Data.model_point_table()) == len(_committed())
            p = _point(model, last)
            for name in (*REPORTS, *CHECKS):
                _refused(p.cells[name], message.format(last, month))
        finally:
            _close(model)
    shipped = mx.read_model(model_path(SEC), name=_name("last"))
    try:
        assert len(_point(shipped, last).result_cf()) == 1
    finally:
        _close(shipped)
    runner = tmp_path / "204" / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message.format(last, 204) in done.stderr.decode(errors="replace")


# What the contract does not issue, refused by proj_len() as a point past cover is, as
# (case, the table's edit, the References set, the point, the message, and the frame the
# point projects at the shipped References, or None).  Data reads any whole age, as
# TD_FR_S does, so each reads.  The product issues from 18 to 65 and covers to 75
# (product-spec.md), and the compiled caches are sized from those.  Each bound is refused
# just past it here, and accepted at it in the edges test.  And each bound, moved past a
# committed twin, refuses it, which at the shipped bound projects its frame: the Reference
# is what refuses it.
NOT_ISSUED = [
    ("an issue age of 17", _set("issue_age", [10], 17), {}, 10,
     "point_id 10: the issue age, 17, is below issue_age_min, 18", None),
    ("an issue age below a bound raised to 31", None, {"issue_age_min": 31}, 10,
     "point_id 10: the issue age, 30, is below issue_age_min, 31", 420),
    ("an issue age of 66", _set("issue_age", [11], 66), {}, 11,
     "point_id 11: the issue age, 66, is above issue_age_max, 65", None),
    ("an issue age above a bound lowered to 64", None, {"issue_age_max": 64}, 11,
     "point_id 11: the issue age, 65, is above issue_age_max, 64", 120),
    ("cover to 76", _set("cover_end_age", [1], 76), {}, 1,
     "point_id 1: the cover runs to attained age 76, past cover_end_age_max, 75", None),
    ("cover past a bound lowered to 74", None, {"cover_end_age_max": 74}, 1,
     "point_id 1: the cover runs to attained age 75, past cover_end_age_max, 74", 204),
    ("cover that ends at issue", _set("cover_end_age", [7], 40), {}, 7,
     "point_id 7: the cover ends at attained age 40, at or before the issue age, 40: it "
     "covers no month", None),
    ("cover that ends before issue", _set("cover_end_age", [7], 39), {}, 7,
     "point_id 7: the cover ends at attained age 39, at or before the issue age, 40: it "
     "covers no month", None),
]


@pytest.mark.parametrize("case, edit, refs, point, message, frame", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    frame):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.1).

    ``TD_FR_S`` projects any issue age its tables reach, a cover past 75 until a lookup
    fails, and a cover that ends at issue as an empty frame on which every check holds, and
    so would modelx here, but the contract writes none of them, and the compiled model's
    caches are sized from the contract: a frame of at most 57 years and the horizon,
    attained ages from 18 to 74.  So the frame refuses such a point, naming it, as it
    refuses a point past its cover, and every report with it (:data:`NOT_ISSUED`): each
    bound just past it, and each bound moved past a committed twin, which projects at the
    shipped bound, on a model read afresh.  A bound off by one, or a refusal lost, lets a
    point through.  The table reads either way.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        _set_refs(model, refs)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, point).result_cf, message)
    finally:
        _close(model)
    if frame is not None:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) == frame
        finally:
            _close(shipped)


# The error the platform's power raises past the largest float, as Python words it.
OVERFLOWED = f"OverflowError: {(errno.ERANGE, os.strerror(errno.ERANGE))}"

# result_pols alone prints where a cash flow is not a finite number, or the power that
# overflows is the inflation's, which no count or rate reads.
CASH_ALONE = ("comm_rate_init", "comm_rate_renew", "expense_infl")


def _past_1(month, total, death, ptia, ratio):
    """The line ``decr_rate(month)`` raises on point 1 past 1 (§6.1)."""
    return (f"ValueError: point_id 1: the insured decrement decr_rate({month}) is {total}, "
            f"not a number from 0 to 1: an annual death rate of {death} and an annual PTIA "
            f"rate of {ptia}, under ptia_ratio {ratio}")


def _shock_past(month, beta, g0, point=1):
    """The line ``shock_lapse_factor(month)`` raises at a multiplier that is infinite."""
    return (f"ValueError: point_id {point}: the premium-shock multiplier "
            f"shock_lapse_factor({month}) is inf, not a finite number, under "
            f"shock_lapse_beta {beta} and shock_lapse_g0 {g0}")


def _not_finite(point, month, net, premiums, claims, expenses):
    """The message ``net_cf(month)`` refuses a cash flow that is not finite with."""
    return (f"point_id {point}: net_cf({month}) is {net}, not a finite number: premiums of "
            f"{premiums}, claims of {claims} and expenses of {expenses}")


# Each Reference's domain, held by proj_len() at both edges, as (case, the References set,
# the point whose twin is read, the message where refused, and what the point does where
# accepted: None where its reports project in finite floats, or the line its reports raise,
# type and message, where a later rule refuses the point, where a computed value leaves its
# range, and where an amount or a power passes the largest float).  NaN and the infinities
# are outside every domain: TD_FR_S reads shock_lapse_beta and shock_lapse_g0, sel_lapse_ref
# and ptia_ratio through a max or a min, which lose a NaN or read an infinity as their
# bound; tech_rate and tariff_drift through powers with no real value or a changing sign
# below -1; and the bounds of the contract stand in comparisons a NaN switches off.  Each is
# refused at the nearest value outside each edge of its domain, and accepted at the edge
# itself; and at a value written as an int, which each message prints as the float it is, as
# the compiled model, which holds a C double, does.  And each a finite number is asked of
# is refused at an infinity in single precision, beside which numpy casts the largest double
# to an infinity too, so that a bare comparison with it lets one through.  issue_age_min,
# issue_age_max and cover_end_age_max are whole numbers below 2**53, which the compiled
# model holds as long long: each is refused at a fraction and at exactly 2**53, and its
# largest whole number accepted, or refused by a later rule.
def _domain(ref, rule, accepted, refused, point=1, also=None):
    """The DOMAINS cases of ``ref``: each of ``accepted`` is accepted, and its reports do
    what ``accepted`` maps it to; each of ``refused`` is refused by the domain's ``rule``,
    and NaN and the infinities by it too.  ``also`` are References set beside it."""
    also = also or {}
    message = f"point_id {point}: {ref} must be {rule}, not {{}}"
    if not isinstance(accepted, dict):
        accepted = dict.fromkeys(accepted)
    cases = [(f"{ref}={value!r}", {**also, ref: value}, point, None, report)
             for value, report in accepted.items()]
    return cases + [(f"{ref}={value!r}", {**also, ref: value}, point,
                     message.format(float(value)), None)
                    for value in (*refused, math.nan, math.inf, -math.inf)]


_FINITE_0 = "a finite number, 0 or more"
_FROM_0_TO_1 = "a number from 0 to 1"
_BOUNDED = "a whole number below 2**53, 0 or more"
_NOT_WHOLE = (-1, 0.5, 57.5, WHOLE, 1e300)
_SINGLE = np.float32("inf")
_LOADED = {"sel_lapse_lambda": 0.25}
_SHOCKED = {"shock_lapse_beta": 1.5}
DOMAINS = [
    *_domain("ptia_ratio", _FINITE_0, {0.0: None, BIG: _past_1(0, 1.004, 0.004, 1.0, BIG)},
             (BELOW_0, -1, _SINGLE)),
    *_domain("suicide_year1_factor", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1, 2)),
    *_domain("acc_share", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1, 2), point=6),
    *_domain("tech_rate", "a finite number above -1", (math.nextafter(-1.0, 0.0), BIG),
             (-1.0, -2, _SINGLE), point=2),
    *_domain("tariff_drift", "a finite number above -1", {
        math.nextafter(-1.0, 0.0): None, BIG: _shock_past(12, 1.5, 0.1)},
             (-1.0, -2, _SINGLE), also=_SHOCKED),
    *_domain("shock_lapse_beta", _FINITE_0, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("shock_lapse_g0", "a finite number", {
        BIG: None, -BIG: _shock_past(12, 1.5, -BIG)}, (_SINGLE, -_SINGLE), also=_SHOCKED),
    *_domain("sel_lapse_lambda", _FINITE_0, {0.0: None, BIG: _past_1(
        48, 1.2, 1.0, 0.2, 0.2)}, (BELOW_0, -1, _SINGLE)),
    *_domain("sel_lapse_ref", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1, 2),
             also=_LOADED),
    *_domain("acq_expense", _FINITE_0, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("maint_expense", _FINITE_0, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("claim_expense", _FINITE_0, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("comm_rate_init", _FINITE_0, {0.0: None, BIG: "ValueError: " + _not_finite(
        1, 0, -math.inf, 1575.0, 59.13019945177732, math.inf)}, (BELOW_0, -1, _SINGLE)),
    *_domain("comm_rate_renew", _FINITE_0, {0.0: None, BIG: "ValueError: " + _not_finite(
        1, 12, -math.inf, 1484.4403200000006, 57.41355851422797, math.inf)},
             (BELOW_0, -1, _SINGLE)),
    *_domain("expense_infl", "a finite number, -1 or more", {-1.0: None, BIG: OVERFLOWED},
             (math.nextafter(-1.0, -2.0), -2, _SINGLE)),
    *_domain("roll_fwd_tol", _FINITE_0, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("issue_age_min", _BOUNDED, {0: None, 58.0: None, WHOLE - 1: (
        f"ValueError: point_id 1: the issue age, 58, is below issue_age_min, "
        f"{int(WHOLE - 1)}")}, _NOT_WHOLE),
    *_domain("issue_age_max", _BOUNDED, {58.0: None, WHOLE - 1: None, 0: (
        "ValueError: point_id 1: the issue age, 58, is above issue_age_max, 0")},
             _NOT_WHOLE),
    *_domain("cover_end_age_max", _BOUNDED, {75.0: None, WHOLE - 1: None, 0: (
        "ValueError: point_id 1: the cover runs to attained age 75, past "
        "cover_end_age_max, 0")}, _NOT_WHOLE),
]


@pytest.fixture(scope="module")
def domain_model():
    """One model for every case of :data:`DOMAINS`, its References set and set back by each.

    Setting a Reference of a Space drops every ItemSpace of it and every value they hold, so
    each case projects afresh.
    """
    model = mx.read_model(model_path(SEC), name=_name("domain"))
    yield model
    _close(model)


@pytest.mark.parametrize("case, refs, point, message, report", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_each_reference_is_held_to_its_domain_at_both_edges(domain_model, case, refs, point,
                                                            message, report):
    """``proj_len()`` holds each Reference to its domain, NaN and the infinities outside it.

    ``TD_FR_S`` checks none of them, and off its domain each projects a negative rate or
    expense, a power that changes sign each year, or a NaN that a comparison loses, every
    check passing: a NaN ``shock_lapse_beta`` reads as certain lapse, a NaN
    ``sel_lapse_ref`` as no loading at all.  The frame refuses each such Reference, by name,
    before it projects anything, and every report and check with it, at the nearest value
    outside each edge of its domain, and accepts the edge itself (:data:`DOMAINS`): the
    three bounds of the contract at a fraction and at exactly ``2**53`` too.  Each edge
    accepted projects its reports, in finite floats over the whole frame, but where a later
    rule refuses the point; where a computed value leaves its range, or a cash flow is not a
    finite number, which is refused where it first is, naming the point and the month; and
    where a power passes the largest float, Python's own error.  There the line each report
    raises is held whole, and where the cash flow alone is at fault (:data:`CASH_ALONE`)
    ``result_pols`` prints.  A whole float, ``58.0``, reads as the whole number.
    """
    shipped = {ref: getattr(domain_model.Projection, ref) for ref in refs}
    try:
        p = _point(_set_refs(domain_model, refs), point)
        if message is not None:
            for name in (*REPORTS, *CHECKS):
                _refused(p.cells[name], message)
            return
        raising = () if report is None else REPORTS[
            :2 if case.split("=")[0] in CASH_ALONE else 3]
        assert [_raises(p.cells[name]) for name in raising] == [report] * len(raising)
        for name in REPORTS[len(raising):]:
            frame = p.cells[name]()
            assert len(frame) == (COVER[point] // 12 if name == "result_cf_annual"
                                  else COVER[point]), (case, name)
            assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, name)
    finally:
        _set_refs(domain_model, shipped)


def test_every_reference_has_a_domain(sec_model):
    """Every number the Projection Space holds as a Reference is held to a domain.

    The default ``idx`` is not one of them: it finds a row, and no formula computes with it;
    nor are the timings' and the kinds' codes, which name a branch.
    """
    numbers = {name for name, value in sec_model.Projection.refs.items()
               if isinstance(value, (int, float)) and not isinstance(value, bool)
               and not name.startswith("_")}
    tried = {case.split("=")[0] for case, *_ in DOMAINS}
    assert numbers - {"idx", *TIMINGS, *KINDS} == tried, numbers ^ tried


# An insured decrement past 1, as (case, the edits of the tables, the References set, the
# row of the committed table and its label, the month it is met, and the sum there): a
# ptia_ratio that takes the PTIA rate past its own cap, met at attained age 61, and on the
# point in force at 54, which is 62, at its own t = 0, the ratio written as an int there,
# which the message prints as the float it is; a mortality rate of 0.9 with the shipped
# ratio; and the nearest sum above 1 that a float holds.  TD_FR_S caps the sum at 1 and
# projects every life out.
HALF = {"mort_table.csv": lambda t: t.assign(mort_rate=0.5)}
PAST_ONE = [
    ("a ptia_ratio of 200", {}, {"ptia_ratio": 200.0}, ("twin", 1, 0), 1, 36, 1.005180116),
    ("the same in force", {}, {"ptia_ratio": 200}, ("derived", 1, 54), 13, 0,
     1.0056463264),
    ("a mortality rate of 0.9", {"mort_table.csv": lambda t: t.assign(mort_rate=0.9)}, {},
     ("twin", 7, 0), 7, 0, 1.08),
    ("the nearest sum above 1", HALF, {"ptia_ratio": 1.0000000000000004}, ("twin", 1, 0), 1,
     0, 1.0000000000000002),
]


def _insured(point, month, p, total):
    """The message ``decr_rate(month)`` refuses ``p``, labelled ``point``, with, the two
    rates being ``p``'s own and their sum ``total``."""
    return (f"point_id {point}: the insured decrement decr_rate({month}) is {total}, not a "
            f"number from 0 to 1: an annual death rate of {p.mort_rate(month)} and an "
            f"annual PTIA rate of {p.ptia_rate(month)}, under ptia_ratio "
            f"{float(p.ptia_ratio)}")


@pytest.mark.parametrize("case, edits, refs, row, label, month, total", PAST_ONE,
                         ids=[c[0] for c in PAST_ONE])
def test_an_insured_decrement_past_1_is_refused_in_its_month(tmp_path, case, edits, refs,
                                                             row, label, month, total):
    """``decr_rate`` refuses ``q_d + q_p > 1`` where it is first met, naming the point, the
    month, the two rates and ``ptia_ratio`` (§6.1, *caps*).

    The notes require the two dependent rates to sum below 1.  ``TD_FR_S`` caps the sum at
    1, and every policy left is claimed in the month; here the inputs are refused by the
    cell and by the report that meets it.  The months before it still answer.
    """
    model = _set_refs(_read_edited(tmp_path, lambda t: t, edits), refs)
    try:
        p = _row(model, *row)
        assert p.mort_rate(month) + p.ptia_rate(month) == total > 1.0
        for call in (lambda: p.decr_rate(month), p.result_cf, p.check_pols_roll_fwd):
            _refused(call, _insured(label, month, p, total))
        assert all(0.0 < p.decr_rate(t) <= 1.0 for t in range(month))
    finally:
        _close(model)


def test_an_insured_decrement_of_exactly_1_claims_every_policy(tmp_path):
    """At exactly 1 the sum is accepted, and every policy in force is claimed in the month.

    A mortality rate of 0.5 at every age under a ``ptia_ratio`` of 1: half the policies die
    and half are claimed for PTIA in the first month, none lapses or is left, and the frame
    and the checks hold, as in ``TD_FR_S`` under the same inputs, cell by cell.
    """
    refs = {"ptia_ratio": 1.0}
    model = _set_refs(_read_edited(tmp_path / "sec", lambda t: t, HALF), refs)
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=HALF),
                                name=_name("half_s")), refs)
    try:
        p, sp = _row(model, "twin", 1, 0), _point(s, 1)
        assert p.decr_rate(0) == p.decr_rate_mth(0) == 1.0
        assert p.pols_death(0) == p.pols_ptia(0) == 0.5 and p.pols_if(1) == 0.0
        assert p.check_pols_roll_fwd() is True and p.check_decrement_closure() is True
        _sweep_s(sp)
        assert twin_mismatches(sp, p, exempt=TWIN_EXEMPT_DEFAULT | SPEC.exempt, rtol=0.0,
                               atol=0.0, codes=codes(p),
                               arg_map=SPEC.twin_arg_map) == []
    finally:
        _close(s)
        _close(model)


# A premium-shock multiplier past the largest float, on the anchor cell in force 54 months
# with a cotisation of the year before of 1e-300, as (case, the edits of the tables, the
# References set): a beta of 1e10 on the shipped lapse rates, and, with it and a g0 of 0
# written as ints, which the message prints as the floats they are, on lapse rates of 0.
NO_LAPSE = {"lapse_table.csv": lambda t: t.assign(lapse_rate=0.0)}
_SMALL_BEFORE = _set("prem_pp_prev_init", [13], 1e-300)
_SHOCK_REFS = ("shock_lapse_beta", "shock_lapse_g0")
SHOCKS_PAST = [
    ("a shock past the largest float", {}, {"shock_lapse_beta": 1e10}),
    ("the same on a lapse rate of 0", NO_LAPSE,
     {"shock_lapse_beta": 10 ** 10, "shock_lapse_g0": 0}),
]


def test_a_shock_past_the_largest_float_is_refused_in_its_month(tmp_path):
    """``shock_lapse_factor`` refuses a multiplier that is not a finite number (§6.1).

    The lapse rate's bound comes first, ``min(1.0, rate * factor)``, as ``TD_FR_S``'s does,
    which reads a NaN as certain lapse, and an infinite multiplier on a lapse rate of 0 is
    NaN.  Every input is finite, so the multiplier is the one value there that can leave the
    floats, under a ``shock_lapse_beta`` or a rise far outside the product: a cotisation of
    the year before of 1e-300 on model point 13, beside the 2 715 euros of its year, makes a
    rise of 1e303, which a beta of 1e10 takes past them (:data:`SHOCKS_PAST`).  Refused,
    naming the point and the month, by the report too; and a beta of 1 projects it, every
    policy lapsing in month 0 but where no policy lapses.
    """
    in_force = _label(_committed(), "derived", 1, 54)
    assert in_force == 13
    for i, (case, edits, refs) in enumerate(SHOCKS_PAST):
        model = _read_edited(tmp_path / str(i), _SMALL_BEFORE, edits)
        try:
            p = _point(_set_refs(model, refs), in_force)
            g0 = float(refs.get("shock_lapse_g0", 0.1))
            for call in (lambda: p.lapse_rate(0), p.result_cf):
                assert _raises(call) == _shock_past(0, 1e10, g0, in_force), case
            p = _point(_set_refs(model, {"shock_lapse_beta": 1.0}), in_force)
            assert p.lapse_rate(0) == (0.0 if edits else 1.0)
            assert p.result_cf()["pols_if"][1] == (0.0 if not edits else p.pols_if(1))
            assert (p.pols_if(1) > 0.0) == bool(edits), case
        finally:
            _close(model)


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
def test_a_shock_past_single_precision_is_refused_in_its_month(domain_model):
    """A multiplier infinite in single precision is refused as one infinite in double is.

    Either Reference given as numpy's single can make the multiplier one, whose largest is
    3.4e38 and beside which numpy casts the largest double to an infinity, so that a bare
    comparison with it lets the infinite one through.  At a ``shock_lapse_beta`` of 3.4e38
    and a ``shock_lapse_g0`` of -10, either one so given, S point 1 has none in its first
    policy year and is refused from its first renewal on, by the report too; and with both
    in double the multiplier is a finite number, 3.4e39, and is projected with.
    """
    beta, g0, shipped = 3.4e38, -10.0, {
        ref: getattr(domain_model.Projection, ref) for ref in _SHOCK_REFS}
    try:
        for given in (np.float32(beta), g0), (beta, np.float32(g0)):
            p = _row(_set_refs(domain_model, dict(zip(_SHOCK_REFS, given))), "twin", 1, 0)
            assert [p.shock_lapse_factor(t) for t in (0, 11)] == [1.0, 1.0]
            for t in (12, 100, p.proj_len() - 1):
                assert _raises(lambda: p.shock_lapse_factor(t)) == (  # noqa: B023
                    _shock_past(t, *map(float, given))), (given, t)
            assert _raises(p.result_cf) == _shock_past(12, *map(float, given)), given
        p = _row(_set_refs(domain_model, dict(zip(_SHOCK_REFS, (beta, g0)))), "twin", 1, 0)
        assert 10.0 * beta < p.shock_lapse_factor(12) < math.inf
        assert p.lapse_rate(12) == 1.0 and p.result_cf()["pols_if"][13] == 0.0
    finally:
        _set_refs(domain_model, shipped)


# Cash flows that are not finite numbers, each on inputs every other rule accepts, as (case,
# the columns written into S point 1's row, the edits of the tables, the References set, the
# month it is first met, the net flow there, and the checks that fail): a cotisation past
# the largest float, whose commission is past it too; an accidental capital past it, which a
# death is paid, and past the PTIA gate no claim times it is not a number, which the gate's
# check sees; a maintenance charge that a hundred policies take past it; a capital past it
# in the second policy year, whose share left to an accident, 0, is not a number; and the
# same with no policy in force, 0 times it.  Each net flow is TD_FR_S's own.
YEAR_2_PAST = {"benefit_schedule.csv": lambda t: t.assign(
    benefit_factor=t["benefit_factor"].where(t["policy_year"] != 2, 1e308))}
NOT_FINITE = [
    ("a cotisation", {"sum_assured": 1e308, "rating_factor": 1e4}, {}, {}, 0, math.nan,
     []),
    ("an accidental capital", {"accident_multiplier": 1e308}, {}, {"acc_share": 0.12}, 0,
     -math.inf, ["check_ptia_gate"]),
    ("a maintenance charge", {"policy_count": 100.0}, {}, {"maint_expense": 1e308}, 0,
     -math.inf, []),
    ("a capital in the second policy year", {}, YEAR_2_PAST, {}, 12, math.nan, []),
    ("the same with no policy in force", {"policy_count": 0.0}, YEAR_2_PAST, {}, 12,
     math.nan, []),
]


@pytest.mark.parametrize("case, columns, edits, refs, month, net, failing", NOT_FINITE,
                         ids=[c[0] for c in NOT_FINITE])
def test_a_cash_flow_that_is_not_a_finite_number_is_refused_in_its_month(
        tmp_path, case, columns, edits, refs, month, net, failing):
    """``net_cf`` refuses a month whose net flow is not a finite number, naming the point,
    the month and the three amounts (FRLIB-SEC-PLAN.md §6.1, *Carried into M2 and after*).

    Every input is finite, and the arithmetic takes an amount past the largest float, or 0
    times one that is.  ``TD_FR_S`` reports the infinity or the NaN, which is asserted, and
    its four checks, none of which reads a net flow, hold on it, but the gate's where a PTIA
    claim is not a number.  So the one cell that every cash flow reaches refuses it, in the
    first month it is met (:data:`NOT_FINITE`), and ``liability_cf`` and both reports of the
    cash flows with it.  Every month before it still answers, and ``result_pols`` and the
    checks, S's outcomes, answer over the whole frame: the counts and the rates of such a
    point are numbers.
    """
    s_columns = {"pols_if_init" if c == "policy_count" else c: v
                 for c, v in columns.items()}
    points = _s_table()
    for column, value in s_columns.items():
        points = _set(column, [1], value)(points)
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits,
                                            model_points=points), name=_name("finite_s")),
                  refs)
    sec = None
    try:
        sec = _set_refs(_read_edited(tmp_path / "sec", _restate(1, columns), edits), refs)
        sp, p = _point(s, 1), _row(sec, "twin", 1, 0)
        theirs = sp.net_cf(month)
        assert repr(theirs) == repr(net) and not math.isfinite(theirs), theirs
        assert all(math.isfinite(sp.net_cf(t)) for t in range(month))
        assert [check for check in CHECKS if sp.cells[check]() is not True] == failing
        message = _not_finite(1, month, net, p.premiums(month),
                              p.claims(month, _code(p, "ALL")), p.expenses(month))
        for call in (lambda: p.net_cf(month), p.result_cf, p.result_cf_annual,
                     lambda: p.liability_cf(month)):
            _refused(call, message)
        assert all(p.net_cf(t) == sp.net_cf(t) for t in range(month))
        assert len(p.result_pols()) == COVER[1]
        assert [check for check in CHECKS if p.cells[check]() is not True] == failing
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


# The extra rows of the edges test, each a committed row under a label of its own with the
# columns changed, and the frame it projects, as {label: ((row_kind, S point, month), the
# columns changed, proj_len)}: the anchor cell's duration written 54.0; its shares to six
# decimals and its amounts to the cent, as an extract carries them, the total a cent and a
# half below the cotisations it carries; rule 10's edge, a share each past the cohort; a
# count of 0, of a cohort of none, and of one that has all lapsed, each ratio's edge of 1;
# the constante point's cotisation half a cent below its level; the total of the first
# policy year a cent and a half above its instalment, and, on the monthly payer at 23
# months, the two years' 23 instalments less 12.5 cents and 12.5 more, and at 7 its seven
# and 4.5 cents, each within half a cent of rule 16's bound; at 24, the two years', more
# than the closing one, from where a total is held from below alone, on the constante point
# at 60 the closing year's less a cent and a half, and on the quarterly payer its six
# instalments less 4 cents; S point 4's own first two years as an insurer bills them, at 12
# months twelve instalments of 77,77 euros for a cotisation of 933,20, and at 23 those and
# eleven of 84,70; the waiting-period point issued 120 months on, the horizon; the youngest
# issue age with cover to the oldest end, the contract's longest cover, and the oldest issue
# age with a year of it; re-ratings that lower the card; a capital accelerated to no age,
# and past the end of cover; a window longer than cover; no additional capital beside a
# rating near 0; and a level on the revisable form, which no formula reads.  On a row valued
# on an anniversary, the share lapsed by the last one is its share lapsed to date, taken
# from the row and not typed: pandas before 3.1 reads that number two units in the last
# place off (fr_sec_support, "Floats in CSV"), and rule 11 asks that the two be one.
EDGES = {
    22: (("derived", 1, 54), {"duration_mth": 54.0}, 150),
    23: (("derived", 1, 54), {
        "lapse_cum_init": 0.332823, "lapse_cum_prev_anniv_init": 0.312452,
        "cohort_frac_init": 0.647394, "prem_refund_pp_init": 5234.985}, 150),
    24: (("derived", 1, 54), {"lapse_cum_init": 0.352607,
                              "cohort_frac_init": 0.647394}, 150),
    25: (("derived", 1, 54), {"policy_count": 0.0, "cohort_frac_init": 0.0}, 150),
    26: (("derived", 2, 60), {"prem_pp_init": 3914.384}, 144),
    27: (("derived", 9, 6), {"prem_refund_pp_init": 296.015}, 270),
    28: (("derived", 4, 30), {**_AT_23[0], "prem_refund_pp_init": _AT_23[1] - 0.125}, 337),
    29: (("derived", 4, 30), {
        "duration_mth": 24, "prem_pp_prev_init": float("nan"),
        "lapse_cum_prev_anniv_init": lambda row: row["lapse_cum_init"],
        "prem_refund_pp_init": 1016.4 + 1099.6}, 336),
    30: (("future", 9, -13), {"duration_mth": -120}, 396),
    31: (("twin", 1, 0), {"issue_age": 18}, 684),
    32: (("twin", 11, 0), {"cover_end_age": 66}, 12),
    33: (("derived", 1, 66), {"tariff_factor_init": 0.5}, 138),
    34: (("derived", 1, 54), {"ptia_end_age": 0}, 150),
    35: (("twin", 7, 0), {"ptia_end_age": 80}, 300),
    36: (("derived", 9, 6), {"waiting_period_y": 30}, 270),
    37: (("twin", 5, 0), {"rating_factor": 1e-9, "accident_multiplier": 1}, 204),
    38: (("derived", 1, 54), {
        "policy_count": 0.0, "lapse_cum_init": 1.0, "lapse_cum_prev_anniv_init": 1.0,
        "cohort_frac_init": 0.0}, 150),
    39: (("derived", 2, 60), {"prem_refund_pp_init": 3914.375}, 144),
    40: (("derived", 4, 30), {**_AT_23[0], "prem_refund_pp_init": _AT_23[1] + 0.125}, 337),
    41: (("derived", 4, 30), {**_AT_7[0], "prem_refund_pp_init": _AT_7[1] + 0.045}, 353),
    42: (("derived", 8, 90), {"prem_refund_pp_init": 3344.4 + 3640.8 / 2 - 0.04}, 114),
    43: (("derived", 4, 30), {
        "duration_mth": 12, "prem_pp_init": 933.2, "prem_pp_prev_init": float("nan"),
        "lapse_cum_prev_anniv_init": lambda row: row["lapse_cum_init"],
        "prem_refund_pp_init": 933.24}, 348),
    44: (("derived", 4, 30), {
        "duration_mth": 23, "prem_pp_init": 1016.4, "prem_pp_prev_init": 933.2,
        "prem_refund_pp_init": 1864.94}, 337),
    45: (("derived", 1, 54), {"level_premium": 3900.0}, 150),
}


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """Each edge of the in-force interface is read, and projects its reports (T5).

    :data:`EDGES`, each a committed row under a label of its own with columns changed, in
    one table: ``Data`` reads it, and each row projects the frame given, its three reports
    in finite floats over the whole of it, every check closing.  ``54.0`` is a whole number
    of months, read back as the ``int`` the policy clock counts in, and the row projects
    what the committed row does, bit for bit; so do the shares and amounts an extract
    rounds, to 1e-5 relative; a level on the ``revisable`` form moves nothing; a count of 0
    projects zeros, so that every check closes at a tolerance of 0 too, the edge of
    ``roll_fwd_tol``'s domain; the window longer than cover pays the cotisations back in
    every month; and PTIA cover to an age of 0 pays no PTIA claim.
    """
    committed = _committed()
    rows = []
    for label, (case, changes, _) in EDGES.items():
        assert label > committed.index.max()
        row = committed.loc[[_label(committed, *case)]].assign(**changes)
        rows.append(row.set_axis(pd.Index([label], name="point_id")))
    model = mx.read_model(_sec_inputs(tmp_path, pd.concat([committed, *rows])),
                          name=_name("edges"))
    try:
        assert len(model.Data.model_point_table()) == len(committed) + len(EDGES)
        for label, (case, changes, frame) in EDGES.items():
            p = _point(model, label)
            assert p.proj_len() == frame, (label, p.proj_len())
            for name in REPORTS:
                df = p.cells[name]()
                assert len(df), (label, name)
                assert np.isfinite(df.to_numpy(dtype=float)).all(), (label, name)
            assert list(p.result_cf().index) == list(range(frame)), label
            for name in CHECKS:
                assert p.cells[name]() is True, (label, name)
            if label not in (22, 23, 25, 34, 35, 36, 38, 45):           # read again below
                _release(model, _key(model, label))
        whole, shipped = _point(model, 22), _row(sec_model, "derived", 1, 54)
        assert type(whole.duration_mth_init()) is int and whole.duration_mth_init() == 54
        for name in REPORTS:
            for same in (whole, _point(model, 45)):
                assert frame_mismatches(shipped.cells[name](), same.cells[name](), rtol=0.0,
                                        atol=0.0) == [], (name, same.point_id())
            assert frame_mismatches(shipped.cells[name](), _point(model, 23).cells[name](),
                                    rtol=1e-5, atol=0.0) == [], name
        for label in (25, 38):
            assert (_point(model, label).result_cf() == 0.0).all().all(), label
        waiting = _point(model, 36)
        assert all(waiting.in_waiting(t) for t in range(270))
        assert [waiting.benefit_death_pp(t) for t in range(270)] == [
            waiting.prem_refund_pp(t) for t in range(270)]
        assert (_point(model, 34).result_cf()["claims_ptia"] == 0.0).all()
        assert (_point(model, 35).result_cf()["claims_ptia"] > 0.0).all()
        none = _point(_set_refs(model, {"roll_fwd_tol": 0.0}), 25)
        assert [none.cells[name]() for name in CHECKS] == [True] * len(CHECKS)
    finally:
        _close(model)


# The S months a point is restated at by the every-state test, by default: every month of
# the first two policy years and of the first month of the third, the months about the
# fourth anniversary, the end of PTIA cover and the opening of the final year, each fifth
# anniversary and the month before it, and the last covered month; with FRLIB_SEC_FULL=1,
# every month.
def _every_state_months(s_point):
    n = s_point.proj_len()
    if SEC_FULL:
        return list(range(1, n))
    gate = 12 * (s_point.ptia_end_age() - s_point.issue_age())
    months = {*range(1, 26), 47, 48, 49, gate - 1, gate, gate + 1, n - 13, n - 12, n - 11,
              n - 1, *(m for a in range(60, n, 60) for m in (a - 1, a))}
    return sorted(m for m in months if 0 < m < n)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    table = s.Data.model_point_table()
    return [(point_id, d) for key, point_id in zip(point_keys(s), table.index)
            for d in _every_state_months(projection(s, key))]


def _restated(root, s, states, edits, held=lambda s, table: table):
    """The twins of ``s``'s points and a row in force at each of ``states``, ``(S point,
    month)``, built by the generator out of ``s`` into a copy of the product directory, as
    ``held`` holds them: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table = held(s, build_sec_table(spec, s)[0])
    return _sec_inputs(root, table, edits), table


def _as_billed(s, table):
    """``table``, the generator's out of ``s``, as an administration system holds it: each
    share to six decimals, each amount to the cent, and the total collected the sum of the
    instalments billed, each to the cent (D6)."""
    billed = {}
    for label, policy in s.Data.model_point_table()["policy_id"].items():
        p = _point(s, label)
        billed[policy] = [0.0, *itertools.accumulate(
            round(p.prem_inst_pp(t), 2) for t in range(p.proj_len()))]
    table = table.copy()
    for columns, places in ((["lapse_cum_init", "lapse_cum_prev_anniv_init",
                              "cohort_frac_init"], 6),
                            (["prem_pp_init", "prem_pp_prev_init", "level_premium"], 2)):
        table[columns] = table[columns].astype(float).round(places)
    table["prem_refund_pp_init"] = [round(billed[policy][d], 2) for policy, d in
                                    zip(table["source_policy_id"], table["source_mth"])]
    return table


def _states_apart(a, b):
    """The state columns, the count among them, in which two tables of :func:`_restated`
    differ on the states, ``(S policy, month)``, they share, of which there must be some."""
    both = a.index.intersection(b.index)
    assert len(both), "the two tables share no state"
    return {c for c in ("policy_count", *STATE)
            if (a.loc[both, c] - b.loc[both, c]).abs().max() > 1e-9 * max(
                1.0, a.loc[both, c].abs().max())}


def _refused_in_force(folder, refs):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``, read with
    ``refs`` set first: ``Data``'s refusal, or each row's ``proj_len()``'s, each by the line
    that names it; and how many rows were asked.  Each row is released once asked."""
    model = _set_refs(mx.read_model(folder, name=_name("every")), refs)
    try:
        try:
            model.Data.model_point_table()
        except Exception as err:                # reported, with the rows' states
            return [f"Data: {_raised(err)}"], 0
        refused, asked = [], 0
        for key in point_keys(model):
            try:
                projection(model, key).proj_len()
            except Exception as err:            # reported, so every row is asked
                refused.append(_raised(err))
            asked += 1
            _release(model, key)
        return refused, asked
    finally:
        _close(model)


# The other inputs that move the states S reaches, beside the splice's: a beta under which
# the renewal at age 60 sheds every policy left, whose later states are a cohort of none;
# and no claims at all, under which the lapses and the policies in force make up the whole
# cohort, and their two shares sum to 1 to a rounding on either side of it.
ALL_LAPSE = {"shock_lapse_beta": 60.0}
NO_CLAIMS = {"mort_table.csv": lambda t: t.assign(mort_rate=0.0)}


def test_every_state_s_reaches_is_accepted_in_force(s_model, spliced, tmp_path):
    """Every state ``TD_FR_S`` reaches is a valid opening state (T5).

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in force
    can be, so they must accept each state the S model reaches: a rule exercised only on
    the rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the edges of its windows, or with
    ``FRLIB_SEC_FULL=1`` at every month of its frame (:func:`_every_state_months`), into
    one table beside the twins: ``Data`` reads it, and no row's ``proj_len()`` refuses it
    (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  It runs on each set of inputs on which
    the states differ (precised at M9): S as shipped; the splice's S, its variants and its
    four switches on, whose drift, shock and loading move every state; :data:`ALL_LAPSE`,
    which empties the cohort, a count of 0 among its states; and :data:`NO_CLAIMS`, whose
    two shares sum to 1 but for rounding, above it on some state, which rule 10's tolerance
    is for.  Between them the sets move every state column and the count away from S's
    shipped states.
    """
    found, states = {}, {}
    for tag, shared, refs, edits in (("shipped", s_model, {}, {}),
                                     ("spliced", spliced[0], SPLICED_REFS, SPLICED_TABLES),
                                     ("all_lapse", None, ALL_LAPSE, {}),
                                     ("no_claims", None, {}, NO_CLAIMS)):
        s = shared
        try:
            if s is None:
                folder = temp_inputs(tmp_path / f"s_{tag}", model_path(TWIN), edits=edits)
                s = _set_refs(mx.read_model(folder, name=_name(tag)), refs)
            reached = _states(s)
            folder, rows = _restated(tmp_path / tag, s, reached, edits)
            assert len(rows) == len(s.Data.model_point_table()) + len(reached)
        finally:
            if shared is None and s is not None:
                _close(s)
        states[tag] = rows.set_index(["source_policy_id", "source_mth"])
        refused, asked = _refused_in_force(folder, refs)
        if refused or asked != len(rows):
            found[tag] = f"{len(refused)} refused of {asked}, first: {refused[:5]}"
    assert not found, found
    apart = {tag: _states_apart(states["shipped"], states[tag]) for tag in states
             if tag != "shipped"}
    assert set().union(*apart.values()) == {"policy_count", *STATE}, apart
    assert (states["all_lapse"]["cohort_frac_init"] == 0.0).sum() > 0
    no_claims = states["no_claims"]
    whole = (no_claims["lapse_cum_init"] + no_claims["cohort_frac_init"]).where(
        no_claims["duration_mth"] > 0)
    assert whole.max() > 1.0 and (whole - 1.0).abs().max() < 1e-12, whole.max()


def test_every_state_is_accepted_as_an_extract_bills_it(s_model, spliced, tmp_path):
    """Every state ``TD_FR_S`` reaches is accepted as an administration system holds it, its
    instalments billed to the cent (T5, D6).

    An extract may carry each amount to the cent, and the total collected is the sum of
    instalments each billed to the cent, so on a fractionated payer it parts from the
    point's own annual cotisations by up to half a cent for each.  Each state of the test
    above, of S as shipped and of the splice's S, is held so (:func:`_as_billed`): ``Data``
    reads the table and no row's ``proj_len()`` refuses it.  On some point the total billed
    is more than two cents from the exact one, so that a tolerance for the three columns'
    rounding alone would refuse it.
    """
    for tag, s, refs, edits in (("shipped", s_model, {}, {}),
                                ("spliced", spliced[0], SPLICED_REFS, SPLICED_TABLES)):
        reached = _states(s)
        exact = _restated(tmp_path / f"{tag}_exact", s, reached, edits)[1]
        folder, rows = _restated(tmp_path / tag, s, reached, edits, _as_billed)
        refused, asked = _refused_in_force(folder, refs)
        assert not refused and asked == len(rows), (tag, len(refused), refused[:5])
        early = rows["duration_mth"].between(1, 23)
        apart = (rows["prem_refund_pp_init"] - exact["prem_refund_pp_init"]).abs()[early]
        assert 0.02 < apart.max() < 0.13, (tag, apart.max())


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell that gives its extent,
# reading the file as it stands (FRLIB-SEC-PLAN.md §6.1, caps; USLIB-SEC-PLAN.md §7.1,
# Precised at M3, item 9).  Each case is the shipped tables with one fault, read from a
# copy, refused by its Data cell alone, naming the file, the column and its lines, the
# header line 1, and through a projection of the anchor cell, which reads all five.  The
# lines are the shipped files': mort_table.csv and premium_rate_table.csv each hold the ages
# 18 to 74 on lines 2 to 58; lapse_table.csv the policy years 1 to 4 on lines 2 to 5;
# benefit_schedule.csv the years 1 to 57 on lines 2 to 58; and freq_loading_table.csv its
# four modes, annual, half_yearly, quarterly and monthly, on lines 2 to 5.
MORT, CARD, LAPSE, SCHEDULE, FREQ = (
    "mort_table.csv", "premium_rate_table.csv", "lapse_table.csv", "benefit_schedule.csv",
    "freq_loading_table.csv")


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _dropped(where):
    return lambda table: table[~where(table)]


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _at(column, *values):
    return lambda table: table[column].isin(values)


_MORT_RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
_CARD_RATE = f"{CARD}: prem_rate must be a number above 0 and at most 1; it is not on line "
_LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
_FACTOR = f"{SCHEDULE}: benefit_factor must be a number, 0 or more; it is not on line "
_MORT_AGES = (f"{MORT}: the ages must run from the first to the last, one row an age, none "
              f"below 0; ")
_CARD_AGES = (f"{CARD}: the ages of each rate_id must run from its first to its last, one "
              f"row an age, none below 0; ")
_LAPSE_YEARS = (f"{LAPSE}: the policy years must run from 1, one row a year, without a gap "
                f"or a repeat; ")
_SCHEDULE_YEARS = (f"{SCHEDULE}: the policy years of each schedule_id must run from 1, one "
                   f"row a year, without a gap or a repeat; ")
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", _BLANK, _at("age", 60)),
     "mort_age_first", _MORT_RATE + "[44]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", ABOVE_1, _at("age", 18, 74)),
     "mort_age_first", _MORT_RATE + "[2, 58]"),
    ("a negative mortality rate", MORT, _written("mort_rate", BELOW_0, _at("age", 61)),
     "mort_age_first", _MORT_RATE + "[45]"),
    ("a text mortality rate", MORT, _written("mort_rate", "high", _at("age", 62)),
     "mort_age_first", _MORT_RATE + "[46]"),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _at("age", 62)),
     "mort_age_first", _MORT_RATE + "[46]"),
    ("a mortality age not whole", MORT, _written("age", 60.5, _at("age", 60)),
     "mort_age_first", f"{MORT}: age must be a whole number below 2**53; it is not on line "
     "[44]"),
    ("a mortality age of 2**53", MORT, _written("age", WHOLE, _at("age", 74)),
     "mort_age_first", f"{MORT}: age must be a whole number below 2**53; it is not on line "
     "[58]"),
    ("a blank mortality age", MORT, _written("age", _BLANK, _at("age", 60)),
     "mort_age_first", f"{MORT}: age must be a whole number below 2**53; it is not on line "
     "[44]"),
    ("a mortality age twice", MORT, _repeated(_at("age", 60)), "mort_age_first",
     _MORT_AGES + "age 60, repeats on lines [44, 59]"),
    ("a gap in the mortality ages", MORT, _dropped(_at("age", 60, 61, 70)),
     "mort_age_first", _MORT_AGES + "no line holds ages 60 to 61; no line holds age 70"),
    ("no mortality age", MORT, _dropped(lambda t: t["age"] > 0), "mort_age_first",
     f"{MORT} holds no age"),
    ("a mortality age below 0", MORT, _written("age", -1, _at("age", 18)),
     "mort_age_first", _MORT_AGES + "age -1, below 0, is on lines [2]; no line holds ages "
     "0 to 18"),

    ("a blank tariff rate", CARD, _written("prem_rate", _BLANK, _at("age", 60)),
     "card_count", _CARD_RATE + "[44]"),
    ("a tariff rate of 0", CARD, _written("prem_rate", 0.0, _at("age", 60, 74)),
     "card_count", _CARD_RATE + "[44, 58]"),
    ("a tariff rate past 1", CARD, _written("prem_rate", ABOVE_1, _at("age", 60)),
     "card_count", _CARD_RATE + "[44]"),
    ("a text tariff rate", CARD, _written("prem_rate", "1,56 %", _at("age", 60)),
     "card_count", _CARD_RATE + "[44]"),
    ("a line of no card", CARD, _written("rate_id", _BLANK, _at("age", 20)),
     "card_count", f"{CARD}: each line must name its rate_id; it does not on line [4]"),
    ("a tariff age not whole", CARD, _written("age", "sixty", _at("age", 60)),
     "card_count", f"{CARD}: age must be a whole number below 2**53; it is not on line "
     "[44]"),
    ("a tariff age of 2**53", CARD, _written("age", WHOLE, _at("age", 74)),
     "card_count", f"{CARD}: age must be a whole number below 2**53; it is not on line "
     "[58]"),
    ("a tariff age twice", CARD, _repeated(_at("age", 60)), "card_count",
     _CARD_AGES + "s3_2019, age 60, repeats on lines [44, 59]"),
    ("a gap in a card's ages", CARD, _dropped(_at("age", 60)), "card_count",
     _CARD_AGES + "no line holds s3_2019, age 60"),
    ("a tariff age below 0", CARD, _written("age", -18, _at("age", 18)), "card_count",
     _CARD_AGES + "s3_2019, age -18, below 0, is on lines [2]; no line holds s3_2019, ages "
     "-17 to 18"),

    ("a blank lapse rate", LAPSE, _written("lapse_rate", _BLANK, _at("policy_year", 2)),
     "lapse_last_year", _LAPSE_RATE + "[3]"),
    ("a lapse rate past 1", LAPSE, _written("lapse_rate", ABOVE_1, _at("policy_year", 1)),
     "lapse_last_year", _LAPSE_RATE + "[2]"),
    ("a negative lapse rate", LAPSE, _written("lapse_rate", BELOW_0, _at("policy_year", 4)),
     "lapse_last_year", _LAPSE_RATE + "[5]"),
    ("a text lapse rate", LAPSE, _written("lapse_rate", "low", _at("policy_year", 1, 3)),
     "lapse_last_year", _LAPSE_RATE + "[2, 4]"),
    ("a lapse year not whole", LAPSE, _written("policy_year", 2.5, _at("policy_year", 2)),
     "lapse_last_year", f"{LAPSE}: policy_year must be a whole number below 2**53; it is "
     "not on line [3]"),
    ("a lapse year of 2**53", LAPSE, _written("policy_year", WHOLE, _at("policy_year", 4)),
     "lapse_last_year", f"{LAPSE}: policy_year must be a whole number below 2**53; it is "
     "not on line [5]"),
    ("a lapse year missing", LAPSE, _dropped(_at("policy_year", 2)), "lapse_last_year",
     _LAPSE_YEARS + "no line holds policy_year 2"),
    ("two lapse years missing", LAPSE, _dropped(_at("policy_year", 2, 3)),
     "lapse_last_year", _LAPSE_YEARS + "no line holds policy years 2 to 3"),
    ("a lapse year twice", LAPSE, _repeated(_at("policy_year", 2)), "lapse_last_year",
     _LAPSE_YEARS + "policy_year 2, repeats on lines [3, 6]"),
    ("a lapse year 0", LAPSE, _written("policy_year", 0, _at("policy_year", 1)),
     "lapse_last_year", _LAPSE_YEARS + "policy_year 0, below 1, is on lines [2]; no line "
     "holds policy_year 1"),
    ("no lapse year", LAPSE, _dropped(_at("policy_year", 1, 2, 3, 4)), "lapse_last_year",
     _LAPSE_YEARS + "no line holds one"),

    ("a blank benefit factor", SCHEDULE,
     _written("benefit_factor", _BLANK, _at("policy_year", 3)), "schedule_count",
     _FACTOR + "[4]"),
    ("a negative benefit factor", SCHEDULE,
     _written("benefit_factor", BELOW_0, _at("policy_year", 3, 57)), "schedule_count",
     _FACTOR + "[4, 58]"),
    ("an infinite benefit factor", SCHEDULE,
     _written("benefit_factor", math.inf, _at("policy_year", 3)), "schedule_count",
     _FACTOR + "[4]"),
    ("a line of no schedule", SCHEDULE,
     _written("schedule_id", _BLANK, _at("policy_year", 5)), "schedule_count",
     f"{SCHEDULE}: each line must name its schedule_id; it does not on line [6]"),
    ("a schedule year not whole", SCHEDULE,
     _written("policy_year", 5.5, _at("policy_year", 5)), "schedule_count",
     f"{SCHEDULE}: policy_year must be a whole number below 2**53; it is not on line [6]"),
    ("a schedule year of 2**53", SCHEDULE,
     _written("policy_year", WHOLE, _at("policy_year", 57)), "schedule_count",
     f"{SCHEDULE}: policy_year must be a whole number below 2**53; it is not on line [58]"),
    ("a schedule year missing", SCHEDULE, _dropped(_at("policy_year", 1)),
     "schedule_count", _SCHEDULE_YEARS + "no line holds constant, policy_year 1"),
    ("three schedule years missing", SCHEDULE, _dropped(_at("policy_year", 5, 6, 7)),
     "schedule_count", _SCHEDULE_YEARS + "no line holds constant, policy years 5 to 7"),
    ("a schedule year twice", SCHEDULE, _repeated(_at("policy_year", 9)),
     "schedule_count", _SCHEDULE_YEARS + "constant, policy_year 9, repeats on lines "
     "[10, 59]"),
    ("a schedule year below 1", SCHEDULE,
     _written("policy_year", 0, _at("policy_year", 57)), "schedule_count",
     _SCHEDULE_YEARS + "constant, policy_year 0, below 1, is on lines [58]"),

    ("a line of no mode", FREQ, _written("prem_freq", _BLANK, _at("instalments", 2)),
     "freq_loading_count", f"{FREQ}: each line must name its prem_freq; it does not on "
     "line [3]"),
    ("a mode twice", FREQ, _repeated(_at("prem_freq", "annual")), "freq_loading_count",
     f"{FREQ}: each prem_freq must have one line; annual is on lines [2, 6]"),
    ("ten instalments a year, none, a blank and a negative number", FREQ,
     lambda t: t.assign(instalments=[0, _BLANK, -1, 10]), "freq_loading_count",
     f"{FREQ}: instalments must be 1, 2, 3, 4, 6 or 12, a number of instalments that "
     "divides the year; it is not on line [2, 3, 4, 5]"),
    ("five to nine instalments a year, but six", FREQ,
     lambda t: t.assign(instalments=[5, 7, 8, 9]), "freq_loading_count",
     f"{FREQ}: instalments must be 1, 2, 3, 4, 6 or 12, a number of instalments that "
     "divides the year; it is not on line [2, 3, 4, 5]"),
    ("eleven instalments a year, and more than twelve", FREQ,
     lambda t: t.assign(instalments=[11, 13, 24, 52]), "freq_loading_count",
     f"{FREQ}: instalments must be 1, 2, 3, 4, 6 or 12, a number of instalments that "
     "divides the year; it is not on line [2, 3, 4, 5]"),
    ("a fraction of an instalment", FREQ,
     _written("instalments", 2.5, _at("instalments", 2)), "freq_loading_count",
     f"{FREQ}: instalments must be 1, 2, 3, 4, 6 or 12, a number of instalments that "
     "divides the year; it is not on line [3]"),
    ("a loading of 0, and an infinite one", FREQ, _then(
        _written("prem_freq_load", 0.0, _at("instalments", 4)),
        _written("prem_freq_load", math.inf, _at("instalments", 12))),
     "freq_loading_count", f"{FREQ}: prem_freq_load must be a number above 0; it is not on "
     "line [4, 5]"),
    ("a blank loading", FREQ, _written("prem_freq_load", _BLANK, _at("instalments", 4)),
     "freq_loading_count", f"{FREQ}: prem_freq_load must be a number above 0; it is not on "
     "line [4]"),
    ("a negative fee, and an infinite one", FREQ, _then(
        _written("prem_freq_fee", BELOW_0, _at("instalments", 12)),
        _written("prem_freq_fee", math.inf, _at("instalments", 1))),
     "freq_loading_count", f"{FREQ}: prem_freq_fee must be a number, 0 or more; it is not "
     "on line [2, 5]"),
    ("a text fee", FREQ, _written("prem_freq_fee", "none", _at("instalments", 1, 12)),
     "freq_loading_count", f"{FREQ}: prem_freq_fee must be a number, 0 or more; it is not "
     "on line [2, 5]"),
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§6.1, T5).

    ``TD_FR_S`` caps a blank mortality rate at NaN and carries it to every flow; reads a
    rate past 1 as certain death, whose monthly rate has no real value before the cap, and a
    negative one as a birth; reads a blank lapse rate as certain lapse; puts ten instalments
    a year at twelve due months; and meets a gap in an age or a policy year as a
    ``KeyError`` only where a projection reaches it.  Here the cell that counts the table's
    keys, or gives its extent, refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), and so does a projection of the anchor cell, whichever table it
    is.  A key is a whole number below ``2**53``, and each file's is refused at exactly
    ``2**53``.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, 1).result_cf(), message)
    finally:
        _close(model)


# The least and the greatest value each rule of the assumption tables accepts, by column: a
# rate from 0 to 1, a tariff rate or a loading above 0, and a factor, a loading or a fee as
# large as a float is.  They are written on the first line and the last of each table.
LEAST = 5e-324                              # the float next above 0
TABLE_EDGES = {MORT: {"mort_rate": (0.0, 1.0)}, CARD: {"prem_rate": (LEAST, 1.0)},
               LAPSE: {"lapse_rate": (0.0, 1.0)}, SCHEDULE: {"benefit_factor": (0.0, BIG)},
               FREQ: {"prem_freq_load": (LEAST, BIG), "prem_freq_fee": (0.0, BIG)}}


def _with_edges(columns):
    """An edit of a table that writes each column's two values of ``columns``, ``{column:
    (first, last)}``, on its first line and its last."""
    return _then(*(
        _written(column, value, lambda table, row=row: table.index == row % len(table))
        for column, values in columns.items() for value, row in zip(values, (0, -1))))


def _from_age_0(table):
    """``table``, whose ages run from 18, with its first line at every age below too."""
    first = table.iloc[[0]]
    return pd.concat([*(first.assign(age=age) for age in range(18)), table],
                     ignore_index=True)


def test_each_assumption_table_is_read_at_the_edges_its_rules_accept(sec_model, tmp_path):
    """The last value each rule of the assumption tables accepts is read, as it stands.

    Each case of :data:`UNREADABLE` breaks a rule, so a rule drawn tighter than its message
    says, which refuses a rate of exactly 1, passes them all.  So the tables are read here
    at both edges of each column of values (:data:`TABLE_EDGES`), each in the array or the
    vector made of it.  And a mortality table and a card may begin at age 0: with the ages
    from 0 to 17 added to both, each is held from age 0, and the points project what the
    committed tables project, bit for bit.
    """
    model = _read_edited(tmp_path / "edges", lambda t: t, {
        file: _with_edges(columns) for file, columns in TABLE_EDGES.items()})
    try:
        data = model.Data
        held = {"mort_rate": data.mort_table_array(),
                "prem_rate": data.premium_rate_table_array()[0],
                "lapse_rate": data.lapse_table_array()[1:],
                "benefit_factor": data.benefit_schedule_array()[0, 1:]}
        modes = data.model_point_table()["prem_freq"]
        for column in TABLE_EDGES[FREQ]:
            by_mode = dict(zip(modes, data.cells[column]()))
            held[column] = [by_mode[mode] for mode in data.freq_loading_table().index]
        for columns in TABLE_EDGES.values():
            for column, edges in columns.items():
                assert (held[column][0], held[column][-1]) == edges, column
    finally:
        _close(model)
    model = _read_edited(tmp_path / "young", lambda t: t,
                         {MORT: _from_age_0, CARD: _from_age_0})
    try:
        assert model.Data.mort_age_first() == 0 and list(model.Data.card_age_first()) == [0]
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case).result_cf(), _row(sec_model, *case).result_cf()
            assert mine.equals(base), case
    finally:
        _close(model)


# Each assumption table's check, the Data cell that gives its extent or counts its keys,
# with every column of numbers it reads, the keys among them and the one it checks first
# ahead.  The last three tables are checked as the model point table is read, whose columns
# name their keys, and the first two by the cells made from them alone.
CHECKED = [(MORT, "mort_age_first", ("age", "mort_rate")),
           (LAPSE, "lapse_last_year", ("policy_year", "lapse_rate")),
           (CARD, "card_count", ("age", "prem_rate")),
           (SCHEDULE, "schedule_count", ("policy_year", "benefit_factor")),
           (FREQ, "freq_loading_count",
            ("instalments", "prem_freq_load", "prem_freq_fee"))]


@pytest.mark.parametrize("file, check, columns", CHECKED, ids=[file for file, *_ in CHECKED])
def test_a_vector_asked_first_reads_no_table_ahead_of_its_check(sec_model, tmp_path, file,
                                                                check, columns):
    """A ``Data`` vector asked before any other cell refuses a table in its check's words.

    One cell checks each assumption table, whole, before a value of it is read, and names
    the file, the column and the lines.  A vector that read a column ahead of it would
    raise, on a text there, pandas' ``Unable to parse string``, which names neither, and no
    projection would show it, each reading the model point table first.  So with a text in
    every column of numbers, the keys among them, on line 5, every vector is asked on its
    own, ``Data`` cleared before each: the cells made from the table refuse it as its check
    does, and so, where the check comes with the model point table's, does every vector of
    the model points; and any other is the committed one.
    """
    vectors = _vectors()
    refusing = {name for name, (_, shape, came) in vectors.items() if f"*{file}*" in came
                or shape == "[point]" and file in (CARD, SCHEDULE, FREQ)}
    model = _read_edited(tmp_path, lambda t: t,     # line 5, the header line 1
                         {file: _then(*[_written(column, "none", lambda t: t.index == 3)
                                        for column in columns])})
    try:
        data, refused = model.Data, set()
        said = _did(data.cells[check])
        assert said[0] == "raised" and re.fullmatch(
            rf"ValueError: {re.escape(file)}: {columns[0]} must be .*; it is not on "
            r"line \[5\]", said[1]), said
        for name in vectors:
            data.clear_all()
            did = _did(data.cells[name])
            if did[0] == "raised":
                assert did == said, name
                refused.add(name)
            else:
                np.testing.assert_array_equal(did[1], sec_model.Data.cells[name](),
                                              err_msg=name)
        assert refused == refusing, refused ^ refusing
    finally:
        _close(model)


# Data's rules on the model point table in the order it asks them, each by a case of
# MALFORMED or, for the three tables it checks before it looks an id up in them, of
# UNREADABLE; and the horizon's own rule, asked before a duration is held to it.
A_HORIZON = "a horizon that is not a number"
IN_ORDER = (
    "no point_id column", *(f"no {column} column" for column in READ_COLUMNS),
    "a repeated point_id", "a blank count", "a fraction of a month", A_HORIZON,
    "issued past the horizon", "a lapse ratio above 1", "a year-opening ratio above 1",
    "a negative cohort's share", "a card's factor of 0", "a negative cotisation",
    "a negative total collected", "lapse_cum_init 0.1 before issue",
    "lapse_cum_prev_anniv_init 0.1 before issue", "cohort_frac_init 0.9 before issue",
    "tariff_factor_init 1.02 before issue", "prem_pp_init 296.0 before issue",
    "prem_refund_pp_init 296.0 before issue", "no cotisation in force",
    "nothing collected in force", "a policy in force of a cohort of none",
    "more than the cohort, lapsed and in force",
    "a lapse ratio at an anniversary before any", "two ratios at one anniversary",
    "a lapse ratio that fell", "a re-rating in the first policy year",
    "no cotisation of the year before", "a cotisation of the year before at an anniversary",
    "an unknown premium form", "a decreasing capital", "an unknown sex",
    "an unknown smoker status", "a line of no mode", "a line of no card",
    "a line of no schedule", "a card the file lacks", "a schedule the file lacks",
    "a mode the file lacks", "half a year of age", "a blank end of cover",
    "a negative end of PTIA cover", "a window of half a year", "no capital",
    "a rating of 0", "a negative level cotisation",
    "an accidental capital below the capital", "no level on a constante policy in force",
    "a constante cotisation two cents below its level",
    "a constante year before two cents below its level",
    "three cents too little collected mid-year")


def _cells_changed(edit):
    """``{(label, column)}``, the cells of the committed table ``edit`` changes; none where
    it drops a column or relabels a row, a fault of the whole table."""
    base = _committed()
    table = edit(base.copy())
    if not table.index.equals(base.index) or not table.columns.equals(base.columns):
        return set()
    apart = (table.astype(object) != base.astype(object)) & ~(table.isna() & base.isna())
    return {(label, column) for column in base.columns
            for label in base.index[apart[column]]}


def test_a_table_breaking_two_rules_is_refused_by_the_first(malformed):
    """``Data.model_point_table()`` asks its rules in the order it states them.

    A table may break several rules, and the one named is the first, so a user who mends
    what is named meets the next.  Each two consecutive rules of :data:`IN_ORDER` are broken
    in one table, each by its own case, on cells of its own, so that the second is still
    broken with the first mended, and the table is refused with the first's message.  The
    rules are every one :data:`MALFORMED` holds, told apart by their messages with the
    labels struck out.
    """
    model, _ = malformed
    data = model.Data
    root = data.input_dir()
    cases = {case: ({}, edit, message) for case, edit, message in MALFORMED}
    cases[A_HORIZON] = ({"future_horizon_mth": math.nan}, lambda t: t, (
        "future_horizon_mth must be a whole number of months, 0 or more, below 2**53, not "
        "nan"))
    for case, file, edit, _, message in UNREADABLE:
        if case in IN_ORDER:
            broken = f"broken_{file}"
            temp_inputs(root / broken[:-4], model_path(SEC), edits={file: edit})
            shutil.copy(root / broken[:-4] / file, root / broken)
            cases[case] = ({FILE_REFS[file]: broken}, lambda t: t,
                           message.replace(file, broken))

    def rule(message):
        return re.sub(r" at point_id \[.*", "", message)

    held = {rule(cases[case][2]) for case in IN_ORDER}
    unheld = {rule(message) for _, _, message in MALFORMED} - held
    assert len(held) == len(IN_ORDER) and not unheld, unheld
    shipped = {ref: getattr(data, ref) for case in IN_ORDER for ref in cases[case][0]}
    found = []
    for number, (first, then) in enumerate(zip(IN_ORDER, IN_ORDER[1:])):
        (refs, edit, message), (refs_then, edit_then, _) = cases[first], cases[then]
        both = _cells_changed(edit) & _cells_changed(edit_then)
        assert not both, (first, then, both)
        name = f"twice_{number:03d}_sec.csv"
        temp_inputs(root / "twice", model_path(SEC), model_point_file=name,
                    model_points=_then(edit, edit_then)(_committed()))
        shutil.copy(root / "twice" / name, root / name)
        for ref, value in {**shipped, **refs, **refs_then}.items():
            setattr(data, ref, value)
        data.model_point_file = name
        line = _raises(data.model_point_table)
        if line != f"ValueError: {message.format(file=name)}":
            found.append(f"{first}, then {then}: {line}")
    for ref, value in shipped.items():
        setattr(data, ref, value)
    assert not found, "\n".join(found)


# proj_len()'s rules in the order it asks them, each as (the Reference that breaks it, the
# value, its message): the contract's three bounds, each a whole number; the four rules on
# the point's own row, which the table's fault, or a bound, breaks; and the assumptions,
# each off its domain.
def _refused_as(ref, rule, value):
    return ref, value, f"{ref} must be {rule}, not {float(value)}"


FRAME_ORDER = [
    _refused_as("issue_age_min", _BOUNDED, math.nan),
    _refused_as("issue_age_max", _BOUNDED, math.nan),
    _refused_as("cover_end_age_max", _BOUNDED, math.nan),
    ("issue_age_min", 41, "the issue age, 40, is below issue_age_min, 41"),
    ("issue_age_max", 39, "the issue age, 40, is above issue_age_max, 39"),
    ("cover_end_age_max", 39,
     "the cover runs to attained age 40, past cover_end_age_max, 39"),
    (None, None, "the cover ends at attained age 40, at or before the issue age, 40: it "
     "covers no month"),
    (None, None, "duration_mth 204 is at or past the end of cover, policy month 204"),
    _refused_as("ptia_ratio", _FINITE_0, -1.0),
    _refused_as("suicide_year1_factor", _FROM_0_TO_1, -1.0),
    _refused_as("acc_share", _FROM_0_TO_1, -1.0),
    _refused_as("tech_rate", "a finite number above -1", -1.0),
    _refused_as("tariff_drift", "a finite number above -1", -1.0),
    _refused_as("shock_lapse_beta", _FINITE_0, -1.0),
    _refused_as("shock_lapse_g0", "a finite number", math.nan),
    _refused_as("sel_lapse_lambda", _FINITE_0, -1.0),
    _refused_as("sel_lapse_ref", _FROM_0_TO_1, -1.0),
    _refused_as("acq_expense", _FINITE_0, -1.0),
    _refused_as("maint_expense", _FINITE_0, -1.0),
    _refused_as("claim_expense", _FINITE_0, -1.0),
    _refused_as("comm_rate_init", _FINITE_0, -1.0),
    _refused_as("comm_rate_renew", _FINITE_0, -1.0),
    _refused_as("expense_infl", "a finite number, -1 or more", -2.0),
    _refused_as("roll_fwd_tol", _FINITE_0, -1.0),
]


def test_a_point_breaking_every_rule_of_its_frame_is_refused_by_each_in_turn(tmp_path):
    """``proj_len()`` asks its rules in one order, the point's own before the assumptions.

    One table holds a point whose cover ends at its issue age and one in force past its
    cover, and every Reference of :data:`FRAME_ORDER` is set off its domain at once.  The
    point is refused by the first rule; then each is mended in turn, the bounds first from a
    NaN to a whole number that the point still breaks and then to the shipped one, and the
    refusal is the next rule's, to the last, the tolerance's: with that mended too, the
    anchor cell projects its cover.
    """
    table = _committed()
    ended, past = 7, _label(table, "derived", 1, 203)
    model = _read_edited(tmp_path, _then(
        _set("cover_end_age", [ended], 40), _set("duration_mth", [past], 204),
        _set("prem_pp_prev_init", [past], _BLANK)))
    try:
        space = model.Projection
        shipped = {ref: getattr(space, ref) for ref, *_ in FRAME_ORDER if ref}
        assert set(shipped) == {case.split("=")[0] for case, *_ in DOMAINS}
        for ref, value, _ in reversed(FRAME_ORDER):
            if ref:
                setattr(space, ref, value)
        for at, (ref, value, message) in enumerate(FRAME_ORDER):
            assert ref is None or repr(getattr(space, ref)) == repr(value), ref
            point = ended if at < 7 else past if at == 7 else 1
            _refused(_point(model, point).proj_len, f"point_id {point}: {message}")
            if ref is not None:
                later = [v for r, v, _ in FRAME_ORDER[at + 1:] if r == ref]
                setattr(space, ref, later[0] if later else shipped[ref])
        assert _point(model, 1).proj_len() == COVER[1]
    finally:
        _close(model)


def test_a_read_beyond_a_table_is_refused_naming_its_point(tmp_path):
    """An attained age a table lacks is refused by the one cell that reads the table.

    Copies whose mortality table and whose rate card each end at 73, both readable: the
    anchor cell, covered to 75, reaches 74 at its policy month 192, where
    ``mort_rate_base_py`` and ``prem_rate_py`` refuse it, naming the point, the age and, for
    the card, the card, where ``TD_FR_S``'s lookups raise ``KeyError``; and so does the
    point in force at 203, whose whole frame is at 74, though its year's cotisation is a
    column and no report reads the card there.  A point whose cover ends at 65 projects.
    Each card's own ages are its extent: the anchor cell on a second card that ends at 70 is
    refused at 71, which the first rates.  Beyond the lapse table and the benefit schedule
    the last year is read, as in ``TD_FR_S``.
    """
    cut = _dropped(_at("age", 74))
    for file, cell, message in (
            (MORT, "mort_rate_base", "{}: mort_table.csv has no rate at attained age 74"),
            (CARD, "prem_rate", "{}: premium_rate_table.csv has no rate at attained age 74 "
                                "on the card s3_2019")):
        model = _read_edited(tmp_path / file, lambda t: t, edits={file: cut})
        try:
            anchor, last = _row(model, "twin", 1, 0), _row(model, "derived", 1, 203)
            assert anchor.cells[cell](191) > 0.0
            _refused(lambda: anchor.cells[cell](192), message.format("point_id 1"))
            _refused(anchor.result_cf, message.format("point_id 1"))
            _refused(lambda: last.cells[cell](0), message.format("point_id 18"))
            if file == CARD:
                assert last.result_cf()["premiums"][0] == 0.0
            else:
                _refused(last.result_cf, message.format("point_id 18"))
            assert len(_row(model, "twin", 7, 0).result_cf()) == 300
        finally:
            _close(model)

    def ends_at_70(cards):
        both = _second_card(cards)
        return both[(both["rate_id"] != "second") | (both["age"] <= 70)]

    model = _read_edited(tmp_path / "second", _set("premium_rate_id", [1], "second"),
                         {CARD: ends_at_70})
    try:
        p = _row(model, "twin", 1, 0)
        assert p.prem_rate(12 * (70 - 58)) > 0.0
        _refused(lambda: p.prem_rate(12 * (71 - 58)),
                 "point_id 1: premium_rate_table.csv has no rate at attained age 71 on the "
                 "card second")
        assert _row(model, "twin", 5, 0).prem_rate(12 * (71 - 58)) > 0.0
    finally:
        _close(model)


# The rows the float keys are read on, by what they are: the anchor cell, constante in
# force, the monthly payer mid-year, the waiting-period point issued 13 months on and the
# half-yearly payer on an anniversary.
FLOAT_KEYED = (("twin", 1, 0), ("derived", 2, 60), ("derived", 4, 30), ("future", 9, -13),
               ("derived", 10, 72))


def test_keys_written_as_floats_and_lines_in_any_order_read_alike(sec_model, tmp_path):
    """A key written ``58.0`` is the key 58, in every table and every extent, on any line.

    ``TD_FR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  And a
    table is read by its keys, so the extents are the least and the greatest key and not the
    first line's and the last's.  Each assumption table's keys are written as floats and its
    lines last to first, the model point table's ages, window and ``duration_mth`` as
    floats, and points of each kind project what the committed tables project, exactly, in
    the three reports (:data:`FLOAT_KEYED`).
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    def turned(column):
        return lambda table: as_float(column)(table).iloc[::-1]

    edits = {MORT: turned("age"), CARD: turned("age"), LAPSE: turned("policy_year"),
             SCHEDULE: turned("policy_year"), FREQ: turned("instalments")}
    model = _read_edited(tmp_path, as_float(
        "duration_mth", "issue_age", "cover_end_age", "ptia_end_age", "waiting_period_y"),
        edits=edits)
    try:
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case), _row(sec_model, *case)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0.0, atol=0.0) == [], (case, report)
            for name in ("proj_len", "t_entry", "duration_mth_init", "prem_cycle"):
                assert type(mine.cells[name]()) is int, (case, name)
    finally:
        _close(model)


# Two payment modes no shipped line makes, three and six instalments a year, each with a
# loading and a fee of its own.
MODES = pd.DataFrame({"prem_freq": ["four_monthly", "two_monthly"], "instalments": [3, 6],
                      "prem_freq_load": [1.03, 1.035], "prem_freq_fee": [4.5, 9.0]})


def test_three_and_six_instalments_a_year_are_payment_modes_too(tmp_path):
    """A mode of three instalments a year, and one of six, project ``TD_FR_S``'s numbers.

    ``Data`` takes a mode whose instalments divide the year, and the four shipped make 1, 2,
    4 and 12 of it.  On :data:`MODES`, S points 4 and 8 pay by four months and by two, and
    rows restated inside a year, on an instalment and between two, continue S's projection
    in every cell (:func:`_compare`), with the splice's References, their totals collected
    held by rule 16 among the rest.
    """
    edits = {FREQ: lambda t: pd.concat([t, MODES], ignore_index=True)}
    points = _set("prem_freq", [4], "four_monthly")(_s_table())
    points = _set("prem_freq", [8], "two_monthly")(points)
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits,
                                            model_points=points), name=_name("modes_s")),
                  SPLICED_REFS)
    sec = None
    try:
        cases = ((4, 7), (4, 20), (8, 8), (8, 29))
        spec = dataclasses.replace(SPEC, derived=cases, future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                                      name=_name("modes")), SPLICED_REFS)
        for s_point in (4, 8):
            _sweep_s(_point(s, s_point))
        for s_point, d in cases:
            p = _row(sec, "derived", s_point, d)
            assert (p.prem_instalments(), p.prem_cycle()) == ((3, 4) if s_point == 4
                                                             else (6, 2))
            assert _compare(_point(s, s_point), p, d) == [], (s_point, d)
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """``model_point_table_sec.csv`` is what TD_FR_S and its table generate today.

    Every row and column, the text cells, the seven opening-state columns and
    ``level_premium`` included: an edit to an S row the table copies or derives from, or to
    an S formula a row's state is read from, fails here until
    ``python tools/gen_sec_points.py TD_FR_SEC`` regenerates it, in the same commit.  Text
    and integers compare exactly, and a float by its value, to 1e-12, because the text the
    writer picks for a computed float depends on the platform's parser (§5).  The generator
    reads S itself: the rows of the spec's ``derived_refs`` are read with References set on
    S, which drops what an S model given to it had cached.
    """
    assert check_generated(SEC) == []


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On the twin of the worked example's point the two coincide, and its policies enter as
    new business at ``t = 0``.  The same point valued 54 months after issue is in policy
    year 5 at attained age 62 at ``t = 0``, has 150 months of cover left, next pays at
    ``t = 6``, its fifth anniversary, loses its PTIA cover at ``t = 30``, policy month 84,
    and lapses last at ``t = 137``, policy month 191.  Valued on its fifth anniversary the
    ``constante`` point pays at ``t = 0``.  The waiting-period point issued 13 months on has
    nothing in force and nothing to do before ``t = 13``, though Python's remainder makes
    ``t = 1``, policy month -12, an anniversary: it pays first at ``t = 13``, waits to
    ``t = 24``, and its frame of 289 months ends where its cover does.  A code no timing or
    no kind has is refused rather than answered with another's value.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 203)] == [0, 1, 203]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    old = _row(sec_model, "derived", 1, 54)
    assert (old.duration_mth(0), old.duration(0), old.policy_year(0), old.age(0)) == (
        54, 4, 5, 62)
    assert (old.proj_len(), old.expiry_mth(), old.t_entry(), old.pols_new_biz(0)) == (
        150, 204, 0, 0.0)
    assert old.pols_if(0) == old.pols_if_init() == old.policy_count()
    assert [t for t in range(150) if old.prem_due(t)] == list(range(6, 150, 12))
    assert [old.ptia_rate(t) > 0.0 for t in (29, 30)] == [True, False]
    assert [old.lapse_rate(t) > 0.0 for t in (137, 138)] == [True, False]
    assert old.is_active(149) and not old.is_active(150)
    level = _row(sec_model, "derived", 2, 60)
    assert (level.duration_init(), level.duration(0)) == (4, 5)
    assert level.prem_due(0) and level.premiums(0) > 0.0 and not level.prem_due(1)
    fut = _row(sec_model, "future", 9, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 289)
    assert fut.duration_mth(1) % 12 == 0 and not fut.prem_due(1)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    assert [t for t in range(40) if fut.prem_due(t)] == [13, 25, 37]
    assert [t for t in range(40) if fut.in_waiting(t)] == list(range(13, 25))
    _refused(lambda: old.pols_if_at(0, len(TIMINGS)), "invalid timing")
    _refused(lambda: old.claims(0, len(KINDS)), "invalid kind")


def test_a_cotisation_the_point_does_not_carry_is_refused_naming_its_year(sec_model):
    """A policy year closed before those a point in force carries is asked of no card.

    The anchor cell in force 54 months carries the cotisations of its policy years 4 and 5,
    the ``constante`` point on its fifth anniversary that of the year it closes, its fifth,
    and the waiting-period point at 6 that of its first.  The year before those was struck
    on a card the point no longer holds, so ``prem_pp_py`` refuses it, naming the point and
    the year, where today's card would answer with a cotisation nobody was billed.
    """
    for case, carried, before in ((("derived", 1, 54), {3: 2520.0, 4: 2715.0}, 2),
                                  (("derived", 2, 60), {4: 3914.389140852196}, 3),
                                  (("derived", 9, 6), {0: 296.0}, -1)):
        p = _row(sec_model, *case)
        assert {y: p.prem_pp_py(y) for y in carried} == pytest.approx(carried, rel=1e-12)
        _refused(lambda: p.prem_pp_py(before),
                 f"point_id {p.point_id()}: the cotisation of policy year {before + 1} was "
                 f"struck before the valuation date, and the model point carries none")


def _under_references():
    """The committed rows read from S under References of their own, ``{(S point, month):
    the References}`` (the spec's ``derived_refs``)."""
    return dict(SPEC.derived_refs)


def test_the_committed_rows_continue_their_s_points(sec_model, s_model):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small count only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell, at the
    shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the derived
    rows from their months, and the row issued 13 months on from S's issue month, all to
    1e-9 relative with no absolute floor but on the residuals, every cell but those expense
    inflation moves (:func:`_continues_s`), which the inflation test holds.  The two rows
    read from S under References of their own are S's under them, which the test after this
    one compares.
    """
    table = sec_model.Data.model_point_table()
    policies = {policy: label for label, policy in
                s_model.Data.model_point_table()["policy_id"].items()}
    found, compared = [], []
    for point_id in table.index[table["row_kind"] != "twin"]:
        s_point = policies[table.at[point_id, "source_policy_id"]]
        month = int(table.at[point_id, "source_mth"])
        if (s_point, month) in _under_references():
            continue
        compared.append((s_point, month))
        found += [f"point {point_id}: {line}" for line in _continues_s(
            _point(s_model, s_point), _point(sec_model, point_id), month)]
    assert not found, found[:20]
    assert compared == [*SPEC.derived, *((p, -k) for p, k in SPEC.future)]


def test_the_committed_rows_under_references_of_their_own_are_s_under_them(sec_model):
    """Each row read from S under References of its own opens with S's state under them,
    and with those References set in both models is S's through its whole frame (K14).

    At S's shipped References the card has been re-rated on no point, so the spec reads two
    rows from S under a drift of 2 % (``derived_refs``): the anchor cell at 66, mid-year,
    and the half-yearly payer at 72, on an anniversary.  Each row's state columns are S's
    under it at its month, as the spec's extractors read them, to 1e-12 relative, the card's
    factor ``1.02^5`` on both, the anchor cell's the factor of the year under way and the
    other's that of the year the anniversary closes; and with the drift set in both models
    the row is S's in every month of its frame, in every cell S evaluates and the three
    reports.  At the shipped References the committed model projects each from that history,
    which the K14 test after this one holds column by column.
    """
    assert set(_under_references()) == {(1, 66), (10, 72)}
    for (s_point, d), refs in _under_references().items():
        row = _row(sec_model, "derived", s_point, d)
        sec = _set_refs(mx.read_model(model_path(SEC), name=_name("under_sec")), refs)
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("under_s")), refs)
        try:
            sp = _point(s, s_point)
            for column, extract in SPEC.state.items():
                want, got = extract(sp, d), row.cells[column]()
                if want is None:
                    assert math.isnan(got), (s_point, d, column)
                else:
                    assert got == pytest.approx(want, rel=1e-12, abs=0.0), (
                        s_point, d, column)
            assert row.tariff_factor_init() == pytest.approx(1.02 ** 5, rel=1e-12)
            _sweep_s(sp)
            assert _continues_s(sp, _row(sec, "derived", s_point, d), d) == [], (s_point, d)
        finally:
            _close(sec)
            _close(s)


# Each history column (FRLIB-SEC-PLAN.md H3, K14; §6.1), as (column, today's References,
# those S reached the history under, the S point and month it is read at, and what month 0
# opens with on that row, read off the projection, which must be the column).  Each state
# departs from what today's References reach at the same month, and is one Data accepts
# beside the rest of the row with its own column alone set back to today's: the two lapse
# ratios of a block that a premium shock moved through policy year 3, where today's beta is
# 0, and the cohort's share of one that met none, where today's is 1.5; the card's factor,
# the two cotisations and the total collected of a block re-rated at 2 % a year, where
# today's drift is 0; and the level struck at the shipped 0.5 %, where today's tech_rate is
# 1 %.  The total is read under a three-year window, on a monthly payer at 30: in the first
# two policy years the point's own two cotisations fix it to the cent (Data, rule 16).
_LOADING = {"sel_lapse_lambda": 0.25}
_DRIFT = {"tariff_drift": 0.02}
HISTORIES = [
    ("lapse_cum_init", _LOADING, {**_LOADING, "shock_lapse_beta": 0.5}, (1, 54),
     lambda p: p.lapse_cum(0)),
    ("lapse_cum_prev_anniv_init", _LOADING, {**_LOADING, **_SHOCKED}, (1, 54),
     lambda p: p.sel_lapse_ref + (p.sel_lapse_factor(0) - 1.0) / p.sel_lapse_lambda),
    ("cohort_frac_init", {**_LOADING, **_SHOCKED}, _LOADING, (1, 54),
     lambda p: (p.lapse_cum(1) - p.lapse_cum(0)) / p.lapse_rate_mth(0)
     / (1.0 - p.mort_rate_mth(0) - p.ptia_rate_mth(0))),
    ("tariff_factor_init", {}, _DRIFT, (1, 66), lambda p: p.prem_pp(6) / 3210.0),
    ("prem_pp_init", {}, _DRIFT, (4, 30), lambda p: 12.0 * p.prem_inst_pp(0)),
    ("prem_pp_prev_init", _SHOCKED, {**_SHOCKED, **_DRIFT}, (1, 30),
     lambda p: p.prem_pp_init() / (1.0 + p.shock_lapse_g0
                                   + (p.shock_lapse_factor(0) - 1.0) / p.shock_lapse_beta)),
    ("prem_refund_pp_init", {}, _DRIFT, (13, 30),
     lambda p: p.benefit_death_pp(0) - p.prem_inst_pp(0)),
    ("level_premium", {"tech_rate": 0.01}, {}, (2, 60), lambda p: p.prem_pp(0)),
]


@pytest.mark.parametrize("column, now, then, source, opened", HISTORIES,
                         ids=[c[0] for c in HISTORIES])
def test_each_history_column_is_read_from_the_model_point(tmp_path, column, now, then,
                                                          source, opened):
    """Each history column is the point's own, read, never rebuilt (K14, D6).

    A model that rebuilt a history from today's References, or dropped it, would pass every
    comparison with S at today's References, since S rebuilds it alike.  So each column is
    read on a state S reaches under References of its own (:data:`HISTORIES`), which
    departs from what S reaches under today's at the same month by more than 1e-6 of
    itself: the row the generator builds out of S under the one, beside a copy holding S's
    value under the other in that column alone.  At today's References month 0 opens with
    the column, to the float's rounding, on each row, in the cells it is there for (the
    history's ``opened``), and the two rows' cash flows part; and with the References of the
    history set in both models the row is S's under them through its whole frame, in every
    cell and the three reports (:func:`_continues_s`).
    """
    s_point, d = source
    table = _s_table_with_variants().loc[:13]
    table.loc[13, "waiting_period_y"] = 3
    folder = temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table)
    s = mx.read_model(folder, name=_name("history_s"))
    today = sec = None
    try:
        shipped = {ref: getattr(s.Projection, ref) for ref in {**now, **then}}
        theirs = SPEC.state[column](_point(_set_refs(s, now), s_point), d)
        _set_refs(s, {**shipped, **then})
        spec = dataclasses.replace(SPEC, derived=(source,), future=(), derived_refs={})
        rows = build_sec_table(spec, s)[0].set_index("point_id")
        label = _label(rows, "derived", s_point, d)
        mine = rows.at[label, column]
        assert abs(mine - theirs) > 1e-6 * max(abs(mine), abs(theirs)), (mine, theirs)
        twin = rows.loc[[label]].assign(**{column: theirs})
        twin.index = pd.Index([rows.index.max() + 1], name="point_id")
        inputs = _sec_inputs(tmp_path / "sec", pd.concat([rows, twin]))
        today = _set_refs(mx.read_model(inputs, name=_name("history_today")), now)
        p, q = _point(today, label), _point(today, twin.index[0])
        assert p.cells[column]() == pytest.approx(mine, rel=1e-12, abs=0.0)
        assert opened(p) == pytest.approx(mine, rel=1e-9, abs=0.0), (column, opened(p))
        assert opened(q) == pytest.approx(theirs, rel=1e-9, abs=0.0), (column, opened(q))
        assert frame_mismatches(q.result_cf(), p.result_cf(), atol=0.0), (
            f"{column} moves no cash flow")
        sec = _set_refs(mx.read_model(inputs, name=_name("history_sec")), then)
        sp = _point(s, s_point)
        _sweep_s(sp)
        assert _continues_s(sp, _point(sec, label), d) == [], column
    finally:
        for model in (sec, today, s):
            if model is not None:
                _close(model)


def _assumptions(folder, proj):
    """Every input that is an assumption, as one month may see it: the Projection's
    References, and the five assumption tables beside ``folder``'s model as dicts."""
    def read(file, key, column):
        return pd.read_csv(folder.parent / file).set_index(key)[column].to_dict()

    freq = pd.read_csv(folder.parent / FREQ).set_index("prem_freq")
    return {
        **{ref: getattr(proj, ref) for ref in CHANGED_REFS},
        "mort": read(MORT, "age", "mort_rate"),
        "card": read(CARD, ["rate_id", "age"], "prem_rate"),
        "lapse": read(LAPSE, "policy_year", "lapse_rate"),
        "schedule": read(SCHEDULE, ["schedule_id", "policy_year"], "benefit_factor"),
        "freq": {mode: (float(r.prem_freq_load), float(r.prem_freq_fee), int(r.instalments))
                 for mode, r in freq.iterrows()}}


def _written_out(pt, before, today, d):
    """The cash flows of S's model point ``pt`` from policy month ``d`` on, the product
    written out month by month from issue.

    ``before`` are the assumptions of every month before ``d`` and ``today`` those from it
    on (:func:`_assumptions`), so that what a policy in force was charged, has lost and has
    paid before the valuation date is what it was under the first, and everything from it on
    is under the second.  It is the technical notes' processing order and nothing of either
    model's: one loop over the policy months, its states plain numbers.  ``d = 0`` with one
    set of assumptions throughout is ``TD_FR_S``.
    """
    pt = types.SimpleNamespace(**pt)            # a Series' columns, read in every month
    months = 12 * (pt.cover_end_age - pt.issue_age)

    def claimed(a, age, loading):
        death = min(a["mort"][age] * loading, 1.0)
        return death, 0.0 if age >= pt.ptia_end_age else min(a["ptia_ratio"] * death, 1.0)

    def tariff(a, year, factor):
        load = a["freq"][pt.prem_freq][0]
        return (pt.sum_assured * a["card"][pt.premium_rate_id, pt.issue_age + year] * factor
                * pt.rating_factor * load)

    issue = before if d > 0 else today
    level = pt.level_premium
    if pt.premium_form == "constante" and level == 0.0:         # struck once, at issue
        worth = lives = 0.0
        surviving = 1.0
        for year in range(months // 12):
            weight = surviving * (1.0 + issue["tech_rate"]) ** -year
            worth += weight * tariff(issue, year, (1.0 + issue["tariff_drift"]) ** year)
            lives += weight
            surviving *= 1.0 - sum(claimed(issue, pt.issue_age + year, 1.0))
        level = worth / lives

    share, lapsed, factor, collected = 1.0, 0.0, 1.0, 0.0
    cotisation = previous = opened = None
    flows = []
    for m in range(months):
        a, year = (before if m < d else today), m // 12
        _, fee, instalments = a["freq"][pt.prem_freq]
        if m % 12 == 0:                                         # the renewal, or the issue
            factor *= 1.0 + a["tariff_drift"] if m else 1.0
            previous, opened = cotisation, lapsed
            cotisation = fee + (level if pt.premium_form == "constante"
                                else tariff(a, year, factor))
        due = cotisation / instalments if m % (12 // instalments) == 0 else 0.0
        collected += due
        loading = 1.0 + a["sel_lapse_lambda"] * max(0.0, opened - a["sel_lapse_ref"])
        death, ptia = claimed(a, pt.issue_age + year, loading)
        gone = 1.0 - (1.0 - death - ptia) ** (1.0 / 12.0)
        dies, disabled = gone * death / (death + ptia), gone * ptia / (death + ptia)
        leaves = 0.0
        if year < months // 12 - 1:
            rise = cotisation / previous - 1.0 if year else 0.0
            shock = (1.0 + a["shock_lapse_beta"] * max(0.0, rise - a["shock_lapse_g0"])
                     if year else 1.0)
            table = a["lapse"]
            leaves = 1.0 - (1.0 - min(1.0, table[min(year + 1, max(table))] * shock)) ** (
                1.0 / 12.0)
        years = [y for schedule, y in a["schedule"] if schedule == pt.benefit_schedule_id]
        capital = pt.sum_assured * a["schedule"][pt.benefit_schedule_id,
                                                 min(year + 1, max(years))]
        waiting = m < 12 * pt.waiting_period_y
        extra = (pt.accident_multiplier - 1.0) * a["acc_share"] * capital
        answered = a["suicide_year1_factor"] if year == 0 else 1.0
        premium = share * due
        deaths = share * dies * (answered * (collected if waiting else capital) + extra)
        disabilities = share * disabled * ((0.0 if waiting else capital) + extra)
        commission = premium * a["comm_rate_init" if year == 0 else "comm_rate_renew"]
        expense = (commission + share * (a["acq_expense"] if m == 0 else 0.0)
                   + a["claim_expense"] * share * (dies + disabled)
                   + share * a["maint_expense"] / 12.0
                   * (1.0 + a["expense_infl"]) ** ((m - d) // 12 if m >= d else 0))
        if m >= d:
            flows.append({
                "pols_if": share, "premiums": premium, "claims_death": deaths,
                "claims_ptia": disabilities, "claims_lapse": 0.0, "expenses": expense,
                "commissions": commission,
                "net_cf": premium - deaths - disabilities - expense})
        lapsed += share * (1.0 - dies - disabled) * leaves
        share *= (1.0 - dies - disabled) * (1.0 - leaves)
    return pd.DataFrame(flows).rename_axis("t")


def _parts(mine, theirs, count):
    """The largest relative gap between ``count`` times ``mine``'s columns and ``theirs``,
    with where it is, floored at 1e-9 of a euro: ``(gap, (t, column))``."""
    assert list(mine.index) == list(theirs.index)
    gaps = pd.DataFrame({c: (count * mine[c] - theirs[c]).abs()
                         / theirs[c].abs().clip(lower=1e-9) for c in mine})
    return gaps.max().max(), (int(gaps.max(axis=1).idxmax()), gaps.max().idxmax())


# The assumptions changed at the valuation date, each Reference that is one, and each
# assumption table, in the test below: every value a point in force could have seen change
# since issue, one at a time and all at once.
CHANGED_REFS = {
    "ptia_ratio": 0.35, "suicide_year1_factor": 0.9, "tech_rate": 0.02,
    "tariff_drift": 0.05, "acc_share": 0.3, "shock_lapse_beta": 0.7, "shock_lapse_g0": 0.02,
    "sel_lapse_lambda": 0.6, "sel_lapse_ref": 0.2, "acq_expense": 400.0,
    "maint_expense": 60.0, "expense_infl": 0.05, "claim_expense": 300.0,
    "comm_rate_init": 0.6, "comm_rate_renew": 0.1}
CHANGED_TABLES = {
    CARD: lambda t: t.assign(prem_rate=t["prem_rate"] * 1.17),
    MORT: lambda t: t.assign(mort_rate=t["mort_rate"] * 1.4),
    LAPSE: lambda t: t.assign(lapse_rate=t["lapse_rate"] * 0.6),
    SCHEDULE: lambda t: t.assign(benefit_factor=0.9),
    FREQ: lambda t: t.assign(prem_freq_fee=t["prem_freq_fee"] + 7.0,
                             prem_freq_load=t["prem_freq_load"] * 1.1)}
FILE_REFS = {CARD: "premium_rate_file", MORT: "mort_table_file", LAPSE: "lapse_file",
             SCHEDULE: "benefit_schedule_file", FREQ: "freq_loading_file"}

# The rows it is asked of: the anchor cell mid-year and on an anniversary; the renewal at
# age 60 at the valuation date; constante, derived, mid-year; the monthly payer mid-year;
# the quarterly one with its first policy year's instalments to pay;
# inside the one-year window, and inside a two-year one in its second year.  With
# FRLIB_SEC_FULL=1 more of each point's.
CHANGED_ROWS = ((1, 54), (1, 60), (5, 24), (2, 30), (4, 30), (8, 3), (9, 6), (13, 18),
                (15, 30))
MORE_CHANGED_ROWS = ((1, 7), (1, 24), (2, 60), (3, 25), (4, 200), (6, 6), (7, 100), (8, 11),
                     (8, 90), (9, 12), (10, 72), (10, 75), (11, 5), (12, 23), (14, 66),
                     (15, 5), (16, 49))


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_an_assumption_changed_at_the_valuation_date_reaches_back_over_no_month(tmp_path,
                                                                               grid):
    """A policy in force keeps its history whatever changes at the valuation date (K14).

    ``TD_FR_S`` cannot say what a policy in force is worth once an assumption has changed
    since issue: it recomputes the past at today's.  So the product is written out here
    month by month (:func:`_written_out`), each month before the valuation date at the
    assumptions of then and each from it on at today's, and the model, opened with S's state
    under the former and run under the latter, must agree with it in every cash flow of
    every month, to 1e-9 relative.  Every Reference that is an assumption and every
    assumption table is changed in turn (:data:`CHANGED_REFS`, :data:`CHANGED_TABLES`), then
    all at once, the four switches being on before as after, on the rows of
    :data:`CHANGED_ROWS`: so a fact of the past that the opening state did not carry, or
    that a formula rebuilt, shows wherever some cash flow reads it, whether or not
    FRLIB-SEC-PLAN.md §6.1 lists it.

    Held first with one set of assumptions throughout: the product written out is
    ``TD_FR_S`` on every point and variant, month by month, so the comparison rests on the
    notes' rules and not on the loop's own.  And each change but ``tech_rate``'s, which
    prices new business alone, and the acquisition expense's, charged at issue, moves some
    cash flow of some row.
    """
    then = {**SWITCHED_ON}
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), edits=SPLICED_TABLES,
                           model_points=_s_table_with_variants())
    s = _set_refs(mx.read_model(s_folder, name=_name("changed_s")), then)
    sec = None
    try:
        before = _assumptions(s_folder, s.Projection)
        points = s.Data.model_point_table()
        if grid == "core":
            for point_id, pt in points.iterrows():
                theirs = _point(s, point_id).result_cf()
                gap, where = _parts(_written_out(pt, before, before, 0), theirs,
                                    pt.pols_if_init)
                assert gap < 1e-9, (point_id, gap, where)
        cases = CHANGED_ROWS if grid == "core" else MORE_CHANGED_ROWS
        spec = dataclasses.replace(SPEC, derived=cases, future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
        folder = _sec_inputs(tmp_path / "sec", table, SPLICED_TABLES)
        sec = _set_refs(mx.read_model(folder, name=_name("changed")), then)
        for file, edit in CHANGED_TABLES.items():
            edit(pd.read_csv(folder.parent / file)).to_csv(
                folder.parent / f"changed_{file}", index=False)
        changes = {"nothing": ({}, ())}
        changes.update({ref: ({ref: value}, ()) for ref, value in CHANGED_REFS.items()})
        changes.update({file: ({}, (file,)) for file in CHANGED_TABLES})
        changes["everything"] = (CHANGED_REFS, tuple(CHANGED_TABLES))
        unmoved, found, kept = [], [], None
        for what, (refs, files) in changes.items():
            _set_refs(sec, {**{r: before[r] for r in CHANGED_REFS}, **refs})
            for file, ref in FILE_REFS.items():
                setattr(sec.Data, ref, f"changed_{file}" if file in files else file)
            today = dict(before, **refs)
            if files:
                edited = _assumptions(_changed_files(tmp_path / what, folder, files),
                                      sec.Projection)
                today.update({k: edited[k] for k in ("mort", "card", "lapse", "schedule",
                                                     "freq")})
            frames = {}
            for s_point, d in cases:
                pt = points.loc[s_point]
                theirs = _row(sec, "derived", s_point, d).result_cf()
                frames[s_point, d] = theirs
                gap, where = _parts(_written_out(pt, before, today, d), theirs,
                                    pt.pols_if_init)
                if not gap < 1e-9:
                    found.append(f"{what} changed, point {s_point} at {d}: {gap:.2e} apart "
                                 f"at (t, column) {where}")
            if what == "nothing":
                kept = frames
            elif all(frames[case].equals(kept[case]) for case in cases):
                unmoved.append(what)
        assert not found, found[:20]
        assert unmoved == ["tech_rate", "acq_expense"], unmoved
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def _changed_files(root, folder, files):
    """A folder holding ``folder``'s five assumption tables, ``files`` among them as they
    are changed, under their own names; a path inside it, as :func:`_assumptions` takes
    one."""
    root.mkdir(parents=True)
    for file in FILE_REFS:
        source = f"changed_{file}" if file in files else file
        shutil.copy(folder.parent / source, root / file)
    return root / SEC


def test_an_anniversary_at_the_valuation_date_is_repriced_at_today_s_card(tmp_path):
    """A renewal at ``t = 0`` is month 0's own event, made on today's card, drift and fee;
    mid-year the next renewal is, and until it the cotisation is the model point's (D6).

    The anchor cell on its fifth anniversary and the quarterly payer mid-year at 30, each
    opened from S as shipped, are run on a card raised 10 %, under a drift of 3 % and with
    every fee 5 euros more.  On the first the cotisation of month 0 is today's card at the
    attained age of 63 times one drift and today's fee, and its premium shock measures it
    against the closing year's 2 715 euros; on the second the six months left of the year
    under way collect quarters of the cotisation struck at its last renewal, though
    ``prem_rate`` is today's card's there, and the renewal at ``t = 6`` is today's card's,
    one drift on.  The second policy year of a point issued at the valuation date is one
    drift on too, which the twin shows.
    """
    s = mx.read_model(model_path(TWIN), name=_name("renewal_s"))
    sec = None
    try:
        spec = dataclasses.replace(SPEC, derived=((1, 60), (8, 30)), future=(),
                                   derived_refs={})
        table, _ = build_sec_table(spec, s)
        rates = pd.read_csv(model_path(TWIN).parent / CARD).set_index("age")["prem_rate"]
        edits = {CARD: lambda t: t.assign(prem_rate=t["prem_rate"] * 1.1),
                 FREQ: lambda t: t.assign(prem_freq_fee=t["prem_freq_fee"] + 5.0)}
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path, table, edits),
                                      name=_name("renewal")),
                        {"tariff_drift": 0.03, "shock_lapse_beta": 1.5})
        p = _row(sec, "derived", 1, 60)
        today = 150000.0 * rates[63] * 1.1 * 1.03 + 5.0
        assert p.prem_pp_init() == 150000.0 * rates[62] == 2715.0
        assert p.prem_pp(0) == pytest.approx(today, rel=1e-12)
        assert p.premiums(0) == pytest.approx(today * p.policy_count(), rel=1e-12)
        assert p.prem_pp(12) == pytest.approx(
            150000.0 * rates[64] * 1.1 * 1.03 ** 2 + 5.0, rel=1e-12)
        rise = today / 2715.0 - 1.0
        assert rise > 0.1
        assert p.shock_lapse_factor(0) == pytest.approx(1.0 + 1.5 * (rise - 0.1), rel=1e-12)
        q = _row(sec, "derived", 8, 30)
        struck = 150000.0 * rates[60] * 1.04 + 6.0
        assert q.prem_pp(0) == q.prem_pp_init() == pytest.approx(struck, rel=1e-12)
        assert q.prem_rate(0) == pytest.approx(rates[60] * 1.1, rel=1e-12)
        assert [q.prem_inst_pp(t) for t in range(6)] == pytest.approx(
            [struck / 4, 0.0, 0.0, struck / 4, 0.0, 0.0], rel=1e-12)
        assert q.prem_pp(6) == pytest.approx(
            150000.0 * rates[61] * 1.1 * 1.03 * 1.04 + 11.0, rel=1e-12)
        twin = _row(sec, "twin", 1, 0)
        assert [twin.prem_pp(t) for t in (0, 12)] == pytest.approx(
            [150000.0 * rates[58] * 1.1 + 5.0, 150000.0 * rates[59] * 1.1 * 1.03 + 5.0],
            rel=1e-12)
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def _relabelled_row(table, point, label, columns):
    """The row ``point`` of ``table`` under ``label``, with ``columns`` written in it."""
    return table.loc[[point]].assign(**columns).set_axis(
        pd.Index([label], name="point_id"))


def test_the_card_and_its_factor_hold_each_re_rating_once(tmp_path):
    """``tariff_factor_init`` holds the re-ratings the card's file does not (§6.1).

    The two committed rows read from S under a drift of 2 % stand beside the card the
    policies were issued on, with a factor of ``1.02^5``.  Beside the card those five
    re-ratings made, the card in force, each with a factor of 1 is the same projection, in
    the three reports, to 1e-12 relative.  With its factor left as it was beside that card,
    each renewal from month 0 on is re-rated twice: the anchor cell's next cotisation is
    3 991,23 euros for 3 614,98, and its premiums over the frame 10,41 % more.
    """
    rated = {CARD: lambda t: t.assign(prem_rate=t["prem_rate"] * 1.02 ** 5)}
    moved = {20: 120, 21: 121}
    issued = in_force = None
    try:
        issued = _set_refs(_read_edited(tmp_path / "issued", lambda t: t), _DRIFT)
        in_force = _set_refs(_read_edited(tmp_path / "in_force", lambda t: pd.concat([
            t, *(_relabelled_row(t, p, q, {"tariff_factor_init": 1.0})
                 for p, q in moved.items())]), rated), _DRIFT)
        for point, label in moved.items():
            kept, same = _point(issued, point), _point(in_force, label)
            assert kept.tariff_factor_init() == pytest.approx(1.02 ** 5, rel=1e-12)
            for report in REPORTS:
                assert frame_mismatches(kept.cells[report](), same.cells[report](),
                                        rtol=1e-12, atol=0.0) == [], (point, report)
        once, twice = _point(issued, 20), _point(in_force, 20)
        assert once.prem_pp(6) == pytest.approx(3614.98, abs=0.005)
        assert twice.prem_pp(6) == pytest.approx(3991.23, abs=0.005)
        paid = [p.result_cf()["premiums"].sum() for p in (once, twice)]
        assert paid[1] / paid[0] == pytest.approx(1.1041, abs=5e-5)
    finally:
        for model in (issued, in_force):
            if model is not None:
                _close(model)


def test_an_extract_written_after_its_anniversary_s_renewal_renews_twice(tmp_path):
    """A point valued on its anniversary opens with the year the anniversary closes, and no
    rule of ``Data`` can say that an extract holds the year it opens instead (D6).

    ``model-sec.md`` warns of it, and this holds what it says.  The anchor cell at 60 under
    a drift of 2 %, its factor and cotisation those after the renewal, is re-rated again in
    month 0, 3 327,81 euros for 3 262,56; and at 24, under a beta of 1.5, the renewal at age
    60 is measured against itself, its shock 1 for 1,420796 and the premiums of its frame
    28 939,69 euros for 27 947,89.  Both are read; at 12 the table is refused, the total
    collected being the first year's (:data:`MALFORMED`).  Should a rule come to refuse
    them, the page's warning goes with it.
    """
    for month, refs, late, want in (
            (60, _DRIFT, lambda p: {"tariff_factor_init": 1.02 ** 5,
                                    "prem_pp_init": p.prem_pp(60)},
             lambda p: (p.prem_pp(0),)),
            (24, _SHOCKED, lambda p: {"prem_pp_init": p.prem_pp(24)},
             lambda p: (p.shock_lapse_factor(0), p.result_cf()["premiums"].sum()))):
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("late_s")), refs)
        sec = None
        try:
            spec = dataclasses.replace(SPEC, derived=((1, month),), future=(),
                                       derived_refs={})
            table = build_sec_table(spec, s)[0].set_index("point_id")
            point = _label(table, "derived", 1, month)
            rows = pd.concat([table, _relabelled_row(table, point, 100,
                                                     late(_point(s, 1)))])
            sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / str(month), rows),
                                          name=_name("late")), refs)
            found = want(_point(sec, point)), want(_point(sec, 100))
            assert found[0] == pytest.approx({60: (3262.56,), 24: (1.420796, 27947.89)}[
                month], rel=2e-6)
            assert found[1] == pytest.approx({60: (3327.81,), 24: (1.0, 28939.69)}[month],
                                             rel=2e-6)
        finally:
            if sec is not None:
                _close(sec)
            _close(s)


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Expense inflation steps on the valuation date's anniversaries, for every point (D7).

    ``TD_FR_S`` inflates the maintenance charge by the policy year, ``(1 + i)^duration(t)``,
    which on a policy in force would inflate today's charge by the years the policy has
    already run.  Here the factor is ``(1 + i)^(t // 12)`` on every committed point, the
    same for one issued at the valuation date as for one in force 203 months, so the block's
    expenses are in the euros of the valuation date; and the maintenance in the expense
    total is a twelfth of the charge times it, per policy in force.  On the constante point
    valued at 60, S's maintenance in month ``t + 60`` is this model's in month ``t`` times
    the inflation of the five policy years before the valuation date, 2.30 euros a month for
    its 2.08; on the twins the two totals are the same, bit for bit, the commission in the
    total of the point whose level is struck from the tariff's two sums
    (:func:`_level_struck`) to 1e-12, and bit for bit where ``sum()`` compensates
    (:func:`_hold_the_sums_bits`).
    """
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        for t in range(p.t_entry(), p.proj_len()):
            assert p.inflation_factor(t) == (1.0 + INFLATION) ** (t // 12), (label, t)
            maintained = p.expenses(t) - p.claim_expenses(t) - p.commissions(t)
            issued = p.acq_expense * p.pols_new_biz(t)
            assert maintained - issued == pytest.approx(
                p.maint_expense / 12.0 * p.inflation_factor(t) * p.pols_if(t),
                rel=1e-9, abs=1e-12), (label, t)
    p, sp = _row(sec_model, "derived", 2, 60), _point(s_model, 2)
    before = (1.0 + INFLATION) ** 5
    assert [round(x, 2) for x in (25.0 / 12.0, 25.0 / 12.0 * before)] == [2.08, 2.30]
    for t in range(0, p.proj_len(), 7):
        assert sp.inflation_factor(t + 60) == pytest.approx(
            p.inflation_factor(t) * before, rel=1e-12)
        maintained = [m.expenses(u) - m.claim_expenses(u) - m.commissions(u)
                      for m, u in ((p, t), (sp, t + 60))]
        assert maintained[1] == pytest.approx(maintained[0] * before, rel=1e-9), t
    struck = {}
    for s_point in S_POINTS:
        twin, sp = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
        mine, theirs = ([m.expenses(t) for t in range(m.proj_len())] for m in (twin, sp))
        if _level_struck(sp):
            assert mine == pytest.approx(theirs, rel=1e-12, abs=0.0), s_point
            struck[s_point] = (mine, theirs)
        else:
            assert mine == theirs, s_point
    assert list(struck) == [2]
    _hold_the_sums_bits()
    for s_point, (mine, theirs) in struck.items():
        assert mine == theirs, s_point


def test_acquisition_is_charged_on_new_business_and_commission_by_policy_year(sec_model):
    """The 250 euros are charged per policy issued, in its issue month, and never in force;
    the 40 % commission is the first policy year's, whichever months of the frame it is
    (D7).

    On every committed point, the expense total less the claim expense, the commission and
    the maintenance is ``acq_expense * policy_count()`` in the issue month and nothing in
    any other, so nothing at all on a point in force, where ``TD_FR_S``'s charge on
    ``t == 0`` would charge every one again in the valuation month; and the acquisition of
    the point issued 13 months on is not inflated, though its month is in the second year
    since the valuation date.  And the commission is 40 % of the cotisation collected in the
    policy's first twelve months and 5 % after, read off ``duration_mth(t)``: on the
    waiting-period point valued at 6 the first year's months left collect none, the first
    5 % falling at ``t = 6``, and on a monthly payer issued at the valuation date twelve
    instalments pay 40 %.
    """
    charged = {}
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        for t in range(p.proj_len()):
            rest = (p.expenses(t) - p.claim_expenses(t) - p.commissions(t)
                    - p.maint_expense / 12.0 * p.inflation_factor(t) * p.pols_if(t)
                    * p.is_active(t))
            want = 250.0 * p.policy_count() if p.duration_mth(t) == 0 else 0.0
            assert rest == pytest.approx(want, abs=1e-9), (label, t)
            if want:
                charged[label] = t
            rate = 0.4 if p.duration_mth(t) < 12 else 0.05
            assert p.commissions(t) == rate * p.premiums(t), (label, t)
    future = _label(_committed(), "future", 9, -13)
    assert charged == {**dict.fromkeys(S_POINTS, 0), future: 13}
    p = _row(sec_model, "derived", 9, 6)
    assert [t for t in range(20) if p.commissions(t) > 0.0] == [6, 18]
    assert p.commissions(6) == 0.05 * p.premiums(6)
    monthly = _row(sec_model, "twin", 4, 0)
    assert all(monthly.commissions(t) == 0.4 * monthly.premiums(t) > 0.0 for t in range(12))
    assert monthly.commissions(12) == 0.05 * monthly.premiums(12) > 0.0


def test_the_instalments_fall_on_the_policy_clock(sec_model):
    """Each instalment falls due by months since issue, whatever month a point is valued in.

    On every committed point an instalment is due where ``duration_mth(t)`` is a multiple of
    the months between instalments, from issue, and in no other month; the instalments of
    each whole policy year of the frame sum to its annual cotisation; and those left of the
    year under way are shares of the cotisation its last renewal struck.  The monthly payer
    at 30 has six left of its third year, each a twelfth of the 1 099.60 euros that
    renewal struck; the quarterly one at 90, the last quarter of its eighth year, and one a
    month later would have been due at ``t = 2``.
    """
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        cycle = 12 // p.prem_instalments()
        for t in range(p.proj_len()):
            m = p.duration_mth(t)
            due = m >= 0 and m % cycle == 0
            assert p.prem_due(t) == due, (label, t)
            assert p.prem_inst_pp(t) == (
                p.prem_pp(t) / p.prem_instalments() if due else 0.0), (label, t)
        first = next(t for t in range(p.t_entry(), p.proj_len() + 12)
                     if p.duration_mth(t) % 12 == 0)
        for opens in range(first, p.proj_len(), 12):
            year = [p.prem_inst_pp(t) for t in range(opens, opens + 12)]
            assert math.fsum(year) == pytest.approx(p.prem_pp(opens), rel=1e-12), (label,
                                                                                   opens)
    monthly = _row(sec_model, "derived", 4, 30)
    assert monthly.prem_pp_init() == pytest.approx(1099.60, rel=1e-12)
    assert [monthly.prem_inst_pp(t) for t in range(6)] == [monthly.prem_pp_init() / 12] * 6
    quarterly = _row(sec_model, "derived", 8, 90)
    assert [t for t in range(12) if quarterly.prem_due(t)] == [0, 3, 6, 9]
    assert quarterly.prem_inst_pp(3) == quarterly.prem_pp_init() / 4
    assert quarterly.prem_inst_pp(6) == quarterly.prem_pp(6) / 4
    assert quarterly.prem_inst_pp(6) != quarterly.prem_inst_pp(3)


def test_a_window_opened_before_the_valuation_date_is_waited_from_issue(sec_model, spliced):
    """A point valued inside its *délai d'attente* waits the months left of it, and a death
    there returns what was collected since issue (§6.1).

    The committed row of the waiting-period point at 6 is inside its year for six months
    more, ``t = 0`` to 5: a death returns the 296 euros its issue collected, less the
    suicide void of the first policy year, and a PTIA claim nothing; from ``t = 6``, its
    first anniversary, the capital of 40 000 euros is paid.  A two-year window on a monthly
    payer valued in its second year, at 13, returns the twelve instalments of the first
    year, the thirteenth, the column, and each of the second year's as it falls due, the
    last at ``t = 10``, policy month 23: S's own total, month for month, 24 instalments of
    two cotisations.
    """
    p = _row(sec_model, "derived", 9, 6)
    assert [t for t in range(40) if p.in_waiting(t)] == list(range(6))
    assert [p.benefit_death_pp(t) for t in range(7)] == [296.0] * 6 + [40000.0]
    assert [p.benefit_ptia_pp(t) for t in (0, 5, 6)] == [0.0, 0.0, 40000.0]
    assert p.claims(0, _code(p, "DEATH")) == pytest.approx(
        0.98 * 296.0 * p.pols_death(0), rel=1e-12)
    assert p.claims(0, _code(p, "PTIA")) == 0.0 < p.pols_ptia(0)
    s, sec = spliced
    sp, q = _point(s, 13), _row(sec, "derived", 13, 13)
    try:
        assert [t for t in range(60) if q.in_waiting(t)] == list(range(11))
        years = [sp.prem_pp(0), sp.prem_pp(12)]
        assert q.prem_refund_pp_init() == pytest.approx(years[0] + years[1] / 12, rel=1e-12)
        assert [q.benefit_death_pp(t) for t in range(11)] == pytest.approx(
            [years[0] + years[1] * (t + 2) / 12 for t in range(11)], rel=1e-12)
        assert q.benefit_death_pp(10) == pytest.approx(sum(years), rel=1e-12)
    finally:
        _release(sec, _row_key(sec, "derived", 13, 13))


def test_ptia_cover_ends_with_the_age_and_takes_no_state(sec_model):
    """PTIA cover ends in the first month at ``ptia_end_age``, on whichever ``t`` it falls,
    and the point in force carries nothing for it (§6.1).

    The anchor cell's cover closes at its policy month 84, at attained age 65: at ``t = 30``
    on the row at 54 and ``t = 18`` on the row at 66, and it is closed at ``t = 0`` on the
    quarterly payer at 90.  Up to it the monthly PTIA rate is ``ptia_ratio`` times the death
    rate and after it exactly 0, the death rate then being the whole decrement's.
    """
    for (s_point, d), closes in (((1, 54), 30), ((1, 66), 18), ((8, 90), 0)):
        p = _row(sec_model, "derived", s_point, d)
        assert d + closes >= 84 and p.duration_mth(closes) == max(d, 84)
        for t in range(p.proj_len()):
            if t < closes:
                assert p.ptia_rate_mth(t) == pytest.approx(
                    p.ptia_ratio * p.mort_rate_mth(t), rel=1e-12) and p.pols_ptia(t) > 0.0
            else:
                assert p.age(t) >= 65
                assert p.ptia_rate(t) == p.ptia_rate_mth(t) == p.pols_ptia(t) == 0.0
                assert p.mort_rate_mth(t) == pytest.approx(p.decr_rate_mth(t), rel=1e-14)
                assert p.mort_rate_mth(t) > 0.0
        assert p.check_ptia_gate() is True


# ---------------------------------------------------------------------------
# The caps and the bounds
#
# mort_rate and ptia_rate cap the annual rate at 1, the bound second, as TD_FR_S's do:
# min(q, 1.0); and lapse_rate at 1 with the bound first, min(1.0, w).  No cap binds as
# shipped, the largest rate being 0.0159, so each is held on inputs that make it bind.  The
# mortality table is scaled to 0.99 from attained age 66, a year after PTIA cover ends on
# the anchor cell, and the selective-lapsation loading takes it past 1: before 65 the two
# rates would sum past 1 there, which this model refuses where TD_FR_S caps the sum.  And a
# premium-shock beta of 60 takes the lapse rate past 1 through the policy year at age 60.
HEAVY = {MORT: lambda t: t.assign(mort_rate=t["mort_rate"].where(t["age"] < 66, 0.99))}

# Each cap, as {cap: (the tables' edits, the References set, the months S point 1 is
# restated in force at, the cell that caps the rate)}.
CAPS = {"mortality": (HEAVY, SPLICED_REFS, (90, 95), "mort_rate"),
        "lapse": ({}, ALL_LAPSE, (23, 24, 30), "lapse_rate")}


def _capped(tmp_path, cap):
    """``TD_FR_S`` on ``cap``'s tables and under its References (:data:`CAPS`), its point 1
    swept, and ``TD_FR_SEC``'s rows, built from it by the generator: the twins, and point 1
    restated in force at ``cap``'s months, with one policy, a thousandth of its cohort,
    where S has none left."""
    edits, refs, months, _ = CAPS[cap]
    s = _set_refs(mx.read_model(temp_inputs(tmp_path, model_path(TWIN), edits=edits),
                                name=_name("capped_s")), refs)
    _sweep_s(_point(s, 1))
    spec = dataclasses.replace(SPEC, derived=tuple((1, d) for d in months), future=(),
                               derived_refs={})
    table, _ = build_sec_table(spec, s)
    emptied = (table["row_kind"] == "derived") & (table["policy_count"] == 0.0)
    table.loc[emptied, ["policy_count", "cohort_frac_init"]] = [1.0, 0.001]
    return s, table


def test_the_mortality_cap_binds_alike_in_both_models(tmp_path):
    """Where the loaded annual mortality rate passes 1, both models' rate is 1 (§6.1).

    Under :data:`HEAVY` and :data:`SPLICED_REFS`, the anchor cell's rate is 1.0, the float,
    from attained age 66, policy month 96: every policy in force dies in that month and none
    is after it.  Two rows built from S by the generator are compared with S in every cell,
    as T2 compares them: one in force in the month before the cap, 95, and one mid-year at
    90.  The uncapped rate, above 1 there, has no real monthly rate.
    """
    s, table = _capped(tmp_path / "s", "mortality")
    sec = None
    try:
        sp = _point(s, 1)
        assert sp.mort_rate_base(96) * sp.sel_lapse_factor(96) > 1.0
        assert [sp.mort_rate(t) == 1.0 for t in (95, 96)] == [False, True]
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table, HEAVY),
                                      name=_name("heavy")), SPLICED_REFS)
        for d in (90, 95):
            p = _row(sec, "derived", 1, d)
            assert _compare(sp, p, d) == [], d
            capped = range(96 - d, p.proj_len())
            for name in ("mort_rate", "mort_rate_mth", "decr_rate"):
                assert {(type(p.cells[name](t)), p.cells[name](t)) for t in capped} == {
                    (float, 1.0)}, (d, name)
            assert p.pols_death(96 - d) == p.pols_if(96 - d) > 0.0
            assert [p.pols_if(t) for t in capped[1:]] == [0.0] * (len(capped) - 1), d
            assert p.check_pols_roll_fwd() is True and p.check_decrement_closure() is True
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def test_the_lapse_bound_binds_alike_in_both_models(tmp_path):
    """Where the shocked annual lapse rate passes 1, both models' rate is 1 (§6.1).

    Under :data:`ALL_LAPSE`, a beta of 60, the card's 38 % step at age 60 takes the anchor
    cell's rate in its third policy year to 8 % times 17.8, and every policy that survives
    month 24 lapses in it.  Rows restated at 23, at 24, the renewal being month 0's, and at
    30, with one policy where S has none left, are compared: the first two are S's in every
    cell, and on all three the rate is the float 1.0 through the year.
    """
    s, table = _capped(tmp_path / "s", "lapse")
    sec = None
    try:
        sp = _point(s, 1)
        assert sp.lapse_rate_base(24) * sp.shock_lapse_factor(24) > 1.0
        lone = table[table["cohort_frac_init"] == 0.001]
        assert list(zip(lone["row_kind"], lone["source_mth"])) == [("derived", 30)]
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table),
                                      name=_name("lapsed")), ALL_LAPSE)
        for d in (23, 24, 30):
            p = _row(sec, "derived", 1, d)
            if d != 30:
                assert _continues_s(sp, p, d) == [], d
            year = range(max(24 - d, 0), 36 - d)
            assert {(type(p.lapse_rate(t)), p.lapse_rate(t)) for t in year} == {
                (float, 1.0)}
            assert p.lapse_rate(36 - d) < 1.0
            assert p.pols_if(year[0]) > 0.0 == p.pols_if(year[0] + 1), d
            assert p.check_pols_roll_fwd() is True and p.check_decrement_closure() is True
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


# A NaN that reaches a bound, as (the bound, the Reference that carries it, the cells called
# without the frame, which must stay NaN, and the two rates decr_rate then refuses).
NAN_BOUNDS = [
    ("the cap on mortality", {"sel_lapse_lambda": float("nan")},
     ("sel_lapse_factor", "mort_rate", "ptia_rate")),
    ("the cap on PTIA", {"ptia_ratio": float("nan")}, ("ptia_rate",)),
]


@pytest.mark.parametrize("bound, refs, stays", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_mortality_cap_stays_nan_and_is_refused(bound, refs, stays):
    """A NaN that reaches ``min(q, 1.0)`` stays NaN, and is not read as certain death (H6).

    ``min`` keeps its first argument unless a later one compares smaller, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first,
    ``min(1.0, q)``, a cap would turn a NaN into certainty.  Each is written with its bound
    second, as ``TD_FR_S`` writes it, and the sum of the two rates refuses what is left.
    The cells are called on their own, without the frame, which refuses the Reference first
    (the domain test): on the anchor cell in force 54 months, whose lapse ratio is past its
    reference, so that the loading reads the lambda.  The lapse rate's bound keeps
    ``TD_FR_S``'s order, and no NaN reaches it: ``Data`` holds the table's rates, and
    ``shock_lapse_factor`` refuses a multiplier that is not a number.
    """
    model = _set_refs(mx.read_model(model_path(SEC), name=_name("nan")), refs)
    try:
        p = _row(model, "derived", 1, 54)
        lost = [f"{name}(0) = {value!r}" for name in stays for value in [p.cells[name](0)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
        _refused(lambda: p.decr_rate(0), _insured(13, 0, p, math.nan))
        model.Projection.shock_lapse_beta = float("nan")
        _refused(lambda: _row(model, "derived", 1, 54).shock_lapse_factor(0),
                 "point_id 13: the premium-shock multiplier shock_lapse_factor(0) is nan, "
                 "not a finite number, under shock_lapse_beta nan and shock_lapse_g0 0.1")
    finally:
        _close(model)


def _nan_in_the_last_month(t):
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


@pytest.mark.parametrize("check, resid", [(c, f"{c}_resid") for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid):
    """Each check returns False where its residual is NaN (USLIB-SEC-PLAN.md §7.1, item 11).

    A check compares ``abs(resid)`` with its tolerance, or the residual with 0, over the
    frame, which no NaN passes, as ``TD_FR_S``'s are; but no input the frame accepts gives a
    NaN residual any more, so the residual's formula is replaced, on a model read for the
    test, by one that is NaN in the frame's last month and 0 in every other.  Then the check
    is the bool False on every committed point, where with its own formula it is True.  A
    check that asked whether any residual was past its tolerance would pass NaN, and one
    that stopped a month short of the frame's end would not see it.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        model.Projection.cells[resid].formula = _nan_in_the_last_month
        for key in point_keys(model):
            p, shipped = projection(model, key), projection(sec_model, key)
            assert math.isnan(p.cells[resid](p.proj_len() - 1)), key
            assert shipped.cells[check]() is True and p.cells[check]() is False, key
    finally:
        _close(model)


# What each check guards, broken, as (what is broken, the cell, the text of its formula, the
# text in its place, the checks that must say so, and the kinds of row they must say it on).
# A cohort opened short is a point in force's alone, since new business opens with none.
BROKEN = [
    ("the PTIA gate a year late", "ptia_rate", "or age(t) >= ptia_end_age():",
     "or age(t) > ptia_end_age():", {"check_ptia_gate"}, {"twin", "derived", "future"}),
    ("a lapse that pays", "claims", "\n        return 0.0\n",
     "\n        return 0.01 * pols_lapse(t)\n", {"check_no_cash_value"},
     {"twin", "derived", "future"}),
    ("PTIA left out of the count", "pols_if_at",
     "(1.0 - mort_rate_mth(t - 1) - ptia_rate_mth(t - 1))", "(1.0 - mort_rate_mth(t - 1))",
     {"check_pols_roll_fwd", "check_decrement_closure"}, {"twin", "derived", "future"}),
    ("a death counted twice", "pols_death", "return pols_if(t)", "return 2 * pols_if(t)",
     {"check_pols_roll_fwd", "check_decrement_closure"}, {"twin", "derived", "future"}),
    ("a cohort opened short", "pols_if_init", "return policy_count()",
     "return 0.9 * policy_count()", {"check_decrement_closure"}, {"derived"}),
]
# The rows each is asked of: the anchor cell issued at the valuation date, in force at 54,
# before its PTIA cover ends, and to be issued, the waiting-period point.
BROKEN_ROWS = (("twin", 1, 0), ("derived", 1, 54), ("future", 9, -13))


@pytest.mark.parametrize("what, cell, text, broken, checks, kinds", BROKEN,
                         ids=[c[0] for c in BROKEN])
def test_a_check_fails_where_what_it_guards_is_broken(what, cell, text, broken, checks,
                                                      kinds):
    """Each ``check_*`` can fail, on a point in force too, and no other fails with it.

    The formulas are right, so no input makes a check fail, and one whose residual had
    become 0 by construction, or that no longer read the cell it guards, would pass every
    other test.  So what each guards is broken in turn in the model's own formula
    (:data:`BROKEN`), and the checks that must say so are False on the rows they must say
    it on, and every other check, and every other row, True.
    """
    model = mx.read_model(model_path(SEC), name=_name("broken"))
    try:
        source = model.Projection.cells[cell].formula.source
        assert source.count(text) == 1, (what, source.count(text))
        model.Projection.cells[cell].formula = source.replace(text, broken)
        for case in BROKEN_ROWS:
            p = _row(model, *case)
            failed = {name for name in CHECKS if p.cells[name]() is False}
            assert failed == (checks if case[0] in kinds else set()), (case, failed)
    finally:
        _close(model)


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``claims`` at each kind and for their total, in
    every month before issue and in the two months cover has ended by, ``proj_len()`` and
    the one after it, against :data:`OUTSIDE_COVER`; the count and ``pols_if_at`` at each
    timing, 0.0 there
    but for the expiring cohort, which ``pols_if``, ``BEF_NB`` and ``BEF_DECR`` hold at
    ``t = proj_len()``; then whether a read keyed by a policy year or an attained age was
    made at a month outside cover on the way, or a cell keyed by the policy year asked of a
    year that is not the policy's, which only a fresh ItemSpace can say.  A cell that raises
    is reported as a fault too, so the scan goes on.  Returns ``(faults, the calls made)``.
    """
    faults, end, made = [], p.proj_len(), 0
    for t in [*range(p.t_entry()), end, end + 1]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()
                 if name != "claims"]
        calls += [("claims", (t, _code(p, kind)), OUTSIDE_COVER["claims"])
                  for kind in KINDS]
        counted = [("pols_if", (t,))] + [("pols_if_at", (t, _code(p, c))) for c in TIMINGS]
        if t != end:
            calls += [(name, args, 0.0) for name, args in counted]
        else:
            calls += [("pols_if_at", (t, _code(p, c)), 0.0)
                      for c in ("BEF_LAPSE", "AFT_DECR")]
        for name, args, want in calls:
            made += 1
            try:
                got = p.cells[name](*args)
            except Exception as err:        # reported, so the scan goes on
                faults.append(f"{where}: {name}{args} raised {_raised(err)}")
                continue
            if got != want or type(got) is not type(want):
                faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
    expiring = p.pols_if_at(end - 1, _code(p, "AFT_DECR"))
    held = {p.pols_if(end), *(p.pols_if_at(end, _code(p, c)) for c in TIMINGS[:2])}
    if held != {expiring} or not expiring > 0.0:
        faults.append(f"{where}: the count at t = proj_len() is {held}, not the expiring "
                      f"cohort {expiring!r}")
    read = {name: sorted(t for t in p.cells[name].keys() if not p.is_active(t))
            for name in KEYED_READS}
    read.update({name: sorted(y for y in p.cells[name].keys()
                              if not 0 <= y < p.proj_len_y()) for name in BY_YEAR})
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    return faults, made


def test_every_guarded_cell_holds_its_outside_cover_value(spliced):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no table.

    On every committed point, in every month before issue and in the two months after cover,
    on a model that evaluates nothing else: ``is_active``'s docstring promises that outside
    cover every rate, factor, amount and flow is 0 and every flag False, and no table is
    read at a policy year or an attained age the policy does not have, the count alone
    running on to the expiring cohort.  ``TD_FR_S`` raises in 24 of its monthly cells at
    ``t = proj_len()``, where age 75 is in neither table, and at ``t = -1`` is silently
    wrong in most.

    The committed table's one point issued after the valuation date is the waiting-period
    point, so the same scan runs on the splice's future rows, the core's or, with
    ``FRLIB_SEC_FULL=1``, all of them: each premium form, mode and window among them.  Each
    row is made afresh first and released after.

    Several of these guards change no number the frame shows: once the count is zero
    outside cover, every cash flow is too, and an unguarded value multiplies a zero count.
    They are held here because they are what the docstrings promise a caller, and because
    the compiled model needs them: a table read at a policy year or an age the policy does
    not have wraps round there rather than fail (USLIB-SEC-PLAN.md F4, R1).
    """
    with_t = {name for name, cells in spliced[1].Projection.cells.items()
              if cells.parameters[:1] == ("t",)}
    clocks = {"duration_mth", "duration", "policy_year", "age", "inflation_factor"}
    assert with_t - {"pols_if", "pols_if_at"} - clocks == set(OUTSIDE_COVER), (
        "a monthly cell whose value outside cover is said nowhere")
    faults, made = [], 0
    model = mx.read_model(model_path(SEC), name=_name("cover"))
    try:
        table = model.Data.model_point_table()
        for key, point_id in zip(point_keys(model), table.index):
            found, calls = _outside_cover_faults(projection(model, key),
                                                 f"point {point_id}")
            faults, made = faults + found, made + calls
    finally:
        _close(model)
    sec = spliced[1]
    futures = _selected(FUTURES, CORE_FUTURES)
    for s_point, k in futures:
        key = _row_key(sec, "future", s_point, -k)
        if key in sec.Projection.itemspaces:
            _release(sec, key)
        try:
            found, calls = _outside_cover_faults(projection(sec, key),
                                                 _case_id("future", s_point, -k))
            faults, made = faults + found, made + calls
        finally:
            _release(sec, key)
    assert made > 40 * (2 * len(table) + 13)
    assert futures and not faults, (
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    The anchor cell's twin, the same cell restated at month 12 and the same issued a year
    on, summed as ``run_sec.py --block`` sums them, are indexed 0..215 and equal S's frame
    added to itself moved twelve months earlier and twelve later.  A model whose frames sat
    on the policy clock would fail it.
    """
    s, sec = spliced
    cases = (("twin", 1, 0), ("derived", 1, 12), ("future", 1, -12))
    assert {case for case in cases if case[0] != "twin"} <= CORE_GRID
    keys = [_row_key(sec, *case) for case in cases]
    try:
        frames = [projection(sec, key).result_cf() for key in keys]
    finally:
        for key in keys:
            _release(sec, key)
    block = pd.concat(frames).groupby(level="t").sum()
    sdf = _point(s, 1).result_cf()
    expected = pd.concat([sdf, sdf.set_axis(sdf.index - 12).loc[0:],
                          sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
    assert list(block.index) == list(range(216))
    assert frame_mismatches(expected, block) == []


# The generator's columns, which an extract carries none of.
GENERATED = ("row_kind", "source_policy_id", "source_mth", "source_refs")


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(GENERATED))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id``, ``source_mth`` and ``source_refs`` record how the
    generator made each shipped row, and an administration extract carries none of them.
    Read without them, and with every label changed, every point projects what the committed
    table projects, in the three reports, to 1e-12, and ``run_sec.py``, run beside that
    extract, prints the point without saying where it came from.  On every shipped row
    ``source_mth`` equals ``duration_mth``, so a formula that read the one for the other
    would pass every test that leaves ``duration_mth`` as generated.  And a refusal names
    the extract's label.
    """
    extract = _extract()
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(GENERATED) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key in zip(point_keys(model), point_keys(sec_model)):
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
    finally:
        _close(model)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    committed = _committed()
    label = EXTRACT_LABELS[list(committed.index).index(_label(committed, "derived", 4, 30))]
    row = _row(sec_model, "derived", 4, 30)
    assert _run_sec(runner, str(label)).splitlines()[:3] == [
        f"model point {label}: TD-000004-M30 - M45 N, capital 200,000 EUR, cover to 75, "
        f"PTIA to 65, revisable, monthly",
        f"at the valuation date: in force 30 months: policy year 3, attained age 47, "
        f"{row.pols_if(0):.6f} in force",
        "proj_len = 330 months from the valuation date (t = 0..329); cover ends at policy "
        "month 360"]
    last = EXTRACT_LABELS[list(committed.index).index(_label(committed, "derived", 1, 203))]
    moved = _then(_set("duration_mth", [last], 205),
                  _set("prem_pp_prev_init", [last], 6690.0))(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 205 is at or past the end of cover, "
                 f"policy month 204")
    finally:
        _close(model)


def test_a_column_a_label_alone_reads_is_not_asked_for(sec_model, tmp_path):
    """A table without ``policy_id`` or ``issue_date`` projects, and only the label of each
    raises, as ``TD_FR_S``'s does.

    No formula but the label's own reads either
    (:func:`test_the_page_names_every_column_no_cell_or_check_reads`), so ``Data`` asks for
    neither, as ``TD_FR_S`` does not.  On the committed table without both, every ``Data``
    vector is the committed table's, and points at issue, in force and not yet issued
    project its cash flows, bit for bit; and of the nine labels those two raise
    ``KeyError``, naming the column, as ``TD_FR_S``'s do on its own table without them, and
    the others are the committed table's.
    """
    dropped = list(LABEL_COLUMNS)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().drop(columns=dropped)),
                      name=_name("unlabelled_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed().drop(columns=dropped)),
                        name=_name("unlabelled"))
    try:
        for name in _vectors():
            np.testing.assert_array_equal(sec.Data.cells[name](),
                                          sec_model.Data.cells[name](), err_msg=name)
        for case in FLOAT_KEYED:
            point_id = _label(_committed(), *case)
            p, base = _point(sec, point_id), _point(sec_model, point_id)
            assert p.result_cf().equals(base.result_cf()), case
            for label in LABELS:
                want = (("raised", f"KeyError: '{label}'") if label in dropped
                        else ("ok", base.cells[label]()))
                assert _did(p.cells[label]) == want, (case, label)
        assert set(dropped) < set(LABELS)
        for label in dropped:
            assert _did(_point(s, 1).cells[label]) == ("raised", f"KeyError: '{label}'")
    finally:
        _close(sec)
        _close(s)


# The numbers a page writes as words before a list.
COUNT_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}

# model-sec.md's two sentences on the columns no cell reads but a label: a count in words
# and the columns it numbers, up to a colon.
UNREAD = rf"The model reads every column of `{re.escape(TABLE)}` but (\w+), ([^:]*):"
LABEL_ALONE = r"(\w+) more are read by a label alone, ([^:]*):"


def _page_columns(sentence):
    """The columns ``model-sec.md`` lists in its one match of ``sentence``, in the page's
    order: the names in backticks, which the count word before them must number."""
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    ((word, listed),) = re.findall(sentence, " ".join(page.split()))
    names = re.findall(r"`([^`]+)`", listed)
    assert len(names) == COUNT_WORDS[word.lower()], (word, names)
    return names


def _named_in(source, columns):
    """Which of ``columns`` the Python ``source`` names as a string constant, sorted."""
    return sorted({node.value for node in ast.walk(ast.parse(source))
                   if isinstance(node, ast.Constant) and node.value in columns})


def test_the_page_names_every_column_no_cell_or_check_reads(sec_model):
    """``model-sec.md`` names each column of the table that no cell or check reads, and each
    that a label alone reads, and no other.

    The columns the model needs are those :data:`MALFORMED` holds ``Data`` refusing the
    table without, each by its name, the case's edit taking that column out and no other.
    The rest of the committed table's are the columns the page names, in the file's order:
    the generator's (:data:`GENERATED`), and the two a label alone reads
    (:data:`LABEL_COLUMNS`).  No formula of either space, the checks' among them, names one
    of the generator's as a string constant, and only the label of its name each of the
    two, where each column the model needs is one in some formula; and ``run_sec.py`` names
    the generator's four, its report saying where a row came from, and ``policy_id``, under
    which it prints each point.  The model projects without all six
    (:func:`test_an_in_force_extract_needs_none_of_the_generator_columns`,
    :func:`test_a_column_a_label_alone_reads_is_not_asked_for`).
    """
    committed, needed = _committed(), []
    columns = [committed.index.name, *committed.columns]
    for case, edit, message in MALFORMED:
        found = re.fullmatch(r"\{file\} has no (\w+) column", message)
        if found is not None:
            table = edit(committed.copy())
            left = [name for name in (table.index.name, *table.columns) if name is not None]
            assert set(columns) - set(left) == {found.group(1)}, case
            needed.append(found.group(1))
    rest = [column for column in columns if column not in needed]
    assert len(needed) + len(rest) == len(columns) == len({*needed, *rest})
    unread = [column for column in rest if column not in LABEL_COLUMNS]
    labels = [column for column in rest if column in LABEL_COLUMNS]
    assert _page_columns(UNREAD) == unread == list(GENERATED), unread
    assert _page_columns(LABEL_ALONE) == labels == list(LABEL_COLUMNS), labels
    sources = {f"{space.name}.{name}": cells.formula.source
               for space in (sec_model.Data, sec_model.Projection)
               for name, cells in space.cells.items()}
    named = {name: _named_in(source, rest) for name, source in sources.items()}
    assert {name: found for name, found in named.items() if found} == {
        f"Projection.{column}": [column] for column in labels}
    assert {column for source in sources.values()
            for column in _named_in(source, needed)} == set(needed)
    runner = (model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8")
    assert _named_in(runner, rest) == sorted([*unread, "policy_id"])


@pytest.mark.parametrize("dropped,origin", [
    pytest.param("row_kind", "", id="row_kind", marks=FULL_ONLY),
    pytest.param("source_refs", " (S's TD-000001 at its month 66)", id="source_refs",
                 marks=FULL_ONLY),
    pytest.param("source_policy_id", None, id="source_policy_id", marks=FULL_ONLY),
    pytest.param("source_mth", None, id="source_mth", marks=FULL_ONLY),
    pytest.param("policy_id", None, id="policy_id", marks=FULL_ONLY),
    pytest.param("issue_date", " (S's TD-000001 at its month 66, under tariff_drift 0.02)",
                 id="issue_date", marks=FULL_ONLY),
])
def test_run_sec_does_without_a_column_what_its_page_says(tmp_path, dropped, origin):
    """On the committed table without one of the columns the model does not ask for,
    ``run_sec.py`` does what ``model-sec.md`` says it does.

    Without ``row_kind`` it prints a point without saying where its row came from; without
    ``source_refs``, saying so but for the References ``TD_FR_S`` ran under there; and
    without ``source_policy_id`` or ``source_mth``, or ``policy_id``, under which it prints
    each point, it stops at ``KeyError``, naming the column.  Without ``issue_date`` it
    prints what it prints on the committed table.  The point is the anchor cell at 66, whose
    row came from ``TD_FR_S`` run under a drift of 2 %, which the report names there
    (:func:`test_run_sec_prints_a_point_and_the_block`).
    """
    committed = _committed()
    label = _label(committed, "derived", 1, 66)
    folder = _sec_inputs(tmp_path, committed.drop(columns=dropped))
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, str(label), check=False)
    said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
    if origin is None:
        assert done.returncode != 0 and said == [f"KeyError: '{dropped}'"], said
    else:
        assert done.returncode == 0, said
        head, *_ = done.stdout.decode("ascii").splitlines()
        want = f"model point {label}: TD-000001-M66{origin} - M58 N, "
        assert head.startswith(want), head


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


def test_run_sec_prints_a_point_and_the_block(sec_model):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell issued at the valuation date, the runner's default, with
    its three lines, each asserted whole, so that a longer number cannot pass for the one
    asserted, and its first twelve rows of cash flows and counts.  Then the first two lines
    of points whose product line carries each option, and whose row came from S restated in
    force, issued later and run under a Reference of its own, which only the committed
    table's generator columns can say.  And the block: a line for each committed point, in
    table order, its first twelve rows, which must be the committed points' frames summed
    row by row, as this test sums them, and those frames summed into projection years, each
    year's count the one in force in its first month.  Nothing else runs the runner on the
    committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    first = _row(sec_model, "twin", 1, 0)
    life = "M58 N, capital 150,000 EUR, cover to 75, PTIA to 65"
    assert out.splitlines()[:3] == [
        f"model point 1: TD-000001 (S's TD-000001) - {life}, revisable, annual",
        "at the valuation date: issued at the valuation date, t = 0",
        "proj_len = 204 months from the valuation date (t = 0..203); cover ends at policy "
        "month 204"]
    assert first.result_cf().head(12).round(2).to_string() in out
    assert first.result_pols().head(12).round(6).to_string() in out
    drifted = _row(sec_model, "derived", 1, 66)
    for point_id, lines in (
            ("5", ["model point 5: TD-000005 (S's TD-000005) - M58 S, capital 150,000 EUR, "
                   "cover to 75, PTIA to 65, revisable, annual, rating 1.50",
                   "at the valuation date: issued at the valuation date, t = 0"]),
            ("6", [f"model point 6: TD-000006 (S's TD-000006) - {life}, revisable, annual, "
                   f"accident multiplier 2.00",
                   "at the valuation date: issued at the valuation date, t = 0"]),
            ("19", ["model point 19: TD-000009-F13 (S's TD-000009, issued 13 months on) - "
                    "M52 N, capital 40,000 EUR, cover to 75, PTIA to 65, revisable, "
                    "annual, waiting period 1 y",
                    "at the valuation date: to be issued at t = 13, 13 months after the "
                    "valuation date"]),
            ("20", [f"model point 20: TD-000001-M66 (S's TD-000001 at its month 66, under "
                    f"tariff_drift 0.02) - {life}, revisable, annual",
                    f"at the valuation date: in force 66 months: policy year 6, attained "
                    f"age 63, {drifted.pols_if(0):.6f} in force"])):
        assert _run_sec(runner, point_id).splitlines()[:2] == lines, point_id
    out = _run_sec(runner, "--block")
    table = sec_model.Data.model_point_table()
    points = [projection(sec_model, key) for key in point_keys(sec_model)]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", block["pols_if"].groupby(years).first())
    assert annual.head(12).round(2).to_string() in out
    for wrong in (("--help",), ("1", "2"), ("--block", "1"), ("--build",)):
        done = _run_sec(runner, *wrong, check=False)
        assert done.returncode != 0 and done.stdout == b"", wrong
        assert b"usage: python run_sec.py" in done.stderr, wrong
    done = _run_sec(runner, "99", check=False)
    assert done.returncode != 0 and b"no model point 99 in the table" in done.stderr


# run_sec.py run as though it sat at /m/temporaire_deces, a copy too shallow to have a
# library above it: the source compiled under that name, so that its own __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/temporaire_deces/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_its_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` outside a library stops, saying it cannot build.

    ``--cython`` builds with the library's own ``build_sec_cy.py``, at the root of the
    library holding the product, and runs what it built
    (:func:`test_run_sec_prints_the_compiled_model_as_it_prints_modelx`).  A product
    directory taken out of its library has no such tool above it: beside a copy of the model
    and its inputs alone, in a folder not named ``products``, and at a path too shallow to
    hold a library above the product.  Each must exit nonzero having printed nothing, and
    say why.  Neither needs modelx-cython, since neither gets as far as compiling.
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
        assert "in no library that carries one, so it cannot build" in stderr, stderr


def test_the_runner_sums_the_block_as_groupby_does(sec_model):
    """``run_sec.py``'s running sum of the block is pandas' ``groupby`` sum, bit for bit.

    A block run keeps one point's frame at a time, so it sums the frames as it goes,
    compensated, with ``add``, so that the block is the frames concatenated and summed by
    ``t``, as a runner that kept every point would, to the last bit.  The printed block, to
    two decimals, cannot show a last bit, so ``add`` itself is read from the runner, which
    runs the model when imported (``fr_sec_support.runner_add``), and run here on the
    committed points' frames (``block_sum_faults``).  A plain running sum is not
    ``groupby``'s on them, so the comparison can fail.
    """
    def plain(total, compensation, frame):
        total[:len(frame)] += frame

    frames = [projection(sec_model, key).result_cf() for key in point_keys(sec_model)]
    assert block_sum_faults(runner_add(model_path(SEC).parent / "run_sec.py"), frames) == []
    assert block_sum_faults(plain, frames) != []


def _defaulted(model_name):
    """The cells of ``model_name``'s Projection with a parameter that has a default, sorted,
    read from its source, as the build reads it."""
    source = (model_path(model_name) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    return sorted(node.name for node in ast.parse(source).body
                  if isinstance(node, ast.FunctionDef)
                  and (node.args.defaults or any(node.args.kw_defaults)))


def test_no_cell_takes_a_default():
    """No cell has a defaulted parameter (R12).

    ``TD_FR_S`` defaults one, ``claims``' ``kind=None``, for its total.  A compiled model
    declares a defaulted parameter in its ``.pxd`` as ``long long kind=*``, which the typing
    guard would read as a parameter named ``kind=*``, and a ``kind`` traced both as a code
    and as ``None`` compiles to a Python object with a dict for a cache, on ``net_cf``'s
    path.  So here the total is the code ``ALL``, which ``net_cf`` passes, and the spec's
    ``twin_arg_map`` maps S's ``None`` onto; modelx keys ``TD_FR_S``'s ``claims(t)`` by the
    arguments bound, ``(t, None)``, so the twin identity, which
    ``test_model_conventions_fr.py`` asserts, pairs the totals as before.
    """
    assert _defaulted(TWIN) == ["claims"]
    assert _defaulted(SEC) == []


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
    outside the parentheses and quotes of the column, ``claims`` of ``claims(t, kind)``.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)|\"[^\"]*\"", "", line[start:end])
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE_LINE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it.
    """
    lines, found, i = doc.splitlines(), [], 0
    while i < len(lines):
        if not _RULE_LINE.match(lines[i]):
            i += 1
            continue
        spans = [m.span() for m in re.finditer("=+", lines[i])]
        gaps = set()
        for (_, end), (start, _) in zip(spans, spans[1:]):
            gaps.update(range(end, start))
        i += 1
        while i < len(lines) and lines[i].strip():
            taken = {j for j, ch in enumerate(lines[i]) if ch != " "}
            if not _RULE_LINE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only TD_FR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its clock, t counting policy months from issue and t = 0
# the issue month; a policy month read off t; and its count's recursion through AFT_DECR.
STALE = re.compile(r"~\.TD_FR_S\.|``t = 0`` is the issue month"
                   r"|``t`` counts \*\*policy months|from issue, 0-based"
                   r"|policy_year\(t\) = t // 12|``t // 12``\.|in the issue month t = 0"
                   r"|is always 1\.0|the twelfth of policy year|``duration_mth\(t\) = t``")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only TD_FR_S is.

    Whitespace is collapsed first, as ``test_model_conventions_fr.py`` collapses it, so that
    a phrase split across a line break still matches.  The model docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table and the product.  The
    symbol map in the Projection docstring maps every cell running in force adds, which are
    exactly the cells ``TD_FR_S`` lacks, and names nothing the model lacks: every name in it
    is a cell or a Reference.  No row of a simple table in any docstring puts text between
    two of its columns (:func:`_table_overruns`), which would drop the table from the
    rendered page.  And no docstring says what :data:`STALE` matches, which some docstring
    of ``TD_FR_S`` does.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    assert all(flat.values()), [where for where, doc in flat.items() if not doc]
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE,
                   "assurance temporaire décès"):
        assert phrase in flat["model"], phrase
    added = set(sec_model.Projection.cells) - set(s_model.Projection.cells)
    assert set(NEW_CELLS) == added, added ^ set(NEW_CELLS)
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
    assert not stale, f"docstrings that describe TD_FR_S: {stale}"
    assert any(STALE.search(re.sub(r"\s+", " ", doc)) for _, doc in _docs(s_model))


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent; the column check
    in the test above runs everywhere.
    """
    core = pytest.importorskip("docutils.core")
    faults, parsed = [], 0
    for where, doc in _docs(sec_model):
        stream = io.StringIO()
        core.publish_doctree(re.sub(r":[a-z]+:`", "`", inspect.cleandoc(doc)),
                             settings_overrides={"report_level": 2, "halt_level": 5,
                                                 "warning_stream": stream})
        parsed += 1
        faults += [f"{where}: {line}" for line in stream.getvalue().splitlines()
                   if re.search(r"\((WARNING|ERROR|SEVERE)/", line)]
    assert not faults, f"{len(faults)} docutils messages, first:\n  " + "\n  ".join(
        faults[:10])
    assert parsed > len(sec_model.Projection.cells)


def test_the_sec_model_reads_the_s_tables_in_place(sec_model, s_model):
    """One copy of each assumption table serves both models (D1).

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a table
    reaches both models, and the two can never drift apart.  Every Reference of S's
    ``Projection`` is here at S's value but the row's key, S's ``point_id`` and this model's
    ``idx``, and those this model adds are the contract's three bounds and the timings' and
    the kinds' codes, each group counted from 0.
    """
    assert sec_model.Data.input_dir() == s_model.Data.input_dir()
    files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
    assert len(files) == 6
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE}

    def numbers(model):
        return {r: v for r, v in model.Projection.refs.items()
                if isinstance(v, (int, float)) and not r.startswith("_")}

    theirs = numbers(s_model)
    del theirs["point_id"]
    assert numbers(sec_model) == {
        **theirs, "issue_age_min": 18, "issue_age_max": 65, "cover_end_age_max": 75,
        "idx": 0, **{code: i for group in (TIMINGS, KINDS) for i, code in enumerate(group)}}


# Parameters a formula could confuse, each pair equal somewhere a point or the shipped
# References hold them: the three ages that fall together on S points 7, 10 and 11; the
# rating and the accidental multiplier, both 1 on most points; the count and the cohort's
# share in force, one number on every point that stands for one policy; the two lapse
# ratios, equal on an anniversary; the year under way's cotisation and the constante level,
# equal where the mode has no fee; and the four switches, which ship at 0.  Each pair as
# (what, how a row's value of each is read).
CONFUSABLE = [
    ("ptia_end_age and cover_end_age", lambda p: (p.ptia_end_age(), p.cover_end_age())),
    ("ptia_end_age and issue_age", lambda p: (p.ptia_end_age(), p.issue_age())),
    ("rating_factor and accident_multiplier",
     lambda p: (p.rating_factor(), p.accident_multiplier())),
    ("cohort_frac_init and policy_count",
     lambda p: (p.cohort_frac_init(), p.policy_count())),
    ("lapse_cum_init and lapse_cum_prev_anniv_init",
     lambda p: (p.lapse_cum_init(), p.lapse_cum_prev_anniv_init())),
    ("prem_pp_init and level_premium", lambda p: (p.prem_pp_init(), p.level_premium())),
    ("tariff_factor_init and rating_factor",
     lambda p: (p.tariff_factor_init(), p.rating_factor())),
    ("sel_lapse_lambda and shock_lapse_beta",
     lambda p: (p.sel_lapse_lambda, p.shock_lapse_beta)),
    ("tariff_drift and acc_share", lambda p: (p.tariff_drift, p.acc_share)),
]


def test_parameters_a_formula_could_confuse_differ_on_some_core_row(sec_model, spliced):
    """Each pair of :data:`CONFUSABLE` is equal somewhere and apart on some core row.

    A formula that read one parameter of a pair for the other would pass every comparison
    with S on a row where the two are equal, so each pair that the shipped points or
    References hold equal somewhere must be apart on some row the default run compares with
    S: a core T2 or T3 row, read through the projection as the formulas read it.  And no two
    of the numbers the Projection holds as References are one number there, those the splice
    sets and those it leaves as shipped alike; the row's position and the codes, which no
    formula computes with, aside.
    """
    sec = spliced[1]
    rows = [projection(sec, _row_key(sec, *case)) for case in sorted(CORE_GRID)]
    shipped = [projection(sec_model, key) for key in point_keys(sec_model)]
    for what, read in CONFUSABLE:
        assert any(len(set(read(p))) == 1 for p in shipped), f"{what} never ship equal"
        assert any(len(set(read(p))) == 2 for p in rows), f"{what} on no core row apart"
    numbers = {ref: value for ref, value in rows[0].refs.items()
               if isinstance(value, (int, float)) and not ref.startswith("_")
               and ref not in {"idx", *TIMINGS, *KINDS}}
    same = [(a, b) for a, b in itertools.combinations(sorted(numbers), 2)
            if numbers[a] == numbers[b]]
    assert not same, f"References of one value on the splice: {same}"


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

    The default run thins the splice to a core (the module docstring), and this test is what
    keeps the thinning from costing a branch.  First, statically, over S's table with the
    variants, each property below holds of some core case: both premium forms, each payment
    mode, each sex and smoker status, a rating, an accidental capital, a window and each
    variant; and each kind of valuation month §6.1 names: the second month, on an instalment
    and between two, the month before the first renewal, on it and after it, the renewal at
    age 60 and a month in its year, on an anniversary, mid-year, about the lapse ratio's
    crossing, the PTIA gate and the month before it, the final policy year's opening and the
    month before it, and the last covered month.  And of some core future case: issued off
    the valuation anniversaries, on them, more than a year and more than two years on,
    constante, fractionated and under a window.

    Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
    :data:`IN_FRAME`, what no column of the table shows: every opening-state column in use,
    apart from its issue value and from what it could be mistaken for, and every branch and
    both sides of every ``min`` and ``max`` the full grid reaches.

    Each core row's branches were recorded by the T2 or T3 case that compared it
    (:func:`_settle`), and a row no case has recorded is evaluated here.  With
    ``FRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
    the core does not.
    """
    assert set(CORE_SPLICES) <= set(SPLICES), set(CORE_SPLICES) - set(SPLICES)
    assert set(CORE_FUTURES) <= set(FUTURES), set(CORE_FUTURES) - set(FUTURES)
    s_table = _s_table_with_variants()

    def at(p, column):
        return s_table.at[p, column]

    def gate(p):
        return 12 * (at(p, "ptia_end_age") - at(p, "issue_age"))

    def sixty(p):
        return 12 * (60 - at(p, "issue_age"))

    splices = {
        **{f"{form}": (lambda k, p, d, form=form: at(p, "premium_form") == form)
           for form in ("revisable", "constante")},
        **{f"paying {mode}": (lambda k, p, d, mode=mode: at(p, "prem_freq") == mode)
           for mode in ("annual", "half_yearly", "quarterly", "monthly")},
        "a woman": lambda k, p, d: at(p, "sex") == "F",
        "a smoker, rated": lambda k, p, d: (
            at(p, "smoker") == "S" and at(p, "rating_factor") != 1.0),
        "an accidental capital": lambda k, p, d: at(p, "accident_multiplier") > 1.0,
        "a window": lambda k, p, d: at(p, "waiting_period_y") == 1,
        **{f"variant {v}": (lambda k, p, d, v=v: p == v) for v in VARIANTS},
        "in the second month": lambda k, p, d: d == 1,
        "on an instalment mid-year": lambda k, p, d: (
            at(p, "prem_freq") == "quarterly" and d % 12 in (3, 6, 9)),
        "between a fractionated payer's instalments": lambda k, p, d: (
            at(p, "prem_freq") in ("quarterly", "half_yearly") and d % 3 != 0),
        "the month before the first renewal": lambda k, p, d: d == 11,
        "on the first renewal": lambda k, p, d: d == 12,
        "the month after it": lambda k, p, d: d == 13,
        "on the renewal at age 60": lambda k, p, d: d == sixty(p),
        "in the policy year at age 60": lambda k, p, d: sixty(p) < d < sixty(p) + 12,
        "on an anniversary": lambda k, p, d: d % 12 == 0,
        "mid-year": lambda k, p, d: d % 12 not in (0, 11) and d > 12,
        "the lapse ratio's crossing": lambda k, p, d: d in (47, 48, 49),
        "the month before the PTIA gate": lambda k, p, d: d == gate(p) - 1,
        "at the PTIA gate": lambda k, p, d: d == gate(p) < COVER[p],
        "past the PTIA gate": lambda k, p, d: gate(p) < d < COVER[p],
        "the month before the final year": lambda k, p, d: d == COVER[p] - 13,
        "the final year's opening": lambda k, p, d: d == COVER[p] - 12,
        "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
    }
    futures = {
        "issued off the anniversaries": lambda p, k: k % 12 != 0,
        "issued on them": lambda p, k: k % 12 == 0,
        "issued more than a year on": lambda p, k: 12 < k < 24,
        "issued more than two years on": lambda p, k: k > 24,
        "constante": lambda p, k: at(p, "premium_form") == "constante",
        "fractionated": lambda p, k: at(p, "prem_freq") != "annual",
        "a window": lambda p, k: at(p, "waiting_period_y") > 0,
        "a count apart from 1": lambda p, k: at(p, "pols_if_init") != 1.0,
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
# The C step's representation (FRLIB-SEC-PLAN.md §6.1, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns each
# table into an array indexed by integers (USLIB-SEC-PLAN.md R5-R8); a timing and a kind are
# int codes, and the claims total is a code of its own (R9, R12); and every sum TD_FR_S
# takes with Python's sum is written out as the loop sum runs.  These tests hold the
# representation in modelx, with no compiler, in seconds: the compiled section after the
# fingerprint holds the compiled model to modelx on it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself.  The tariff's annuity, its premiums' value and the
# closure's exits sum their terms as TD_FR_S's sum() does, written out, so they are S's bits
# only where sum() compensates.  Python 3.11's sum() adds left to right, and there S's sums
# part from these on some points and in many months: the sums' bit test holds the rest and
# skips the bits there, with this reason, and so does each test that holds S's bits on every
# twin, the one whose level is struck from the tariff's two sums among them.
SUM_COMPENSATES = sum([0.1] * 10) == 1.0
SUM_311 = ("Python 3.11's sum() adds floats left to right, without the compensation it has "
           "from 3.12, so the sum written out here is not its bits; the rest was held")


def _hold_the_sums_bits():
    """Skip the rest of the calling test, naming Python 3.11 (:data:`SUM_311`), where
    ``sum()`` adds floats left to right (:data:`SUM_COMPENSATES`); return where it
    compensates, so that the test goes on to hold the bits."""
    if not SUM_COMPENSATES:
        pytest.skip(SUM_311)


def _level_struck(s_proj):
    """Whether S's cotisation on ``s_proj`` is a level it strikes from the tariff's two
    sums: the ``constante`` form with no level given."""
    return s_proj.premium_form() == "constante" and s_proj.level_premium() == 0.0


def test_the_sums_bits_skip_only_where_sum_adds_left_to_right(monkeypatch):
    """The guard of the sums' bits skips where, and only where, ``sum()`` adds left to
    right.

    :data:`SUM_COMPENSATES` must be ``sum()``'s own answer on this interpreter, which
    ``math.fsum``, rounding once, gives too: 1.0 for ten tenths where ``sum()``
    compensates, as from Python 3.12, and not on Python 3.11.  So the bits are held
    wherever ``sum()`` compensates; inverted, the guard would skip them there without a
    word, CI running this module on Python 3.13 alone.  And :func:`_hold_the_sums_bits`
    goes on where :data:`SUM_COMPENSATES` holds, and skips, naming Python 3.11, where it
    does not.
    """
    assert SUM_COMPENSATES == (sum([0.1] * 10) == math.fsum([0.1] * 10)), SUM_COMPENSATES
    module = sys.modules[__name__]
    monkeypatch.setattr(module, "SUM_COMPENSATES", True)
    try:
        _hold_the_sums_bits()
    except pytest.skip.Exception as err:
        pytest.fail(f"the guard skips where sum() compensates: {err}")
    monkeypatch.setattr(module, "SUM_COMPENSATES", False)
    with pytest.raises(pytest.skip.Exception, match="Python 3.11's sum"):
        _hold_the_sums_bits()


def test_the_all_total_is_s_total_bit_for_bit(sec_model, s_model):
    """``claims(t, ALL)`` is ``TD_FR_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its three kinds with Python's ``sum``, which compensates from Python 3.12, and
    the total here is written left to right (``Projection.claims``), which is ``sum``'s
    float wherever at most two kinds are non-zero in a month, on any Python
    (USLIB-SEC-PLAN.md R12; §6.2, *Record — M4*).  So the kinds non-zero together are
    counted, in every month of every committed point's frame and the month after it: never
    three, the lapse kind being 0.0 in every month by the product's design, and none, one
    and two in some month each, which is asserted, so that the count is no vacuous one.  The
    total is compared by ``float.hex`` with ``sum`` of the row's own three kinds there; and
    on every twin, whose kinds are S's to the last bit, with S's ``claims(t)`` itself.  T1
    compares the totals to 1e-9; this compares their bits.
    """
    total = _code(sec_model.Projection, "ALL")
    kinds = [_code(sec_model.Projection, kind) for kind in KINDS if kind != "ALL"]
    found, counts = [], {0: 0, 1: 0, 2: 0, 3: 0}
    table = sec_model.Data.model_point_table()
    for key, label in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            counts[sum(v != 0.0 for v in values)] += 1
            if values[2] != 0.0:
                found.append(f"point {label}, t = {t}: the lapse kind is {values[2]!r}")
            if p.claims(t, total).hex() != sum(values).hex():
                found.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, the kinds' "
                             f"sum {sum(values)!r}")
    assert counts[3] == 0 and counts[2] > 0 and counts[1] > 0 and counts[0] > 0, counts
    assert not found, found[:10]
    twins = table.index[table["row_kind"] == "twin"]
    assert list(twins) == list(S_POINTS)
    for label in twins:
        s, p = _point(s_model, label), _point(sec_model, label)
        found += [f"point {label}, t = {t}: {p.claims(t, total)!r}, S {s.claims(t)!r}"
                  for t in range(p.proj_len())
                  if p.claims(t, total).hex() != s.claims(t).hex()]
    assert not found, found[:10]


def _neumaier(terms, guard=True):
    """``terms`` summed as Python's ``sum`` adds floats from 3.12, written out in Python,
    so that it is that sum on any interpreter: from ``0``, each addition's error carried
    and added back at the end where it is a finite number other than zero.  Without its
    ``guard``, the error is added back wherever it is not zero, finite or not, as a loop
    without the test of its finiteness adds it."""
    total, c = 0, 0.0
    for x in terms:
        u = total + x
        if abs(total) >= abs(x):
            c += (total - u) + x
        else:
            c += (x - u) + total
        total = u
    if c != 0.0 and (math.isfinite(c) or not guard):
        total += c
    return float(total)


def _plain(terms):
    """``terms`` added left to right from ``0``, as Python 3.11's ``sum`` adds them."""
    total = 0
    for x in terms:
        total = total + x
    return float(total)


def _sums(p):
    """The three sums ``TD_FR_S`` takes with ``sum``, as ``p`` holds them: ``(the cell, its
    arguments, the terms in S's order, the value that rests on their total)``, the last a
    function of the total: the annuity and the premiums' value themselves, and, in every
    month, the closure's residual, the exits' total and the count carried on less the count.
    """
    years = range(p.proj_len_y())
    annuity = [p.disc_factor(y) * p.pols_tariff(y) for y in years]
    yield "tariff_annuity", (), annuity, lambda total: total
    yield ("tariff_prem_pv", (), [p.disc_factor(y) * p.pols_tariff(y)
                                  * p.prem_tariff_pp_py(y) for y in years],
           lambda total: total)
    before, exits = _code(p, "BEF_NB"), []
    for t in range(p.t_entry(), p.proj_len()):
        exits.append(p.pols_death(t) + p.pols_ptia(t) + p.pols_lapse(t))
        yield ("check_decrement_closure_resid", (t,), list(exits),
               lambda total: total + p.pols_if_at(t + 1, before) - p.policy_count())


SUMMED = ("tariff_annuity", "tariff_prem_pv", "check_decrement_closure_resid")


def test_each_sum_carries_every_term_s_error_in_s_order(sec_model):
    """The three sums ``TD_FR_S`` takes with ``sum`` are written out as that sum adds
    floats from Python 3.12, on any interpreter.

    A compiled cell cannot call ``sum``, so each is Neumaier's loop written out
    (``Projection.tariff_annuity``), and nothing else sees it: T1 and T2 compare to 1e-9,
    the closure's check allows 1e-10 of the count, the fingerprint covers the reports alone,
    and C4 compares two engines that run the same loop.  So, on every committed point, each
    sum is held by ``float.hex`` to :func:`_neumaier` of its own terms in S's order, the
    tariff's by policy year and, in every month of the frame, the closure's exits from
    ``t_entry()`` on (:func:`_sums`).  Each must part somewhere from its terms added left to
    right, and from its terms less the last, so that a plain loop, or one a term short,
    fails here for each of the three.
    """
    found, plain, short = [], dict.fromkeys(SUMMED, 0), dict.fromkeys(SUMMED, 0)
    for key, label in zip(point_keys(sec_model), sec_model.Data.model_point_table().index):
        p = projection(sec_model, key)
        for cell, args, terms, value in _sums(p):
            got, want = p.cells[cell](*args), value(_neumaier(terms))
            if got.hex() != want.hex():
                found.append(f"point {label}: {cell}{args} is {got!r}, compensated "
                             f"{want!r}")
            plain[cell] += value(_plain(terms)).hex() != want.hex()
            short[cell] += value(_neumaier(terms[:-1])).hex() != want.hex()
    assert not found, f"{len(found)} sums apart, first: {found[:10]}"
    assert all(plain.values()) and all(short.values()), (plain, short)


# Terms whose order a compensated sum shows, 1, 2**-53, 2**-106 and 2**-106, which sum to
# 1.0 in that order and to 1 + 2**-52 in the reverse one; two whose sum passes the largest
# float, where the error the loop carries is not finite; and two whose sum passes single
# precision's, 3.4e38, as the last of the sum, since the error is an infinity there and, a
# term later, no number.  Each is set in place of the first factor of the tariff's terms, a
# policy year each, the others 1, and of a month's deaths, with no other exit and no count
# carried on, on a model read for the purpose, whose Reference single is numpy's.
ORDER_TERMS = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)


def _order_by_year(y):
    return (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)[y] if 0 <= y < 4 else 0.0


def _order_by_month(t):
    return (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)[t] if 0 <= t < 4 else 0.0


def _largest_by_year(y):
    return 1.7976931348623157e308 if y < 2 else 0.0


def _largest_by_month(t):
    return 1.7976931348623157e308 if t < 2 else 0.0


def _largest_single_by_year(y):
    return (single(3.4028234663852886e38) if y >= proj_len_y() - 2   # noqa: F821
            else 0.0)


def _largest_single_by_month(t):
    return single(3.4028234663852886e38) if 2 <= t < 4 else 0.0      # noqa: F821


def _one(y):
    return 1.0


def _none(t):
    return 0.0


def _no_count(t, timing):
    return 0.0


def test_a_tolerance_past_single_precision_passes_nothing(tmp_path):
    """The two checks of the count strike their tolerance in double, however
    ``roll_fwd_tol`` is given.

    On 1e39 policies, past the largest number in single precision, one given as numpy's
    single would make the tolerance an infinity, within which any residual is.  At 1e-18,
    less than a double rounds, both checks fail, and at 1e-10 both hold, given either way.
    """
    model = _read_edited(tmp_path, _set("policy_count", [1], 1e39))
    try:
        for kind, (tol, holds) in itertools.product(
                (float, np.float32), ((1e-18, False), (1e-10, True))):
            p = _point(_set_refs(model, {"roll_fwd_tol": kind(tol)}), 1)
            assert (p.check_pols_roll_fwd(), p.check_decrement_closure()) == (
                holds, holds), (kind, tol)
    finally:
        _close(model)


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
def test_a_sum_keeps_s_order_and_an_infinite_total_is_infinite():
    """A sum is taken from its first term on, and one past the largest float is infinite.

    No committed row's sums show the order they are taken in, a compensated sum of a few
    hundred terms of like size rounding alike in any, so each of the three is run on
    :data:`ORDER_TERMS`, by setting the cells its terms are made of, where a loop from the
    last term parts by an ulp.  And on two terms of the largest float, whose sum passes it:
    ``sum`` adds its error back only where that is a finite number, and so gives the
    infinity, where a loop that lost the test of it would give a NaN.  So would one that met
    the largest double bare on two terms of the largest number in single precision, beside
    which numpy casts that double to an infinity, which the infinite error is not past.  All
    on S point 1's twin, whose closure leaves its exits' total less the one policy issued.
    """
    assert _neumaier(ORDER_TERMS) == 1.0 != _neumaier(ORDER_TERMS[::-1]) == 1.0 + 2.0 ** -52
    largest = (BIG, BIG)
    assert _neumaier(largest) == math.inf and math.isnan(_neumaier(largest, guard=False))
    for by_year, by_month, want in (
            (_order_by_year, _order_by_month, 1.0),
            (_largest_by_year, _largest_by_month, math.inf),
            (_largest_single_by_year, _largest_single_by_month, math.inf)):
        model = _set_refs(mx.read_model(model_path(SEC), name=_name("sum_order")),
                          {"single": np.float32})
        try:
            cells = model.Projection.cells
            for name, formula in (("disc_factor", by_year), ("pols_tariff", _one),
                                  ("prem_tariff_pp_py", _one), ("pols_death", by_month),
                                  ("pols_ptia", _none), ("pols_lapse", _none),
                                  ("pols_if_at", _no_count)):
                cells[name].formula = formula
            p = _row(model, "twin", 1, 0)
            got = {cell: p.cells[cell](*args) for cell, args in (
                ("tariff_annuity", ()), ("tariff_prem_pv", ()),
                ("check_decrement_closure_resid", (3,)))}
            assert got == {"tariff_annuity": want, "tariff_prem_pv": want,
                           "check_decrement_closure_resid": want - 1.0}, got
        finally:
            _close(model)


def test_a_tariff_past_the_largest_float_has_an_infinite_value_as_s_s(tmp_path):
    """``tariff_prem_pv`` at a tariff past the largest float is infinite, as S's sum is.

    A ``constante`` point of a capital of 1e308 at a rating of 1,000: every input is a
    finite number, and each year's cotisation is infinite, so that the error the loop
    carries is not a number.  ``sum`` leaves it out, and the value is the infinity, on any
    Python; a loop without the test of the error would give a NaN.
    """
    columns = {"sum_assured": 1e308, "rating_factor": 1000.0}
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=_then(
        *(_set(column, [2], value) for column, value in columns.items()))(_s_table())),
        name=_name("largest_s"))
    sec = _read_edited(tmp_path / "sec", _restate(2, columns))
    try:
        sp, p = _point(s, 2), _row(sec, "twin", 2, 0)
        assert p.prem_tariff_pp_py(0) == math.inf
        assert math.isnan(_neumaier([math.inf] * 17, guard=False))
        assert p.tariff_prem_pv() == sp.tariff_prem_pv() == math.inf
        assert p.tariff_annuity().hex() == _neumaier(
            [p.disc_factor(y) * p.pols_tariff(y) for y in range(17)]).hex()
    finally:
        _close(sec)
        _close(s)


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
def test_a_tariff_past_single_precision_has_an_infinite_value_as_s_s(tmp_path):
    """``tariff_prem_pv`` past the largest number in single precision is infinite, as S's
    sum is.

    A ``constante`` point of a capital of 8.6e38, with ``ptia_ratio`` given as numpy's
    single: the value of its cotisations passes 3.4e38 as the last year's is added, and the
    error the loop carries is an infinity, which it must leave out.  In double the value is
    3.5e38, in both models.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=_set(
        "sum_assured", [2], 8.6e38)(_s_table())), name=_name("past_single_s"))
    sec = _read_edited(tmp_path / "sec", _restate(2, {"sum_assured": 8.6e38}))
    try:
        double = _row(sec, "twin", 2, 0).tariff_prem_pv()
        assert double == pytest.approx(_point(s, 2).tariff_prem_pv(), rel=1e-12)
        assert np.finfo(np.float32).max < double < 3.5e38
        for model in (s, sec):
            _set_refs(model, {"ptia_ratio": np.float32(0.2)})
        p = _row(sec, "twin", 2, 0)
        last = p.proj_len_y() - 1
        terms = [p.disc_factor(y) * p.pols_tariff(y) * p.prem_tariff_pp_py(y)
                 for y in range(last + 1)]
        assert _plain(terms[:last]) < math.inf == _plain(terms)
        assert p.tariff_prem_pv() == _point(s, 2).tariff_prem_pv() == math.inf
    finally:
        _close(sec)
        _close(s)


@pytest.mark.filterwarnings("error::RuntimeWarning")
def test_no_bound_is_met_bare_beside_a_number_in_single_precision(domain_model):
    """Each float Reference may be given as numpy's single, and no formula warns of it.

    A comparison of a number in single precision with the largest double, written bare,
    casts that double to an infinity, and numpy warns of the overflow: so each number is met
    as a double, by ``float()`` of it, and a warning is an error here.  On the anchor cell
    in force, and for the two its tariff is struck with on the level premium of S point 2,
    every check is asked, and holds in double, which allows less than a single rounds; and
    the cash flows are those of the same number in double, to 1e-3.
    """
    shipped = {ref: value for ref, value in _references("Projection").items()
               if type(value) is float}
    assert len(shipped) == 16
    level, revisable = ("derived", 2, 60), ("derived", 1, 54)
    beside = {"tariff_drift": _SHOCKED, "shock_lapse_g0": _SHOCKED,
              "sel_lapse_ref": _LOADED}
    try:
        for ref, value in shipped.items():
            label = _label(_committed(), *(
                level if ref in ("ptia_ratio", "tech_rate") else revisable))
            flows = []
            for kind in (np.float32, float):
                given = {**beside.get(ref, {}), ref: kind(np.float32(value or 0.25))}
                p = _point(_set_refs(domain_model, {**shipped, **given}), label)
                holds = [p.cells[check]() for check in CHECKS]
                assert kind is np.float32 or all(holds), (ref, holds)
                flows.append(float(p.result_cf()["net_cf"].sum()))
            assert flows[0] == pytest.approx(flows[1], rel=1e-3), ref
    finally:
        _set_refs(domain_model, shipped)


def test_the_sums_are_s_sums_bit_for_bit(sec_model, s_model):
    """The three sums ``TD_FR_S`` takes with ``sum`` are S's floats to the last bit.

    On every twin of S's points: the tariff's annuity and its premiums' value, and the
    closure's residual, which rests on the exits' sum, in every month of the frame.  First,
    what rests on no ``sum``: each agrees with S's to 1e-9 of the policy it is made of.
    Then, where ``sum()`` adds left to right, on Python 3.11 (:data:`SUM_COMPENSATES`), S's
    sums are plain and these are not, and the bits skip, naming Python 3.11
    (:data:`SUM_311`).  Elsewhere every bit must agree, and S's sums must part from a plain
    sum of the same terms on some twin, each of the three, so that the comparison can fail.
    """
    rows, plain = [], dict.fromkeys(SUMMED, 0)
    for label in S_POINTS:
        s, p = _point(s_model, label), _row(sec_model, "twin", label, 0)
        for cell, args, terms, value in _sums(p):
            want = s.cells[cell](*args)
            rows.append((cell, label, args, p.cells[cell](*args), want))
            plain[cell] += value(_plain(terms)).hex() != want.hex()
    assert {row[0] for row in rows} == set(SUMMED)
    assert all(mine == pytest.approx(want, rel=1e-9, abs=1e-9)
               for *_, mine, want in rows), "a sum parts from S's by more than 1e-9"
    _hold_the_sums_bits()
    apart = [f"{cell}{args}, point {label}: {mine!r}, S {want!r}"
             for cell, label, args, mine, want in rows if mine.hex() != want.hex()]
    assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
    assert all(plain.values()), plain


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each premium form; each sex and each smoker status; each payment mode; the
# two cards and the two schedules of the splice's tables; a level given, at an amount and
# next to 0, and none; and the numbers TD_FR_S reads with int, each written as a float.
DECODED = [
    (1, {"premium_form": "revisable"}), (1, {"premium_form": "constante"}),
    (1, {"sex": "M"}), (1, {"sex": "F"}), (1, {"smoker": "N"}), (1, {"smoker": "S"}),
    (1, {"prem_freq": "annual"}), (1, {"prem_freq": "half_yearly"}),
    (1, {"prem_freq": "quarterly"}), (1, {"prem_freq": "monthly"}),
    (1, {"premium_rate_id": "second"}), (1, {"benefit_schedule_id": "steps"}),
    (3, {"level_premium": 3900.0}), (3, {"level_premium": 5e-324}),
    (3, {"level_premium": 0.0}), (9, {"waiting_period_y": 1.0}),
    (7, {"issue_age": 40.0, "cover_end_age": 65.0, "ptia_end_age": 65.0}),
]

# The cells each decoded point is compared on, TD_FR_S's own, which read the text or the
# number themselves, and the flags here, each against S's reading of its column.
DECODING_CELLS = ("premium_form", "benefit_shape", "benefit_schedule_id", "sex", "smoker",
                  "premium_rate_id", "prem_freq", "issue_date", "issue_age",
                  "cover_end_age", "ptia_end_age", "waiting_period_y", "proj_len_y",
                  "sum_assured", "rating_factor", "accident_multiplier", "level_premium",
                  "prem_instalments", "prem_cycle", "prem_freq_load", "prem_freq_fee")
DECODES = {"is_constante": lambda s: s.premium_form() == "constante",
           "has_level_premium": lambda s: s.level_premium() > 0.0}


def test_every_decode_is_td_fr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``TD_FR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's, both on :data:`SPLICED_TABLES`, a second card
    and a second schedule ahead of the shipped ones, which sort before them, so that a code
    or an array that took the keys in any order but the file's would give a point the
    other's rows.  On each pair every cell of :data:`DECODING_CELLS` agrees exactly, in
    value and in type, the labels among them; each flag of :data:`DECODES` is S's comparison
    of the column, as a bool; and the rows the two codes give hold S's own table at every
    key S holds: the card's rate at each age, less the card's first, and the schedule's
    factor at each policy year.  T1 and the splice see these through the cells that use
    them, at the values their points carry; this sees every value, on its own.
    """
    s_table, rows = _s_table(), []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"TD-9{i:05d}")
        rows.append(row.set_axis([i]).rename_axis("point_id"))
    table = pd.concat(rows)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table,
                                  edits=SPLICED_TABLES), name=_name("decoded_s"))
    sec, found = None, []
    seen = {"premium_rate_code": set(), "benefit_schedule_code": set()}
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=(), derived_refs={})
        twins, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, SPLICED_TABLES),
                            name=_name("decoded"))
        data = sec.Data
        for (base, changes), label in zip(DECODED, table.index, strict=True):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), _row(sec, "twin", label, 0)
            for cell in DECODING_CELLS:
                want, got = sp.cells[cell](), p.cells[cell]()
                if got != want or type(got) is not type(want):
                    found.append(f"{case}: {cell}() is {got!r}, S {want!r}")
            for cell, read in DECODES.items():
                want, got = read(sp), p.cells[cell]()
                if got != want or type(got) is not bool:
                    found.append(f"{case}: {cell}() is {got!r}, S's column gives {want!r}")
            card, schedule = p.premium_rate_code(), p.benefit_schedule_code()
            seen["premium_rate_code"].add(card)
            seen["benefit_schedule_code"].add(schedule)
            rates = s.Data.premium_rate_table().loc[sp.premium_rate_id(), "prem_rate"]
            factors = s.Data.benefit_schedule().loc[sp.benefit_schedule_id(),
                                                    "benefit_factor"]
            first = data.card_age_first()[card]
            for held, keys, less in (
                    (data.premium_rate_table_array()[card], rates, first),
                    (data.benefit_schedule_array()[schedule], factors, 0)):
                found += [f"{case}: row {card if less else schedule} at {k} is "
                          f"{held[k - less]!r}, S's {v!r}" for k, v in keys.items()
                          if held[k - less] != v]
            assert (first, data.card_age_last()[card]) == (rates.index.min(),
                                                           rates.index.max()), case
            assert data.schedule_last_year()[schedule] == factors.index.max(), case
    finally:
        if sec is not None:
            _close(sec)
        _close(s)
    assert not found, found[:20]
    assert seen == {"premium_rate_code": {0, 1}, "benefit_schedule_code": {0, 1}}, seen


# The model's label accessors, which the registry names under "reporting": four that refuse
# what is not one of their column's codes, and five that hand back a name, a date or a key
# as the table holds it.
LABELS = tuple(meta(SEC)["reporting"])
MODE_NUMBERS = {"annual": 1, "half_yearly": 2, "quarterly": 4, "monthly": 12}


def _numbered(kind):
    """``(columns, edits)``: the five columns of names, dates and keys written as numbers of
    ``kind``, ``int`` or ``float``, and the edits that key the assumption tables by the
    whole numbers they are, as a system that codes its modes, cards and schedules writes
    them."""
    return ({"policy_id": lambda t: [kind(900001 + i) for i in range(len(t))],
             "issue_date": kind(20260101),
             "prem_freq": lambda t: t["prem_freq"].map(MODE_NUMBERS).astype(kind),
             "premium_rate_id": kind(2019), "benefit_schedule_id": kind(1)},
            {FREQ: lambda t: t.assign(prem_freq=t["prem_freq"].map(MODE_NUMBERS)),
             CARD: lambda t: t.assign(rate_id=2019),
             SCHEDULE: lambda t: t.assign(schedule_id=1)})


# Tables Data accepts whose names, dates and keys are not text, each as _numbered gives
# them: whole numbers; and floats, with the first policy's name and date blank.
LABELLED = {
    "whole numbers": _numbered(int),
    "floats and blanks": ({**_numbered(float)[0],
                           "policy_id": lambda t: [math.nan, *range(2, len(t) + 1)],
                           "issue_date": lambda t: [math.nan, *[20260101] * (len(t) - 1)]},
                          _numbered(float)[1]),
}


@pytest.mark.parametrize("case", LABELLED)
def test_each_label_is_s_value_of_its_column_on_any_table_data_accepts(sec_model, tmp_path,
                                                                        case):
    """A label is ``TD_FR_S``'s value of its column, text or not, and raises on no table
    ``Data`` accepts that holds the column.

    ``policy_id`` and ``issue_date`` are not read by ``Data``, which takes a table without
    them too (:func:`test_a_column_a_label_alone_reads_is_not_asked_for`), and a mode, a
    card or a schedule is any key its table holds, so each may be a number, which pandas
    reads as an int or a float, or a blank, NaN.  On each table of :data:`LABELLED` the nine
    labels of every twin are S's own on the same table, in value and in type, and the codes
    ``Data`` decodes from the numbers, and every vector with them, are the committed
    table's.  The compiled labels are held to these
    (:func:`test_the_compiled_model_returns_each_label_as_modelx_does`).
    """
    columns, edits = LABELLED[case]
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits,
                                  model_points=_s_table().assign(**columns)),
                      name=_name("labels_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed().assign(**columns),
                                    edits), name=_name("labels"))
    try:
        found, kinds = [], set()
        for point in S_POINTS:
            sp, p = _point(s, point), _point(sec, point)     # a twin keeps S's label
            for label in LABELS:
                want, got = sp.cells[label](), p.cells[label]()
                kinds.add(type(got).__name__)
                blank = got != got and want != want
                if type(got) is not type(want) or not (got == want or blank):
                    found.append(f"point {point}: {label}() is {got!r}, S {want!r}")
        assert not found, found
        assert len(LABELS) == 9 and len(kinds) == 2 and "str" in kinds, (LABELS, kinds)
        for name in _vectors():
            np.testing.assert_array_equal(sec.Data.cells[name](),
                                          sec_model.Data.cells[name](), err_msg=name)
    finally:
        _close(sec)
        _close(s)


# A card and a schedule that end before the shipped ones, so that the arrays, as wide as
# their widest row, pad them: a card from 20 to 70 beside one from 18 to 74, and a schedule
# of ten years beside one of 57.
def _short_card(cards):
    shipped = cards[cards["rate_id"] == "s3_2019"]
    short = shipped[(shipped["age"] >= 20) & (shipped["age"] <= 70)].assign(rate_id="short")
    return pd.concat([cards, short], ignore_index=True)


def _short_schedule(schedules):
    short = schedules[schedules["policy_year"] <= 10].assign(schedule_id="short",
                                                             benefit_factor=0.5)
    return pd.concat([schedules, short], ignore_index=True)


PADDED = {CARD: _short_card, SCHEDULE: _short_schedule}


def test_every_padded_array_holds_nan_and_no_reader_reads_it(tmp_path):
    """The padding is NaN, and no reader reads it: a key outside a table is refused, by
    name, at both ends, or read at the table's last.

    ``Data`` pads what no file holds with NaN, as its docstring says, so that a read past a
    check, were one lost, would make every number after it NaN rather than another key's
    value: the ages past a card's last, up to the longest card's, policy year 0 of the lapse
    rates and of each schedule, and the years past a schedule's last.  Inside, nothing is
    NaN, and the mortality rates pad nothing.  The committed files hold one card and one
    schedule, so both are read beside a shorter one (:data:`PADDED`).

    On the extract labelled otherwise than by position (:func:`_extract`), where a label
    read as ``idx + 1`` would name another point, the card's reader refuses an age below the
    card's first and one past its last, naming the point, the age and the card, on the
    shorter card where the array holds NaN and past the array's end; and the mortality
    table's an age on either side of it.  The lapse rates and a schedule run on at their
    last year, as ``TD_FR_S``'s do, so that no month reads past them; and before issue and
    from the month cover ends, where the policy year may be 0 or less, both are 0.0.
    """
    extract = _extract()
    short, sold = extract.index[0], extract.index[3]
    table = _then(_set("premium_rate_id", [short], "short"),
                  _set("benefit_schedule_id", [short], "short"))(extract)
    model = mx.read_model(_sec_inputs(tmp_path, table, PADDED), name=_name("padded"))
    try:
        data = model.Data
        cards = data.premium_rate_table_array()
        assert cards.shape == (2, 57) and list(data.card_age_first()) == [18, 20]
        assert list(data.card_age_last()) == [74, 70]
        assert not np.isnan(cards[0]).any() and not np.isnan(cards[1, :51]).any()
        assert np.isnan(cards[1, 51:]).all()
        mort = data.mort_table_array()
        assert (data.mort_age_first(), data.mort_age_last()) == (18, 74)
        assert mort.shape == (57,) and not np.isnan(mort).any()
        lapse = data.lapse_table_array()
        assert lapse.shape == (data.lapse_last_year() + 1,) == (5,) and np.isnan(lapse[0])
        assert not np.isnan(lapse[1:]).any()
        schedules = data.benefit_schedule_array()
        assert schedules.shape == (2, 58) and list(data.schedule_last_year()) == [57, 10]
        assert np.isnan(schedules[:, 0]).all() and np.isnan(schedules[1, 11:]).all()
        assert not np.isnan(schedules[0, 1:]).any()
        assert not np.isnan(schedules[1, 1:11]).any()

        p, q = _point(model, short), _point(model, sold)
        assert (p.point_id(), p.issue_age(), p.cover_end_age()) == (short, 58, 75)
        assert (q.point_id(), q.issue_age(), q.cover_end_age()) == (sold, 45, 75)
        off_card = ("point_id {}: premium_rate_table.csv has no rate at attained age {} "
                    "on the card {}")
        off_table = "point_id {}: mort_table.csv has no rate at attained age {}"
        for proj, age, message in (
                (p, 19, off_card.format(short, 19, "short")),
                (p, 71, off_card.format(short, 71, "short")),
                (p, 77, off_card.format(short, 77, "short")),
                (q, 17, off_card.format(sold, 17, "s3_2019")),
                (q, 75, off_card.format(sold, 75, "s3_2019"))):
            _refused(lambda: proj.prem_rate_py(age - proj.issue_age()), message)
        for age in (17, 75):
            _refused(lambda: q.mort_rate_base_py(age - 45), off_table.format(sold, age))
        assert [p.prem_rate_py(a - 58) for a in (20, 70)] == [cards[1, 0], cards[1, 50]]
        assert [q.prem_rate_py(a - 45) for a in (18, 74)] == [cards[0, 0], cards[0, 56]]
        assert [q.mort_rate_base_py(a - 45) for a in (18, 74)] == [mort[0], mort[56]]
        assert [q.lapse_rate_base(t) for t in (0, 47, 48, 359)] == [
            lapse[1], lapse[4], lapse[4], lapse[4]]
        assert [p.benefit_factor(t) for t in (0, 119, 120, 203)] == [0.5] * 4
        for t in (-1, -13, 360, 372):
            assert (q.lapse_rate_base(t), q.benefit_factor(t)) == (0.0, 0.0), t
    finally:
        _close(model)


# The two age-keyed tables moved whole by MOVED_AGES, every age that far past any a frame
# reads and no gap in either, so that every frame refuses them by name before a rate is
# read: each array, asked directly, is held from its table's or its card's first age
# (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_AGES = 2 ** 40


def _moved(table):
    """An age-keyed table with every age moved by :data:`MOVED_AGES`."""
    return table.assign(age=table["age"] + MOVED_AGES)


MOVED = {MORT: _moved, CARD: _moved}


def test_each_array_of_ages_is_held_from_its_first_age(sec_model, tmp_path):
    """The mortality rates and each card's are held from their first age, and nothing below
    it is padded: no array is sized by an age a file gives.

    On both tables moved whole by ``2**40`` (:data:`MOVED_AGES`), each array is the shipped
    table's, every rate in its place, where one padded from age 0 would ask for terabytes
    and raise a ``MemoryError`` that names nothing; each first and last age is the shipped
    one moved; and the anchor cell is refused by name, by the mortality table's reader, and
    by the card's where the card alone is moved.  The compiled model's arrays are held alike
    (:func:`test_the_compiled_arrays_of_ages_are_held_from_their_first_age`).
    """
    shipped = sec_model.Data
    model = mx.read_model(temp_inputs(tmp_path / "both", model_path(SEC), edits=MOVED),
                          name=_name("moved"))
    try:
        data = model.Data
        for name in ("mort_age_first", "mort_age_last"):
            assert data.cells[name]() == shipped.cells[name]() + MOVED_AGES, name
        for name in ("card_age_first", "card_age_last"):
            assert list(data.cells[name]()) == [
                a + MOVED_AGES for a in shipped.cells[name]()], name
        for name in ("mort_table_array", "premium_rate_table_array"):
            np.testing.assert_array_equal(data.cells[name](), shipped.cells[name]())
        _refused(_point(model, 1).result_cf,
                 "point_id 1: mort_table.csv has no rate at attained age 58")
    finally:
        _close(model)
    model = mx.read_model(temp_inputs(tmp_path / "card", model_path(SEC),
                                      edits={CARD: _moved}), name=_name("moved_card"))
    try:
        _refused(_point(model, 1).result_cf, "point_id 1: premium_rate_table.csv has no "
                                             "rate at attained age 58 on the card s3_2019")
    finally:
        _close(model)


# Data's readers, each a DataFrame or a path, which only the label accessors, the reports
# and Data's own cells read.  Every other Data cell is a vector or an int in the Data
# docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "premium_rate_table", "mort_table",
           "lapse_table", "freq_loading_table", "benefit_schedule")


def _docstring_table(source, head_words):
    """A docstring's table, row by row: ``[[column text, ...], ...]``, the columns cut by
    the widths of the rule above the header that starts with ``head_words``, the last
    column running to the line's end, and a line whose first column is blank joined to the
    row above it, column by column."""
    lines = ast.get_docstring(ast.parse(source)).splitlines()
    head = next(i for i, line in enumerate(lines)
                if line.split()[:len(head_words)] == list(head_words))
    starts = [m.start() for m in re.finditer(r"=+", lines[head - 1])]
    rows = []
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        cells = [line[a:b].strip() for a, b in zip(starts, starts[1:] + [None])]
        if cells[0]:
            rows.append(cells)
        else:
            rows[-1] = [" ".join(x for x in (old, new) if x)
                        for old, new in zip(rows[-1], cells)]
    return rows


def _source(space):
    """The source of a Space of the model, as text."""
    return (model_path(SEC) / space / "__init__.py").read_text(encoding="utf-8")


def _vectors():
    """The Data docstring's table of its vectors, ``{cells: [dtype, shape, from]}``."""
    rows = _docstring_table(_source("Data"), ("Cells", "dtype"))
    names = [re.fullmatch(r"(\w+)\(\)", cells[0]).group(1) for cells in rows]
    assert len(set(names)) == len(names), names
    return dict(zip(names, (cells[1:] for cells in rows)))


def test_each_data_vector_is_the_int64_or_float64_its_docstring_states(sec_model):
    """Every ``Data`` cell but the readers is the int64 or float64 array, or the int, that
    the Data docstring's table of its vectors states.

    That is what compiles to a typed memoryview or a C ``long long`` (the Data docstring):
    an array of bools, objects or text compiles as a Python object, and so does a count
    returned as a numpy int.  The typing guard, C3, finds that in the compiled model's
    declarations; this finds it in seconds, in every run, naming the cell.  And each vector
    is of R5's kind, int64 for ages, months, years, codes, flags and keys, float64 for
    counts, amounts, rates and shares, as the table states it: a month held as a float64
    reads the same numbers, and compiled reads a double through ``int()``, Python
    arithmetic, which neither C3 nor C5 sees.  Every such cell is in the table, and every
    one the table names is a cell.
    """
    data, vectors = sec_model.Data, _vectors()
    held = {name for name, cells in data.cells.items()
            if not cells.parameters and name not in READERS}
    assert set(READERS) < set(data.cells)
    assert set(vectors) == held, set(vectors) ^ held
    assert {dtype for dtype, *_ in vectors.values()} == {"int64", "float64", "int"}
    found = []
    for name, (dtype, *_) in vectors.items():
        value = data.cells[name]()
        if dtype == "int":
            if type(value) is not int:
                found.append(f"{name}: {type(value).__name__}, not an int")
        elif not (isinstance(value, np.ndarray) and value.dtype == np.dtype(dtype)):
            found.append(f"{name}: {getattr(value, 'dtype', type(value).__name__)}, not "
                         f"{dtype}")
    assert not found, found


def _references(space):
    """The References a Space's source assigns, a name to a literal value."""
    return {node.targets[0].id: node.value.value for node in ast.parse(_source(space)).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and isinstance(node.value, ast.Constant)}


def test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code(sec_model):
    """The ``Data`` docstring's table of its vectors states each vector's shape and source,
    and the ``Projection`` docstring's *Codes* table each code's value, as the model holds
    them.

    The dtype column is held by the test above.  The Shape column must name, for every
    vector, a shape this test maps to the arrays' extents: ``[point]`` the table's points,
    ``[card, age]`` the cards by the longest card's ages, ``[age]`` the mortality table's
    ages, ``[policy year]``, ``[schedule, year]``, each year from 0, ``[card]``,
    ``[schedule]``, and ``scalar`` an int; and the vector must have that shape.  The From
    column must name only columns of the model point table or of the payment modes, or a
    value of the first, and only files ``Data`` reads; and where it names one column alone,
    ``prem_pp_prev_init`` blank where it is, the vector must be that column, element by
    element.  And the *Codes* table must list exactly the timings and the kinds, each with
    the value the model's Reference of that name holds and the cell it is a code of.  A
    table the docutils build renders without a fault can still say what the model does not
    do.
    """
    data, table = sec_model.Data, sec_model.Data.model_point_table()
    ages = [last - first + 1 for first, last in zip(data.card_age_first(),
                                                    data.card_age_last())]
    shapes = {"[point]": (len(table),), "[card]": (data.card_count(),), "scalar": (),
              "[card, age]": (data.card_count(), max(ages)),
              "[age]": (data.mort_age_last() - data.mort_age_first() + 1,),
              "[policy year]": (data.lapse_last_year() + 1,),
              "[schedule]": (data.schedule_count(),),
              "[schedule, year]": (data.schedule_count(),
                                   max(data.schedule_last_year()) + 1)}
    files = {file for file in FILE_REFS} | {data.model_point_file}
    assert files == {data.refs[ref] for ref in (*FILE_REFS.values(), "model_point_file")}
    known = {*table.columns, *data.freq_loading_table().columns,
             *(v for c in table.columns if not pd.api.types.is_numeric_dtype(table[c])
               for v in table[c].dropna().unique() if isinstance(v, str))}
    found, columns = [], 0
    for name, (dtype, shape, came) in _vectors().items():
        value = data.cells[name]()
        if np.shape(value) != shapes[shape]:
            found.append(f"{name}: the Shape {shape} is {shapes[shape]}, the vector "
                         f"{np.shape(value)}")
        named = re.findall(r"\*([\w.]+\.csv)\*", came)
        read = re.findall(r"``(\w+)``", came)
        if not (named or read or came == "the table's index"):
            found.append(f"{name}: From {came!r} names neither a file nor a column")
        found += [f"{name}: From names {file}, which Data does not read"
                  for file in named if file not in files]
        found += [f"{name}: From names {column}, no column or value of its table"
                  for column in read if column not in known]
        alone = re.fullmatch(r"``(\w+)``(, NaN where blank)?", came)
        if alone:
            want = pd.to_numeric(table[alone.group(1)]).to_numpy(dtype=dtype)
            blank = bool(np.isnan(want.astype(float)).any())
            if not np.array_equal(value, want, equal_nan=dtype == "float64"):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
            if blank != bool(alone.group(2)):
                found.append(f"{name}: From {came!r}, and the column is "
                             f"{'' if blank else 'not '}blank on some point")
            columns += 1
    assert not found, found
    assert columns == 17, columns
    codes_listed = _docstring_table(_source("Projection"),
                                    ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes_listed] == [*TIMINGS, *KINDS], codes_listed
    for code, value, meaning in codes_listed:
        cells = "pols_if_at" if code in TIMINGS else "claims"
        assert int(value) == refs[code] and meaning.startswith(f":func:`{cells}`"), (
            code, value, meaning)


def test_every_parameterless_cell_returns_a_python_number(sec_model):
    """Every parameterless cell but the reporting ones returns a Python int, float or bool.

    R11: a ``Projection`` cell that reads a ``Data`` vector converts the element, ``int()``,
    ``float()`` or ``bool()``, so that modelx returns a Python number, as the compiled cell
    does, and not a numpy scalar, whose arithmetic and printing differ, and which C4 takes
    for Python's number of its kind.  A conversion left out moves no number and still
    compiles, so it is asserted here: on every committed point, each parameterless cell
    outside :func:`fr_sec_support.reporting_cells` returns exactly an ``int``, a ``float``
    or a ``bool``.  The conventions ask it of every cell, at every argument
    (``test_every_computed_cell_returns_one_python_type``).
    """
    space = sec_model.Projection
    reporting = reporting_cells(SEC, space)
    names = sorted(name for name, cells in space.cells.items()
                   if not cells.parameters and name not in reporting)
    assert {"point_id", "is_constante", "has_level_premium", "premium_rate_code",
            "benefit_schedule_code", "prem_cycle", "tariff_annuity"} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
    assert not found, found


# Rows and months on which every line of a computed cell that reads a float Reference runs,
# at one or the other of the values the test below sets: a point of each premium form at
# issue or on an anniversary, one inside a policy year, one in its first, and one issued
# later, each over its next fourteen months.
INT_ROWS = (("twin", 2, 0), ("derived", 1, 54), ("derived", 2, 60), ("derived", 9, 6),
            ("future", 9, -13))
INT_MONTHS = range(14)


def _types_returned(model, computed):
    """The types each cell of ``computed`` returns on :data:`INT_ROWS`, over
    :data:`INT_MONTHS`, at every code and in two policy years, ``{cell: {type, ...}}``.  The
    rows are released."""
    types_of = {name: set() for name in computed}
    for row in INT_ROWS:
        proj = _row(model, *row)
        y = proj.policy_year(0)
        args = {(): [()], ("t",): [(t,) for t in INT_MONTHS], ("y",): [(y,), (y + 1,)],
                ("t", "timing"): list(itertools.product(INT_MONTHS, range(len(TIMINGS)))),
                ("t", "kind"): list(itertools.product(INT_MONTHS, range(len(KINDS))))}
        for name in computed:
            cells = proj.cells[name]
            types_of[name] |= {type(cells(*a)) for a in args[tuple(cells.parameters)]}
        _release(model, _row_key(model, *row))
    return types_of


def test_a_float_reference_set_to_an_int_changes_no_cell_s_type():
    """Each float Reference set to an int, 0 or 1, leaves every computed cell the type it
    returns under the shipped References.

    Compiled, such a Reference is a C ``double`` whatever it is set to, so a cell that hands
    it back returns a float, where modelx hands back the int it was given: with
    ``suicide_year1_factor`` 0, ``suicide_factor`` would be 0 in modelx and 0.0 compiled.
    No other test sees it, every one of them setting floats there.  So each float
    Reference of ``Projection`` is set to 0 and to 1 in turn, which every domain holds, and
    then all of them together, a product of two ints being an int where a float's and an
    int's is not; and on :data:`INT_ROWS` every computed cell must return the types it
    returns as shipped, one each, which C3 and C4 hold the compiled cells to.
    """
    model = mx.read_model(model_path(SEC), name=_name("int_references"))
    try:
        computed = sorted(set(model.Projection.cells)
                          - reporting_cells(SEC, model.Projection))
        shipped = {ref: value for ref, value in _references("Projection").items()
                   if type(value) is float}
        assert len(shipped) == 16, shipped
        base = _types_returned(model, computed)
        assert all(len(kinds) == 1 for kinds in base.values()), base
        found = []
        for refs in (*({ref: value} for ref in shipped for value in (0, 1)),
                     *(dict.fromkeys(shipped, value) for value in (0, 1))):
            got = _types_returned(_set_refs(model, {**shipped, **refs}), computed)
            found += [f"{name} under {refs}: {sorted(t.__name__ for t in got[name])}"
                      for name in computed if got[name] != base[name]]
        assert not found, found
    finally:
        _close(model)


def _comment(file):
    """``file`` beside the model, and its comment lines joined into one line."""
    source = (model_path(SEC).parent / file).read_text(encoding="utf-8")
    return source, " ".join(line.lstrip("# ") for line in source.splitlines()
                            if line.startswith("#"))


def _sizes():
    """``spec_sec.py``'s ``cells_param_size`` for ``Projection``, read as mx2cy reads it."""
    return ast.literal_eval(_comment("spec_sec.py")[0])["spaces"]["Projection"][
        "cells_param_size"]


def test_the_spec_sizes_each_cache_as_its_comment_derives():
    """``spec_sec.py`` gives each cache the size its comment derives from the contract.

    The spec check, C3, holds the compiled caches to the spec, and C4 at the contract's
    longest covers holds the spec to the largest argument a projection reads; neither sees a
    size above the comment's.  So this reads the spec as mx2cy does, and the bounds of the
    contract from the model's own References, and holds each size to the comment's
    derivation from them: ``t`` to ``12 * (cover_end_age_max - issue_age_min) +
    future_horizon_mth + 1``, and ``y`` to ``cover_end_age_max - issue_age_min``.  The two
    2-D caches of ``t`` share one inner width, the four timings' and the four kinds', since
    gcc refuses two widths of one outer size and MSVC, which builds the Windows leg, accepts
    them (UKLIB-SEC-PLAN.md §6.3, *Record — M8*); and the codes are dense from 0, ints, as
    the caches index them.  A change to a bound or a size is derived again in the comment
    and here.  And each cell takes the parameters the comment sizes it by, read from the
    model's source: ``y`` the seven cells of a policy year the comment names, ``(t,
    timing)`` and ``(t, kind)`` the count and the claims, and ``t`` every other cell with a
    parameter, so that a cell renamed off its cache is held here as well as by C3 on a
    build.  And ``model-sec.md`` states each size twice, in its table of what the cells
    compile to and in its table of the sizes.
    """
    comment, sizes = _comment("spec_sec.py")[1], _sizes()
    for formula in ("12 * (cover_end_age_max - issue_age_min) + future_horizon_mth + 1",
                    "cover_end_age_max - issue_age_min = 57 policy years",
                    "57, which is cover_end_age_max - issue_age_min"):
        assert formula in comment, formula
    proj, data = _references("Projection"), _references("Data")
    for names in (TIMINGS, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    years = proj["cover_end_age_max"] - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 1
    assert len(TIMINGS) == len(KINDS) == 4
    assert sizes == {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4), "y": years}
    assert (t, years) == (805, 57)
    taking = {}
    for node in ast.parse(_source("Projection")).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            taking.setdefault(params[0] if len(params) == 1 else params, set()).add(
                node.name)
    cells = {"y": {"prem_rate_py", "prem_tariff_pp_py", "prem_pp_py", "mort_rate_base_py",
                   "ptia_rate_base_py", "disc_factor", "pols_tariff"},
             ("t", "timing"): {"pols_if_at"}, ("t", "kind"): {"claims"}}
    assert {key: names for key, names in taking.items() if key != "t"} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    assert "seven cells of a policy year" in comment
    for names in cells.values():
        assert all(name in comment for name in names), names
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    for row in (f"| a C array of {t} by `t`, of ", f"| a C array of {t} by 4 | ",
                f"| a C array of {years} by policy year | ", f"| `t` | {t} | {t - 1}. ",
                f"| `t`, `timing`; `t`, `kind` | {t} by 4 | ",
                f"| `y` | {years} | {years - 1}: "):
        assert page.count(f"\n{row}") == 1, row


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the last month of
    the longest cover, a ``constante`` point issued at 18 and covered to 75, needs the limit
    the comment states in the export, and the reports and checks the sample runs in
    ascending ``t`` less, from a script's top level.  The limit is four times the first,
    rounded up to the thousand.  No build can tell a lower limit above the reports' need: a
    limit of 1,000 builds the same model.  So this holds the limit, read from the sample's
    code, to the value derived from its comment's need, and holds the call before the import
    of the export.  A change to the need is measured again and written in the comment.
    """
    source, comment = _comment("sample_sec.py")
    need = re.search(r"needs a limit of ([\d,]+) in the export", comment)
    reports = re.search(r"ascending t, need ([\d,]+)", comment)
    assert need and reports, comment
    need, reports = (int(m.group(1).replace(",", "")) for m in (need, reports))
    tree = ast.parse(source)
    calls = [(node.lineno, node.args[0].value) for node in ast.walk(tree)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "setrecursionlimit"
             and isinstance(node.args[0], ast.Constant)]
    imports = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
               and node.module == f"{SEC}_nomx"]
    assert len(calls) == 1 and len(imports) == 1, (calls, imports)
    (line, limit), = calls
    assert reports < need and line < imports[0], (reports, need, line, imports)
    assert limit == -(-4 * need // 1000) * 1000, (limit, need)


def _runner_on_a_fake(tmp_path, run, import_module):
    """``run_sec.py``'s ``compiled_model`` on a fake product in a fake library.

    It and the two functions it calls are read from the runner, which runs the model when
    imported, and given empty sources, the library's tool at its root, where ``_tool`` finds
    it, and an empty file standing for the extension module; ``run`` stands for the build
    and ``import_module`` for the import, so that nothing is built or imported.  Returned
    with the product's folder, its sources, the tool the last of them, the extension module
    and the ``sys`` the runner sees.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name in ("_built", "_tool", "compiled_model")]
    assert len(found) == 3
    here = tmp_path / "products" / "product"
    tool = tmp_path / "build_sec_cy.py"
    sources = [here / SEC / "Projection" / "__init__.py",
               here / SEC / "Data" / "__init__.py", here / SEC / "__init__.py",
               here / "sample_sec.py", here / "spec_sec.py", tool]
    for path in sources:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    suffix = importlib.machinery.EXTENSION_SUFFIXES[0]
    built = here / f"{SEC}_nomx_cy" / f"_mx_classes{suffix}"
    built.parent.mkdir()
    built.write_bytes(b"")
    stub = types.SimpleNamespace(path=[], modules={}, executable=sys.executable,
                                 exit=sys.exit, stderr=io.StringIO())
    space = {"HERE": here, "NAME": SEC, "SUFFIXES": (suffix,), "Path": pathlib.Path,
             "sys": stub, "subprocess": types.SimpleNamespace(run=run, DEVNULL=None),
             "importlib": types.SimpleNamespace(import_module=import_module)}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)
    return types.SimpleNamespace(compiled_model=space["compiled_model"], here=here,
                                 sources=sources, built=built, sys=stub)


def test_run_sec_rebuilds_in_place_exactly_when_a_source_is_newer(tmp_path):
    """``run_sec.py --cython`` rebuilds its package where, and only where, it is stale.

    ``compiled_model`` builds in place when no build for this interpreter is there, or
    when the model, ``sample_sec.py``, ``spec_sec.py`` or the tool is newer than it, and
    otherwise imports what is there.  So it is run on a fake product
    (:func:`_runner_on_a_fake`), the files' times set by ``os.utime``.  Built after every
    source, it must not build; with any one source newer than the build, or no build, it
    must, and say so on stderr.
    """
    builds = []

    class Imported(Exception):
        """Raised by the stubbed import, once the runner has decided."""

    def run(args, **kwargs):
        builds.append(args)
        return types.SimpleNamespace(returncode=0)

    def import_module(name):
        raise Imported(name)

    runner = _runner_on_a_fake(tmp_path, run, import_module)
    built, tool = runner.built, runner.sources[-1]

    def rebuilt(newer=None):
        base = 1_000_000_000
        for path in runner.sources:
            os.utime(path, (base, base))
        if built.exists():
            os.utime(built, (base + 10, base + 10))
        if newer is not None:
            os.utime(newer, (base + 20, base + 20))
        builds.clear()
        runner.sys.stderr = io.StringIO()
        with pytest.raises(Imported):
            runner.compiled_model(None)
        assert ("building" in runner.sys.stderr.getvalue()) == bool(builds)
        return builds == [[sys.executable, str(tool), str(runner.here)]]

    assert not rebuilt(), "built after every source, the runner rebuilt"
    for source in runner.sources:
        assert rebuilt(source), f"{source.name} newer than the build, the runner did not"
    built.unlink()
    assert rebuilt(), "with no build, the runner did not build"


def test_run_sec_stops_at_a_failed_build_and_at_a_package_not_compiled(tmp_path):
    """``run_sec.py --cython`` stops, saying why, where its build fails, and where the
    package it imports is not compiled.

    It would otherwise print the numbers of the model as it was when last built, or those
    of the translated source run uncompiled, and nothing would say so.  On a fake product
    without a build (:func:`_runner_on_a_fake`), a build that returns anything but 0, as one
    killed by a signal does, stops it before it imports anything; and after one that returns
    0 it returns the package's model where the module of its ``Projection`` is an extension
    module, and stops where that is a ``.py`` file.
    """
    imported, code = [], None

    class Projection:
        """Stands for the class of the package's space, in a module of the test's."""

    model = types.SimpleNamespace(Projection=Projection())

    def run(args, **kwargs):
        return types.SimpleNamespace(returncode=code)

    def import_module(name):
        imported.append(name)
        return types.SimpleNamespace(mx_model=model)

    runner = _runner_on_a_fake(tmp_path, run, import_module)
    runner.built.unlink()
    module = runner.sys.modules[Projection.__module__] = types.SimpleNamespace()
    module.__file__ = str(runner.built)
    for code in (1, 2, -9):
        with pytest.raises(SystemExit) as stopped:
            runner.compiled_model(None)
        assert stopped.value.code == "the build failed; build_sec_cy.py printed why"
    assert imported == []
    code = 0
    assert runner.compiled_model(None) is model
    module.__file__ = str(runner.built.with_name("_mx_classes.py"))
    with pytest.raises(SystemExit) as stopped:
        runner.compiled_model(None)
    assert stopped.value.code == (
        f"{runner.built.parent} imported without its extension modules, so it would run "
        f"uncompiled; rebuild it with the library's build_sec_cy.py")
    assert imported == [f"{SEC}_nomx_cy"] * 2


# run_sec.py over the block in a child, counting after each collection it makes, pass by
# pass, a pass beginning where the runner freezes what is alive, the Projection ItemSpaces
# still alive: modelx's, or the compiled class's, whose base the first freeze hides.
RELEASED_CHILD = '''\
import contextlib, gc, io, json, runpy, sys
runner, result, *args = sys.argv[1:]
collect, freeze, passes = gc.collect, gc.freeze, []


def counted(*a, **k):
    found = collect(*a, **k)
    if passes:
        passes[-1].append(sum(type(o).__name__ in ("ItemSpace", "_c_Projection")
                              for o in gc.get_objects()))
    return found


def begun():
    freeze()
    passes.append([])


gc.collect, gc.freeze = counted, begun
sys.argv = [runner, "--block", *args]
with contextlib.redirect_stdout(io.StringIO()) as printed:
    runpy.run_path(runner, run_name="__main__")
with open(result, "w") as f:
    json.dump({"passes": passes, "lines": len(printed.getvalue().splitlines())}, f)
'''


def _released(tmp_path, runner, *args):
    """``run_sec.py --block`` with ``args`` in a child: for each pass it makes over the
    points, the ItemSpaces alive after each collection (:data:`RELEASED_CHILD`)."""
    child, result = tmp_path / "released.py", tmp_path / "released.json"
    child.write_text(RELEASED_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(runner), str(result),
                           *args], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr[-4000:]
    found = json.loads(result.read_text())
    assert found["lines"] > 24, found
    return found["passes"]


def test_the_block_run_collects_each_point_it_releases_in_both_passes(tmp_path):
    """``run_sec.py --block`` holds one point's cells at a time (USLIB-SEC-PLAN.md F5, K2).

    A deleted ItemSpace refers to itself, in modelx as compiled, so it is freed only when
    Python's cyclic collector runs, and a block that deleted its points without collecting
    would hold them all, a few hundred kilobytes each compiled, with every number it prints
    unchanged.  The runner reads every point twice, for its frame and for its flows.  So it
    is run on three short points of the table, beside a copy of the model, in a child that
    counts, after each collection, the ItemSpaces still alive (:func:`_released`): one
    collection for each point in each of the two passes, and none alive after any.  A
    release that no longer deletes, no longer collects, or is left out of either pass fails
    here, in every run; the compiled run is held alike
    (:func:`test_the_compiled_block_run_collects_each_point_in_both_passes`), and
    ``test_compiled_conventions_fr.py`` holds a compiled run to at least one collection a
    point.
    """
    table = _committed().loc[[18, 17, 16]]
    folder = _sec_inputs(tmp_path / "block", table)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    assert _released(tmp_path, runner) == [[0] * len(table)] * 2


# What the C step's Data cannot hold, or a cell cannot take, as (case, the table's edit,
# the call, its arguments, the message): a point_id that is not a whole number below 2**53,
# which Data.point_id refuses when a refusal first names a point, here a point past its
# cover; and a timing and a kind no cell takes, each refused by the cell, as TD_FR_S's
# are, ValueError and its message.
NOT_HELD_POINT = 18
_PAST_COVER = _then(_set("duration_mth", [NOT_HELD_POINT], 204),
                    _set("prem_pp_prev_init", [NOT_HELD_POINT], float("nan")))
NOT_HELD = [
    ("a label with a fraction", _then(_PAST_COVER, _relabel(NOT_HELD_POINT, 18.5)),
     "result_cf", (), f"{TABLE}: point_id must be a whole number; [18.5] is not"),
    ("a label of 2**53", _then(_PAST_COVER, _relabel(NOT_HELD_POINT, 2 ** 53)),
     "result_cf", (), f"{TABLE}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a timing no cell takes", None, "pols_if_at", (0, 9), "invalid timing"),
    ("a kind no cell takes", None, "claims", (0, 9), "invalid kind"),
]


@pytest.mark.parametrize("case, edit, cell, args, message", NOT_HELD,
                         ids=[c[0] for c in NOT_HELD])
def test_what_the_c_step_cannot_hold_or_take_is_refused(tmp_path, case, edit, cell, args,
                                                        message):
    """A label the vectors cannot hold, and a code no cell takes, are refused.

    ``Data.point_id`` reads each label by value, and refuses one that is not a whole number,
    or is ``2**53`` or more in size, naming every such label, when a refusal first names a
    point: here the anchor cell in its last covered month, moved past its cover, a refusal
    of ``proj_len()``'s, which meets the label's own first.  A projection that names no
    point reads no label, and runs.  And a timing or a kind no cell takes is refused by the
    cells, as ``TD_FR_S``'s are (:data:`NOT_HELD`), on point 1: compiled, a code past a
    cache raises ``IndexError`` instead, which the compiled refusal test holds.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        keys = point_keys(model)
        p = projection(model, keys[NOT_HELD_POINT - 1] if edit is not None else keys[0])
        _refused(lambda: p.cells[cell](*args), message)
        if edit is not None:
            _refused(model.Data.point_id, message)
            assert len(projection(model, keys[0]).result_cf()) == COVER[1]
    finally:
        _close(model)


# A divisor the inputs the model accepts can bring to 0, as (case, the S point, the columns
# written into its row, the tables' edits, the References, the call that meets it and its
# arguments): the tariff's annuity, which the level cotisation is the premiums' value over,
# on a cover of two years whose decrements take more than every policy, 0.5 and 2.5, at a
# technical rate of 1, 1 - 2 / 2, where the reports refuse the insured decrement first; and
# the cotisation of the year before, which the premium shock divides this year's by, on a
# capital so small that its tariff is 0.  Each raises Python's own ZeroDivisionError, "float
# division by zero", in TD_FR_S as here; compiled, where a division by a C double raises
# Cython's own words, "float division", the model checks each divisor first and raises
# Python's (USLIB-SEC-PLAN.md §7.3, *For M17 and later*, item 8; *Record — M20*).
ZERO_DIVISORS = [
    ("an annuity of 0", 2, {"cover_end_age": 60}, HALF,
     {"ptia_ratio": 5.0, "tech_rate": 1.0}, "prem_level_pp", ()),
    ("a cotisation of the year before of 0", 1, {"sum_assured": 5e-324}, {},
     {"shock_lapse_beta": 1.5}, "shock_lapse_factor", (12,)),
]

# A power an input the model accepts pushes past the largest float, given as ZERO_DIVISORS
# gives each: the card's drift at 1e20 a year, past it in policy year 17, (1e20)**16; the
# technical rate next above -1, the discount over 20 years, on a constante cover of 25; and
# expense inflation of 1e20.  Python's float power raises OverflowError past the largest
# float, where C's pow gives an infinity, so each cell calls Python's own power where its is
# infinite from a finite base, and raises the platform's message in both engines
# (USLIB-SEC-PLAN.md §7.7, *Record — M22*).
OVERFLOWS = [
    ("the card's drift past the largest float", 1, {}, {}, {"tariff_drift": 1e20},
     "prem_rate", (192,)),
    ("the discount past the largest float", 7, {"premium_form": "constante"}, {},
     {"tech_rate": math.nextafter(-1.0, 0.0)}, "disc_factor", (20,)),
    ("expense inflation past the largest float", 1, {}, {}, {"expense_infl": 1e20},
     "inflation_factor", (192,)),
]


def _of_s_and_sec(tmp_path, s_point, columns, edits, refs, ask):
    """What ``ask`` gives on S's point, and on its twin, each model read on the same edited
    tables, with ``columns`` written into the point's row and ``refs`` set."""
    s_columns = _then(*(_set(c, [s_point], v) for c, v in columns.items()))
    s = _set_refs(mx.read_model(temp_inputs(
        tmp_path / "s", model_path(TWIN), model_points=s_columns(_s_table()), edits=edits),
        name=_name("raises_s")), refs)
    sec = None
    try:
        sec = _set_refs(_read_edited(tmp_path / "sec", _restate(s_point, columns), edits),
                        refs)
        return ask(_point(s, s_point)), ask(_row(sec, "twin", s_point, 0))
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


@pytest.mark.parametrize("case, s_point, columns, edits, refs, cell, args",
                         [*ZERO_DIVISORS, *OVERFLOWS],
                         ids=[c[0] for c in (*ZERO_DIVISORS, *OVERFLOWS)])
def test_a_zero_divisor_and_a_power_past_the_floats_raise_what_s_raises(
        tmp_path, case, s_point, columns, edits, refs, cell, args):
    """Each divisor the accepted inputs can bring to 0, and each power they can push past
    the largest float, raises what ``TD_FR_S`` raises.

    ``ZeroDivisionError: float division by zero`` (:data:`ZERO_DIVISORS`) and Python's
    ``OverflowError``, with the platform's words (:data:`OVERFLOWS`): on S's point and its
    twin, the same line in both models, by the call that meets it and by ``result_cf``, but
    for the annuity, before which the report refuses the insured decrement its years are
    made of.  The compiled refusal test holds the compiled model, whose C division raises
    other words and whose C power gives an infinity, to the same.
    """
    want = OVERFLOWED if case in {c[0] for c in OVERFLOWS} else (
        "ZeroDivisionError: float division by zero")
    theirs, (met, reported) = _of_s_and_sec(
        tmp_path, s_point, columns, edits, refs, lambda p: [
            _raises(call) for call in (lambda: p.cells[cell](*args), p.result_cf)])
    assert theirs == [want, want] and met == want, (theirs, met)
    if cell == "prem_level_pp":
        want = ("ValueError: point_id 2: the insured decrement decr_rate(0) is 1.5, not a "
                "number from 0 to 1: an annual death rate of 0.5 and an annual PTIA rate "
                "of 1.0, under ptia_ratio 5.0")
    assert reported == want, reported


@pytest.mark.parametrize("number", [np.float64, np.float32], ids=lambda n: n.__name__)
@pytest.mark.parametrize("ref, value, cell, last, past", [
    ("tariff_drift", 1e20, "prem_rate", (180,), (192,)),
    ("tech_rate", -0.9999999, "disc_factor", (44,), (45,)),
    ("expense_infl", 1e20, "inflation_factor", (180,), (192,))],
    ids=["tariff_drift", "tech_rate", "expense_infl"])
def test_a_power_of_a_numpy_rate_is_the_python_number_s(domain_model, number, ref, value,
                                                        cell, last, past):
    """A rate set as a numpy number, in double precision or in single, is raised to a power
    as the same number set as a Python float is: to the same float in the last year its
    power is one, and past it to the same ``OverflowError``.

    A base in single precision passes its own largest float, 3.4e38, years sooner, and
    ``float.__pow__`` refuses it, a ``TypeError`` that names nothing.  So each of the three
    cells reads its Reference through ``float()``, as a compiled model's C double holds it.
    """
    shipped, said = getattr(domain_model.Projection, ref), []
    try:
        for held in (float(number(value)), number(value)):
            p = _point(_set_refs(domain_model, {ref: held}), 1)
            answer = p.cells[cell](*last)
            said.append((answer, type(answer), _raises(lambda: p.cells[cell](*past))))
    finally:
        _set_refs(domain_model, {ref: shipped})
    assert said[0] == said[1] and said[0][1:] == (float, OVERFLOWED), said


@pytest.mark.parametrize("ref, cell, args", [
    ("tariff_drift", "prem_rate", (192,)), ("tech_rate", "disc_factor", (3,)),
    ("expense_infl", "inflation_factor", (192,))])
@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan], ids=repr)
def test_a_power_from_a_base_that_is_not_finite_is_s_s(domain_model, s_model, value, ref,
                                                       cell, args):
    """A power from a base that is not a finite number is the value ``TD_FR_S``'s gives.

    The frame refuses each of the three References off the finite numbers, and a cell asked
    without it does not: Python's power from an infinite base or a NaN raises nothing, and
    gives the infinity, the zero or the NaN that C's gives.  So each cell calls Python's own
    power only from a finite base, the second half of its test, and returns S's value;
    without that half it would raise the float the power returns, which is no exception, a
    ``TypeError`` in both engines (USLIB-SEC-PLAN.md §7.7, *Record — M22*).
    """
    shipped = getattr(domain_model.Projection, ref)
    s = mx.read_model(model_path(TWIN), name=_name("base_s"))
    try:
        _set_refs(s, {ref: value})
        want = _point(s, 1).cells[cell](*args)
        got = _point(_set_refs(domain_model, {ref: value}), 1).cells[cell](*args)
        assert repr(got) == repr(want) and not (math.isfinite(got) and got), (got, want)
    finally:
        _set_refs(domain_model, {ref: shipped})
        _close(s)


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (FRLIB-SEC-PLAN.md V2, after USLIB-SEC-PLAN.md D2), so before it changed anything the
    model was frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of
    ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and its
    values at five fixed months, the frame's first and last and the three quartiles between.
    Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of the
    column's own magnitude (``fr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.
    ``python tools/gen_sec_fingerprint.py TD_FR_SEC --check`` runs the same comparison from
    the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# TD_FR_SEC's fingerprint, frozen from the model as its E step left it and committed alone,
# before its C step changed anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: TD_FR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (31999.132433944782, 2065.7583157155095, (
                1575.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2666.688320212748, 882.1434657395555, (
                882.1434657395555, 1.549997711923326, 1.2533563998068566, 1.013298879256705,
                0.8544615771102442)),
            "commissions": (2151.206621697239, 630.0, (
                630.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (18462.951104689262, 1904.9366097464354, (
                633.7263348086672, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-18462.951104689262, 1904.9366097464354, (
                -633.7263348086672, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (820800.0, 7290.0, (
                1575.0, 2715.0, 3824.9999999999995, 5145.0, 7290.0)),
            "prem_inst_pp": (68400.0, 7290.0, (
                1575.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    2: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (36367.458450351056, 3914.389140852196, (
                3914.389140852196, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3703.8908203313295, 1817.899122080434, (
                1817.899122080434, 1.549997711923326, 1.2533563998068566, 1.013298879256705,
                0.8544615771102442)),
            "commissions": (3188.409121815821, 1565.7556563408784, (
                1565.7556563408784, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (21794.07462097695, 3197.3896649352832, (
                2037.3598193199848, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-21794.07462097695, 3197.3896649352832, (
                -2037.3598193199848, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (798535.384733848, 3914.389140852196, (
                3914.389140852196, 3914.389140852196, 3914.389140852196, 3914.389140852196,
                3914.389140852196)),
            "prem_inst_pp": (66544.61539448734, 3914.389140852196, (
                3914.389140852196, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    3: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (36233.77310041557, 3900.0, (
                3900.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3692.1703535362867, 1812.1434657395555, (
                1812.1434657395555, 1.549997711923326, 1.2533563998068566,
                1.013298879256705, 0.8544615771102442)),
            "commissions": (3176.688655020779, 1560.0, (
                1560.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (21672.109737836512, 3185.418083927259, (
                2028.7263348086674, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-21672.109737836512, 3185.418083927259, (
                -2028.7263348086674, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (795600.0, 3900.0, (
                3900.0, 3900.0, 3900.0, 3900.0, 3900.0)),
            "prem_inst_pp": (66300.0, 3900.0, (
                3900.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    4: {"rows": 360, "months": (0, 89, 179, 269, 359),
        "result_cf": {
            "pols_if": (140.42559232610068, 1.0, (
                1.0, 0.5458163124661677, 0.333025507739861, 0.19844078033966825,
                0.12050632658848441)),
            "premiums": (29404.0848763763, 103.19863272285095, (
                77.76666666666667, 70.82876348102637, 65.72813437759056, 95.91965852351765,
                101.695289008022)),
            "claims_death": (9111.804702987632, 32.606006648854326, (
                21.325645930952245, 21.7253426330524, 24.258079533468962,
                28.847860588893344, 32.13101939497406)),
            "claims_ptia": (1106.5025905619223, 5.653290436450697, (
                4.352172638969846, 4.34506852661048, 4.851615906693793, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2394.770062783298, 283.2095847768754, (
                283.2095847768754, 4.867181347627457, 4.223697500920019, 5.4567550971551135,
                5.554697132071092)),
            "commissions": (1778.2294774764443, 31.10666666666667, (
                31.10666666666667, 3.5414381740513186, 3.2864067188795283,
                4.795982926175883, 5.0847644504011)),
            "net_cf": (16791.007520043448, 231.1207366801308, (
                -231.1207366801308, 39.89117097373603, 32.39474143650779,
                61.615042837469204, 64.00957248097684)),
            "liability_cf": (-16791.007520043448, 231.1207366801308, (
                231.1207366801308, -39.89117097373603, -32.39474143650779,
                -61.615042837469204, -64.00957248097684)),
        },
        "result_pols": {
            "pols_if": (140.42559232610068, 1.0, (
                1.0, 0.5458163124661677, 0.333025507739861, 0.19844078033966825,
                0.12050632658848441)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.045583649912477264, 0.00016303003324427164, (
                0.00010880431597424615, 0.00010862671316526199, 0.00012129039766734481,
                0.0001442393029444667, 0.0001606550969748703)),
            "pols_ptia": (0.0055325129528096114, 2.8266452182253487e-05, (
                2.1760863194849232e-05, 2.17253426330524e-05, 2.4258079533468963e-05, 0.0,
                0.0)),
            "pols_lapse": (0.8285381656432051, 0.010594857535209681, (
                0.010594857535209681, 0.002806469896536158, 0.0017120059019445609,
                0.0010198416550579758, 0.0)),
            "mort_rate": (2.1341092032000004, 0.0158812235, (
                0.0013047146, 0.0023850693, 0.00436, 0.0086875731, 0.0158812235)),
            "mort_rate_mth": (0.17859902912630732, 0.0013331673242641395, (
                0.00010880431597424615, 0.00019901697821095296, 0.00036420753019942664,
                0.0007268632117731766, 0.0013331673242641395)),
            "ptia_rate": (0.16019845008000003, 0.0013416800800000002, (
                0.00026094292, 0.00047701386000000007, 0.000872, 0.0, 0.0)),
            "ptia_rate_mth": (0.013380254611560453, 0.00011222133168474019, (
                2.1760863194849232e-05, 3.98033956421906e-05, 7.284150603988533e-05, 0.0,
                0.0)),
            "lapse_rate": (22.320000000000007, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.9197668189485406, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (6.5687999999999995, 0.0486, (
                0.0044, 0.0074, 0.0113, 0.0278, 0.0486)),
            "prem_pp": (1372790.4000000001, 10126.800000000001, (
                933.2, 1557.2, 2368.4, 5800.400000000001, 10126.800000000001)),
            "prem_inst_pp": (114399.20000000001, 843.9000000000001, (
                77.76666666666667, 129.76666666666668, 197.36666666666667,
                483.36666666666673, 843.9000000000001)),
            "benefit_pp": (72000000.0, 200000.0, (
                200000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
        },
    },
    5: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (47998.698650917184, 3098.6374735732643, (
                2362.5, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3742.2916310613673, 1197.1434657395555, (
                1197.1434657395555, 1.549997711923326, 1.2533563998068566,
                1.013298879256705, 0.8544615771102442)),
            "commissions": (3226.8099325458593, 945.0, (
                945.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (33386.91401081304, 2886.171809711302, (
                1106.2263348086674, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-33386.91401081304, 2886.171809711302, (
                -1106.2263348086674, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (1231200.0, 10935.0, (
                2362.5, 4072.5, 5737.499999999999, 7717.5, 10935.0)),
            "prem_inst_pp": (102600.0, 10935.0, (
                2362.5, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    6: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (31999.132433944782, 2065.7583157155095, (
                1575.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2666.688320212748, 882.1434657395555, (
                882.1434657395555, 1.549997711923326, 1.2533563998068566, 1.013298879256705,
                0.8544615771102442)),
            "commissions": (2151.206621697239, 630.0, (
                630.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (18462.951104689262, 1904.9366097464354, (
                633.7263348086672, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-18462.951104689262, 1904.9366097464354, (
                -633.7263348086672, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (820800.0, 7290.0, (
                1575.0, 2715.0, 3824.9999999999995, 5145.0, 7290.0)),
            "prem_inst_pp": (68400.0, 7290.0, (
                1575.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    7: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (133.43385439221163, 1.0, (
                1.0, 0.5942474533190174, 0.3981432431523895, 0.26414683375075376,
                0.18237738761043576)),
            "premiums": (7640.781459501789, 393.19002929442644, (
                239.99999999999997, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2397.160594569027, 10.309417918827695, (
                6.928361052978559, 7.048034669722444, 7.923726514729725, 8.82432483855228,
                10.233316653413569)),
            "claims_ptia": (479.75222644156366, 2.061883583765539, (
                1.413951235301747, 1.409606933944489, 1.5847453029459453,
                1.7648649677104562, 2.0466633306827138)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1053.5172401800796, 348.09605889445106, (
                348.09605889445106, 1.4068930242205329, 1.066225001869302,
                0.8018561266128686, 0.6295503526732413)),
            "commissions": (466.0390729750894, 96.0, (
                96.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (3710.351398311118, 360.52499424904084, (
                -116.4383711827314, -9.864534627887465, -10.574696819544972,
                -11.391045932875606, -12.909530336769524)),
            "liability_cf": (-3710.351398311118, 360.52499424904084, (
                116.4383711827314, 9.864534627887465, 10.574696819544972,
                11.391045932875606, 12.909530336769524)),
        },
        "result_pols": {
            "pols_if": (133.43385439221163, 1.0, (
                1.0, 0.5942474533190174, 0.3981432431523895, 0.26414683375075376,
                0.18237738761043576)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.023987611322078176, 0.00010309417918827695, (
                7.069756176508733e-05, 7.048034669722444e-05, 7.923726514729725e-05,
                8.82432483855228e-05, 0.00010233316653413568)),
            "pols_ptia": (0.0047975222644156355, 2.061883583765539e-05, (
                1.413951235301747e-05, 1.409606933944489e-05, 1.5847453029459452e-05,
                1.764864967710456e-05, 2.0466633306827136e-05)),
            "pols_lapse": (0.7889602786029137, 0.01059534208123289, (
                0.01059534208123289, 0.0030557873001048675, 0.0020471667865106496,
                0.0013579659520750068, 0.0)),
            "mort_rate": (0.8618908691999999, 0.0067084004, (
                0.000847975, 0.0014221389, 0.0023850693, 0.004, 0.0067084004)),
            "mort_rate_mth": (0.07197903517121684, 0.0005611066584237009, (
                7.069756176508733e-05, 0.00011860437315056963, 0.00019901697821095296,
                0.00033406892345636907, 0.0005611066584237009)),
            "ptia_rate": (0.17237817384, 0.0013416800800000002, (
                0.00016959500000000003, 0.00028442778, 0.00047701386000000007, 0.0008,
                0.0013416800800000002)),
            "ptia_rate_mth": (0.014395807034243372, 0.00011222133168474019, (
                1.413951235301747e-05, 2.3720874630113926e-05, 3.98033956421906e-05,
                6.681378469127382e-05, 0.00011222133168474019)),
            "lapse_rate": (18.720000000000002, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.6111860490391638, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (2.6508000000000003, 0.0214, (
                0.0024, 0.0048, 0.0074, 0.0105, 0.0214)),
            "prem_pp": (265080.0, 2140.0, (
                239.99999999999997, 479.99999999999994, 740.0, 1050.0, 2140.0)),
            "prem_inst_pp": (22090.0, 2140.0, (
                239.99999999999997, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30000000.0, 100000.0, (
                100000.0, 100000.0, 100000.0, 100000.0, 100000.0)),
        },
    },
    8: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (32433.727295078083, 537.5222152374143, (
                411.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10094.204905451286, 56.6666972497704, (
                49.10813174808625, 46.8963247168825, 49.32328368278124, 51.461074770517996,
                55.84120643750993)),
            "claims_ptia": (775.2881035914863, 10.022067703691073, (
                10.022067703691073, 9.379264943376503, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2685.0231369908497, 416.5434657395555, (
                416.5434657395555, 1.549997711923326, 1.2533563998068566, 1.013298879256705,
                0.8544615771102442)),
            "commissions": (2169.5414384753417, 164.4, (
                164.4, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (18879.21114904446, 453.11231429224483, (
                -64.67366519133282, -57.82558737218233, -50.57664008258809,
                -52.4743736497747, -56.695668014620175)),
            "liability_cf": (-18879.21114904446, 453.11231429224483, (
                64.67366519133282, 57.82558737218233, 50.57664008258809, 52.4743736497747,
                56.695668014620175)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (854855.9999999999, 7587.6, (
                1644.0, 2829.6, 3983.9999999999995, 5356.8, 7587.6)),
            "prem_inst_pp": (71238.0, 1896.9, (
                411.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (30600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    9: {"rows": 276, "months": (0, 68, 137, 206, 275),
        "result_cf": {
            "pols_if": (125.50848805483719, 1.0, (
                1.0, 0.6055141066456856, 0.4103144448719831, 0.27408078754297854,
                0.18852866996133602)),
            "premiums": (7308.2419460328065, 371.91763603605756, (
                296.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2243.1623679119416, 10.202231269152984, (
                0.05773084503943323, 7.421892349663838, 8.446223594128373,
                9.474844723187678, 10.053610499177255)),
            "claims_ptia": (224.20571963181393, 1.7688819451426894, (
                0.0, 1.4843784699327678, 1.6892447188256747, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1037.4675812328378, 370.5191563894113, (
                370.5191563894113, 1.4261828931032772, 1.1008714210007398,
                0.8350708154672826, 0.6449124792024166)),
            "commissions": (469.01209730164044, 118.4, (
                118.4, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (3803.4062772562133, 342.46507685723583, (
                -74.57688723445074, -10.332453712699884, -11.236339733954788,
                -10.30991553865496, -10.698522978379671)),
            "liability_cf": (-3803.4062772562133, 342.46507685723583, (
                74.57688723445074, 10.332453712699884, 11.236339733954788,
                10.30991553865496, 10.698522978379671)),
        },
        "result_pols": {
            "pols_if": (125.50848805483719, 1.0, (
                1.0, 0.6055141066456856, 0.4103144448719831, 0.27408078754297854,
                0.18852866996133602)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05831366724711025, 0.0002550557817288246, (
                0.00019901697821095296, 0.00018554730874159595, 0.00021115558985320933,
                0.00023687111807969196, 0.0002513402624794314)),
            "pols_ptia": (0.006055329352150237, 4.4222048628567235e-05, (
                3.98033956421906e-05, 3.710946174831919e-05, 4.223111797064187e-05, 0.0,
                0.0)),
            "pols_lapse": (0.7473536737018835, 0.010593710437073484, (
                0.010593710437073484, 0.003113021693700847, 0.0021089492839691665,
                0.0014083827760899054, 0.0)),
            "mort_rate": (1.9900619076, 0.0158812235, (
                0.0023850693, 0.0036697248, 0.0061544958, 0.0103217056, 0.0158812235)),
            "mort_rate_mth": (0.16658341580674807, 0.0013331673242641395, (
                0.00019901697821095296, 0.00030642937415522226, 0.0005146189525915649,
                0.0008642383152906996, 0.0013331673242641395)),
            "ptia_rate": (0.13138899096, 0.0013416800800000002, (
                0.00047701386000000007, 0.00073394496, 0.00123089916, 0.0, 0.0)),
            "ptia_rate_mth": (0.010977131947648603, 0.00011222133168474019, (
                3.98033956421906e-05, 6.128587483104446e-05, 0.00010292379051831299, 0.0,
                0.0)),
            "lapse_rate": (17.28, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.4877537410754131, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (6.097199999999999, 0.0486, (
                0.0074, 0.0099, 0.0197, 0.0314, 0.0486)),
            "prem_pp": (243888.0, 1944.0, (
                296.0, 396.00000000000006, 788.0, 1256.0, 1944.0)),
            "prem_inst_pp": (20324.0, 1944.0, (
                296.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (11040000.0, 40000.0, (
                40000.0, 40000.0, 40000.0, 40000.0, 40000.0)),
        },
    },
    10: {"rows": 420, "months": (0, 104, 209, 314, 419),
        "result_cf": {
            "pols_if": (150.67329004852957, 1.0, (
                1.0, 0.5104228068995023, 0.29367264941667337, 0.16681769501335034,
                0.09759159602021353)),
            "premiums": (13171.48763260062, 269.72135299583465, (
                193.68749999999997, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (4055.7606905648504, 13.791629569873994, (
                7.314564545937245, 7.592580981388772, 9.492078636541276, 11.72231515808276,
                13.68982358328444)),
            "claims_ptia": (811.4901782042241, 2.7583259139747986, (
                1.4927682746810702, 1.5185161962777547, 1.8984157273082556,
                2.3444630316165522, 2.7379647166568883)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1438.6636114391895, 329.5637072991222, (
                329.5637072991222, 1.2513868041009955, 0.8635272286958143,
                0.5900145515599147, 0.40849313807081444)),
            "commissions": (789.944581111461, 77.475, (
                77.475, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (6865.573152392355, 239.27379891675614, (
                -144.68354011974054, -10.362483981767522, -12.254021592545346,
                -14.656792741259226, -16.83628143801214)),
            "liability_cf": (-6865.573152392355, 239.27379891675614, (
                144.68354011974054, 10.362483981767522, 12.254021592545346,
                14.656792741259226, 16.83628143801214)),
        },
        "result_pols": {
            "pols_if": (150.67329004852957, 1.0, (
                1.0, 0.5104228068995023, 0.29367264941667337, 0.16681769501335034,
                0.09759159602021353)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01622980356408448, 5.5166518279495974e-05, (
                2.9855365493621406e-05, 3.037032392555509e-05, 3.79683145461651e-05,
                4.6889260632331036e-05, 5.475929433313776e-05)),
            "pols_ptia": (0.003245960712816896, 1.1033303655899195e-05, (
                5.971073098724281e-06, 6.0740647851110185e-06, 7.593662909233022e-06,
                9.37785212646621e-06, 1.0951858866627553e-05)),
            "pols_lapse": (0.8829983508560866, 0.010595861409740214, (
                0.010595861409740214, 0.002624923611580439, 0.0015101278784706961,
                0.0008576561635458593, 0.0)),
            "mort_rate": (0.9271950251999999, 0.0067084004, (
                0.0003581938, 0.0007137236, 0.0015501314, 0.00336672, 0.0067084004)),
            "mort_rate_mth": (0.07742277634220751, 0.0005611066584237009, (
                2.9855365493621406e-05, 5.9500327013276934e-05, 0.00012928788098443,
                0.00028108085673152666, 0.0005611066584237009)),
            "ptia_rate": (0.18543900504000005, 0.0013416800800000002, (
                7.163875999999999e-05, 0.00014274472, 0.00031002628000000005,
                0.0006733440000000001, 0.0013416800800000002)),
            "ptia_rate_mth": (0.0154845552684415, 0.00011222133168474019, (
                5.971073098724281e-06, 1.1900065402655388e-05, 2.5857576196886004e-05,
                5.621617134630534e-05, 0.00011222133168474019)),
            "lapse_rate": (25.92000000000001, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (2.2283475888579174, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (2.8548000000000004, 0.0214, (
                0.0015, 0.002, 0.0052, 0.0093, 0.0214)),
            "prem_pp": (732802.5, 5486.749999999999, (
                387.37499999999994, 515.5, 1335.4999999999998, 2386.125,
                5486.749999999999)),
            "prem_inst_pp": (61066.875, 2743.3749999999995, (
                193.68749999999997, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (105000000.0, 250000.0, (
                250000.0, 250000.0, 250000.0, 250000.0, 250000.0)),
        },
    },
    11: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (77.28976906945658, 1.0, (
                1.0, 0.7505769767054833, 0.6198597346130224, 0.5152640739226141,
                0.4501174106236662)),
            "premiums": (32554.416768706753, 3495.0, (
                3495.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (10175.533471837241, 91.34290932507884, (
                89.87552554872113, 81.83501879567224, 80.35597991377479, 86.6255952017249,
                90.01227358887841)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (3285.1939664976844, 1650.1750430532811, (
                1650.1750430532811, 1.7087106158048073, 1.4781812120683593,
                1.3197015468048208, 1.2107038828469219)),
            "commissions": (2850.9708384353376, 1398.0, (
                1398.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (19093.68933037182, 3085.023002104673, (
                1754.9494313979976, -83.54372941147705, -81.83416112584315,
                -87.94529674852973, -91.22297747172534)),
            "liability_cf": (-19093.68933037182, 3085.023002104673, (
                -1754.9494313979976, 83.54372941147705, 81.83416112584315,
                87.94529674852973, 91.22297747172534)),
        },
        "result_pols": {
            "pols_if": (77.28976906945658, 1.0, (
                1.0, 0.7505769767054833, 0.6198597346130224, 0.5152640739226141,
                0.4501174106236662)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0679749146840831, 0.0006113981329844975, (
                0.0006113981329844975, 0.0005455667919711483, 0.0005357065327584986,
                0.0005775039680114993, 0.0006000818239258561)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.4825077565161765, 0.010589762513333328, (
                0.010589762513333328, 0.005193504465484044, 0.0031851914234730717,
                0.0026470396336434597, 0.0)),
            "mort_rate": (1.3331169527999998, 0.0158812235, (
                0.0073121565, 0.0086875731, 0.0103217056, 0.0133669081, 0.0158812235)),
            "mort_rate_mth": (0.11169775606850507, 0.0013331673242641395, (
                0.0006113981329844975, 0.0007268632117731766, 0.0008642383152906996,
                0.0011207922252662872, 0.0013331673242641395)),
            "ptia_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.9200000000000035, 0.12, (
                0.12, 0.08, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (0.6854437393110335, 0.010596241035318976, (
                0.010596241035318976, 0.006924382628299419, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (4.111199999999999, 0.0486, (
                0.0233, 0.0278, 0.0314, 0.0409, 0.0486)),
            "prem_pp": (616680.0, 7290.0, (
                3495.0, 4170.0, 4710.0, 6135.0, 7290.0)),
            "prem_inst_pp": (51390.0, 7290.0, (
                3495.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (18000000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    12: {"rows": 204, "months": (0, 50, 101, 152, 203),
        "result_cf": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "premiums": (4266.550991192638, 275.43444209540127, (
                210.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1345.893987393505, 7.55555963330272, (
                6.547750899744834, 6.252843295584334, 6.5764378243708315, 6.861476636069066,
                7.445494191667991)),
            "claims_ptia": (103.37174714553153, 1.3362756938254763, (
                1.3362756938254763, 1.2505686591168672, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (802.3092480751401, 336.1434657395555, (
                336.1434657395555, 1.549997711923326, 1.2533563998068566, 1.013298879256705,
                0.8544615771102442)),
            "commissions": (286.8275495596319, 84.0, (
                84.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (2014.9760085784615, 253.24006742380004, (
                -134.0274923331258, -9.053409666624528, -7.829794224177688,
                -7.874775515325771, -8.299955768778235)),
            "liability_cf": (-2014.9760085784615, 253.24006742380004, (
                134.0274923331258, 9.053409666624528, 7.829794224177688, 7.874775515325771,
                8.299955768778235)),
        },
        "result_pols": {
            "pols_if": (107.45935927662629, 1.0, (
                1.0, 0.662384808195529, 0.4932627221788433, 0.3640332215298248,
                0.27924079956646236)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.06737020168289859, 0.000377777981665136, (
                0.00033406892345636907, 0.0003126421647792167, 0.0003288218912185416,
                0.0003430738318034533, 0.00037227470958339955)),
            "pols_ptia": (0.005168587357276577, 6.681378469127382e-05, (
                6.681378469127382e-05, 6.252843295584336e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.6485926861029438, 0.010591993185516553, (
                0.010591993185516553, 0.0034047240609559127, 0.002535165374419787,
                0.0018704630964185066, 0.0)),
            "mort_rate": (1.7747378160000005, 0.0158812235, (
                0.004, 0.0056463264, 0.0079702506, 0.0112506591, 0.0158812235)),
            "mort_rate_mth": (0.1486095188036718, 0.0013331673242641395, (
                0.00033406892345636907, 0.00047199476937117196, 0.0006666262752759167,
                0.0009424245137894528, 0.0013331673242641395)),
            "ptia_rate": (0.08832417264, 0.0013416800800000002, (
                0.0008, 0.0011292652800000001, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.007382352547033346, 0.00011222133168474019, (
                6.681378469127382e-05, 9.439895387423441e-05, 0.0, 0.0, 0.0)),
            "lapse_rate": (12.960000000000004, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.117456817184161, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (5.4719999999999995, 0.0486, (
                0.0105, 0.0181, 0.0255, 0.0343, 0.0486)),
            "prem_pp": (109440.0, 972.0, (
                210.0, 362.00000000000006, 509.99999999999994, 686.0, 972.0)),
            "prem_inst_pp": (9120.0, 972.0, (
                210.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (4080000.0, 20000.0, (
                20000.0, 20000.0, 20000.0, 20000.0, 20000.0)),
        },
    },
    13: {"rows": 150, "months": (0, 37, 74, 111, 149),
        "result_cf": {
            "pols_if": (64.82167473083496, 0.6473941575758959, (
                0.6473941575758959, 0.5226943842731997, 0.420769744413296,
                0.3360257165765779, 0.27924079956646236)),
            "premiums": (23478.449319496875, 2065.7583157155095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7632.665777699674, 56.6666972497704, (
                45.83499841459187, 47.93615559991737, 50.023232566552615, 51.80126439011814,
                55.84120643750993)),
            "claims_ptia": (280.7152086444632, 9.824977988791234, (
                9.166999682918377, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1330.8642958925561, 104.07861049431735, (
                1.4037398263806269, 1.2035350350703213, 1.037221301986495,
                0.8884300909456498, 0.7936429830151147)),
            "commissions": (1173.9224659748438, 103.28791578577548, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (14234.204037260182, 1905.0130079714218, (
                -56.40573792389088, -49.139690634987694, -51.06045386853911,
                -52.68969448106379, -56.63484942052504)),
            "liability_cf": (-14234.204037260182, 1905.0130079714218, (
                56.40573792389088, 49.139690634987694, 51.06045386853911, 52.68969448106379,
                56.63484942052504)),
        },
        "result_pols": {
            "pols_if": (64.82167473083496, 0.6473941575758959, (
                0.6473941575758959, 0.5226943842731997, 0.420769744413296,
                0.3360257165765779, 0.27924079956646236)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05088443851799783, 0.000377777981665136, (
                0.00030556665609727916, 0.0003195743706661158, 0.00033348821711035075,
                0.0003453417626007876, 0.00037227470958339955)),
            "pols_ptia": (0.0018714347242964214, 6.549985325860822e-05, (
                6.111333121945584e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.3157697594767219, 0.003327670619780096, (
                0.003327670619780096, 0.0026865803503498026, 0.0021623090605805825,
                0.0017264084750594204, 0.0)),
            "mort_rate": (1.5213496655999998, 0.0158812235, (
                0.0056463264, 0.0073121565, 0.0094694547, 0.0122632184, 0.0158812235)),
            "mort_rate_mth": (0.1274384320169153, 0.0013331673242641395, (
                0.00047199476937117196, 0.0006113981329844975, 0.0007925670073435365,
                0.0010277242055135583, 0.0013331673242641395)),
            "ptia_rate": (0.037646542559999996, 0.0013416800800000002, (
                0.0011292652800000001, 0.0, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.0031481351896820446, 0.00011222133168474019, (
                9.439895387423441e-05, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (8.280000000000001, 0.06, (
                0.06, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (0.7097357707915666, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (4.712999999999999, 0.0486, (
                0.0181, 0.0233, 0.0288, 0.0374, 0.0486)),
            "prem_pp": (706950.0, 7290.0, (
                2715.0, 3495.0, 4320.0, 5610.0, 7290.0)),
            "prem_inst_pp": (57555.0, 7290.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (22500000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    14: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (60.99230520915644, 0.6255418849662953, (
                0.6255418849662953, 0.5107731034041908, 0.41332667626328573,
                0.33189498937674067, 0.27924079956646236)),
            "premiums": (20525.55307626048, 2448.6143616602794, (
                2448.6143616602794, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (7361.549420066425, 56.6666972497704, (
                48.2873564465262, 46.84285827000299, 49.138363029186465, 51.16447714067125,
                55.84120643750993)),
            "claims_ptia": (226.49193711781362, 9.824977988791234, (
                9.657471289305242, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1173.5433039471804, 123.79187517109625, (
                123.79187517109625, 1.1539435598985865, 0.999859297847426,
                0.8613058892467245, 0.7791762815135931)),
            "commissions": (1026.2776538130242, 122.43071808301397, (
                122.43071808301397, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (11763.96841512906, 2266.8776587533516, (
                2266.8776587533516, -47.99680182990158, -50.138222327033894,
                -52.025783029917974, -56.620382719023524)),
            "liability_cf": (-11763.96841512906, 2266.8776587533516, (
                -2266.8776587533516, 47.99680182990158, 50.138222327033894,
                52.025783029917974, 56.620382719023524)),
        },
        "result_pols": {
            "pols_if": (60.99230520915644, 0.6255418849662953, (
                0.6255418849662953, 0.5107731034041908, 0.41332667626328573,
                0.33189498937674067, 0.27924079956646236)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04907699613377617, 0.000377777981665136, (
                0.000321915709643508, 0.00031228572180001996, 0.0003275890868612431,
                0.00034109651427114166, 0.00037227470958339955)),
            "pols_ptia": (0.0015099462474520908, 6.549985325860822e-05, (
                6.438314192870162e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.29608641772818733, 0.0032151832012738153, (
                0.0032151832012738153, 0.0026253065354833694, 0.0021240596048795147,
                0.001705185925432531, 0.0)),
            "mort_rate": (1.4874717072, 0.0158812235, (
                0.0061544958, 0.0073121565, 0.0094694547, 0.0122632184, 0.0158812235)),
            "mort_rate_mth": (0.12460646340068826, 0.0013331673242641395, (
                0.0005146189525915649, 0.0006113981329844975, 0.0007925670073435365,
                0.0010277242055135583, 0.0013331673242641395)),
            "ptia_rate": (0.03087095088, 0.0013416800800000002, (
                0.00123089916, 0.0, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.0025817414664366383, 0.00011222133168474019, (
                0.00010292379051831299, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.92, 0.06, (
                0.06, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (0.6788776938006289, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (4.604399999999999, 0.0486, (
                0.0197, 0.0233, 0.0288, 0.0374, 0.0486)),
            "prem_pp": (563672.0362827162, 3914.389140852196, (
                3914.389140852196, 3914.389140852196, 3914.389140852196, 3914.389140852196,
                3914.389140852196)),
            "prem_inst_pp": (46972.66969022635, 3914.389140852196, (
                3914.389140852196, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (21600000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    15: {"rows": 330, "months": (0, 82, 164, 246, 329),
        "result_cf": {
            "pols_if": (114.41201144076621, 0.7564714049836567, (
                0.7564714049836567, 0.4819093714041822, 0.3060288037729379,
                0.1904342216492075, 0.12050632658848441)),
            "premiums": (27246.93412433366, 103.19863272285095, (
                69.31799641000242, 71.72417811065579, 89.57463086433891, 95.35041477975821,
                101.695289008022)),
            "claims_death": (8511.903209271284, 32.606006648854326, (
                19.56051699513031, 22.795332037268484, 26.49665403119682,
                30.186376229661622, 32.13101939497406)),
            "claims_ptia": (985.5372359170883, 5.653290436450697, (
                3.9121033990260634, 4.559066407453697, 5.299330806239365, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1658.719985019941, 5.610716426547551, (
                5.05948637951169, 4.737366836796596, 5.327330385325265, 5.3796922623368335,
                5.537384838288124)),
            "commissions": (1362.346706216683, 5.159931636142548, (
                3.4658998205001215, 3.5862089055327893, 4.478731543216946,
                4.767520738987911, 5.0847644504011)),
            "net_cf": (16090.77369412535, 64.98190964744907, (
                40.78588963633436, 39.63241282913701, 52.451315641577466, 59.78434628775976,
                64.02688477475982)),
            "liability_cf": (-16090.77369412535, 64.98190964744907, (
                -40.78588963633436, -39.63241282913701, -52.451315641577466,
                -59.78434628775976, -64.02688477475982)),
        },
        "result_pols": {
            "pols_if": (114.41201144076621, 0.7564714049836567, (
                0.7564714049836567, 0.4819093714041822, 0.3060288037729379,
                0.1904342216492075, 0.12050632658848441)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04255951604635641, 0.00016303003324427164, (
                9.780258497565156e-05, 0.00011397666018634241, 0.0001324832701559841,
                0.0001509318811483081, 0.0001606550969748703)),
            "pols_ptia": (0.004927686179585441, 2.8266452182253487e-05, (
                1.9560516995130316e-05, 2.2795332037268483e-05, 2.6496654031196827e-05, 0.0,
                0.0)),
            "pols_lapse": (0.5886385312662066, 0.005237284788449597, (
                0.005237284788449597, 0.002477762660796399, 0.0015730924289215492,
                0.0009786294009586124, 0.0)),
            "mort_rate": (2.0920861728, 0.0158812235, (
                0.0015501314, 0.0028337008, 0.005180116, 0.0094694547, 0.0158812235)),
            "mort_rate_mth": (0.17509439757090295, 0.0013331673242641395, (
                0.00012928788098443, 0.00023651057013944027, 0.0004329111133417422,
                0.0007925670073435365, 0.0013331673242641395)),
            "ptia_rate": (0.151793844, 0.0013416800800000002, (
                0.00031002628000000005, 0.00056674016, 0.0010360232000000001, 0.0, 0.0)),
            "ptia_rate_mth": (0.012679328300479577, 0.00011222133168474019, (
                2.5857576196886004e-05, 4.730211402788806e-05, 8.658222266834846e-05, 0.0,
                0.0)),
            "lapse_rate": (19.200000000000003, 0.08, (
                0.08, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.6461662992985557, 0.006924382628299419, (
                0.006924382628299419, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (6.427199999999999, 0.0486, (
                0.0052, 0.0085, 0.0168, 0.0288, 0.0486)),
            "prem_pp": (1342797.6, 10126.800000000001, (
                1099.6000000000001, 1786.0000000000002, 3512.4, 6008.400000000001,
                10126.800000000001)),
            "prem_inst_pp": (111899.80000000002, 843.9000000000001, (
                91.63333333333334, 148.83333333333334, 292.7, 500.70000000000005,
                843.9000000000001)),
            "benefit_pp": (66000000.0, 200000.0, (
                200000.0, 200000.0, 200000.0, 200000.0, 200000.0)),
        },
    },
    16: {"rows": 270, "months": (0, 67, 134, 201, 269),
        "result_cf": {
            "pols_if": (119.66864812700011, 0.9367397540508258, (
                0.9367397540508258, 0.5889989184765558, 0.403268161186013,
                0.27243553364880896, 0.18852866996133602)),
            "premiums": (7012.2419460328065, 371.91763603605756, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2242.8252290180126, 10.202231269152984, (
                0.05407877758338502, 7.870649384497148, 8.301177548922894,
                9.417969065038774, 10.053610499177255)),
            "claims_ptia": (224.2057196318139, 1.7688819451426894, (
                0.0, 1.5741298768994296, 1.6602355097845791, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (653.8453584055287, 19.238245797107822, (
                1.985098035012382, 1.3902145868042521, 1.0819662802456576,
                0.8144748968101818, 0.6449124792024166)),
            "commissions": (350.61209730164035, 18.59588180180288, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (3891.3656389774515, 342.47715896979673, (
                -2.039176812595767, -10.83499384820083, -11.04337933895313,
                -10.232443961848956, -10.698522978379671)),
            "liability_cf": (-3891.3656389774515, 342.47715896979673, (
                2.039176812595767, 10.83499384820083, 11.04337933895313, 10.232443961848956,
                10.698522978379671)),
        },
        "result_pols": {
            "pols_if": (119.66864812700011, 0.9367397540508258, (
                0.9367397540508258, 0.5889989184765558, 0.403268161186013,
                0.27243553364880896, 0.18852866996133602)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05715143995143644, 0.0002550557817288246, (
                0.00018642711522126663, 0.0001967662346124287, 0.00020752943872307235,
                0.00023544922662596936, 0.0002513402624794314)),
            "pols_ptia": (0.005822883893015475, 4.4222048628567235e-05, (
                3.728542304425333e-05, 3.935324692248574e-05, 4.1505887744614476e-05, 0.0,
                0.0)),
            "pols_lapse": (0.6854881005075172, 0.009923549709309882, (
                0.009923549709309882, 0.0030280146301313866, 0.0020727325357657086,
                0.0013999285270065763, 0.0)),
            "mort_rate": (1.9757514918, 0.0158812235, (
                0.0023850693, 0.004, 0.0061544958, 0.0103217056, 0.0158812235)),
            "mort_rate_mth": (0.16538931393748235, 0.0013331673242641395, (
                0.00019901697821095296, 0.00033406892345636907, 0.0005146189525915649,
                0.0008642383152906996, 0.0013331673242641395)),
            "ptia_rate": (0.1285269078, 0.0013416800800000002, (
                0.00047701386000000007, 0.0008, 0.00123089916, 0.0, 0.0)),
            "ptia_rate_mth": (0.010738311573795458, 0.00011222133168474019, (
                3.98033956421906e-05, 6.681378469127382e-05, 0.00010292379051831299, 0.0,
                0.0)),
            "lapse_rate": (16.560000000000006, 0.12, (
                0.12, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.4241762948634993, 0.010596241035318976, (
                0.010596241035318976, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (6.0527999999999995, 0.0486, (
                0.0074, 0.0105, 0.0197, 0.0314, 0.0486)),
            "prem_pp": (242112.0, 1944.0, (
                296.0, 420.0, 788.0, 1256.0, 1944.0)),
            "prem_inst_pp": (20028.0, 1944.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (10800000.0, 40000.0, (
                40000.0, 40000.0, 40000.0, 40000.0, 40000.0)),
        },
    },
    17: {"rows": 114, "months": (0, 28, 56, 84, 113),
        "result_cf": {
            "pols_if": (43.71584952591353, 0.5257179282012301, (
                0.5257179282012301, 0.4465029021889163, 0.3776017415891335,
                0.31765562602510616, 0.27924079956646236)),
            "premiums": (19085.012571300995, 537.5222152374143, (
                478.50845824875967, 0.0, 0.0, 507.16897251168456, 0.0)),
            "claims_death": (5933.895539358582, 56.6666972497704, (
                48.21344396680653, 48.68198003266203, 53.379170658478465, 53.40389339415514,
                55.84120643750993)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1058.3875476434634, 27.624468448344174, (
                25.068882040157355, 1.016477020527138, 0.9048963972586609,
                26.17203265411005, 0.7510882989750755)),
            "commissions": (954.2506285650497, 26.87611076187072, (
                23.925422912437984, 0.0, 0.0, 25.35844862558423, 0.0)),
            "net_cf": (12092.729484298945, 453.23104953929976, (
                405.22613224179577, -49.69845705318917, -54.284067055737125,
                427.59304646341934, -56.59229473648501)),
            "liability_cf": (-12092.729484298945, 453.23104953929976, (
                -405.22613224179577, 49.69845705318917, 54.284067055737125,
                -427.59304646341934, 56.59229473648501)),
        },
        "result_pols": {
            "pols_if": (43.71584952591353, 0.5257179282012301, (
                0.5257179282012301, 0.4465029021889163, 0.3776017415891335,
                0.31765562602510616, 0.27924079956646236)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.03955930359572389, 0.000377777981665136, (
                0.0003214229597787102, 0.0003245465335510802, 0.00035586113772318975,
                0.0003560259559610343, 0.00037227470958339955)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.2072900997486272, 0.0027021209682517163, (
                0.0027021209682517163, 0.0022947010084172054, 0.0019401804039139484,
                0.0016318759146879025, 0.0)),
            "mort_rate": (1.2892440137999999, 0.0158812235, (
                0.0073121565, 0.0086875731, 0.0112506591, 0.0133669081, 0.0158812235)),
            "mort_rate_mth": (0.10802936727059809, 0.0013331673242641395, (
                0.0006113981329844975, 0.0007268632117731766, 0.0009424245137894528,
                0.0011207922252662872, 0.0013331673242641395)),
            "ptia_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (6.120000000000002, 0.06, (
                0.06, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (0.5245873088459405, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (3.971399999999999, 0.0486, (
                0.0233, 0.0278, 0.0343, 0.0409, 0.0486)),
            "prem_pp": (620222.4, 7587.6, (
                3640.8, 4342.8, 5356.8, 6386.400000000001, 7587.6)),
            "prem_inst_pp": (51685.2, 1896.9, (
                910.2, 0.0, 0.0, 1596.6000000000001, 0.0)),
            "benefit_pp": (17100000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    18: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (0.27924079956646236, 0.27924079956646236, (
                0.27924079956646236,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_death": (55.84120643750993, 55.84120643750993, (
                55.84120643750993,)),
            "claims_ptia": (0.0, 0.0, (
                0.0,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "expenses": (0.6375928722009732, 0.6375928722009732, (
                0.6375928722009732,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-56.47879930971091, 56.47879930971091, (
                -56.47879930971091,)),
            "liability_cf": (56.47879930971091, 56.47879930971091, (
                56.47879930971091,)),
        },
        "result_pols": {
            "pols_if": (0.27924079956646236, 0.27924079956646236, (
                0.27924079956646236,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "pols_death": (0.00037227470958339955, 0.00037227470958339955, (
                0.00037227470958339955,)),
            "pols_ptia": (0.0, 0.0, (
                0.0,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (0.0158812235, 0.0158812235, (
                0.0158812235,)),
            "mort_rate_mth": (0.0013331673242641395, 0.0013331673242641395, (
                0.0013331673242641395,)),
            "ptia_rate": (0.0, 0.0, (
                0.0,)),
            "ptia_rate_mth": (0.0, 0.0, (
                0.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "prem_rate": (0.0486, 0.0486, (
                0.0486,)),
            "prem_pp": (7290.0, 7290.0, (
                7290.0,)),
            "prem_inst_pp": (0.0, 0.0, (
                0.0,)),
            "benefit_pp": (150000.0, 150000.0, (
                150000.0,)),
        },
    },
    19: {"rows": 289, "months": (0, 72, 144, 216, 288),
        "result_cf": {
            "pols_if": (125.50848805483719, 1.0, (
                0.0, 0.6363597384541341, 0.42475678223316515, 0.2790563866613993,
                0.18852866996133602)),
            "premiums": (7308.2419460328065, 371.91763603605756, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2243.162367911941, 10.202231269152984, (
                0.0, 7.154741618965529, 8.019319178759357, 8.84683541025304,
                10.053610499177255)),
            "claims_ptia": (224.2057196318139, 1.7688819451426894, (
                0.0, 1.430948323793106, 1.6038638357518715, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1044.150379621055, 370.560823056078, (
                0.0, 1.5252055509930824, 1.158366735787754, 0.8635115434370682,
                0.6694438213715689)),
            "commissions": (469.0120973016404, 118.4, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (3796.723478867997, 342.4527531024237, (
                0.0, -10.110895493751716, -10.781549750298982, -9.71034695369011,
                -10.723054320548824)),
            "liability_cf": (-3796.723478867997, 342.4527531024237, (
                -0.0, 10.110895493751716, 10.781549750298982, 9.71034695369011,
                10.723054320548824)),
        },
        "result_pols": {
            "pols_if": (125.50848805483719, 1.0, (
                0.0, 0.6363597384541341, 0.42475678223316515, 0.2790563866613993,
                0.18852866996133602)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05831366724711025, 0.0002550557817288246, (
                0.0, 0.00017886854047413823, 0.0002004829794689839, 0.00022117088525632603,
                0.0002513402624794314)),
            "pols_ptia": (0.006055329352150237, 4.4222048628567235e-05, (
                0.0, 3.577370809482765e-05, 4.009659589379679e-05, 0.0, 0.0)),
            "pols_lapse": (0.7473536737018834, 0.010593710437073484, (
                0.0, 0.003271702392686464, 0.002183292277585828, 0.0014340530927008236,
                0.0)),
            "mort_rate": (1.9900619076, 0.0158812235, (
                0.0, 0.00336672, 0.0056463264, 0.0094694547, 0.0158812235)),
            "mort_rate_mth": (0.16658341580674804, 0.0013331673242641395, (
                0.0, 0.00028108085673152666, 0.00047199476937117196, 0.0007925670073435365,
                0.0013331673242641395)),
            "ptia_rate": (0.13138899096, 0.0013416800800000002, (
                0.0, 0.0006733440000000001, 0.0011292652800000001, 0.0, 0.0)),
            "ptia_rate_mth": (0.0109771319476486, 0.00011222133168474019, (
                0.0, 5.621617134630534e-05, 9.439895387423441e-05, 0.0, 0.0)),
            "lapse_rate": (17.28, 0.12, (
                0.0, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.4877537410754131, 0.010596241035318976, (
                0.0, 0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.0)),
            "prem_rate": (6.097199999999999, 0.0486, (
                0.0, 0.0093, 0.0181, 0.0288, 0.0486)),
            "prem_pp": (243888.0, 1944.0, (
                0.0, 371.99999999999994, 724.0000000000001, 1152.0, 1944.0)),
            "prem_inst_pp": (20324.0, 1944.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (11040000.0, 40000.0, (
                0.0, 40000.0, 40000.0, 40000.0, 40000.0)),
        },
    },
    20: {"rows": 138, "months": (0, 34, 68, 102, 137),
        "result_cf": {
            "pols_if": (57.292663214746916, 0.6042416418250397, (
                0.6042416418250397, 0.4961434354726579, 0.40595702645652176,
                0.329848706937037, 0.27924079956646236)),
            "premiums": (23881.23801759961, 2280.7641004322586, (
                0.0, 0.0, 0.0, 2234.2420011512368, 0.0)),
            "claims_death": (7075.963536847406, 56.6666972497704, (
                46.64313012423141, 49.611337558760255, 52.62654249378095, 55.45377993737537,
                55.84120643750993)),
            "claims_ptia": (169.37476047400986, 9.824977988791234, (
                9.328626024846283, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1332.0356786604898, 114.81450702405103, (
                1.3148085099512439, 1.1250022339457464, 0.9863960421496148,
                112.57270036207056, 0.7791762815135931)),
            "commissions": (1194.0619008799808, 114.03820502161294, (
                0.0, 0.0, 0.0, 111.71210005756184, 0.0)),
            "net_cf": (15303.864041617704, 2109.282896158437, (
                -57.28656465902893, -50.736339792706, -53.61293853593057, 2066.215520851791,
                -56.620382719023524)),
            "liability_cf": (-15303.864041617704, 2109.282896158437, (
                57.28656465902893, 50.736339792706, 53.61293853593057, -2066.215520851791,
                56.620382719023524)),
        },
        "result_pols": {
            "pols_if": (57.292663214746916, 0.6042416418250397, (
                0.6042416418250397, 0.4961434354726579, 0.40595702645652176,
                0.329848706937037, 0.27924079956646236)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04717309024564938, 0.000377777981665136, (
                0.00031095420082820943, 0.00033074225039173504, 0.00035084361662520634,
                0.00036969186624916914, 0.00037227470958339955)),
            "pols_ptia": (0.0011291650698267322, 6.549985325860822e-05, (
                6.219084016564189e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.2770708616526841, 0.0031057034276939814, (
                0.0031057034276939814, 0.0025499710434228086, 0.0020860378030123122,
                0.0016945148023254477, 0.0)),
            "mort_rate": (1.4505447324, 0.0158812235, (
                0.0061544958, 0.0079702506, 0.0103217056, 0.0133669081, 0.0158812235)),
            "mort_rate_mth": (0.12151874968513887, 0.0013331673242641395, (
                0.0005146189525915649, 0.0006666262752759167, 0.0008642383152906996,
                0.0011207922252662872, 0.0013331673242641395)),
            "ptia_rate": (0.02348555592, 0.0013416800800000002, (
                0.00123089916, 0.0, 0.0, 0.0, 0.0)),
            "ptia_rate_mth": (0.00196419872332676, 0.00011222133168474019, (
                0.00010292379051831299, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate": (7.56, 0.06, (
                0.06, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (0.6480196168096912, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (4.95312729931584, 0.053658327035519995, (
                0.021750391823039998, 0.028154060481599998, 0.03466813722048,
                0.045156904850879996, 0.053658327035519995)),
            "prem_pp": (742969.094897376, 8048.7490553279995, (
                3262.558773456, 4223.1090722399995, 5200.2205830719995, 6773.535727631999,
                8048.7490553279995)),
            "prem_inst_pp": (60282.81185471999, 8048.7490553279995, (
                0.0, 0.0, 0.0, 6773.535727631999, 0.0)),
            "benefit_pp": (20700000.0, 150000.0, (
                150000.0, 150000.0, 150000.0, 150000.0, 150000.0)),
        },
    },
    21: {"rows": 348, "months": (0, 86, 173, 260, 347),
        "result_cf": {
            "pols_if": (96.20182099363629, 0.6032422801038004, (
                0.6032422801038004, 0.3845305209006092, 0.24237989839216903,
                0.15107443489708877, 0.09759159602021353)),
            "premiums": (12526.96886010371, 297.7788186330989, (
                145.97413533747402, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3557.980623132381, 13.791629569873994, (
                7.552158150799892, 8.802672884664165, 10.14806748126469, 11.573411134092195,
                13.68982358328444)),
            "claims_ptia": (711.5961246264761, 2.7583259139747986, (
                1.5104316301599785, 1.7605345769328336, 2.0296134962529377,
                2.3146822268184395, 2.7379647166568883)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (874.9241318594386, 15.255481075270533, (
                8.560899070958529, 0.9265560455857952, 0.6735881263402688,
                0.4853712651767863, 0.36383444587650426)),
            "commissions": (626.3484430051856, 14.888940931654947, (
                7.298706766873702, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (7382.467980485415, 265.97338207397956, (
                128.35064648555561, -11.489763507182793, -12.851269103857897,
                -14.37346462608742, -16.79162274581783)),
            "liability_cf": (-7382.467980485415, 265.97338207397956, (
                -128.35064648555561, 11.489763507182793, 12.851269103857897,
                14.37346462608742, 16.79162274581783)),
        },
        "result_pols": {
            "pols_if": (96.20182099363629, 0.6032422801038004, (
                0.6032422801038004, 0.3845305209006092, 0.24237989839216903,
                0.15107443489708877, 0.09759159602021353)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.014231922492529522, 5.5166518279495974e-05, (
                3.0208632603199567e-05, 3.5210691538656664e-05, 4.059226992505876e-05,
                4.629364453636878e-05, 5.475929433313776e-05)),
            "pols_ptia": (0.002846384498505905, 1.1033303655899195e-05, (
                6.041726520639914e-06, 7.042138307731334e-06, 8.118453985011751e-06,
                9.258728907273758e-06, 1.0951858866627553e-05)),
            "pols_lapse": (0.488638088245753, 0.0031022963512098455, (
                0.0031022963512098455, 0.001977428096373314, 0.0012463124077287504,
                0.0007766920506666689, 0.0)),
            "mort_rate": (0.8948572859999999, 0.0067084004, (
                0.0006007268, 0.0010981522, 0.0020074651, 0.0036697248, 0.0067084004)),
            "mort_rate_mth": (0.07472728446891619, 0.0005611066584237009, (
                5.007711428648791e-05, 9.15680020826167e-05, 0.00016747374759346068,
                0.00030642937415522226, 0.0005611066584237009)),
            "ptia_rate": (0.17897145720000002, 0.0013416800800000002, (
                0.00012014536000000002, 0.00021963044000000004, 0.00040149302000000003,
                0.00073394496, 0.0013416800800000002)),
            "ptia_rate_mth": (0.014945456893783241, 0.00011222133168474019, (
                1.0015422857297583e-05, 1.8313600416523343e-05, 3.3494749518692135e-05,
                6.128587483104446e-05, 0.00011222133168474019)),
            "lapse_rate": (20.160000000000004, 0.06, (
                0.06, 0.06, 0.06, 0.06, 0.0)),
            "lapse_rate_mth": (1.72805231149251, 0.005143012831822946, (
                0.005143012831822946, 0.005143012831822946, 0.005143012831822946,
                0.005143012831822946, 0.0)),
            "prem_rate": (3.0300393563020807, 0.023627329188479998, (
                0.0018769373654399998, 0.00397469089152, 0.00706611714048, 0.01093039995168,
                0.023627329188479998)),
            "prem_pp": (777491.5850524078, 6057.503104547999, (
                483.9651998939999, 1021.5145409519998, 1813.692517248, 2803.914987618,
                6057.503104547999)),
            "prem_inst_pp": (64790.965421033994, 3028.7515522739996, (
                241.98259994699995, 0.0, 0.0, 0.0, 0.0)),
            "benefit_pp": (87000000.0, 250000.0, (
                250000.0, 250000.0, 250000.0, 250000.0, 250000.0)),
        },
    },
}
# END generated fingerprint: TD_FR_SEC


# ---------------------------------------------------------------------------
# Compiled (FRLIB-SEC-PLAN.md §6.1, *C*, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_fr CI job, which sets FRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_fr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is TD's
# own: the comparison on the splice grid, at the contract's longest covers, where the caps
# bind and on keys written as floats; the labels; the refusals; the deepest calls on a
# 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _td_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, in every month of the frame and the month after it, the count at AFT_DECR, which
# no cell reads, among them (UKLIB-SEC-PLAN.md, M15).
# test_the_c4_comparisons_ask_every_code_on_every_row, which needs no compiler, holds it to
# the codes each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (fr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _td_c4_also, the spec's c4_also,
# asks in every month of every row.  What each takes is derived in modelx, row by row, and
# this must name exactly that (test_the_c4_comparisons_ask_every_code_on_every_row).
CODED = _TD_CODED


def _coded_cells(proj):
    """``{cell: its parameters}`` for every cell of ``proj`` that takes a code: each of a
    month and one more parameter, a timing or a kind, read from the space, so that such a
    cell added later, under whatever name, is held with the others."""
    return {name: tuple(cells.parameters) for name, cells in proj.cells.items()
            if len(cells.parameters) == 2 and cells.parameters[0] == "t"}


def _inner_width():
    """The one inner width ``spec_sec.py`` gives the caches of ``t`` and a code."""
    (width,) = {size[1] for key, size in _sizes().items()
                if isinstance(size, tuple) and key[0] == "t"}
    return width


def _codes_taken(proj, width):
    """``({cell: codes}, lines)``: the codes each cell of :func:`_coded_cells` takes on
    point ``proj``, in modelx, and a line for each other raise.

    Each such cell is asked every code of the caches' inner width, ``width``, and the one
    past it, in the point's first month on the books, and the codes it takes are those it
    does not refuse by its parameter's name, ``invalid timing`` or ``invalid kind``.  A
    refused call caches nothing.
    """
    taken, lines, t = {}, [], proj.t_entry()
    for cell, parameters in sorted(_coded_cells(proj).items()):
        taken[cell] = set()
        for code in range(width + 1):
            try:
                proj.cells[cell](t, code)
            except Exception as err:            # a code the cell does not take
                if _raised(err) != f"ValueError: invalid {parameters[-1]}":
                    lines.append(f"{cell}{(t, code)} raised {_raised(err)}")
                continue
            taken[cell].add(code)
    return taken, lines


class _Asked:
    """A stand-in for a point, which records what :func:`_td_c4_also` asks of each cell of
    a code, the arguments of each call, over the point's frame; its References are the
    point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name) for name in _coded_cells(proj)}

    def _cell(self, name):
        return lambda *args: self.asked.setdefault(name, set()).add(args)

    def proj_len(self):
        return self.months


def test_the_c4_comparisons_ask_every_code_on_every_row(spliced):
    """C4's ``also`` asks every code its cells take, in every month of every row.

    Nothing in a comparison shows what it leaves out: dropped from :func:`_td_c4_also`, a
    code is simply not compared.  So the cells of a code are read from the model, each of a
    month and one more parameter, a timing or a kind (:func:`_coded_cells`); and what each
    takes is derived in modelx, not read from :data:`CODED`: on a fresh read of the
    committed model, and on every row of the splice grid this run selects, the twins, the
    rows restated in force and the future rows among them, each such cell is asked every
    code in the caches' one inner width, 0 to 3, and the 4 past it, in the row's first
    month on the books, and the codes it takes are those it does not refuse, ``invalid
    timing`` or ``invalid kind`` (:func:`_codes_taken`): the count's four timings, and the
    claims' three kinds and their total, ``ALL``.  :data:`CODED` must name exactly the codes
    each takes, by the model's own References, row by row, and each be inside the width.
    Then :func:`_td_c4_also` is run on a stand-in of each of those rows (:class:`_Asked`),
    one at a time: it must ask each cell of a code at every code the cell takes on the row,
    in every month of the frame and the month after it, and no other, so that a code left
    out on one kind of row fails here, where a union over the rows would pass it.  And it
    must be the spec's ``c4_also``, which the conventions' C4 on the committed points passes
    (``fr_sec_support.spec_c4_also``).  Needs no compiler.
    """
    width, found, rows = _inner_width(), [], 0
    fresh = mx.read_model(model_path(SEC), name=_name("codes"))
    try:
        for name, model in (("committed", fresh), ("spliced", spliced[1])):
            for key, label in zip(point_keys(model), model.Data.model_point_table().index):
                p = projection(model, key)
                where = f"{name} row {label}"
                taken, lines = _codes_taken(p, width)
                found += [f"{where}: {line}" for line in lines]
                named = {cell: {_code(p, n) for n in names}
                         for cell, names in CODED.items()}
                if named != taken or any(code >= width for codes_ in taken.values()
                                         for code in codes_):
                    found.append(f"{where}: the cells of a code take {taken} in modelx, "
                                 f"CODED names {named}, inside a width of {width}")
                stand_in = _Asked(p)
                _td_c4_also(stand_in)
                months = range(p.proj_len() + 1)
                want = {cell: {(t, code) for t in months for code in codes_}
                        for cell, codes_ in taken.items()}
                if stand_in.asked != want:
                    apart = {cell: sorted(stand_in.asked.get(cell, set())
                                          ^ want.get(cell, set()))[:4]
                             for cell in {*want, *stand_in.asked}
                             if stand_in.asked.get(cell) != want.get(cell)}
                    found.append(f"{where}: asked or missed {apart}")
                rows += 1
                _release(model, key)
    finally:
        _close(fresh)
    assert rows > len(_committed()) and not found, (rows, found[:10])
    assert SPEC.c4_also is _td_c4_also, SPEC.c4_also


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A splice row runs at most 420 months, half the 840 of
# jplib's Term's, whose twenty rows a chunk this keeps.
C4_CHUNK = 20


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(spliced,
                                                                             sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the others
    return (sample_sec.py).  What the compiled model computes on them is held here: the
    splice grid's rows, S's points and its variants as twins, restated in force at T2's
    months and issued later, under the splice's References, every switch that ships off on
    (:data:`SPLICED_REFS`), and on its tables, a second card and a schedule that steps down
    and ends inside a frame (:data:`SPLICED_TABLES`).  The grid is the one this run's
    ``spliced`` selects, the core by default and the full grid under ``FRLIB_SEC_FULL=1``,
    and the test carries no ``sec_full`` mark, since a skipped compile test fails the
    cython_fr job.  The grid's SEC table goes beside the build :data:`C4_CHUNK` rows at a
    time, modelx sweeps every point fully, and the compiled model must agree at every
    argument modelx caches, identically on x86-64 and to 1e-12 relative elsewhere, with
    every raise and every ``Data`` array (``fr_sec_support.compiled_mismatches``).
    """
    build = sec_build(SEC)
    table = pd.read_csv(spliced[1].Data.input_dir() / TABLE, index_col="point_id")
    assert len(table) > len(_committed()), len(table)
    found = []
    for start in range(0, len(table), C4_CHUNK):
        case = compiled_case(build, tmp_path / f"chunk{start}", edits=SPLICED_TABLES,
                             model_points=table.iloc[start:start + C4_CHUNK])
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs=SPLICED_REFS, also=_td_c4_also)]
    assert not found, _mismatch_lines(found)


# The contract's longest covers (product-spec.md, held by proj_len()): S point 1, revisable,
# and S point 2, constante, whose level is struck by an equivalence over all 57 policy
# years, each issued at 18 with cover to 75, under the label each is given here, and with a
# window as long as cover, which keeps the cotisations collected read in every month.
EXTREMES = {21: 1, 22: 2}


def _contract_extremes(tmp_path):
    """The rows at the contract's longest covers, built by the generator.

    Each of :data:`EXTREMES` in a copy of S's table, read with :data:`SWITCHED_ON` set, its
    twin issued at the valuation date, the same issued ``future_horizon_mth``, 120 months,
    after it, and the same restated in force in its last covered month, 683, opened with S's
    state there; so ``t`` reaches 804, the month after the longest frame, and the policy
    year ``y`` 56, the furthest ``spec_sec.py`` sizes for.  S's tables serve: the mortality
    table and the card run from 18 to 74, and the schedule over 57 years.
    """
    s_table = _s_table()
    table = pd.concat([
        s_table.loc[[base]].assign(
            issue_age=YOUNGEST, cover_end_age=OLDEST, waiting_period_y=OLDEST - YOUNGEST,
            policy_id=f"TD-70{label:04d}").set_axis([label]).rename_axis("point_id")
        for label, base in EXTREMES.items()])
    s = _set_refs(mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=table),
                                name=_name("extremes_s")), SWITCHED_ON)
    try:
        spec = dataclasses.replace(SPEC, derived=tuple((p, LONGEST - 1) for p in EXTREMES),
                                   future=tuple((p, 120) for p in EXTREMES),
                                   derived_refs={})
        return build_sec_table(spec, s)[0]
    finally:
        _close(s)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_longest_covers(sec_build,
                                                                                tmp_path):
    """C4 where the caches end: the contract's longest covers, every cell compiled.

    The rows of :func:`_contract_extremes`, each premium form issued at 18 with cover to 75,
    now and 120 months on, and in force in its last month, with every switch that ships off
    on (:data:`SWITCHED_ON`), read every cache as far as ``spec_sec.py`` sizes it for, which
    is asserted on modelx's own caches first: ``t`` to the size's last, 804, the month after
    the 804-month frame, in the count and the claims, every timing and kind among them; and
    ``y`` to its last, 56, in each of the seven cells of a policy year; and nothing below 0.
    modelx sweeps every row fully, and the compiled model must agree everywhere.  A cache
    one too small for the contract raises ``IndexError`` compiled where modelx reads on, and
    fails here, though the spec check passes it, which holds the caches to the spec and not
    the spec to the contract; and the committed points, whose longest frame is 420 months
    and whose latest policy year is 35, see neither.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "extremes",
                           model_points=_contract_extremes(tmp_path / "s"))
    model = _set_refs(mx.read_model(folder, name=_name("extremes")), SWITCHED_ON)
    try:
        frames, reach = [], {}
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _td_c4_also(p)
            frames.append(p.proj_len())
            for name, cells in p.cells.items():
                if cells.parameters:
                    reach.setdefault(tuple(cells.parameters), {}).setdefault(
                        name, set()).update(args[0] for args in _cached_args(cells))
        assert sorted(frames) == [1, 1, LONGEST, LONGEST, LONGEST + 120, LONGEST + 120]
        assert set(reach) == set(_sizes()) - {"t", "y"} | {("t",), ("y",)}, set(reach)
        for parameters, cells in reach.items():
            size = _sizes()[parameters if len(parameters) > 1 else parameters[0]]
            last = (size[0] if isinstance(size, tuple) else size) - 1
            assert {(min(args), max(args)) for args in cells.values()} == {(0, last)}, (
                parameters, {name: (min(args), max(args)) for name, args in cells.items()})
    finally:
        _close(model)
    found = compiled_mismatches(build, folder, refs=SWITCHED_ON, also=_td_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
@pytest.mark.parametrize("cap", CAPS)
def test_the_compiled_model_computes_what_modelx_computes_where_a_cap_binds(sec_build,
                                                                            tmp_path, cap):
    """C4 where ``mort_rate`` caps the annual rate at 1, and where ``lapse_rate`` does:
    compiled, every cell is modelx's.

    The rows of the two caps' tests (:data:`CAPS`), S point 1's twin and its rows restated
    in force about the capped months, built by the generator from S on the cap's tables and
    under its References, go beside the build with those tables.  The cap must bind on some
    month of each row in modelx, the rate being exactly 1.0 there, which is asserted first;
    then modelx sweeps them fully, and the compiled model must agree at every argument
    modelx caches, identically on x86-64 and to 1e-12 relative elsewhere.  No other compiled
    test reaches the side of ``min(..., 1.0)`` that returns the bound, where the monthly
    rate is exactly 1 and every policy in force leaves.
    """
    build = sec_build(SEC)
    edits, refs, months, rate = CAPS[cap]
    s, rows = _capped(tmp_path / "s", cap)
    _close(s)
    rows = rows[(rows["row_kind"] == "derived") | (rows["source_policy_id"] == "TD-000001")]
    folder = compiled_case(build, tmp_path / "capped", model_points=rows, edits=edits)
    model = _set_refs(mx.read_model(folder, name=_name("capped")), refs)
    try:
        points = [projection(model, key) for key in point_keys(model)]
        assert len(points) == len(months) + 1
        assert all(any(p.cells[rate](t) == 1.0 for t in range(p.proj_len()))
                   for p in points), cap
    finally:
        _close(model)
    found = compiled_mismatches(build, folder, refs=refs, also=_td_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the ages, the window and the capital.  And the assumption tables'
# keys and the number of instalments.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "cover_end_age", "ptia_end_age",
                 "waiting_period_y", "sum_assured")
FLOAT_KEYS = {MORT: lambda t: t.assign(age=t["age"].astype(float)),
              CARD: lambda t: t.assign(age=t["age"].astype(float)),
              LAPSE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              SCHEDULE: lambda t: t.assign(policy_year=t["policy_year"].astype(float)),
              FREQ: lambda t: t.assign(instalments=t["instalments"].astype(float))}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 58.0 as 58, as modelx does.

    The committed table with its labels written ``1.0`` to ``21.0`` and its whole numbers as
    floats (:data:`FLOAT_COLUMNS`), and the five assumption tables' keys as floats
    (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in seconds, modelx's
    ``Data`` on the floats is held to its ``Data`` on the same rows as written: every array
    of the same dtype and values, and every check of the same type, so that a key read as a
    float fails here, naming its cell, and not in the compiled sweep.  Then modelx sweeps
    every point, and the compiled model must agree everywhere, every ``Data`` array
    included, in dtype and shape.
    """
    build = sec_build(SEC)
    rows = _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows), name=_name("ints"))
    floats = rows.assign(**{c: rows[c].astype(float) for c in FLOAT_COLUMNS})
    floats.index = pd.Index(rows.index.astype(float), name="point_id")
    folder = compiled_case(build, tmp_path / "floats", model_points=floats,
                           edits=FLOAT_KEYS)
    written = pd.read_csv(folder.parent / TABLE)
    assert all(written[c].dtype == float for c in ("point_id", *FLOAT_COLUMNS))
    model = mx.read_model(folder, name=_name("floats"))
    try:
        apart, compared = [], 0
        for name, cells in as_written.Data.cells.items():
            if cells.parameters or name in READERS:
                continue
            want, got = cells(), model.Data.cells[name]()
            compared += 1
            if isinstance(want, np.ndarray):
                if not (isinstance(got, np.ndarray) and got.dtype == want.dtype
                        and np.array_equal(got, want, equal_nan=want.dtype.kind == "f")):
                    apart.append(f"{name}: {getattr(got, 'dtype', type(got))}")
            elif type(got) is not type(want) or got != want:
                apart.append(f"{name}: {got!r}, not {want!r}")
        assert not apart and compared == len(_vectors()), (compared, apart)
    finally:
        _close(model)
        _close(as_written)
    found = compiled_mismatches(build, folder, also=_td_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_arrays_of_ages_are_held_from_their_first_age(sec_build, tmp_path):
    """Compiled, the arrays of ages asked directly on the two tables moved whole by
    ``2**40`` are modelx's, the shipped tables' arrays, and each first and last age the
    shipped one moved, where an array padded from age 0 would raise ``MemoryError``
    (:func:`test_each_array_of_ages_is_held_from_its_first_age`): all read in a child, each
    space's class from an extension module.  Modelx's are read from the shipped model read
    afresh, no point swept, and closed: ``sec_model`` would sweep the committed model for
    them and hold it to the module's end.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved tables, asked in the same child, are modelx's, read from the
    moved tables afresh and closed: ``proj_len`` the same frame, and ``result_cf`` the
    mortality reader's refusal, in modelx's words.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits=MOVED)
    ages = ("mort_age_first", "mort_age_last", "card_age_first", "card_age_last")
    arrays = ("mort_table_array", "premium_rate_table_array")
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                        "data": [*ages, *arrays]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    assert all(did == "ok" for did, _ in got["data"].values()), got["data"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_ages"))
    try:
        for name in ages:
            np.testing.assert_array_equal(
                got["data"][name][1], np.add(model.Data.cells[name](), MOVED_AGES))
        for name in arrays:
            np.testing.assert_array_equal(got["data"][name][1], model.Data.cells[name]())
    finally:
        _close(model)
    moved = mx.read_model(folder, name=_name("moved_ages"))
    try:
        p = projection(moved, point_keys(moved)[0])
        want = [_did(p.proj_len), _did(p.result_cf)]
    finally:
        _close(moved)
    assert want == [("ok", COVER[1]), ("raised", "ValueError: point_id 1: mort_table.csv "
                                                 "has no rate at attained age 58")], want
    assert got["values"][0] == want, got["values"]


@pytest.mark.cython
def test_the_compiled_model_returns_each_label_as_modelx_does(sec_build, tmp_path):
    """The labels, compiled, are modelx's: the value of each one's column, text or not.

    The nine labels are reporting cells, which no projection cell calls, so C4's sweep
    compares them only as cells without parameters, on tables where each is text.  Four
    refuse what is not one of their column's codes, as ``Data`` does, and compile to
    ``str``; five hand back a key, a name or a date as the table holds it, which a numeric
    column reads as a number and a blank as NaN, where an accessor typed ``str`` would
    raise ``TypeError`` compiled, and are declared Python objects (sample_sec.py).  So each
    is called on every point of the committed table, of each of :data:`LABELLED`'s, and of
    the committed table without the two columns ``Data`` does not ask for, whose labels
    raise ``KeyError`` there, in modelx and compiled (``fr_sec_support.label_mismatches``),
    and must be the same value of the same kind, or the same raise, in both; that modelx's
    is ``TD_FR_S``'s own is
    :func:`test_each_label_is_s_value_of_its_column_on_any_table_data_accepts`'s and
    :func:`test_a_column_a_label_alone_reads_is_not_asked_for`'s.
    """
    build = sec_build(SEC)
    committed, kinds = _committed(), {}
    cases = {"committed": (committed, {}),
             "unlabelled": (committed.drop(columns=list(LABEL_COLUMNS)), {}),
             **{case: (committed.assign(**columns), edits)
                for case, (columns, edits) in LABELLED.items()}}
    for case, (table, edits) in cases.items():
        folder = compiled_case(build, tmp_path / case.replace(" ", "_"), edits=edits,
                               model_points=table)
        want, found = label_mismatches(build, folder, LABELS)
        assert not found, (case, found)
        assert {label: said for point in want.values() for label, (did, said) in
                point.items() if did == "raised"} == {
            label: f"KeyError: '{label}'" for label in LABEL_COLUMNS
            if label not in table}, case
        kinds[case] = {label for point in want.values() for label, (did, value) in
                       point.items() if did == "ok" and not isinstance(value, str)}
    assert kinds == {"committed": set(), "unlabelled": set(), **dict.fromkeys(LABELLED, {
        "policy_id", "prem_freq", "premium_rate_id", "benefit_schedule_id",
        "issue_date"})}, kinds


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the six files by absolute path.  A refusal names a file by its Reference, so the
# child's names the path, and the test writes each path as the file's name (_named), as
# modelx, reading the files by name, writes it.  Each case's model is collected once it is
# done, with what its points hold.
REFUSALS_CHILD = '''\
import gc, pickle, sys
case_root, package, job_path, result_path = sys.argv[1:5]
sys.path.insert(0, case_root)
import importlib
module = importlib.import_module(package + "._mx_model")
with open(job_path, "rb") as f:
    cases = pickle.load(f)
gc.collect()
gc.freeze()


def did(call):
    try:
        value = call()
    except Exception as err:
        return ("raised", f"{type(err).__name__}: {err}")
    return ("ok", value)


results = []
for files, refs, calls, data in cases:
    model = getattr(module, "_c_" + module.mx_model._name)()
    for ref, path in files.items():
        setattr(model.Data, ref, path)
    for ref, value in refs.items():
        if ref.startswith("Data."):
            setattr(model.Data, ref[len("Data."):], value)
        else:
            setattr(model.Projection, ref, value)
    values = [did(lambda: getattr(model.Projection[idx], cell)(*args))
              for idx, cell, args in calls]
    read = [did(lambda: getattr(model.Data, name)()) for name in data]
    results.append((values, read))
    del model
    gc.collect()
with open(result_path, "wb") as f:
    pickle.dump(results, f)
'''

# The files a case holds its own copy of, by the Data Reference that names each.
CASE_FILES = {"model_point_file": TABLE, **{ref: file for file, ref in FILE_REFS.items()}}


def _named(outcome, files):
    """A compiled outcome with each of a case's ``files``, ``{Reference: absolute path}``,
    written as the file's name in its message, as modelx's ``Data`` names it."""
    if outcome[0] != "raised":
        return outcome
    text = outcome[1]
    for path in files.values():
        text = text.replace(path, pathlib.Path(path).name)
    return ("raised", text)


# The int References the compiled model holds as C long long s, and so the values of them
# the refusal test cannot set compiled: one that is not whole is truncated as it is set,
# 57.5 to 57, and a NaN, an infinity or a number past the C type cannot be set at all, which
# raises as it is set.  The Projection and Data docstrings and model-sec.md say to set each
# whole; the refusal test holds what the compiled model does with each such value (UNHELD),
# and compares every other case.
INT_REFERENCES = ("issue_age_min", "issue_age_max", "cover_end_age_max",
                  "Data.future_horizon_mth")


def _set_reference(model, ref, value):
    """Set ``ref`` on ``model``'s ``Projection``, or, named ``"Data.<name>"``, on its
    ``Data``, as the compiled refusals' child sets it."""
    if ref.startswith("Data."):
        setattr(model.Data, ref[len("Data."):], value)
    else:
        setattr(model.Projection, ref, value)


def _held_compiled(refs):
    """Whether the compiled model holds every Reference of ``refs`` as set: a value of an
    int Reference (:data:`INT_REFERENCES`) that is a whole number a C ``long long``
    holds."""
    return all(ref not in INT_REFERENCES
               or (math.isfinite(value) and value == int(value) and abs(value) < 2 ** 63)
               for ref, value in refs.items())


# Projection's idx past the extract's last row, 21, and -1, beside the last row, 20, as
# (position, cell, arguments): past the last row the first read of a vector raises
# IndexError in both engines, each in its own words, and -1 reads every vector at its last
# element in both, so it is the last point, under that point's own point_id.
IDX_CASE = "an idx past the table and one before it"
IDX_EDGES = [(21, "point_id", ()), (21, "result_cf", ()), (-1, "point_id", ()),
             (-1, "proj_len", ()), (-1, "net_cf", (0,)), (20, "point_id", ()),
             (20, "proj_len", ()), (20, "net_cf", (0,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first point, issued at 58:
# a month either side of the t cache; a timing and a kind past their codes; and a policy
# year either side of the y cache, whose rate no table holds and whose discount factor
# modelx computes.  modelx answers a month outside cover with zero and refuses a code it
# does not take.  None is a number a projection reads.
COMPILED_ONLY = [
    ("net_cf", (805,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("pols_if_at", (0, 4), ("raised", "ValueError: invalid timing")),
    ("pols_if_at", (805, 0), ("ok", 0.0)),
    ("claims", (0, 4), ("raised", "ValueError: invalid kind")),
    ("disc_factor", (57,), None), ("disc_factor", (-1,), None),
    ("prem_rate_py", (57,), ("raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: "
                                       f"premium_rate_table.csv has no rate at attained "
                                       f"age 115 on the card s3_2019")),
]

# Calls with a number that is not whole, which the compiled model cuts to a whole one,
# toward 0, as it is passed, each beside the call it makes of it, as (position, cell,
# arguments): a month, on which modelx raises IndexError or answers for no month; a kind,
# which it refuses; a policy year, whose discount factor it computes; and a position, on
# which it raises IndexError.
CUT = [((0, "net_cf", (1.5,)), (0, "net_cf", (1,))),
       ((0, "net_cf", (-0.5,)), (0, "net_cf", (0,))),
       ((0, "claims", (0, 1.5)), (0, "claims", (0, 1))),
       ((0, "disc_factor", (1.5,)), (0, "disc_factor", (1,))),
       ((1.5, "point_id", ()), (1, "point_id", ()))]


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table, the
    edits, the References, [(position, cell, arguments)], the Data cells to read).

    Each table is an extract, labelled otherwise than by position (:data:`EXTRACT_LABELS`),
    so that a refusal naming a point by ``idx + 1`` names another; a case that edits the
    committed table edits it first, by its own labels, and is then relabelled.  A position,
    not a label, since a table ``Data`` refuses has no keys to give: each is the row's place
    in the table written, ``Projection``'s ``idx``, which the test indexes ``Projection`` by
    in modelx too.  A case that sets an int Reference to a value the compiled model cannot
    hold as set is left out (:func:`_held_compiled`), and held by itself instead
    (:data:`UNHELD`).
    """
    committed = _committed()
    relabel = dict(zip(committed.index, EXTRACT_LABELS))

    def extract(edit=None):
        table = edit(committed) if edit is not None else committed
        return table.rename(index=relabel)

    def at(point):
        return list(committed.index).index(point)

    first, in_force, last, future = (at(_label(committed, *row)) for row in (
        ("twin", 1, 0), ("derived", 1, 54), ("derived", 1, 203), ("future", 9, -13)))
    cases = []
    for case, edit, _ in MALFORMED:
        cases.append((case, extract(edit), {}, {}, [(first, "result_cf", ())],
                      ("model_point_table",)))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, extract(), {file: edit}, {}, [(first, "result_cf", ())],
                      (cell,)))
    for case, refs, point, message, report in DOMAINS:
        if not _held_compiled(refs) or message is report is None:
            continue
        calls = [(at(point), "result_cf", ())]
        if message is not None:
            calls += [(idx, "result_pols", ()) for idx in (in_force, future)]
            calls += [(at(point), check, ()) for check in CHECKS
                      if case.startswith("roll_fwd_tol")]
        elif case.split("=")[0] not in CASH_ALONE:
            calls.append((at(point), "result_pols", ()))
        cases.append((case, extract(), {}, refs, calls, ()))
    for case, edit, refs, point, *_ in NOT_ISSUED:
        cases.append((case, extract(edit), {}, refs,
                      [(at(point), cell, ()) for cell in ("result_cf", "proj_len")], ()))
    label = _label(committed, "derived", 1, 203)
    for month, before in ((204, _BLANK), (205, 6690.0)):
        cases.append((f"past its cover at {month}", extract(_then(
            _set("duration_mth", [label], month),
            _set("prem_pp_prev_init", [label], before))), {}, {},
            [(last, "result_cf", ()), (last, "proj_len", ())], ()))
    for case, edits, refs, _, label, month, _ in PAST_ONE:
        cases.append((case, extract(), edits, refs, [
            (at(label), "decr_rate", (month,)), (at(label), "result_cf", ()),
            (at(label), "check_pols_roll_fwd", ())], ()))
    for case, edits, refs in SHOCKS_PAST:
        cases.append((case, extract(_SMALL_BEFORE), edits, refs, [
            (in_force, "lapse_rate", (0,)), (in_force, "result_cf", ())], ()))
    for case, columns, edits, refs, month, *_ in NOT_FINITE:
        cases.append((case, extract(_restate(1, columns)), edits, refs, [
            (first, "net_cf", (month,)), (first, "liability_cf", (month,)),
            (first, "result_cf", ()), (first, "result_cf_annual", ())], ()))
    young = at(10)
    for case, edit, edits, calls in (
            ("a mortality table that ends at 73", None, {MORT: _dropped(_at("age", 74))},
             [(first, "mort_rate_base", (192,)), (first, "result_cf", ()),
              (last, "mort_rate_base", (0,)), (last, "result_cf", ())]),
            ("a card that ends at 73", None, {CARD: _dropped(_at("age", 74))},
             [(first, "prem_rate", (192,)), (first, "result_cf", ()),
              (last, "prem_rate", (0,))]),
            ("a mortality table from 31", None,
             {MORT: _dropped(lambda t: t["age"] < 31)},
             [(young, "mort_rate_base_py", (0,)), (young, "result_cf", ())]),
            ("ages past both tables", None, {},
             [(first, "mort_rate_base_py", (17,)), (first, "prem_rate_py", (17,))]),
            ("an age before a second card and one past a short one", _then(
                _set("premium_rate_id", [10], "second"),
                _set("premium_rate_id", [1], "short")),
             {CARD: lambda t: _short_card(_second_card(t))},
             [(young, "prem_rate_py", (0,)), (first, "prem_rate_py", (13,)),
              (first, "prem_rate_py", (19,)), (first, "result_cf", ())])):
        cases.append((case, extract(edit), edits, {}, calls, ()))
    cases.append(("a cotisation the point does not carry", extract(), {}, {},
                  [(in_force, "prem_pp_py", (2,)),
                   (at(_label(committed, "derived", 2, 60)), "prem_pp_py", (3,))], ()))
    for case, edit, cell, args, _ in NOT_HELD:
        if edit is not None:
            cases.append((case, edit(committed), {}, {}, [(last, cell, args)],
                          ("point_id",)))
    for case, s_point, columns, edits, refs, cell, args in (*ZERO_DIVISORS, *OVERFLOWS):
        cases.append((case, extract(_restate(s_point, columns)), edits, refs,
                      [(at(s_point), cell, args), (at(s_point), "result_cf", ())], ()))
    for horizon, kind in HORIZONS:
        refs = {"Data.future_horizon_mth": horizon}
        if kind is not None and _held_compiled(refs):
            cases.append((f"future_horizon_mth at {horizon!r}", extract(), {}, refs,
                          [(future, "result_cf", ())], ("model_point_table",)))
    return cases


# Values the model returns where the frame would refuse the point, asked without it, as
# (case, the References, [(cell, arguments)]), on the anchor cell in force 54 months, whose
# lapse ratio is past its reference: each power from a base that is not a finite number,
# from which Python's raises nothing and C's gives the same; and a NaN at each cap, which
# keeps it, its bound standing second.  And the largest horizon Data takes.
ASKED_ALONE = [
    *[(f"{ref} at {value!r}", {ref: value}, [(cell, args)])
      for ref, cell, args in (("tariff_drift", "prem_rate", (120,)),
                              ("tech_rate", "disc_factor", (3,)),
                              ("expense_infl", "inflation_factor", (120,)))
      for value in (math.inf, -math.inf, math.nan)],
    *[(bound, refs, [(cell, (0,)) for cell in stays]) for bound, refs, stays in NAN_BOUNDS],
    ("the largest horizon", {"Data.future_horizon_mth": int(WHOLE) - 1},
     [("proj_len", ()), ("net_cf", (0,))]),
]


# A point a refusal names, as each message writes it: a projection names the row it
# projects, ``point_id 108: ...``, and Data the rows at fault, ``point_id [108, 110]``.
NAMED = re.compile(r"point_id (\[[-\d, ]*\]|-?\d+)")


def _naming():
    """Each message of ``Projection``'s source that names a point, ``raise
    ValueError(f"point_id {point_id()}: ...")``, as ``{its words: a pattern of it}``, what
    it writes from a value matching anything."""
    found = {}
    for node in ast.walk(ast.parse(_source("Projection"))):
        if (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call)
                and node.exc.args and isinstance(node.exc.args[0], ast.JoinedStr)):
            parts = [part.value if isinstance(part, ast.Constant) else None
                     for part in node.exc.args[0].values]
            if parts[0] == "point_id ":
                words = "".join("{}" if part is None else part for part in parts)
                found[words] = "ValueError: " + "".join(
                    ".*" if part is None else re.escape(part) for part in parts)
    return found


def test_every_refusal_naming_a_point_names_its_label_on_an_extract(tmp_path):
    """Every refusal of a projection naming its point names its label, in modelx, on an
    extract whose labels are no row's position plus one.

    The compiled refusal test runs :func:`_refusal_cases` on such an extract, but holds the
    compiled model to modelx alone, both running this source, and the tests of each refusal
    of the frame and the readers read the committed table, whose labels are its positions
    plus one.  So a refusal that named its point by ``idx + 1``, the position ``Projection``
    is keyed by, and not by :func:`point_id`, would pass both.  Here modelx runs every case
    of :func:`_refusal_cases` whose table is the extract, :data:`EXTRACT_LABELS`, and that
    reads no ``Data`` cell, cases that differ in their References alone on one model read
    for them; :data:`NOT_HELD`'s, whose labels are the vectors' bounds, are another test's,
    and ``Data``'s refusals are held to their labels by T5's tables, relabelled as the
    extract is (:func:`malformed_extract`).  Every refusal that names the point it projects,
    ``point_id 108: ...``, names that row's label, and no other; and every message of
    ``Projection``'s source that names one is met, read from that source (:func:`_naming`),
    so that none is held by none.
    """
    assert not set(range(1, len(_committed()) + 1)) & set(EXTRACT_LABELS)
    groups, named = {}, []
    for case, table, edits, refs, calls, cells in _refusal_cases():
        if set(table.index) <= set(EXTRACT_LABELS) and not cells:
            groups.setdefault((table.to_csv(), repr(edits)), (table, edits, []))[2].append(
                (case, refs, calls))
    for i, (table, edits, members) in enumerate(groups.values()):
        model = mx.read_model(_sec_inputs(tmp_path / f"case{i:03d}", table, edits),
                              name=_name("named"))
        try:
            for case, refs, calls in members:
                kept = {ref: getattr(model.Projection, ref) for ref in refs}
                _set_refs(model, refs)
                for idx, cell, args in calls:
                    did, text = _did(lambda: model.Projection[idx].cells[cell](*args))
                    if did == "raised" and NAMED.search(text):
                        named.append((case, table.index[idx], text))
                _set_refs(model, kept)
        finally:
            _close(model)
    apart = [(case, label, text) for case, label, text in named
             if NAMED.findall(text) != [str(label)]
             or not text.startswith(f"ValueError: point_id {label}: ")]
    assert not apart, apart[:10]
    naming = _naming()
    unmet = [words for words, pattern in naming.items()
             if not any(re.fullmatch(pattern, text) for *_, text in named)]
    assert len(naming) > 25 and not unmet, (len(naming), unmet)


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each at NaN and at either infinity, which modelx
# refuses by name on every point and a C long long cannot hold, so that each raises as it is
# set, before anything computes; each bound past the C type, which raises too, held by its
# type alone, its words naming the C type the platform reads it through; and each at a value
# that is not whole, which modelx refuses by name and the compiled model truncates toward 0
# as it is set, 57.5 to 57 and 0.5 to 0.  The refusal test holds it to every value of an int
# Reference its cases leave out, and to no other.
_NOT_AN_INT = ("raised", "ValueError: cannot convert float NaN to integer")
_NO_INT = ("raised", "OverflowError: cannot convert float infinity to integer")
_PAST_C = ("raised", "OverflowError")
UNHELD = [
    *[(ref, value, _NOT_AN_INT if math.isnan(value) else _NO_INT)
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, value, does) for ref in INT_REFERENCES[:3]
      for value, does in ((0.5, ("ok", 0)), (57.5, ("ok", 57)), (1e300, _PAST_C))],
    ("Data.future_horizon_mth", 12.5, ("ok", 12)),
]

# Two References set as modelx takes them and the compiled model does not, as those above
# are: numpy's single, in which modelx computes, held as a double; and a path, which modelx
# reads, no text, so that it raises as it is set, its words naming the platform's class.
SET_OTHERWISE = [
    ("ptia_ratio", np.float32(0.3), ("ok", float(np.float32(0.3)))),
    ("Data.mort_table_file", pathlib.Path(MORT), ("raised", "TypeError")),
]

UNHELD_CHILD = '''\
import pickle, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
results = []
for ref, value in pickle.loads(bytes.fromhex(sys.argv[3])):
    space, name = ((model.Data, ref[len("Data."):]) if ref.startswith("Data.")
                   else (model.Projection, ref))
    try:
        setattr(space, name, value)
        results.append(("ok", getattr(space, name)))
    except Exception as err:
        results.append(("raised", f"{type(err).__name__}: {err}"))
print(pickle.dumps(results).hex())
'''


@pytest.mark.cython
def test_the_compiled_model_refuses_what_modelx_refuses(sec_build, tmp_path):
    """Compiled, the model refuses what modelx refuses, with modelx's error and message.

    An error raised in a cell typed ``long long`` or ``double`` propagates out of the
    compiled model as out of modelx.  So, each on its own inputs and References
    (:func:`_refusal_cases`), on an extract labelled otherwise than by position: every case
    of :data:`MALFORMED`, by a projection and by the ``Data`` reader that checks the table;
    every case of :data:`UNREADABLE`, by a projection and by the ``Data`` cell that checks
    the table; every value of :data:`DOMAINS` that is refused, by the reports of a twin, a
    point in force and the point issued later, and under a tolerance by each check, or that
    a later rule refuses; every case of :data:`NOT_ISSUED`, by ``result_cf`` and
    ``proj_len``; a point past its cover; an insured decrement past 1 (:data:`PAST_ONE`), a
    premium-shock multiplier (:data:`SHOCKS_PAST`) and a cash flow (:data:`NOT_FINITE`) that
    are not finite numbers, by the cell that meets each and by the reports; an attained age
    outside the mortality table and outside a point's card, on either side, by a report and
    by its reader, which below the table would otherwise read an array held from its first
    age at a negative index, and past a shorter card its padding; the cotisation of a year
    the point does not carry; a label the vectors cannot hold, by ``Data.point_id``
    (:data:`NOT_HELD`); and ``Data``'s ``future_horizon_mth`` below the future point, and
    off its own domain (:data:`HORIZONS`), by a projection and by the ``Data`` cell that
    reads it, a ``Data`` Reference set as a ``Projection`` one is.

    And every zero divisor of :data:`ZERO_DIVISORS`, which the model checks before it
    divides, so that compiled it raises Python's ``float division by zero`` as modelx does,
    where a division by a C double would raise Cython's words; and each power of
    :data:`OVERFLOWS` past the largest float: compiled, each cell calls Python's own power
    where C's gives an infinity, so that it raises the platform's ``OverflowError`` as
    modelx does, where it would carry an infinity on.  And, beside them, the values of
    :data:`ASKED_ALONE`, which neither refuses, asked of cells without the frame: a power
    from a base that is not a finite number, and a NaN at each cap.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`): a month
    past the ``t`` cache either side, a timing and a kind past their codes, and a policy
    year past the ``y`` cache either side, each raising ``IndexError`` compiled, beside what
    modelx does.  And ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one
    past the last row raises ``IndexError`` in both engines, compared by its type, the words
    being each engine's own, and ``-1`` is the last row in both, its every outcome the last
    row's and modelx's, which a build without bounds checks, or without Python's negative
    indices, would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN, the infinities and a number past the C type, on which it raises as each is set, and
    one that is not whole, which it truncates, as the Projection and ``Data`` docstrings
    say: every value of an int Reference the cases above leave out, and no other.

    And what ``model-sec.md`` says of the two other ways the engines part: each call of
    :data:`CUT`, whose argument is not whole, is compiled the call of the whole number it is
    cut to, which modelx's is not; and the References of :data:`SET_OTHERWISE`, which modelx
    takes, are held as a double, or raise as they are set.

    The compiled model runs every case in one child, each on a fresh instance of the model
    that reads the case's own copies of the six files by absolute path
    (:data:`REFUSALS_CHILD`), each path in a message written as the file's name, as modelx
    names it (:func:`_named`), and modelx reads each case afresh.
    """
    build = sec_build(SEC)
    refusals, extract = _refusal_cases(), _extract()
    assert len(extract) == IDX_EDGES[0][0]
    in_force = list(_committed().index).index(_label(_committed(), "derived", 1, 54))
    cases = [("refused", *case) for case in refusals]
    cases += [("asked alone", case, extract, {}, refs,
               [(in_force, cell, args) for cell, args in calls], ())
              for case, refs, calls in ASKED_ALONE]
    cases.append(("compiled only", "past the caches", extract, {}, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append(("the edges", IDX_CASE, extract, {}, {}, IDX_EDGES, ()))
    cases.append(("cut", "a number that is not whole", extract, {}, {},
                  [call for pair in CUT for call in pair], ()))
    root = tmp_path / "refused"
    compiled_case(build, root / "base")
    jobs, wants = [], []
    for i, (_, case, table, edits, refs, calls, data) in enumerate(cases):
        folder = _sec_inputs(root / f"case{i:03d}", table, edits)
        model = mx.read_model(folder, name=_name("refused"))
        try:
            for ref, value in refs.items():
                _set_reference(model, ref, value)
            want = [_did(lambda: model.Projection[idx].cells[cell](*args))
                    for idx, cell, args in calls]
            want_data = [_did(model.Data.cells[name]) for name in data]
        finally:
            _close(model)
        files = {ref: str((folder.parent / name).resolve())
                 for ref, name in CASE_FILES.items()}
        jobs.append((files, refs, calls, data))
        wants.append((want, want_data))
    job, result = tmp_path / "cases.pickle", tmp_path / "results.pickle"
    job.write_bytes(pickle.dumps(jobs))
    child = tmp_path / "refusals_child.py"
    child.write_text(REFUSALS_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(root / "base"),
                           build.package.name, str(job), str(result)],
                          capture_output=True, text=True, timeout=900)
    assert done.returncode == 0, done.stderr[-4000:]
    got = pickle.loads(result.read_bytes())
    found, held, edges = [], dict.fromkeys(("refused", "asked alone"), 0), {}
    only = iter(COMPILED_ONLY)
    for (kind, case, *_, calls, data), (files, *_), (want, want_data), (have, read) in zip(
            cases, jobs, wants, got, strict=True):
        outcomes = [(f"{case}: idx {idx}: {cell}{args}", mine, _named(theirs, files))
                    for (idx, cell, args), mine, theirs in zip(calls, want, have,
                                                               strict=True)]
        outcomes += [(f"{case}: Data.{name}", mine, _named(theirs, files))
                     for name, mine, theirs in zip(data, want_data, read, strict=True)]
        if kind == "cut":
            for (where, mine, theirs), (_, its_mine, its_theirs) in zip(outcomes[::2],
                                                                        outcomes[1::2]):
                if not (theirs == its_theirs == its_mine and mine != theirs):
                    found.append(f"{where}: compiled {theirs}, modelx {mine}; of the whole "
                                 f"number {its_theirs}, modelx {its_mine}")
            continue
        for i, (where, mine, theirs) in enumerate(outcomes):
            if kind in held:
                held[kind] += 1
                if mine[0] != ("raised" if kind == "refused" else "ok"):
                    found.append(f"{where}: modelx {mine}, not {kind}")
                elif repr(mine) != repr(theirs):
                    found.append(f"{where}: compiled {theirs}, modelx {mine}")
                continue
            error = (theirs[0], str(theirs[1]).split(":")[0])
            if kind == "compiled only":
                *_, does = next(only)
                if mine != does if does is not None else type(mine[1]) is not float:
                    found.append(f"{where}: modelx {mine}, not {does or 'a number'}")
                if error != ("raised", "IndexError"):
                    found.append(f"{where}: compiled {theirs}, not IndexError")
                continue
            edges[calls[i]] = (mine, theirs)
            if calls[i][0] == len(extract):
                if not (error == (mine[0], str(mine[1]).split(":")[0])
                        == ("raised", "IndexError")):
                    found.append(f"{where}: compiled {theirs}, modelx {mine}, not "
                                 f"IndexError")
            elif theirs != mine:
                found.append(f"{where}: compiled {theirs}, modelx {mine}")
    for (idx, cell, args), outcomes in edges.items():
        if idx == -1 and outcomes != edges[len(extract) - 1, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[len(extract) - 1, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert held["refused"] == sum(len(calls) + len(data) for *_, calls, data in refusals)
    assert held["asked alone"] == sum(len(calls) for *_, calls in ASKED_ALONE)
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, refs, *_ in DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_ISSUED),
                           *({"Data.future_horizon_mth": h} for h, _ in HORIZONS))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld
    model = mx.read_model(model_path(SEC), name=_name("set_otherwise"))
    try:
        for ref, value, _ in SET_OTHERWISE:
            _set_reference(model, ref, value)
        taken = projection(model, point_keys(model)[0])
        assert _did(lambda: taken.net_cf(0))[0] == "ok"
        held = float(SET_OTHERWISE[0][1]) * taken.mort_rate_base_py(0)
        assert float(taken.ptia_rate_base_py(0)) != held    # modelx computes it in single
    finally:
        _close(model)
    sets = [*UNHELD, *SET_OTHERWISE]
    done = subprocess.run([sys.executable, "-P", "-c", UNHELD_CHILD, str(root / "base"),
                           build.package.name,
                           pickle.dumps([(ref, value) for ref, value, _ in sets]).hex()],
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-4000:]
    does = pickle.loads(bytes.fromhex(done.stdout.split()[-1]))

    def alike(got, want):
        """Whether ``got`` is ``want``, or an error of the type ``want`` gives alone."""
        if got[0] == want[0] == "raised" and ":" not in want[1]:
            got = ("raised", got[1].split(":")[0])
        return got == want

    apart = [f"{ref} set to {value!r}: {got}, not {want}"
             for (ref, value, want), got in zip(sets, does, strict=True)
             if not alike(got, want)]
    assert not apart, "\n".join(apart)


# The cold calls the stack test makes compiled, in a thread whose stack is reserved at each
# of these sizes in KiB, and then on the main thread.  1 MiB is the size asserted; the
# others bracket what the calls need, and the test reports the smallest that ran.
STACK_KIB = (64, 96, 128, 160, 192, 256, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300


def _head_rows():
    """Each premium form at the contract's longest cover, now and 120 months on
    (:func:`_longest_rows`), copied once for each of :data:`CHAIN_HEADS` under a label of
    its own, so that each head runs cold on an ItemSpace of its own.  Returns ``(rows,
    heads)``, each head ``(label, cell, its timing or None, the row's proj_len(), its
    t_entry())``."""
    rows, frames = _longest_rows()
    copies, heads, top = [], [], 100
    for label, (months, entry) in frames.items():
        for cell, timing in CHAIN_HEADS:
            top += 1
            copies.append(rows.loc[[label]].set_axis([top]).rename_axis("point_id"))
            heads.append((top, cell, timing, months, entry))
    return pd.concat(copies), heads


@pytest.mark.cython
def test_the_longest_cover_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_head_rows`: each premium form at the contract's longest cover,
    issued at 18 with cover to 75, now and 120 months on.  Each chain head of
    :data:`CHAIN_HEADS`, cold in the last month, on a row of its own, runs its chain one
    cell a month from the end of the frame back to ``t_entry()``, 683 months, and at most
    :data:`CHAIN_OVERHEAD` cells more in modelx on a model just read
    (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): with every switch
    that ships off on (:data:`SWITCHED_ON`), the count's, ``net_cf``'s over it, the lapse
    ratio's, the cohort's share's and the cotisations collected's; and ``net_cf``'s again
    at the shipped References, where it runs deepest.  Compiled each runs on the C stack,
    which the interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives
    an executable's main thread unless the executable asks for more: a host that embeds
    Python, where python.exe itself asks for 2,000,000 bytes.  A thread whose stack is
    reserved at 1 MiB stands in for it on every platform (``fr_sec_support.run_compiled``),
    and in one each call runs cold and returns modelx's number, identically on x86-64
    (``fr_sec_support.exact_here``) and to 1e-12 elsewhere.  A stack too small kills the
    child, and the test fails naming the stack.  The thread's stack is read back too, from
    Windows or from glibc, and must be at most 1 MiB and a page: a stand-in larger than
    asked for would stand for nothing.  And the calls run again on the child's main
    thread, which is what ``run_sec.py --cython`` runs on.

    The calls run first at each size of :data:`STACK_KIB`, before anything is asserted, and
    every size's outcome goes into a warning, which the job's summary shows, and into the
    failure, if there is one: the smallest size that ran bounds the stack the chains need on
    the compiler at hand.  A size below the need kills its child on a stack overflow, by
    design.  Each bracketing child is waited for :data:`BRACKET_TIMEOUT` seconds and the
    asserted runs :data:`ASSERTED_TIMEOUT`, so that an overflow that hangs, rather than ends
    its child, costs minutes, not the job's hour, and a bracketing size that timed out is
    recorded as such.
    """
    build = sec_build(SEC)
    rows, heads = _head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows)
    jobs = []
    for refs in (SWITCHED_ON, {}):
        model = _set_refs(mx.read_model(folder, name=_name("longest")), refs)
        try:
            calls, want = {}, {}
            for label, cell, timing, months, entry in heads:
                if not refs and cell != "net_cf":
                    continue
                key = _key(model, label)
                proj = projection(model, key)
                assert (proj.proj_len(), proj.t_entry()) == (months, entry), label
                args = (months - 1,) if timing is None else (months - 1,
                                                             _code(proj, timing))
                calls[key] = [(cell, args)]
                want[key] = proj.cells[cell](*args)
        finally:
            _close(model)
        jobs.append(({"refs": refs, "calls": calls}, want))
    assert [len(want) for _, want in jobs] == [4 * len(CHAIN_HEADS), 4]

    def children(timeout, **where):
        """Each job's child in turn, or a stand-in for one that timed out."""
        done = []
        for job, _ in jobs:
            try:
                done.append(run_compiled(folder.parent, build.package.name, job,
                                         timeout=timeout, **where))
            except subprocess.TimeoutExpired:
                done.append({"exit": f"none, timed out after {timeout} s", "stderr": ""})
        return done

    runs = {f"a {kib} KiB thread": children(ASSERTED_TIMEOUT if kib == 1024
                                            else BRACKET_TIMEOUT, stack_kib=kib)
            for kib in STACK_KIB}
    runs["the main thread"] = children(ASSERTED_TIMEOUT, main_thread=True)
    exits = {where: [got["exit"] for got in done] for where, done in runs.items()}
    ran = [kib for kib in STACK_KIB if exits[f"a {kib} KiB thread"] == [0, 0]]
    late = [kib for kib in STACK_KIB
            if any(str(exit_).startswith("none") for exit_ in exits[f"a {kib} KiB thread"])]
    record = (f"the compiled cold chains at the longest cover ran on a thread of "
              f"{ran or 'no size'} KiB and not of "
              f"{[kib for kib in STACK_KIB if kib not in ran]} KiB"
              f"{f', timed out at {late} KiB' if late else ''}; on the main thread "
              f"{'they ran' if exits['the main thread'] == [0, 0] else 'they failed'}")
    warnings.warn(record, UserWarning)
    for where in ("a 1024 KiB thread", "the main thread"):
        for got, (_, want) in zip(runs[where], jobs, strict=True):
            assert got["exit"] == 0, (
                f"the compiled model's deepest cold calls failed on {where}, exit code "
                f"{got['exit']} ({record}):\n{got['stderr']}")
            assert all(got["compiled"].values()), got["compiled"]
            for key, value in want.items():
                (did, have), = got["values"][key]
                assert did == "ok" and _as_modelx(have, value), (where, have, value)
            reserved = got["stack"]["reserved"]
            if where == "a 1024 KiB thread" and reserved is not None:
                assert reserved <= (1 << 20) + 4096, (
                    f"the thread has {reserved} bytes of stack, not 1 MiB")


# A compiled model's Reference set after it has computed, in a child of its own: what the
# base Projection, an ItemSpace made before the change and one made after give for
# expenses(12), before expense_infl is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[12]
values = [p.expenses(12), early.expenses(12)]
p.expense_infl = 0.0
values += [p.expenses(12), early.expenses(12), p[13].expenses(12)]
print(json.dumps(values))
"""


@pytest.mark.cython
def test_a_compiled_model_clears_no_cache_when_a_reference_is_set(sec_build, tmp_path):
    """Compiled, a Reference set after a Space has computed leaves its values as they were.

    modelx recomputes what a Reference reaches when it is set.  The compiled model clears
    no cache: the base ``Projection``, and an ItemSpace made before the Reference was set,
    keep the values they computed, and only an ItemSpace made afterwards, which takes the
    References when it is made, computes with the new value.  The Projection docstring and
    ``model-sec.md`` say so, and tell a user to set every Reference on a model just
    imported.  This holds the compiled model to what they say, on ``expense_infl``, which
    moves ``expenses(12)`` on every point on the books then: the base ``Projection``, the
    anchor cell's twin at ``idx`` 0, the anchor cell in force 54 months, made before, and
    the ``constante`` point in force 60 months, made after, so that a modelx-cython that
    began to clear caches would be seen here, and the advice changed with it.  A compiled
    value meets modelx's as C4 holds it (:func:`_as_modelx`), and one the compiled model
    kept, its own value of before, identically.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "stale")
    child = tmp_path / "stale_child.py"
    child.write_text(STALE_CHILD, encoding="utf-8")
    done = subprocess.run([sys.executable, "-P", str(child), str(folder.parent),
                           build.package.name], capture_output=True, text=True,
                          timeout=300)
    assert done.returncode == 0, done.stderr
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        before = (p.expenses(12), projection(model, 12).expenses(12))
        p.expense_infl = 0.0
        fresh = (p.expenses(12), projection(model, 12).expenses(12),
                 projection(model, 13).expenses(12))
    finally:
        _close(model)
    assert _as_modelx(base, before[0]) and _as_modelx(early, before[1]), (base, early,
                                                                          before)
    assert fresh[0] != base and fresh[1] != early
    assert (base_after, early_after) == (base, early), "the compiled model cleared a cache"
    assert _as_modelx(late, fresh[2]), (late, fresh[2])


@pytest.mark.cython
def test_run_sec_prints_the_compiled_model_as_it_prints_modelx(sec_build, tmp_path):
    """``run_sec.py --cython`` prints, for a point and for the block, what modelx prints.

    Each run in an interpreter of its own, as a user runs it.  With ``--build`` it runs the
    session's build, so nothing is built in the tree, and it checks for itself that the
    package it imported is compiled.  Line for line, the compiled model's output is
    modelx's: point 13's description, the anchor cell in force 54 months, its first twelve
    rows and counts; point 19's, issued 13 months on, whose line names its waiting period;
    and the block's lines for each point, its first twelve rows and its first twelve
    projection years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("13",), ("19",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "13", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr


@pytest.mark.cython
def test_the_compiled_block_run_collects_each_point_in_both_passes(sec_build, tmp_path):
    """Compiled, ``run_sec.py --block`` holds one point's caches at a time.

    What :func:`test_the_block_run_collects_each_point_it_releases_in_both_passes` holds in
    modelx, on the session's build and the committed points: a collection after each point
    in each of the two passes, and no ItemSpace alive after any.  Compiled each holds caches
    as long as the contract's longest frame, whatever its own.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    assert _released(tmp_path, runner, "--build", str(build.out)) == [
        [0] * len(_committed())] * 2
