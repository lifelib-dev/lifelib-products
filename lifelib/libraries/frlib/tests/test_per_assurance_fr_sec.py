"""In-force tests for PER_FR_SEC: the splice, future business, counts, regeneration.

``PER_FR_SEC`` is ``PER_FR_S`` taught to run in force at a valuation date in any month
(FRLIB-SEC-PLAN.md §6.8, after USLIB-SEC-PLAN.md's Phase 1 and uklib's).  It runs on two
clocks: ``t`` counts months from the valuation date, the same month for every model point,
and ``duration_mth(t)``, ``duration_mth_init() + t``, the months since the plan's first
versement.  ``PER_FR_S`` runs in force already, but in whole years, so that on each of its
points a plan year and a projection year turn together.  A model point here may be a plan
in force in any month of its plan year, one opened at the valuation date, or one to be
opened after it, as in ``basiclife/BasicTerm_SE``.  A plan in force opens with its count and
three amounts per plan: the balances of its two supports and the base of its *garantie
plancher*, each measured before month 0's own rebalancing and versement.  On a plan not yet
in force the same three are the money it is opened with.

The worked example is not restated here.  ``test_model_conventions_fr.py`` holds the twins
of the three points S opens in their first year to S cell by cell (T1), and this module all
twelve twins, bit for bit, so every golden of ``test_per_assurance_fr.py`` holds on this
model with no number copied.  But a twin cannot tell one clock from the other: a cell left
on ``t`` is S's on every one of them.  Only a plan valued between two anniversaries shows
it.  The conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before it does.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the count, the
  two balances and the base S carries into ``d``, continues S's projection from ``d`` on, in
  every cell of S's and in its two monthly reports.  The months straddle the plan's events:
  each anniversary month, where the management charge falls, and the month after it, where
  the versement and the rebalancing do; the steps of the glide path; the last month of the
  transfer indemnity and the first without it; the last the floor covers, and the last it
  bites in; the last versement; and the frame's last two.  What ships equal or level is
  parted in both models: the two charges, the loading, the indemnity and the rate a plan
  transfers at; a glide path and an exit table that step every year, the second by
  compartment too.  Nine variants of S's points, in a copy of S's table, add a point of two
  and a half plans, a plan from 18 to 80, past the last year each table holds, one that
  retires at 55, a compartment 3 plan that still pays in, one whose base is below 0, one
  whose floor meets its cap, and three under units that lose 30 % a year, whose floor bites
  and whose switches run from euro to units, one of them opened on both supports and on a
  base that is not their sum.  The comparison itself is held: it sees an error an
  absolute floor would pass, its floors on four residuals pass rounding alone, and it leaves
  out no cell that agrees.
* T3, future new business: a plan opened ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before it is opened, the money it will bring among
  them, and no age, plan year or horizon read there.
* The two clocks, one read at a time: each of S's month and year reads moved to the other
  clock in turn, in the model's own formula, leaves the anchor cell's twin as it was, and
  the splice names it.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the plan's
  clock is a closed form; and each chain, called cold, runs one cell a month back to
  ``t_entry()``, over the 744 months from 18 to 80.
* T4, the count algebra: the count rolls forward through the three exits and the horizon,
  ``result_pols`` holds the cells it names, multiplying ``policy_count`` by 2.5 multiplies
  every flow and every count and moves no per-plan amount, a plan restated a month on
  continues its own flows, and the checks, whose tolerances scale, close on ten million
  plans and on a plan of ten billion euros.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point by an extract's label; each assumption table, malformed or holding a value that is
  not a number in its range, before a value of it is read, naming its lines, whichever cell
  of ``Data`` is asked first; the future horizon is a Reference that bounds future business;
  a plan with no month left, one the law or the contract does not open, one whose ages a
  table does not rate, and any point under a Reference off its domain, are refused by the
  frame.  Each rule is asked just past what it accepts, and at the last value it accepts.
  The plans that exist and look odd are accepted: one opened for a child, one retiring at
  50, one rolled forward past 80, one with no money and no versement.  And so is every state
  ``PER_FR_S`` reaches, in every month, to the last digit and to the cent.  The plans that
  exist and are refused project once what the page names has lifted the refusal.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``PER_FR_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each opening amount read rather than rebuilt, and the product
  written out month by month in this module, with every assumption changed at the valuation
  date in turn, which the model must agree with (FRLIB-SEC-PLAN.md H3, K14); the management
  charge, whole at the plan's anniversary and to date on a plan that closes before it, the
  months before the valuation date among them; the money at adhesion; the two annual reports
  of a plan valued between two anniversaries, in its last eleven months, and before it is
  opened; expense inflation on the valuation clock; the commutation test on both sides of
  its threshold; the caps, and a NaN that reaches one; a support the arbitrage charge would
  overdraw, which none does; what ``PER_FR_S`` projects and this model refuses; the checks,
  which hold each residual to the tolerance they state, and fail where a number they read is
  not one, where their tolerance is infinite, in numpy's single precision as in double, and
  where what they guard is broken; the values off the books; the block; an in-force extract,
  and a table without the columns a label alone reads; the runner, and what stops it; what
  the source's computed cells may hold; the docstrings; the shared input tables; the
  columns, the rewritten cells and the numbers the page states, the rule it gives an
  extract, and where it takes each point from; and what the default grid reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module before its C step changes anything
  (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``fr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d`` and
``-k`` for one opened ``k`` months on.  S month ``m`` is the plan's month ``m`` plus the
whole years the point had been in force when S opens it, so the two have one remainder by
12.

**The core grid and the full one** (FRLIB-SEC-PLAN.md V6).  T2 and T3 at every month they
name run by default on a core of cases, chosen so that between them they reach every branch,
every opening column and both sides of every ``min`` and ``max`` the full grid reaches,
which ``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, every month of
every point, and the longer form of the tests that name the variable carry the ``sec_full``
marker or run on more, and are skipped, with the reason shown, or left out, unless
``FRLIB_SEC_FULL=1`` is set.  They are never dropped: one leg of the CI matrix sets it, and
``FRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/frlib/tests/test_per_assurance_fr_sec.py`` runs them alone.  Each splice
row is released once it has been read (``_release``), as ``run_sec.py --block`` releases its
points.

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
``"EC"`` it will, and the string at stage ``"E"``; every comparison with S passes
``fr_sec_support.codes``, ``{}`` at stage ``"E"``.
"""
import ast
import dataclasses
import importlib.machinery
import inspect
import io
import itertools
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import types

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from fr_registry import model_path, point_keys, projection
from fr_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, block_sum_faults, build_sec_table, check_generated,
    codes, fingerprint_mismatches, frame_mismatches, full_sweep, runner_add, sweep,
    temp_inputs, twin_mismatches)

SEC, TWIN = "PER_FR_SEC", "PER_FR_S"
TABLE = "model_point_table_sec.csv"
GRID_FILE, EXITS, MORT, FACTORS = (
    "allocation_grid.csv", "exit_table.csv", "mort_table.csv", "annuity_factor.csv")
SPEC = SEC_SPECS[SEC]

# S's twelve points: the worked example's anchor cell, a holder of 52 two years in who
# retires at 64, a third of a glide path from units to the euro support ahead (1); a
# compartment 3 plan on two supports, paid as an annuity, commuted (2); one opened now on
# the prudent profile (3); the dynamique (4) and the offensif (5); the anchor cell with half
# its savings converted, which is not commuted (6); a single capital (7), and one staged
# over five years (8); a holder of 66 who retires at 70, whose floor ceases on the way (9);
# the anchor cell on a base above its balance, whose floor bites (10); a compartment 2 plan
# opened now, with no floor and no versement (11); and one opened at 35, paid wholly as an
# annuity (12).
S_POINTS = tuple(range(1, 13))
NEW_BUSINESS = (3, 11, 12)

# T2's months, d on S's frame, on every point (FRLIB-SEC-PLAN.md §6.8): the month after S's
# valuation date, a mid-year one, and each side of the first two anniversaries, the month
# that closes a plan year, the one that opens the next and the one after.  Then each point's
# own (_splice_mths): the same three about each step its glide path takes in the shipped
# grid, about the end of its transfer indemnity, policy months 59 and 60, and about the
# cessation of its floor; the last month its floor bites; its last versement and the month
# after; and its last two.
SPLICE_MTHS = (1, 6, 11, 12, 13, 23, 24, 25, 30)

# T3's: opened one month on, which puts the plan's anniversaries a month off the valuation
# years, and twelve, which puts them back on; more than one and more than two years after
# the valuation date, where the months before read plan years below 0 and plan month -12 is
# an anniversary to Python's remainder; and at the horizon's edge.
FUTURE_MTHS = (1, 12, 15, 25, 120)

# Nine more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed so as to reach what S's own cannot:
#
# 13, S point 1 on the mortality table, standing for two and a half plans: a count apart
#   from 1, on which a flow weighted by the wrong count shows;
# 14, S point 12 opened at 18, the least age the law opens a plan at, to retire at 80, the
#   latest the anchor contract admits: 744 months, more years to the horizon than the glide
#   path holds, more plan years than the exit table does, and a floor that ceases on the
#   way;
# 15, S point 4 at 51, three years in, to retire at 55, the least age a conversion is rated
# at;
# 16, S point 2 with a versement: a compartment 3 plan its employer still pays into;
# 17, S point 11 four years in, on two supports, with a floor whose base is 3 000 below 0,
#   what a release has paid having passed the versements it came from;
# 18, S point 10 to retire at 57, on a balance of 700 000 below a base of 900 000: the floor
#   bites at its cap, and then the balance outgrows the cap;
# 19 to 21, which the splice compares under units that lose 30 % a year: S point 1, whose
#   floor then bites year after year; S point 9 on two supports of 20 000 and a base of
#   43 000, whose floor ceases while it bites; and S point 3, whose rebalancings then sell
#   the euro support, opened on money of both supports under a guarantee of a part of it,
#   where every S point not yet in force brings units alone and guarantees the whole.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    13: (1, {"policy_id": "PER-009013", "pols_if_init": 2.5, "mort_basis": "table"}),
    14: (12, {"policy_id": "PER-009014", "age": 18, "retirement_age": 80}),
    15: (4, {"policy_id": "PER-009015", "age": 51, "duration_ifo": 3,
             "retirement_age": 55}),
    16: (2, {"policy_id": "PER-009016", "premium": 1500.0}),
    17: (11, {"policy_id": "PER-009017", "age": 52, "duration_ifo": 4,
              "death_floor_flag": True, "av_euro_init": 20000.0, "av_uc_init": 70000.0,
              "death_floor_init": -3000.0}),
    18: (10, {"policy_id": "PER-009018", "retirement_age": 57, "av_uc_init": 700000.0,
              "death_floor_init": 900000.0}),
    19: (1, {"policy_id": "PER-009019"}),
    20: (9, {"policy_id": "PER-009020", "av_euro_init": 20000.0, "av_uc_init": 20000.0,
             "death_floor_init": 43000.0}),
    21: (3, {"policy_id": "PER-009021", "av_euro_init": 2000.0, "av_uc_init": 3000.0,
             "death_floor_init": 4800.0}),
}
FALLING = (19, 20, 21)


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


# The months of each S point and variant from S's valuation date to its horizon, and the
# plan months it had been in force then.
TERM = {p: 12 * int(row["retirement_age"] - row["age"])
        for p, row in _s_table_with_variants().iterrows()}
HELD = {p: 12 * int(years) for p, years in _s_table_with_variants()["duration_ifo"].items()}


def _steps(row):
    """The S months a point's target euro share steps at, on the shipped grid."""
    grid = pd.read_csv(model_path(TWIN).parent / GRID_FILE)
    share = grid[grid["allocation_profile"] == row["allocation_profile"]].set_index(
        "years_to_horizon")["euro_share"]
    years = [min(k, share.index.max())
             for k in range(int(row["retirement_age"] - row["age"]), 0, -1)]
    return [12 * y for y in range(1, len(years)) if share[years[y]] != share[years[y - 1]]]


def _splice_mths(point_id, row):
    """The S months ``point_id`` is restated at: :data:`SPLICE_MTHS` and its own."""
    n = TERM[point_id]
    months = {*SPLICE_MTHS, n - 12, n - 11, n - 2, n - 1}
    ceases = 12 * int(70 - 1 - row["age"])          # floor_in_force: age(t) + 1 < 70
    for edge in (*_steps(row), 60 - HELD[point_id], ceases):
        months |= {edge - 1, edge, edge + 1}
    if point_id == 10:                              # the last month its floor bites, 30
        months |= {29, 30, 31}
    if point_id == 14:                              # past the last year each table holds
        months |= {203, 204, 539, 540}
    return sorted(m for m in months if 0 < m < n)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each of
# its months.  T3's cases, as (S point, k).
SPLICES = tuple(("derived", p, d) for p, row in _s_table_with_variants().iterrows()
                for d in _splice_mths(p, row))
FUTURES = tuple((p, k) for p in NEW_BUSINESS for k in FUTURE_MTHS) + ((14, 13), (21, 7))

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with FRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 1): "a month after the rebalancing and the versement of a plan year",
    ("derived", 1, 6): "the middle of a plan year",
    ("derived", 1, 23): "the month a plan year closes, its charge month 0's",
    ("derived", 1, 24): "the one that opens the next, its rebalancing month 0's",
    ("derived", 1, 35): "the last month of the transfer indemnity, plan month 59",
    ("derived", 1, 36): "the first without it, plan month 60",
    ("derived", 1, 83): "the last month before a step of the glide path",
    ("derived", 1, 133): "the last plan year, with no rebalancing to come",
    ("derived", 1, 142): "the last two months",
    ("derived", 1, 143): "the last month alone: a charge, no exit charge, and a settlement",
    ("derived", 2, 47): "a compartment 3 plan on two supports, commuted at its horizon",
    ("derived", 3, 6): "a plan in its first year",
    ("derived", 3, 59): "its last month of the indemnity, 59 months after it was opened",
    ("derived", 4, 13): "the dynamique profile, each support sold out once ahead of it",
    ("derived", 5, 11): "the offensif, the month before its first step",
    ("derived", 6, 121): "an annuity that is not commuted, in its last band",
    ("derived", 7, 37): "a single capital, in its last plan year",
    ("derived", 8, 30): "a capital staged over five years, mid-year",
    ("derived", 9, 35): "the last month the floor covers",
    ("derived", 9, 36): "the first without it, on an anniversary",
    ("derived", 9, 37): "past it",
    ("derived", 10, 25): "a base above the balance",
    ("derived", 10, 30): "the last month the floor bites, by the charge to date alone",
    ("derived", 10, 31): "the same plan once its floor no longer does",
    ("derived", 11, 60): "a plan with no floor and no versement",
    ("derived", 12, 263): "a plan paid wholly as an annuity, not commuted, 21 years on",
    ("derived", 13, 30): "two and a half plans",
    ("derived", 14, 203): "a horizon a year further off than the glide path's last",
    ("derived", 14, 540): "the first plan year past the exit table's last",
    ("derived", 14, 611): "a floor in the last month before the 70th birthday's year",
    ("derived", 15, 13): "a plan that retires at 55",
    ("derived", 16, 13): "a compartment 3 plan with a versement",
    ("derived", 17, 30): "a base below 0, on two supports",
    ("derived", 17, 85): "the same with two thirds of its frame gone",
    ("derived", 18, 6): "a floor above its cap, which it pays",
    ("derived", 18, 30): "a balance above the cap",
    ("derived", 19, 24): "units that lose 30 % a year: a rebalancing out of the euro",
    ("derived", 19, 30): "the same mid-year, the floor biting",
    ("derived", 20, 23): "a floor that bites, and ceases while the base is still above",
    ("derived", 21, 6): "a plan in its first year, below its base from the start",
}
CORE_FUTURES = {
    (3, 1): "opened a month off the valuation anniversaries",
    (11, 12): "opened on them, a year on",
    (3, 15): "more than a year on, off them",
    (11, 25): "more than two years on",
    (21, 7): "opened on two supports and a base that is not their sum, below it a month on",
}

SEC_FULL = os.environ.get("FRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "FRLIB_SEC_FULL=1 (FRLIB-SEC-PLAN.md V6)"))

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
#  Expense inflation is the one input PER reads on the valuation clock (D7): S inflates from
# its valuation date and SEC from its own, so at the shipped 1.8 % the expenses of a point
# opened at d differ by 1.018^(d / 12), by design, and at 0 both factors are 1.  The clock
# itself is then asserted on its own, at the shipped rate.  The others part what ships
# equal, which a formula that read the one for the other would pass: the two management
# charges, and the transfer indemnity from the rate a plan transfers at.  The identity does
# not depend on the values, only on both models having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "charge_euro": 0.009, "charge_uc": 0.006,
                "transfer_indemnity": 0.013, "arb_rate": 0.004, "load_rate": 0.031}
FALLING_REFS = {**SPLICED_REFS, "return_uc": -0.30}


def _stepping_exits(table):
    """The exit table with rates of its own in every plan year and compartment: the shipped
    one is level, and one for all three compartments but compartment 3's releases, so that a
    rate read at another year or in another compartment is the same rate."""
    y, c = table["duration"], table["compartment"].str[1].astype(int)
    return table.assign(
        early_release_rate=(
            table["early_release_rate"] * (1 + 0.1 * (y % 7) + 0.03 * c)).round(8),
        transfer_out_rate=(
            table["transfer_out_rate"] * (1 + 0.05 * (y % 5) + 0.02 * c)).round(8))


def _stepping_grid(table):
    """The glide path with a share of its own at every year to the horizon: the shipped one
    steps three times in a plan's life.

    And the dynamique's ninth year from the horizon leaves the euro support a ten-thousandth
    of the account and its last leaves the units nothing, so that the switch into each sells
    a support which then cannot bear its charge: a part of it the one, none of it the other.
    """
    k, euro = table["years_to_horizon"], (
        0.9 * table["euro_share"] + 0.002 * (46 - table["years_to_horizon"])).round(6)
    dynamique = table["allocation_profile"] == "dynamique"
    euro = euro.mask(dynamique & (k == 9), 0.0001).mask(dynamique & (k == 1), 1.0)
    return table.assign(euro_share=euro, uc_share=(1.0 - euro).round(6))


SPLICED_TABLES = {EXITS: _stepping_exits, GRID_FILE: _stepping_grid}

# The S cells T2 and T3 do not compare, each with why.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {
    # a generated row's own name
    "policy_id",
    # the frame, which counts from the valuation date: frame_mismatches asserts what it must
    # get right, that both models' frames end at the same instant; and the plan years that
    # start on it
    "proj_len", "proj_years",
    # S's duration_mth(t) is t itself, on every point; the clocks' own tests hold SEC's
    "duration_mth",
    # the two reports indexed by a year of the frame, each held to S's monthly ones by a
    # test of its own (test_the_two_annual_reports_of_a_plan_valued_in_any_month)
    "result_cf_annual", "result_state_annual"}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1.8 %, the only places an in-force row departs from
# S.
INFLATED = ("expenses", "liability_cf", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", *INFLATED, "result_cf"})

# The residuals whose exact value is 0, or a rounding away from another, and whose computed
# value is rounding about it, each with the floor a comparison with S holds it at in a
# month: a tenth of what its check tolerates then, at which a residual that parts from S's
# by more is seen while the check still passes.  The tolerance is the month's own, since a
# plan's account may grow a thousandfold over its frame.  Every other cell is compared at no
# floor.
FLOORS = {
    "check_pols_roll_fwd_resid": lambda p, t: 1e-11 * max(p.policy_count(), 1.0),
    "check_av_roll_fwd_resid": lambda p, t: p.rounding_pp(t) / 10.0,
    "check_floor_identity_resid": lambda p, t: p.rounding_pp(t) / 10.0,
    "check_euro_share_min_resid": lambda p, t: p.rounding_pp(t) / 10.0}

# The reads keyed by a plan year, an attained age or the years to the horizon, none of which
# may be evaluated at a month before the plan is opened (R1, D4) but the last, which answers
# 0 there without reading either: result_state shows it in every month of the frame.
KEYED_READS = ("age", "duration", "plan_year")

# The cells that scale with policy_count.  Every other cell is a per-plan amount, a share, a
# rate, a factor, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at", "pols_death",
    "pols_release", "pols_transfer", "pols_maturity", "av_at", "claims",
    "annuity_conversion", "premiums", "expenses", "liability_cf", "net_cf",
    "check_pols_roll_fwd_resid", "result_cf", "result_cf_annual", "result_state",
    "result_state_annual", "result_settlement", "result_pols"})

# result_pols' columns in its order: the count, the new business within it, the three exits
# in processing order and the survivors the horizon settles; then, per plan, what each exit
# is paid and the management charge it has borne.  Then a month's three exits, and the
# columns of the reports that no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_release", "pols_transfer",
               "pols_maturity", "claim_pp_death", "claim_pp_early_release",
               "claim_pp_transfer", "mgmt_charge_exit_pp"]
EXITS_OF = ("pols_death", "pols_release", "pols_transfer")
PER_PLAN = {"result_cf": ("av_pp",),
            "result_state": ("years_to_horizon", "alloc_euro", "prem_to_av_pp", "switch_pp",
                             "arbitrage_charge_pp", "av_euro_pp", "av_uc_pp", "av_pp",
                             "death_floor_pp"),
            "result_pols": tuple(RESULT_POLS[6:])}

# The three monthly reports, and all six; S's timings with BEF_NB, the one running in force
# adds, those of a balance and of a base; and the kinds of claim.
REPORTS = ("result_cf", "result_state", "result_pols")
ALL_REPORTS = (*REPORTS, "result_cf_annual", "result_state_annual", "result_settlement")
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_RELEASE", "BEF_TRANSFER", "AFT_DECR")
AV_TIMINGS = ("BEF_REBAL", "BOM", "BEF_CHARGE", "EOM")
KINDS = ("DEATH", "EARLY_RELEASE", "TRANSFER", "MATURITY")
TIMED = {"pols_if_at": TIMINGS, "av_euro_pp_at": AV_TIMINGS, "av_uc_pp_at": AV_TIMINGS,
         "av_pp_at": AV_TIMINGS, "death_floor_pp_at": ("BEF_REBAL", "EOM"),
         "av_at": ("BOM", "EOM")}

# The opening state; and the cells running in force adds to PER_FR_S's, each of which the
# symbol map must name.
OPENING = ("av_euro_pp_init", "av_uc_pp_init", "death_floor_pp_init")
NEW_CELLS = ("policy_count", "duration_mth_init", "age_at_entry", *OPENING, "t_entry",
             "is_active", "pols_new_biz", "result_pols", "rounding_pp")

INFLATION = 0.018       # the shipped inflation_rate, which the inflation test reads

# The edges the domains are tried at: the largest float and the first whole number a double
# does not hold exactly, and the floats next to 0 and to 1.
BIG = 1.7976931348623157e308
WHOLE = 2.0 ** 53
BELOW_0, ABOVE_0 = math.nextafter(0.0, -1.0), math.nextafter(0.0, 1.0)
BELOW_1, ABOVE_1 = math.nextafter(1.0, 0.0), math.nextafter(1.0, 2.0)

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, and the committed
# frames run to 384 months.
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


def _fresh(model, key):
    """The ItemSpace at ``key`` made afresh, nothing evaluated on it or written into it."""
    if key in model.Projection.itemspaces:
        _release(model, key)
    return projection(model, key)


class _Swept:
    """The points of an S model, swept one at a time (:func:`_sweep_s`).

    The tests ask for S's points one after another, and a point swept holds some tens of
    megabytes, so the one swept last is released when another is asked for.
    """

    def __init__(self, model):
        self.model, self.held = model, None

    def point(self, s_point):
        """The ItemSpace of S point ``s_point``, every cell the splice compares read."""
        if self.held != s_point:
            self.release()
            _sweep_s(_point(self.model, s_point))
            self.held = s_point
        return _point(self.model, s_point)

    def release(self):
        """Release every point the model holds."""
        for key in list(self.model.Projection.itemspaces):
            _release(self.model, key)
        self.held = None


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
                       model_point_file=TABLE, edits=dict(edits or {}))


def _read_edited(tmp_path, edit, edits=None):
    """PER_FR_SEC read from a copy whose SEC table is ``edit(_committed())``."""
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


def _refused(call, message):
    """``call()`` raises ``ValueError`` with ``message``, whole, inside modelx's wrapper.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message on the second line of its text and the formula's source after them, so the
    message is that line (:func:`_raised`): the source holds the text of every other refusal
    of the cell.
    """
    with pytest.raises(Exception) as excinfo:
        call()
    assert _raised(excinfo.value) == f"ValueError: {message}"


def _break(model, cell, text, broken):
    """Write ``broken`` for ``text``, which must stand once, in ``cell``'s formula."""
    cells = model.Projection.cells[cell]
    source = cells.formula.source
    assert source.count(text) == 1, (cell, text, source.count(text))
    cells.formula = source.replace(text, broken)


def _checks(proj):
    """The names of the checks that do not hold on ``proj``."""
    return [name for name in proj.cells if name.startswith("check_")
            and not name.endswith("_resid") and proj.cells[name]() is not True]


def _same(table):
    """The edit that changes nothing."""
    return table


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the cells it leaves.

    :func:`fr_sec_support.sweep` reaches no cell a report leaves unread, such as the
    in-force weighted account, and a cell S never evaluates is compared nowhere.  So every
    cell without a parameter is evaluated here, every monthly one over the frame, and each
    keyed by a timing or a kind at every one of them.
    """
    sweep(proj)
    for name, cells in proj.cells.items():
        if not cells.parameters:
            cells()
        for t in range(proj.proj_len() if "t" in cells.parameters else 0):
            if cells.parameters == ("t",):
                cells(t)
            elif name in TIMED:
                for timing in TIMED[name]:
                    if timing != "BEF_NB":              # SEC's alone
                        cells(t, timing)
            else:                                       # claim_pp and claims
                for kind in KINDS + ((None,) if name == "claims" else ()):
                    cells(t, kind)


def _compare(s_proj, sec_proj, month, exempt=frozenset(), inflated=()):
    """Where SEC's row departs from S's point from S month ``month`` on.

    First the two monthly reports S has, ``result_cf`` and ``result_state``, SEC row ``t``
    against S row ``t + month``, frames ending together, every column but ``inflated``.
    Then every cell of S's but :data:`SPLICE_EXEMPT` and ``exempt``, at every argument S
    cached inside its frame from ``month`` on, moved onto SEC's clock, S's timing and kind
    strings mapped onto SEC's codes (``fr_sec_support.codes``).  Both to 1e-9 relative with
    no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes
    an error of 1 % in any value below 1e-7.  The residuals of :data:`FLOORS` alone are held
    each at its own.  Every cell not left out must have been compared somewhere, so that one
    S never evaluated does not pass for one that agrees.  Returns the mismatch lines, empty
    when the row is S's.
    """
    skip = SPLICE_EXEMPT | exempt
    unread = [name for name, cells in s_proj.cells.items() if name not in skip
              and not any("t" not in cells.parameters
                          or args[cells.parameters.index("t")] >= month
                          for args in _cached_args(cells))]
    assert not unread, f"S cells the row is compared with nowhere: {unread}"
    found = []
    for report in ("result_cf", "result_state"):
        theirs, mine = s_proj.cells[report](), sec_proj.cells[report]()
        found += [f"{report}: {line}" for line in frame_mismatches(
            theirs, mine, t_offset=month, atol=0.0,
            columns=[c for c in theirs.columns if c not in inflated])]
    found += twin_mismatches(s_proj, sec_proj, t_offset=month, exempt=skip | set(FLOORS),
                             atol=0.0, codes=codes(sec_proj))
    for name, floor in FLOORS.items():
        for t in range(max(-month, 0), sec_proj.proj_len()):
            theirs, mine = s_proj.cells[name](month + t), sec_proj.cells[name](t)
            if not abs(mine - theirs) <= floor(sec_proj, t) + 1e-9 * abs(theirs):
                found.append(f"{name}({t}): S {theirs!r}, SEC {mine!r}")
    return found


def _apart(s_proj, sec_proj, month, names):
    """Which of ``names``, cells of S's, the row departs from S in, each compared alone:
    :func:`_compare` lists fifty lines of cells at the most."""
    return [name for name in names if twin_mismatches(
        s_proj, sec_proj, t_offset=month, exempt=set(s_proj.cells) - {name}, atol=0.0,
        limit=1, codes=codes(sec_proj))]


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 1.8 % expense inflation compounds from S's valuation date in S
    and from the row's own here (D7), so on a row valued after S's date :data:`INFLATED`'s
    three columns, and :data:`INFLATION_CELLS`, differ by design and are left out; the
    inflation test holds them.  Every other column and cell must agree, to 1e-9 relative,
    with no absolute floor but on the residuals.
    """
    if month == 0:
        return _compare(s_proj, sec_proj, month)
    return _compare(s_proj, sec_proj, month, INFLATION_CELLS, INFLATED)


def _case_id(kind, s_point, month):
    """A case's id: ``point2-d12``, or ``point2-k3`` if opened later."""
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
    """PER_FR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """PER_FR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """PER_FR_S read in place, as committed, its points swept one at a time (_Swept)."""
    swept = _Swept(mx.read_model(model_path(TWIN), name=_name("s")))
    yield swept
    _close(swept.model)


class _Splices:
    """The splice's two pairs of models, S and SEC on the same inputs, each made when first
    asked for and closed at the module's end.

    S is read from a copy of the product directory whose table has the variants appended and
    whose glide path and exit table step every year (:data:`SPLICED_TABLES`), and SEC on the
    same two, on a model point table of its own, built by the generator from the registered
    spec with its rows replaced by the cases this run selects, the core or the full grid
    (:func:`_selected`), out of this S model, so each row opens with the state of the very
    run it is compared with.  :data:`SPLICED_REFS` are set in both before either evaluates
    anything, and :data:`FALLING_REFS` in the pair of :data:`FALLING`.  No input table moves
    with ``d``: PER's one valuation-clock input is the ``inflation_rate`` Reference.

    An S point is swept when a case compares a row with it, and held until another is asked
    for (:class:`_Swept`); each SEC row is projected by the case that compares it and
    released once compared (:func:`_settle`).
    """

    def __init__(self, root):
        self.root, self.pairs = root, {}

    def pair(self, s_point):
        """The pair ``s_point`` belongs to: S's points (:class:`_Swept`) and SEC."""
        falling = s_point in FALLING
        if falling not in self.pairs:
            root = self.root / ("falling" if falling else "main")
            refs = FALLING_REFS if falling else SPLICED_REFS
            s = _set_refs(mx.read_model(
                temp_inputs(root / "s", model_path(TWIN), edits=SPLICED_TABLES,
                            model_points=_s_table_with_variants()),
                name=_name("s_spliced")), refs)
            spec = dataclasses.replace(
                SPEC, future=tuple(case for case in _selected(FUTURES, CORE_FUTURES)
                                   if (case[0] in FALLING) == falling),
                derived=tuple((p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                              if (p in FALLING) == falling))
            table, _ = build_sec_table(spec, s)
            sec = _set_refs(mx.read_model(_sec_inputs(root / "sec", table, SPLICED_TABLES),
                                          name=_name("sec_spliced")), refs)
            for key in point_keys(s):
                _release(s, key)
            self.pairs[falling] = _Swept(s), sec
        return self.pairs[falling]

    def close(self):
        """Close every model read, S's after SEC's."""
        for s, sec in self.pairs.values():
            _close(sec)
            _close(s.model)


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """The splice's models, a pair made when first asked for (:class:`_Splices`)."""
    splices = _Splices(tmp_path_factory.mktemp("spliced"))
    yield splices
    splices.close()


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
    balance, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  ``{"negative": [...], "early": [...],
    "ahead": [...], "raised": [...], "calls": n}``: every cached call with a negative
    argument, a month or a plan year; every precedent keyed by a month before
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


def _pays(p, t):
    """The three amounts a death in month ``t`` is the greatest or the least of: the account
    less the charge the plan bears as it closes, the base, which bears none, and the floor's
    cap."""
    return p.av_pp(t) - p.mgmt_charge_exit_pp(t), p.death_floor_pp(t), p.death_floor_cap


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening column at values it
# could be mistaken at, and each clock's event as month 0's own and as the month's before.
#  Later in the frame, every branch and both sides of each min and max the full grid
# reaches.  The other sides, which no row of the grid reaches, are other tests': the cap on
# mortality and the omega age, which no shipped rate meets; a rebalancing that finds the
# plan on its target, which the splice's glide path, a share of its own at every year, never
# does, and the twins of the points on 0 % do; and a tolerance above S's, which the plan of
# ten billion euros has.
AT_VALUATION = {
    "a count below 1": lambda x: 0.0 < x.pols_if_init() < 1.0,
    "a count above 1": lambda x: x.pols_if_init() > 1.0,
    "no count, before the plan is opened": lambda x: (
        x.pols_if_init() == 0.0 < x.policy_count()),
    "two supports, apart": lambda x: (
        0.0 < x.av_euro_pp_init() != x.av_uc_pp_init() > 0.0),
    "a base below the balance": lambda x: (
        0.0 < x.death_floor_pp_init() < x.av_pp_at(0, "BEF_REBAL")),
    "a base above it": lambda x: x.death_floor_pp_init() > x.av_pp_at(0, "BEF_REBAL") > 0.0,
    "a base below 0": lambda x: x.death_floor_pp_init() < 0.0,
    "a base below the balance that month 0's death is paid": lambda x: (
        x.pols_if_init() > 0.0 and x.floor_in_force(0)
        and x.av_pp_at(0, "BEF_REBAL") > x.death_floor_pp(0) > _pays(x, 0)[0]),
    "the anniversary month's charge as month 0's own event": lambda x: (
        x.is_anniv(0) and x.mgmt_charge_pp(0) > 0.0 == x.mgmt_charge_exit_pp(0)),
    "the rebalancing and the versement as month 0's own": lambda x: (
        x.duration_mth_init() > 0 and x.is_plan_boy(0) and x.switch_pp(0) != 0.0
        and x.premium_pp(0) > 0.0),
    "a month after them": lambda x: x.duration_mth_init() % 12 == 1,
    "the middle of a plan year": lambda x: x.duration_mth_init() % 12 == 6,
    "an exit in month 0 charged for the months before the valuation date": lambda x: (
        x.duration_mth_init() % 12 == 6
        and x.mgmt_charge_exit_pp(0) > 6.5 / 12.0 * x.av_pp(0) * x.charge_uc),
    "the first plan year": lambda x: 0 < x.duration_mth_init() < 12,
    "the last, no rebalancing to come": lambda x: (
        x.proj_years() == 0 and x.duration_mth_init() % 12 != 0),
    "a month left": lambda x: x.proj_len() == 1,
    "the last month of the transfer indemnity": lambda x: (
        x.duration_mth_init() == 59 and x.transfer_indemnity_rate(0) > 0.0
        == x.transfer_indemnity_rate(1)),
    "the first without it": lambda x: (
        x.duration_mth_init() == 60 and x.transfer_indemnity_rate(0) == 0.0),
    "the last month the floor covers": lambda x: (
        x.floor_in_force(0) and not x.floor_in_force(1)),
    "the first without it, by age": lambda x: (
        x.is_plan_boy(0) and x.death_floor_flag() and not x.floor_in_force(0)),
    "no floor": lambda x: not x.death_floor_flag(),
    "a step of the shipped glide path in month 1": lambda x: (
        x.is_anniv(0) and x.years_to_horizon(0) in (11, 6, 3)),
}
IN_FRAME = {
    "new business": lambda x, t: x.pols_new_biz(t) > 0.0,
    "a base above the account past its cover": lambda x, t: (
        x.is_active(t) and x.death_floor_flag() and not x.floor_in_force(t)
        and x.death_floor_pp(t) > x.av_pp(t)),
    "new business on both supports, its base not its money": lambda x, t: (
        x.pols_new_biz(t) > 0.0 and min(x.av_euro_pp_init(), x.av_uc_pp_init()) > 0.0
        and x.death_floor_pp_init() != x.av_euro_pp_init() + x.av_uc_pp_init()),
    "a versement": lambda x, t: x.premium_pp(t) > 0.0,
    "a rebalancing without one": lambda x, t: x.switch_pp(t) != 0.0 == x.premium_pp(t),
    "a switch from units to the euro support": lambda x, t: x.switch_pp(t) > 0.0,
    "one from the euro support to units": lambda x, t: x.switch_pp(t) < 0.0,
    "a switch whose charge the euro support bears in part": lambda x, t: (
        x.switch_pp(t) < 0.0 < x.arbitrage_charge_rest_pp(t) < x.arbitrage_charge_pp(t)),
    "one whose charge the units cannot bear": lambda x, t: (
        x.switch_pp(t) > 0.0 < x.arbitrage_charge_rest_pp(t)),
    "a charge inside the frame": lambda x, t: t > 0 and x.mgmt_charge_pp(t) > 0.0,
    "an exit charged to date": lambda x, t: x.mgmt_charge_exit_pp(t) > 0.0,
    "an exit in the twelfth month, charged the year's": lambda x, t: (
        x.is_anniv(t) and x.claims(t, "EARLY_RELEASE") > 0.0),
    "a death paid the account": lambda x, t: (
        x.floor_in_force(t) and _pays(x, t)[0] > min(_pays(x, t)[1:])),
    "a death paid the base": lambda x, t: (
        x.floor_in_force(t) and _pays(x, t)[2] > _pays(x, t)[1] > _pays(x, t)[0]),
    "a base the account is above but for the charge": lambda x, t: (
        x.floor_in_force(t) and x.av_pp(t) > x.death_floor_pp(t) > _pays(x, t)[0]),
    "a death paid the cap": lambda x, t: (
        x.floor_in_force(t) and _pays(x, t)[1] > _pays(x, t)[2] > _pays(x, t)[0]),
    "an account above the cap under a base above both": lambda x, t: (
        x.floor_in_force(t) and _pays(x, t)[1] > _pays(x, t)[2] < _pays(x, t)[0]),
    "a death past the floor": lambda x, t: (
        x.death_floor_flag() and x.is_active(t) and not x.floor_in_force(t)),
    "a transfer that bears the indemnity": lambda x, t: (
        x.claims(t, "TRANSFER") > 0.0 and x.transfer_indemnity_rate(t) > 0.0),
    "one that does not": lambda x, t: (
        x.claims(t, "TRANSFER") > 0.0 == x.transfer_indemnity_rate(t)),
    "a level mortality": lambda x, t: x.mort_basis() == "flat" and x.pols_death(t) > 0.0,
    "the mortality table": lambda x, t: x.mort_basis() == "table" and x.pols_death(t) > 0.0,
    "more years to the horizon than the glide path holds": lambda x, t: (
        x.years_to_horizon(t) > x.data.allocation_grid().loc["prudent"].index.max()),
    "more plan years than the exit table": lambda x, t: (
        x.is_active(t) and x.plan_year(t) > x.data.exit_table().loc["c1"].index.max()),
    "an annuity commuted": lambda x, t: x.pols_maturity(t) > 0.0 and x.is_commuted(),
    "one handed over": lambda x, t: x.annuity_conversion(t) > 0.0,
    "a capital and nothing converted": lambda x, t: (
        x.claims(t, "MATURITY") > 0.0 == x.annuity_share()),
    "everything converted": lambda x, t: (
        x.pols_maturity(t) > 0.0 and x.annuity_share() == 1.0),
    "a capital in instalments": lambda x, t: (
        x.pols_maturity(t) > 0.0 and x.capital_instalments() > 1),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


# The residuals whose exact value is 0 on every row.
ZERO_RESIDUALS = ("check_pols_roll_fwd_resid", "check_av_roll_fwd_resid",
                  "check_floor_identity_resid")


def _partings(s_proj, sec_proj, month):
    """How far each residual of :data:`FLOORS` parts from S's over the row's frame, at the
    most, and each of :data:`ZERO_RESIDUALS` from the 0 it stands for, as a share of the
    floor it is compared at."""
    out, months = {}, range(max(-month, 0), sec_proj.proj_len())
    assert len(months) == sec_proj.proj_len() + min(month, 0) > 0, month
    for name, floor in FLOORS.items():
        theirs, mine = s_proj.cells[name], sec_proj.cells[name]
        out[name] = max(max(abs(theirs(month + t) - mine(t)),
                            abs(mine(t)) if name in ZERO_RESIDUALS else 0.0)
                        / floor(sec_proj, t) for t in months)
    return out


def _settle(spliced, records, case):
    """Record what the later tests need of a row of the splice, and release it.

    ``case`` is the row's (row_kind, S point, source_mth).  A T2 or T3 case calls this once
    it has compared the row, whatever the comparison found, so the row is released either
    way.  The record is :func:`_rule_breaches`'s, with the row's :func:`_branches` and its
    :func:`_partings`, and a row that raises is recorded as raising, which the rules test
    reports.
    """
    s, sec = spliced.pair(case[1])
    key = _row_key(sec, *case)
    try:
        proj = projection(sec, key)
        record = _rule_breaches(proj)
        record["branches"] = _branches(proj)
        record["partings"] = _partings(s.point(case[1]), proj, case[2])
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "raised": [], "calls": 0,
                  "branches": set(), "partings": {}, "failed": _raised(err)}
    finally:
        _release(sec, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    return records.get(case) or _settle(spliced, records, case)


# ---------------------------------------------------------------------------
# T2 -- the splice


@pytest.mark.parametrize(
    "kind, s_point, month",
    [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
def test_an_in_force_point_continues_its_s_projection(spliced, splice_records, kind,
                                                      s_point, month):
    """Opened with S's state at month d, the point is S from d on, in every cell of S's.

    This is the test that says the opening state is complete: a state the SEC row did not
    carry, or carried from the wrong instant, would make SEC part from S here, and nowhere
    else.  It is the only one that tells the two clocks apart, because on every twin the
    plan years and the projection years turn together: here the row's month 0 is any month
    of its plan year, so a versement, a rebalancing, a charge, an exit rate, an age or a
    year to the horizon left on ``t`` falls in another month, or reads another row.  The
    frame comparisons read SEC row ``t`` against S row ``t + d`` in every column of
    ``result_cf`` and ``result_state``, and fail frames that end apart.  The cell comparison
    then evaluates every cell of S's but :data:`SPLICE_EXEMPT`, at every argument S cached
    inside its own frame from month ``d`` on, moved onto SEC's clock: the counts at each
    timing, the two supports before and after each event of the month, the base, the rates,
    the two charges and the benefit of each kind among them.  Each compares to 1e-9 relative
    with no absolute floor, but the residuals, each at its own (:func:`_compare`).  An S
    cell this model lacked would fail it.

    The row is then recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced.pair(s_point)
    key = _row_key(sec, kind, s_point, month)
    s_proj, sec_proj = s.point(s_point), projection(sec, key)
    try:
        assert sec_proj.proj_len() == TERM[s_point] - month
        assert sec_proj.duration_mth_init() == HELD[s_point] + month
        assert _compare(s_proj, sec_proj, month) == []
    finally:
        _settle(spliced, splice_records, (kind, s_point, month))


# How many rows of one S point the every-month test reads at a time.
ROWS_AT_ONCE = 48


@pytest.mark.parametrize("s_point", [pytest.param(p, id=f"point{p}", marks=FULL_ONLY)
                                     for p in (*S_POINTS, *VARIANTS) if p != 14])
def test_every_month_of_a_point_continues_its_s_projection(spliced, tmp_path, s_point):
    """The splice at every month of a point's frame, not the named ones alone.

    A plan may be valued in any month, and the months the grid names are the ones where an
    event falls: here each S point and variant but the one of 744 months is restated at
    every month S projects, and compared as the grid's rows are (:func:`_compare`), every
    check of the row closing.  A table of :data:`ROWS_AT_ONCE` rows is read at a time.
    """
    s, _ = spliced.pair(s_point)
    refs, compared = FALLING_REFS if s_point in FALLING else SPLICED_REFS, []
    table, _ = build_sec_table(dataclasses.replace(SPEC, future=(), derived=tuple(
        (s_point, d) for d in range(1, TERM[s_point]))), s.model)
    s.release()
    s_proj, twin = s.point(s_point), table["point_id"] == s_point
    for first in range(1, TERM[s_point], ROWS_AT_ONCE):
        months = range(first, min(first + ROWS_AT_ONCE, TERM[s_point]))
        rows = table[twin | ((table["row_kind"] == "derived")
                             & table["source_mth"].isin(months))]
        sec = _set_refs(mx.read_model(
            _sec_inputs(tmp_path / f"from_{first}", rows, SPLICED_TABLES),
            name=_name("every_month")), refs)
        try:
            for d in months:
                key = _row_key(sec, "derived", s_point, d)
                row = projection(sec, key)
                assert row.proj_len() == TERM[s_point] - d
                assert _compare(s_proj, row, d) == [], d
                assert _checks(row) == [], d
                compared.append(d)
                _release(sec, key)
        finally:
            _close(sec)
    assert compared == list(range(1, TERM[s_point]))


# ---------------------------------------------------------------------------
# T3 -- future new business


@pytest.mark.parametrize(
    "s_point, k",
    [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
     for case in FUTURES])
def test_future_new_business_is_the_s_projection_k_months_on(spliced, splice_records,
                                                             s_point, k):
    """Opened k months after the valuation date, the point is S's projection k months on.

    SEC rows ``k ..`` are S rows ``0 ..``, ending together at the horizon, in ``result_cf``
    and ``result_state``; and every cell of S's but :data:`SPLICE_EXEMPT` agrees at every
    argument S cached inside its own frame, moved ``k`` later, as the splice compares them
    (:func:`_compare`).  An S cell this model lacked would fail it.  Before the plan is
    opened every column of the three monthly reports is an exact zero, the money it will
    bring among them, and in month ``k`` that money and the plans arrive together, the money
    as no versement.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no read
    keyed by a plan year or an attained age (:data:`KEYED_READS`) has been evaluated at a
    month before the plan is opened.  A count recursion based at ``t == 0`` rather than at
    ``t_entry()``, or a rate that reads its table before asking whether the plan is on the
    books, still gives the right numbers.

    The rows before it are asserted present before they are asserted zero, in each report: a
    frame that opened with the plan would have none, its zeros would hold of nothing, and
    the comparisons with S, which start there, would not see it.  The row is then recorded
    for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced.pair(s_point)
    key = _row_key(sec, "future", s_point, -k)
    s_proj, sec_proj = s.point(s_point), projection(sec, key)
    try:
        assert _compare(s_proj, sec_proj, -k) == []
        assert sec_proj.proj_len() == TERM[s_point] + k
        for report in REPORTS:
            frame = sec_proj.cells[report]()
            assert list(frame.index[:k]) == list(range(k)), report
            assert (frame.loc[:k - 1] == 0.0).all().all(), report
        assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == s_proj.pols_if_init()
        assert sec_proj.pols_if_init() == 0.0
        money = sec_proj.av_euro_pp_init() + sec_proj.av_uc_pp_init()
        assert sec_proj.av_pp_at(k, _code(sec_proj, "BEF_REBAL")) == money > 0.0
        assert sec_proj.av_pp_at(k - 1, _code(sec_proj, "EOM")) == 0.0
        read = {name: [args[0] for args in _cached_args(sec_proj.cells[name])]
                for name in KEYED_READS}
        assert all(len(months) >= TERM[s_point] for months in read.values()), read
        early = {name: [t for t in months if t < k] for name, months in read.items()}
        assert not any(early.values()), f"read before the plan is opened: {early}"
    finally:
        _settle(spliced, splice_records, ("future", s_point, -k))


# ---------------------------------------------------------------------------
# The comparison itself


def test_the_comparison_sees_an_error_an_absolute_floor_would_pass(tmp_path):
    """T2 and T3 compare with no absolute floor, in both reports and cell by cell.

    The anchor cell restated at 66 stands for a millionth of a plan in S, so that every
    count and every flow of it is small: the transfers of a month are near 3e-5 of a euro.
    With the splice's References in both models the row is S's; and with the monthly
    transfer rate one part in a million too high, :func:`_compare` names it in each report
    and cell by cell.  At the harness's default floor of 1e-9 not one of the three would
    show it (USLIB-SEC-PLAN.md §5.2, T2, precised at M11).
    """
    points = _set("pols_if_init", [1], 1e-6)(_s_table())
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                            model_points=points), name=_name("small_s")),
                  SPLICED_REFS)
    sec = None
    try:
        table, _ = build_sec_table(
            dataclasses.replace(SPEC, derived=((1, 66),), future=()), s)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table),
                                      name=_name("small")), SPLICED_REFS)
        sp = _point(s, 1)
        _sweep_s(sp)
        assert _compare(sp, _row(sec, "derived", 1, 66), 66) == []
        _release(sec, _row_key(sec, "derived", 1, 66))
        _break(sec, "transfer_out_rate_mth", "(1.0 - transfer_out_rate(t))",
               "(1.0 - (1.0 + 1e-6) * transfer_out_rate(t))")
        p = _row(sec, "derived", 1, 66)
        assert 0.0 < p.transfer_out_rate_mth(0) - sp.transfer_out_rate_mth(66) < 1e-9
        found = _compare(sp, p, 66)
        unseen = [where for where in ("result_cf: ", "result_state: ")
                  if not any(line.startswith(where) for line in found)]
        assert not unseen, (unseen, found[:5])
        named = ["transfer_out_rate_mth", "pols_transfer", "pols_if"]
        assert _apart(sp, p, 66, named) == named
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_the_residuals_floors_pass_rounding_alone(spliced, splice_records, sec_model,
                                                  grid):
    """Each residual's floor is a tenth of its check's tolerance and ten times its rounding.

    At or above the tolerance of the check that holds it, a comparison with S would hold
    nothing the check does not; within reach of the rounding, it would fail on a machine
    that rounds otherwise.  So each floor of :data:`FLOORS` is in each month a tenth of what
    its check tolerates then, as the check's docstring states it (:func:`_tolerance`), and
    on every row of the grid no residual parts from S's, or from the 0 it stands for, by
    more than a tenth of its floor (:func:`_partings`).
    """
    for point_id in (1, 12, 13, 17, 25):
        p = _point(sec_model, point_id)
        for name, floor in FLOORS.items():
            for t in range(p.t_entry(), p.proj_len()):
                assert floor(p, t) == pytest.approx(_tolerance(p, name, t) / 10.0,
                                                    rel=1e-12), (name, t)
    cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
    worst = {name: 0.0 for name in FLOORS}
    for case in cases:
        partings = _record_of(spliced, splice_records, case)["partings"]
        assert set(partings) == set(FLOORS), case
        for name, share in partings.items():
            worst[name] = max(worst[name], share)
    assert cases and all(share <= 0.1 for share in worst.values()), worst
    assert all(worst[name] > 0.0 for name in ZERO_RESIDUALS), worst


def test_every_cell_a_comparison_leaves_out_departs_from_s(spliced, sec_model, s_model):
    """Each cell a comparison with S leaves out is one it must.

    A cell exempted without need is compared nowhere, and an error in it passes.  So each S
    cell of :data:`SPLICE_EXEMPT` departs from S on the anchor cell restated mid-year, on
    the splice's inputs, each argument S cached moved onto SEC's clock; and each of
    :data:`INFLATION_CELLS`, which :func:`_continues_s` leaves out, on the committed row at
    85, at the shipped inflation.  The conventions hold the spec's own exemptions so on the
    twins (T1).
    """
    s, sec = spliced.pair(1)
    for s_points, model, case, left_out in (
            (s, sec, ("derived", 1, 6), SPLICE_EXEMPT),
            (s_model, sec_model, ("derived", 1, 85), INFLATION_CELLS)):
        s_proj, key = s_points.point(1), _row_key(model, *case)
        names = sorted(left_out & set(s_proj.cells))
        assert len(names) >= 5, names
        needless = [name for name in names if not twin_mismatches(
            s_proj, projection(model, key), t_offset=case[2],
            exempt=set(s_proj.cells) - {name}, atol=0.0, limit=1,
            codes=codes(projection(model, key)))]
        assert not needless, f"left out, and S's: {needless}"
        if model is not sec_model:
            _release(model, key)


def test_every_twin_is_s_bit_for_bit(sec_model, s_model):
    """On S's twelve points the model is ``PER_FR_S``, to the last bit.

    T1 holds the three points S opens in their first year, to 1e-9, and leaves out the nine
    it opens in force.  Here every cell of S's agrees exactly on all twelve, at every
    argument S cached, at the shipped assumptions, each support's balance at its four
    timings among them: a support formed in one cell a month does S's operations in S's
    order, so every number the notes and ``test_per_assurance_fr.py`` hold of S is this
    model's.  The two reports S indexes by a projection year agree too, every column, since
    on these points it is a plan year.  ``pols_if_init`` is S's count on a plan in force,
    and 0 on the three opened at the valuation date, whose count is here the month's new
    business; and the plan's months are ``t`` plus those it was in force, where S's are
    ``t``.
    """
    table = sec_model.Data.model_point_table()
    twins = table.index[table["row_kind"] == "twin"].tolist()
    assert twins == list(S_POINTS)
    for point_id in twins:
        s_proj, p = s_model.point(point_id), _point(sec_model, point_id)
        assert len(s_proj.cells["av_euro_pp_at"]) >= 4 * s_proj.proj_len(), point_id
        assert twin_mismatches(
            s_proj, p, exempt=TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"duration_mth"},
            rtol=0.0, atol=0.0, codes=codes(p)) == [], point_id
        for annual in ("result_cf_annual", "result_state_annual"):
            assert s_proj.cells[annual]().equals(p.cells[annual]()), (point_id, annual)
        count, held = s_proj.pols_if_init(), HELD[point_id]
        assert (point_id in NEW_BUSINESS) == (held == 0)
        assert (p.pols_if_init(), p.pols_new_biz(0)) == (
            (count, 0.0) if held else (0.0, count))
        assert [p.duration_mth(t) - s_proj.duration_mth(t)
                for t in range(p.proj_len())] == [held] * p.proj_len()


# ---------------------------------------------------------------------------
# The two clocks, one read at a time

# Each month and year PER_FR_S reads, moved to the other clock, as (what, the cell, the text
# of its formula, the text in its place, the splice rows that must say so, and the cells
# they must name).  Those on the plan's clock are moved to t, as a formula left as S writes
# it would stand; the plan's year stands behind the exit table, the transfer indemnity, the
# age, and through the age the mortality table, the glide path and the floor's cessation,
# and each is moved alone where it is read.  Those on t are moved to the plan's clock.
_T_YEAR = "(duration_mth_init() // 12 + t // 12)"
CLOCK_READS = [
    ("the versement", "premium_pp", "if not is_plan_boy(t):",
     "if not (is_active(t) and t % 12 == 0):", ((1, 6), (16, 13)), ("premium_pp",)),
    ("the rebalancing", "switch_pp", "if not is_plan_boy(t):",
     "if not (is_active(t) and t % 12 == 0):", ((1, 6), (11, 60 + 6)), ("switch_pp",)),
    ("the management charge of the supports", "av_euro_pp", "if not is_anniv(t):",
     "if t % 12 != 11:", ((1, 6), (4, 13)), ("av_euro_pp",)),
    ("the same of the units", "av_uc_pp", "if not is_anniv(t):", "if t % 12 != 11:",
     ((1, 6), (4, 13)), ("av_uc_pp",)),
    ("the same of the two together", "mgmt_charge_pp", "if not is_anniv(t):",
     "if t % 12 != 11:", ((1, 6), (4, 13)), ("mgmt_charge_pp",)),
    ("the charge the switch's source cannot bear", "arbitrage_charge_rest_pp",
     "if not is_plan_boy(t):", "if not (is_active(t) and t % 12 == 0):",
     ((4, 13), (15, 13)), ("arbitrage_charge_rest_pp", "av_euro_pp")),
    ("the exit charge's months", "mgmt_charge_exit_pp", "duration_mth(t) % 12 + 1",
     "t % 12 + 1", ((1, 6), (3, 59)), ("mgmt_charge_exit_pp", "claim_pp")),
    ("the exit charge's anniversary", "mgmt_charge_exit_pp", "or is_anniv(t):",
     "or t % 12 == 11:", ((1, 6), (3, 59)), ("mgmt_charge_exit_pp", "claim_pp")),
    ("the exit table's year, on a release", "early_release_rate", "plan_year(t)",
     f"({_T_YEAR} + 1)", ((1, 6), (2, 47)), ("early_release_rate",)),
    ("the same, on a transfer", "transfer_out_rate", "plan_year(t)", f"({_T_YEAR} + 1)",
     ((1, 6), (2, 47)), ("transfer_out_rate",)),
    ("the transfer indemnity's five years", "transfer_indemnity_rate",
     "is_active(t) and plan_year(t)", f"is_active(t) and ({_T_YEAR} + 1)",
     ((1, 35), (3, 59)), ("transfer_indemnity_rate",)),
    ("the age mortality is read at", "mort_rate", "min(age(t), omega_age)",
     f"min(age_at_entry() + {_T_YEAR}, omega_age)", ((3, 6), (13, 30)), ("mort_rate",)),
    ("the glide path", "years_to_horizon", "return retirement_age() - age(t)",
     f"return retirement_age() - age_at_entry() - {_T_YEAR}", ((1, 6), (12, 263)),
     ("years_to_horizon", "alloc_euro", "switch_pp")),
    ("the floor's cessation", "floor_in_force", "and age(t) + 1 <",
     f"and age_at_entry() + {_T_YEAR} + 1 <", ((9, 35), (14, 611)), ("floor_in_force",)),
    ("the settlement's month", "pols_maturity", "if t != proj_len() - 1:",
     "if t % 12 != 11 or t < proj_len() - 12:", ((1, 6), (4, 13)), ("pols_maturity",)),
]


@pytest.fixture(scope="module")
def clocks(spliced, tmp_path_factory):
    """A SEC model on the splice's inputs whose formulas a test may move and put back, its
    rows those :data:`CLOCK_READS` names and S's twins."""
    s, _ = spliced.pair(1)
    rows = tuple(dict.fromkeys(row for *_, rows, _ in CLOCK_READS for row in rows))
    table, _ = build_sec_table(dataclasses.replace(SPEC, derived=rows, future=()), s.model)
    s.release()
    model = _set_refs(mx.read_model(
        _sec_inputs(tmp_path_factory.mktemp("clocks"), table, SPLICED_TABLES),
        name=_name("clocks")), SPLICED_REFS)
    yield model
    _close(model)


@pytest.mark.parametrize("what, cell, text, moved, rows, named", CLOCK_READS,
                         ids=[c[0] for c in CLOCK_READS])
def test_a_read_moved_to_the_other_clock_is_seen_off_the_anniversary(spliced, clocks, what,
                                                                     cell, text, moved,
                                                                     rows, named):
    """Each read on the plan's clock is one no twin can hold there, and the splice does.

    A cell left on ``t``, as ``PER_FR_S`` writes it, is right on every point S has, since
    each is a whole number of years old.  So each of S's month and year reads that this
    model moved to the plan's clock is moved back in turn, in the model's own formula
    (:data:`CLOCK_READS`): the twin of S point 1 is S's still, every cell, and each row
    valued between two anniversaries parts from S in the cells named.  So does the
    settlement's month, which is the frame's end and not a year's.
    """
    s, _ = spliced.pair(1)
    cells = clocks.Projection.cells[cell]
    source = cells.formula.source
    _break(clocks, cell, text, moved)
    try:
        twin = _row(clocks, "twin", 1, 0)
        assert _compare(s.point(1), twin, 0) == [], what
        for s_point, d in rows:
            row = _row(clocks, "derived", s_point, d)
            assert _compare(s.point(s_point), row, d) != [], (what, s_point, d)
            assert _apart(s.point(s_point), row, d, named) == list(named), (s_point, d)
    finally:
        cells.formula = source
        for key in list(clocks.Projection.itemspaces):
            _release(clocks, key)


def test_the_reads_on_the_valuation_clock_are_the_same_for_every_point(sec_model):
    """Three things run on ``t``, for a plan of any age: the credit, the expense's inflation
    and the projection years.

    The monthly returns take no month at all, and one month of either is a twelfth power of
    its annual rate wherever the month falls; the expense a plan in force costs in month
    ``t`` is one number on every point; and ``result_cf_annual`` sums rows ``12 y`` to
    ``12 y + 11`` whatever plan years they belong to, so that its rows are the same twelve
    months on each.
    """
    each = {}
    for key in point_keys(sec_model):
        p = projection(sec_model, key)
        assert (1.0 + p.return_euro_mth()) ** 12 == pytest.approx(1.0338, rel=1e-13)
        assert (1.0 + p.return_uc_mth()) ** 12 == pytest.approx(1.05, rel=1e-13)
        for t in range(p.t_entry(), p.proj_len()):
            carried = (p.av_euro_pp_at(t, _code(p, "BOM")),
                       p.av_euro_pp_at(t, _code(p, "BEF_CHARGE")))
            assert carried[1] == carried[0] * (1.0 + p.return_euro_mth()), (key, t)
            each.setdefault(t, set()).add(round(p.expenses(t) / p.pols_if(t), 12))
        flows, annual = p.result_cf(), p.result_cf_annual()
        assert list(annual.index) == list(range((p.proj_len() + 11) // 12)), key
        for y in annual.index:
            months = flows.loc[12 * y:12 * y + 11]
            assert annual.at[y, "premiums"] == pytest.approx(
                math.fsum(months["premiums"]), rel=1e-13, abs=0.0), (key, y)
    assert len(each) == 384 and all(len(costs) == 1 for costs in each.values())


# ---------------------------------------------------------------------------
# D11's R1 and R2, and D3's closed-form clock


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(spliced,
                                                                        splice_records,
                                                                        grid):
    """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

    Each is a rule of how the model computes, not of what, so no number shows a breach, and
    on a plan opened at ``t = 0`` the clocks coincide and hide it from T1 too.  The splice's
    rows are plans in force at every month T2 names, the variants among them, and plans
    opened later, and on each the reports, the checks and the full sweep are run first
    (:func:`_rule_breaches`):

    * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and a
      compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A plan month
      turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on a plan
      in force past it.
    * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from ``t_entry()``
      on read a month before it.  On a plan opened later a recursion based at ``t == 0``
      reads the zeros before it, so no number shows it and no argument goes negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
      model admits none (:data:`LOOK_AHEAD`).
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``FRLIB_SEC_FULL=1``.  The closed-form clock
    and the recursion depth are asserted on the committed model, in the tests after this
    one.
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
    assert not early, f"read before the plan is opened from the books: {early[:10]}"
    assert not ahead, f"read beyond t + 1: {ahead[:10]}"


def test_the_plans_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the plan's clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate it
      at all 501 months from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.  A
      forward recursion, through ``t - 1``, finds the month before already cached and stays
      shallow, which is why D3 is asserted on its own.  A backward recursion over the frame,
      through ``t + 1``, keeps every step within the look-ahead but opens a chain as long as
      the frame, which a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 524               # the anchor cell, 24 months in
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"
    assert record["swept"] == len(_committed())


# The longest frame proj_len() admits, proj_len_max months on the books, from 18, the least
# age a plan is opened at, to 80 (issue_age_min and retirement_age_max), and the furthest a
# plan may be opened after the valuation date.
LONGEST = 744
LATEST = 120

# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the month's exits, the rates
# they read and Data's first reads of its tables.  On the longest frame a cold net_cf in the
# last month runs 15 cells beyond its chain, and each of the others 10 or fewer.  16, as
# for uklib's Term (UKLIB-SEC-PLAN.md §6.1).  Any chain of two cells a month runs a frame's
# length beyond: PER_FR_S's supports run five, and its count four.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cells that head it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The two supports,
# which meet at the rebalancing, the base, the count; and what reads several of them at
# once.
CHAIN_HEADS = (("net_cf", None), ("av_euro_pp", None), ("av_uc_pp", None),
               ("death_floor_pp", None), ("pols_if_at", "BEF_NB"), ("pols_maturity", None),
               ("death_benefit_pp", None), ("check_av_roll_fwd_resid", None),
               ("check_floor_identity_resid", None), ("check_pols_roll_fwd_resid", None))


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


def _longest_plans(tmp_path):
    """A copy whose table holds the longest plan the law and the anchor contract open,
    opened now and :data:`LATEST` months on, the shipped ``future_horizon_mth``, each on the
    profile that steps the most; its SEC folder, and each row's frame and ``t_entry()``."""
    rows = _committed().loc[[12, 12]].assign(
        age_at_entry=18, retirement_age=80, duration_mth=[0, -LATEST],
        allocation_profile="equilibre").set_axis([1, 2]).rename_axis("point_id")
    return _sec_inputs(tmp_path, rows), {1: (LONGEST, 0), 2: (LONGEST + LATEST, LATEST)}


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so a
    chain of two cells a month, which gives the same numbers, needs twice the stack on every
    platform (F7); ``PER_FR_S``'s supports run five cells a month.  On a model just read,
    nothing is cached, so modelx's stack trace counts how deep a call runs, against one cell
    a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more, with modelx's recursion
    limit where the module leaves it: each of :data:`CHAIN_HEADS` in the last month of the
    frame, ``net_cf``, the deepest call a projection makes, among them, each on a read of
    its own.  On the longest plan there is, 62 years from 18 to 80, opened now, and opened
    120 months on, whose chains stop at ``t_entry()`` (:func:`_longest_plans`), each row's
    frame asserted first (UKLIB-SEC-PLAN.md §6.1, *Record — M1*, *Carried into M2 and
    after*); every head on both with ``FRLIB_SEC_FULL=1``, and by default ``net_cf`` alone
    on the second.  And ``model-sec.md`` states how deep the anchor cell's ``net_cf`` runs
    here and in ``PER_FR_S``, and the deepest of the longest frame's.
    """
    folder, frames = _longest_plans(tmp_path)
    found, measured, deepest = [], 0, 0
    cases = [(label, head) for label, head in itertools.product(frames, CHAIN_HEADS)
             if SEC_FULL or label == 1 or head[0] == "net_cf"]
    for label, (cell, timing) in cases:
        fresh = mx.read_model(folder, name=_name("cold"))
        try:
            p = _point(fresh, label)
            assert (p.proj_len(), p.t_entry()) == frames[label], label
            last = p.proj_len() - 1
            args = (last,) if timing is None else (last, _code(p, timing))
            depth, chain = _cold_depth(p, cell, args), last - p.t_entry()
            measured, deepest = measured + 1, max(deepest, depth)
            if not chain <= depth <= chain + CHAIN_OVERHEAD:
                found.append(f"point {label}: {cell}{args} cold runs {depth} cells deep, "
                             f"where one cell a month back to t_entry() {p.t_entry()} is "
                             f"{chain} and {CHAIN_OVERHEAD} more are allowed")
        finally:
            _close(fresh)
    assert not found, found
    assert measured == len(cases) >= len(CHAIN_HEADS) + 1
    anchor = []
    for name in (SEC, TWIN):
        fresh = mx.read_model(model_path(name), name=_name("cold"))
        try:
            anchor.append(_cold_depth(_point(fresh, 1), "net_cf", (143,)))
        finally:
            _close(fresh)
    assert (f"a cold `net_cf(143)` of point 1 runs {anchor[0]} cells deep, `PER_FR_S`'s "
            f"{anchor[1]}; on the longest frame, {LONGEST} months, no cell's chain is "
            f"longer than {deepest}.") in _page()


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_the_exits_and_the_horizon(sec_model):
    """The count leaves month t by its three exits alone, in their order, and at the horizon
    by the settlement.

    On every committed point and at every ``t`` of its frame, ``pols_if_at(t, "BEF_DECR")``
    less the deaths, the releases and the transfers of the month is what each later timing
    holds, in turn, to 1e-15; the last of them, ``"AFT_DECR"``, is exactly the count month
    ``t + 1`` opens on before its new business, or, in the last month, exactly
    ``pols_maturity``, and nobody is carried past it.  So no plan is lost or counted twice
    between two months, and a plan's survivors settle once.
    """
    matured = 0
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, bef_release, bef_transfer, aft = (_code(p, c) for c in TIMINGS)
        end = p.proj_len()
        for t in range(end):
            where, left = (point_id, t), p.pols_if_at(t, bef_decr)
            assert left == p.pols_if(t), where
            for exits, after in zip(EXITS_OF, (bef_release, bef_transfer, aft)):
                left -= p.cells[exits](t)
                assert p.pols_if_at(t, after) == pytest.approx(left, abs=1e-15), where
            if t < end - 1:
                assert p.pols_maturity(t) == 0.0, where
                assert p.pols_if_at(t + 1, bef_nb) == (
                    p.pols_if_at(t, aft) if t != p.t_entry() - 1 else 0.0), where
        assert p.pols_maturity(end - 1) == p.pols_if_at(end - 1, aft) > 0.0, point_id
        assert p.pols_if(end) == p.pols_if_at(end, bef_nb) == 0.0, point_id
        matured += 1
    assert matured == len(_committed())


def test_result_pols_holds_the_cells_it_names(sec_model):
    """``result_pols()`` sets each count and movement out by month, S's and the new
    business, and what an exit is paid, in :data:`RESULT_POLS`'s columns.

    ``PER_FR_S`` has no such report, so nothing else compares it.  On every committed point
    each column holds the cell of its name, month by month over the frame, ``claim_pp``'s
    three kinds under theirs, and ``pols_new_biz`` the count in the month the plan is opened
    and 0 in every other: on a plan in force in none.  Every column is nonzero on some
    point.
    """
    seen = set()
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        pols, end = p.result_pols(), p.proj_len()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end)), point_id
        for name in RESULT_POLS:
            kind = name.removeprefix("claim_pp_").upper()
            mine = [p.claim_pp(t, _code(p, kind)) if kind in KINDS else p.cells[name](t)
                    for t in range(end)]
            assert list(pols[name]) == mine, (point_id, name)
            if (pols[name] != 0.0).any():
                seen.add(name)
        opened = [p.policy_count() if p.duration_mth(t) == 0 else 0.0 for t in range(end)]
        assert list(pols["pols_new_biz"]) == opened, point_id
        assert (sum(opened) > 0.0) == (p.duration_mth_init() <= 0), point_id
    assert seen == set(RESULT_POLS), set(RESULT_POLS) - seen


def _everything(p):
    """Evaluate on a point of the model every cell at every month of its frame, a cell keyed
    by a timing or a kind at each of them; nothing raises."""
    sweep(p)
    assert full_sweep(p) == {}
    for t in range(p.proj_len()):
        for name, timings in TIMED.items():
            for timing in timings:
                p.cells[name](t, _code(p, timing))
        for kind in KINDS:
            p.claims(t, _code(p, kind))
            p.claim_pp(t, _code(p, kind))


# The committed points T4 projects by default, as (row_kind, S point, source_mth), where the
# full grid takes them all (_t4_points): the plan opened now with no floor and no versement;
# the anchor cell on two supports in an anniversary month; the annuity that is not commuted;
# the single capital in its last plan year; the plan past its floor; the one whose floor
# bites; and the plan opened later.
T4_POINTS = (("twin", 11, 0), ("derived", 1, 83), ("derived", 6, 125), ("derived", 7, 43),
             ("derived", 9, 37), ("derived", 10, 25), ("future", 3, -15))


def _t4_points(table):
    """The ``point_id`` of each committed point T4 projects: those of :data:`T4_POINTS`, and
    with ``FRLIB_SEC_FULL=1`` every one."""
    some = {_label(table, *case) for case in T4_POINTS}
    return [point_id for point_id in table.index if SEC_FULL or point_id in some]


# What T4 multiplies policy_count by: not a whole number, because a count of plans need not
# be one, so that a flow which read the count as whole plans would not follow it.
COUNT_FACTOR = 2.5


def test_scaling_the_count_scales_every_flow_and_no_per_plan_amount(tmp_path):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    plan.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR`, are
    each read afresh.  On every point the counts and the cash flows of the three monthly
    reports are 2.5 times the committed table's, element by element, to 1e-12 relative: a
    scaled count is a computed float, which may come back from the CSV within two ulps
    (``fr_sec_support``'s module docstring).  Their per-plan amounts (:data:`PER_PLAN`) are
    the committed table's exactly.  So is every other cell of :data:`COUNTED`, at every
    argument evaluated: the count at each timing, the claims of each kind, the weighted
    account, which no report shows, among them, and the residual, a rounding about 0 on that
    many plans, to its floor.  And every cell outside :data:`COUNTED` (the two supports, the
    base, the benefits, the settlement, the rates, the clocks, the flags) agrees bit for bit
    at every argument.  So a flow that dropped the count, or read it as whole plans, which a
    table of counts of 1 hides from every comparison with S and a count doubled hides here,
    fails.  Each counted cell but the residual is nonzero on some point.  The points are
    :func:`_t4_points`'s, as in the two tests after this one.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted, nonzero = sorted(COUNTED - set(ALL_REPORTS)), set()
    try:
        for point_id in _t4_points(table):
            key, scaled_key = _key(base, point_id), _key(scaled, point_id)
            one, many = projection(base, key), projection(scaled, scaled_key)
            _everything(one)
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                held = [c for c in b.columns if c in PER_PLAN[report]]
                assert len(held) == len(PER_PLAN[report]), report
                assert d[held].equals(b[held]), (key, report)
                want = COUNT_FACTOR * b.drop(columns=held)
                bad = ((d[want.columns] - want).abs() > 1e-12 * want.abs()).any()
                assert len(want.columns) and not bad.any(), (key, report, list(bad))
            for name in counted:
                for args in _cached_args(one.cells[name]):
                    floor = FLOORS[name](many, args[0]) if name in FLOORS else 0.0
                    was, got = one.cells[name](*args), many.cells[name](*args)
                    assert abs(got - COUNT_FACTOR * was) <= floor + 1e-12 * abs(got), (
                        key, name, args, got, was)
                    if was != 0.0 and not name.endswith("_resid"):
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        _close(scaled)
        _close(base)
    want = {name for name in counted if not name.endswith("_resid")}
    assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


def _month_on(p):
    """The columns that restate ``p``, a point on the books at ``t = 0``, a month on: what
    this model carries into its month 1, before that month's own events (D6)."""
    before = _code(p, "BEF_REBAL")
    return dict(duration_mth=p.duration_mth(1), policy_count=p.pols_if_at(
        1, _code(p, "BEF_NB")), av_euro_pp_init=p.av_euro_pp_at(1, before),
        av_uc_pp_init=p.av_uc_pp_at(1, before),
        death_floor_pp_init=p.death_floor_pp_at(1, before))


def test_a_point_restated_a_month_on_continues_its_own_flows(tmp_path):
    """The state a plan carries into a month is the state its month opens with (T4, D6).

    Each point of :func:`_t4_points` on the books at ``t = 0`` is restated a month on,
    opened with what this model carries into its month 1 (:func:`_month_on`): the count, the
    two balances and the base.  The restatement must continue the point's own frames, its
    row ``t`` the point's row ``t + 1``, in the three monthly reports, to 1e-9 relative with
    no absolute floor.  Scaling every count alike cannot see a flow weighted by the count a
    point opened with rather than the one in force in its month, and the splice sees only
    S's states: this sees both, on this model's own.  It runs at an inflation of 0, set on
    each model as it is read (K7): the restatement moves the valuation date a month on, and
    expense inflation, on the valuation clock, would run a month behind by design (D7).
    Among the points are one valued in an anniversary month, whose charge is month 0's and
    in the state it carries on, and one opened at ``t = 0``.
    """
    table, level = _committed(), {"inflation_rate": 0.0}
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path / "base", table),
                                    name=_name("month_on")), level)
    rows, pairs, frames, top = [], [], {}, table.index.max()
    try:
        for label in _t4_points(table):
            if table.at[label, "duration_mth"] < 0:
                continue
            p, top = _point(model, label), top + 1
            rows.append(table.loc[[label]].assign(**_month_on(p)).set_axis(
                pd.Index([top], name="point_id")))
            pairs.append((label, top))
            frames[label] = {report: p.cells[report]() for report in REPORTS}
            _release(model, _key(model, label))
    finally:
        _close(model)
    assert len(pairs) == (len(table) if SEC_FULL else len(T4_POINTS)) - 1
    restated = _set_refs(mx.read_model(_sec_inputs(tmp_path / "on", pd.concat(
        [table, *rows])), name=_name("month_on")), level)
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


def test_the_checks_close_on_ten_million_plans_and_on_ten_billion_euros(tmp_path):
    """The checks scale their tolerances with what they add up: the count, and the euros.

    A residual is rounding on that many plans, or that many euros, so
    ``check_pols_roll_fwd`` holds it to a share of ``max(policy_count(), 1)`` and the three
    checks of a plan's account to a share of the largest amount of the month.  ``PER_FR_S``
    scales the first by ``pols_if_init()``, which here is 0 on a plan opened at the
    valuation date, and holds the others at 1e-8 of a euro, which a large plan's rounding
    alone passes.  So the points of :func:`_t4_points` are projected from a copy where each
    counts ten million plans, and the anchor cell from one where it holds ten billion euros:
    every check closes on each, and on some point the largest residual of each exceeds S's
    tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at
    M10).  ``PER_FR_S`` itself says False of that plan.
    """
    table, past = _committed(), set()
    rich = {"premium": 1e9, "av_uc_init": 1e10, "death_floor_init": 9e9}
    renamed = {f"{c[:-4]}pp_init" if c.endswith("init") else c: v for c, v in rich.items()}
    model = mx.read_model(_sec_inputs(tmp_path / "plans", table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    euros = mx.read_model(_sec_inputs(tmp_path / "euros", _then(*(
        _set(column, [1, 14], value) for column, value in renamed.items()))(table)),
        name=_name("ten_billion"))
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=_then(*(
        _set(column, [1], value) for column, value in rich.items()))(_s_table())),
        name=_name("ten_billion_s"))
    try:
        for read, points, residuals in (
                (model, _t4_points(table), ("check_pols_roll_fwd_resid",)),
                (euros, (1, 14), ("check_av_roll_fwd_resid",
                                  "check_floor_identity_resid"))):
            for point_id in points:
                key = _key(read, point_id)
                p = projection(read, key)
                assert _checks(p) == [], point_id
                for resid in residuals:
                    least = 1e-10 if resid.startswith("check_pols") else 1e-8
                    if any(abs(p.cells[resid](t)) > least for t in range(p.proj_len())):
                        past.add(resid)
                _release(read, key)
        assert {"check_av_roll_fwd", "check_floor_identity"} <= set(_checks(_point(s, 1)))
    finally:
        for read in (model, euros, s):
            _close(read)
    assert past == {"check_pols_roll_fwd_resid", "check_av_roll_fwd_resid",
                    "check_floor_identity_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or an amount that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids of a case and of its message are the committed table's, which the malformed
# fixture turns into an extract's: 1 to 12 the twins of S's points, 3, 11 and 12 opened
# now; 13 and 14, the anchor cell at 83 and 85, on the level mortality as 1, 6, 10, 19 and
# 23 are; 15, the compartment 3 plan at 50; 16, the plan opened now at 5; 17 and 18, the
# dynamique at 47 and 49; 19, the annuity not commuted at 125; 20, the single capital at 43;
# 21 and 22, the holder who retires at 70 at 35 and 37; 23, the one whose floor bites at 25;
# 24, the compartment 2 plan at 100; and 25, point 3 opened 15 months on.  A {file} in a
# message is the table's filename: every case is read by one model, from a file of its own
# (the malformed fixture).  Each value refused is the next one past what its rule accepts:
# the next float, or the next whole number, on each side of the rule that has one, so that a
# rule drawn wider by anything lets it by.  A number in a file that is not whole is a
# billionth off one instead: pandas before 3.1 reads 1.9999999999999998, the float next to
# 2, as 2.


def _drop(column):
    """The table without ``column``, or, for its label, under another name."""
    if column == "point_id":
        return lambda table: table.rename_axis("point")
    return lambda table: table.drop(columns=column)


def _relabel(old, new):
    return lambda table: table.rename(index={old: new})


# The columns a formula or a check reads, in the order Data asks for them; and the two a
# label alone returns, which Data does not ask for.
COLUMNS = ("point_id", "policy_count", "duration_mth", "age_at_entry", "sex",
           "retirement_age", "compartment", "allocation_profile", "premium",
           "av_euro_pp_init", "av_uc_pp_init", "death_floor_pp_init", "death_floor_flag",
           "exit_form", "annuity_share", "capital_instalments", "mort_basis",
           "mort_rate_flat")
LABEL_COLUMNS = ("policy_id", "deduction_elected")

_BLANK = float("nan")
_AT = "; it is not at point_id "
_ID = "{file}: point_id must be a whole number below 2**53; it is not on line "
_COUNT = "{file}: policy_count must be a number, 0 or more" + _AT
_MONTHS = "{file}: duration_mth must be a whole number of months below 2**53" + _AT
_FLAG = "{file}: death_floor_flag must be True or False" + _AT
_C3 = ("{file}: exit_form must be annuity on a c3 plan, whose rights may be delivered only "
       "as a life annuity" + _AT)
_MIXED = ("{file}: annuity_share must be a number above 0 and below 1 where exit_form is "
          "mixed" + _AT)
_PURE = ("{file}: annuity_share must be 1 where exit_form is annuity and 0 where it is a "
         "capital, or blank" + _AT)
_RATED = (f"{{file}}: retirement_age must be an age {FACTORS} rates for the point's sex "
          f"where a share of the plan is converted" + _AT)
_BASE = ("{file}: death_floor_pp_init must be a finite number, or blank where no claim "
         "reads it" + _AT)
_LEVEL = ("{file}: mort_rate_flat must be a number from 0 to 1 where mort_basis is flat"
          + _AT)
CODES_OF = {"sex": "M or F", "compartment": "c1, c2 or c3",
            "exit_form": "capital_single, capital_staged, annuity or mixed",
            "mort_basis": "flat or table"}
WHOLE_COLUMNS = {"age_at_entry": 0, "retirement_age": 0, "capital_instalments": 1}
AMOUNTS = ("premium", "av_euro_pp_init", "av_uc_pp_init")


def _whole(column):
    return (f"{{file}}: {column} must be a whole number below 2**53, "
            f"{WHOLE_COLUMNS[column]} or more" + _AT)


MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in COLUMNS],
    ("no column, of two missing, but the first", _then(_drop("premium"), _drop("sex")),
     "{file} has no sex column"),
    ("a text point_id", _relabel(12, "anchor"), _ID + "[13]"),
    ("a point_id a billionth off a whole number", _then(
        _relabel(5, 5.000000001), _relabel(6, 4.999999999)), _ID + "[6, 7]"),
    ("a point_id of 2**53, and of -2**53", _then(
        _relabel(1, 2 ** 53), _relabel(2, -2 ** 53)), _ID + "[2, 3]"),
    ("a repeated point_id", _relabel(13, 12),
     "{file}: point_id [12] appears more than once"),
    ("a blank count", _set("policy_count", [14], _BLANK), _COUNT + "[14]"),
    ("a text count", _set("policy_count", [1, 15], "two"), _COUNT + "[1, 15]"),
    ("a negative count", _set("policy_count", [19], BELOW_0), _COUNT + "[19]"),
    ("an infinite count", _set("policy_count", [13], math.inf), _COUNT + "[13]"),
    ("a duration a billionth off a whole number", _then(
        _set("duration_mth", [13], 107.000000001),
        _set("duration_mth", [17], 58.999999999)), _MONTHS + "[13, 17]"),
    ("a blank duration", _set("duration_mth", [13, 17], _BLANK), _MONTHS + "[13, 17]"),
    ("a text duration", _set("duration_mth", [16], "six"), _MONTHS + "[16]"),
    ("an infinite duration", _set("duration_mth", [16], math.inf), _MONTHS + "[16]"),
    ("a duration of 2**53, and of -2**53", _then(
        _set("duration_mth", [18], WHOLE), _set("duration_mth", [25], -WHOLE)),
     _MONTHS + "[18, 25]"),
    ("opened past the horizon, a month and a year", _then(
        _set("duration_mth", [11], -121), _set("duration_mth", [25], -132)),
     "{file}: duration_mth must be -120 or more, a plan opened at most 120 months after "
     "the valuation date" + _AT + "[11, 25]"),
    *[(f"an unknown {column}", _set(column, [2, 14], "autre"),
       f"{{file}}: {column} must be {said}" + _AT + "[2, 14]")
      for column, said in CODES_OF.items()],
    *[(f"a blank {column}", _set(column, [21], _BLANK),
       f"{{file}}: {column} must be {said}" + _AT + "[21]")
      for column, said in CODES_OF.items()],
    *[(f"a floor flag {what}", _set("death_floor_flag", [7, 24], value), _FLAG + "[7, 24]")
      for what, value in (("in French", "oui"), ("left blank", _BLANK), ("of 2", 2))],
    ("a profile the glide path lacks", _then(
        _set("allocation_profile", [5], "equilibree"),
        _set("allocation_profile", [22], _BLANK)),
     f"{{file}}: allocation_profile must be a profile of {GRID_FILE}" + _AT + "[5, 22]"),
    *[(f"{column} {what}", _set(column, [8, 20], value), _whole(column) + "[8, 20]")
      for column, least in WHOLE_COLUMNS.items()
      for what, value in (("a billionth past 5", 5.000000001),
                          ("a billionth short of 5", 4.999999999), ("blank", _BLANK),
                          ("in text", "soixante"), ("below its least", least - 1),
                          ("of 2**53", WHOLE))],
    ("a compartment 3 plan paid as a capital", _then(
        _set("compartment", [7], "c3"), _set("compartment", [11], "c3")), _C3 + "[7, 11]"),
    *[(f"half a settlement {what}", _set("annuity_share", [1, 24], value),
       _MIXED + "[1, 24]")
      for what, value in (("of nothing", 0.0), ("of the whole", 1.0),
                          ("above it", 1.5), ("left blank", _BLANK), ("in text", "30%"))],
    ("an annuity of a share", _then(_set("annuity_share", [2], 0.999),
                                    _set("annuity_share", [7], 0.001)), _PURE + "[2, 7]"),
    ("a pure form's share a thousandth past its 1e-12", _then(
        _set("annuity_share", [2], 1.0 - 1.001e-12),
        _set("annuity_share", [7], 1.001e-12)), _PURE + "[2, 7]"),
    ("a pure form's share in text", _set("annuity_share", [8, 15], "all"),
     _PURE + "[8, 15]"),
    ("instalments of a capital paid at once", _then(
        _set("capital_instalments", [7], 2), _set("capital_instalments", [1], 5)),
     "{file}: capital_instalments must be 1 but where exit_form is capital_staged" + _AT
     + "[1, 7]"),
    ("a conversion at an age the factors lack", _then(
        _set("retirement_age", [1], 54), _set("retirement_age", [12], 81)),
     _RATED + "[1, 12]"),
    *[(f"{column} {what}", _set(column, [4, 21], value),
       f"{{file}}: {column} must be a number, 0 or more" + _AT + "[4, 21]")
      for column in AMOUNTS
      for what, value in (("below 0", BELOW_0), ("of -100", -100.0), ("blank", _BLANK),
                          ("without end", math.inf), ("in text", "16 600"))],
    *[(f"a base {what}", _set("death_floor_pp_init", [9, 24], value), _BASE + "[9, 24]")
      for what, value in (("without end", math.inf), ("without end, below 0", -math.inf),
                          ("in text", "none"))],
    *[(f"a level mortality {what}", _set("mort_rate_flat", [1, 2, 23], value),
       _LEVEL + "[1, 23]")
      for what, value in (("above 1", ABOVE_1), ("below 0", BELOW_0),
                          ("left blank", _BLANK), ("in text", "0,5 %"))],
    # Two faults, of which the first rule's is named.
    ("a count and a duration", _then(_set("duration_mth", [2], _BLANK),
                                     _set("policy_count", [3], _BLANK)), _COUNT + "[3]"),
    ("a code and a flag", _then(_set("death_floor_flag", [2], "maybe"),
                                _set("mort_basis", [13], "")),
     "{file}: mort_basis must be flat or table" + _AT + "[13]"),
    ("a whole number and a form", _then(_set("exit_form", [15], "mixed"),
                                        _set("retirement_age", [3], 64.5)),
     _whole("retirement_age") + "[3]"),
    ("a share and a balance", _then(_set("av_uc_pp_init", [2], -1.0),
                                    _set("annuity_share", [3], 1.0)), _MIXED + "[3]"),
]


# An extract's labels: none is its position plus one, as every committed label is.
EXTRACT_LABELS = tuple(range(100 + len(_committed()), 100, -1))


def _relabelled(message, relabel):
    """``message`` with every ``point_id [...]`` list it holds relabelled by ``relabel``."""
    def labels(match):
        return "point_id [" + ", ".join(str(relabel[int(p)]) for p in
                                        match.group(1).split(", ")) + "]"
    return re.sub(r"point_id \[(\d+(?:, \d+)*)\]", labels, message)


@pytest.fixture(scope="module")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED` as an extract labels its
    rows, each a file of its own.

    Each case's table is the committed one with its fault, made by the committed labels, and
    then relabelled :data:`EXTRACT_LABELS`, in order.  Reading the model costs more than
    every check it makes, so the cases share one read: each points
    ``Data.model_point_file`` at its own file, which clears the table, and reads it afresh.
    Returns ``(model, {case: filename}, {committed label: extract label})``.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:03d}_sec.csv"
        table = edit(_committed()).rename(index=relabel)
        temp_inputs(root, model_path(SEC), model_points=table, model_point_file=files[case])
    assert len(files) == len(MALFORMED), "two cases under one name"
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files, relabel
    _close(model)


@pytest.mark.parametrize("case, edit, message", MALFORMED, ids=[c[0] for c in MALFORMED])
def test_a_malformed_in_force_row_is_refused_naming_its_point(malformed, case, edit,
                                                               message):
    """``Data.model_point_table()`` refuses the table, naming the fault and each point at
    fault by its label (D6, T5).

    The committed labels are the rows' positions plus one, so a check that named a row by
    its place in the table, ``idx + 1``, would pass every case on them.  On the extract each
    label is another and they run down, and each message names the extract's, in the table's
    order; a label that is itself at fault is named by its line, which no relabelling moves.
    """
    model, files, relabel = malformed
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message, relabel).format(file=files[case]))


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a plan opened later than it, and 0 refuses all.

    The committed table's future point, opened 15 months on, reads at the shipped 120 months
    and at 15, the shortest horizon that admits it, and is refused at 14, by name.  At 0 the
    model takes no future new business, D4's fallback for a product that cannot support it,
    and the message says so.  A horizon that is not a whole number of months, 0 or more,
    below ``2**53``, is itself refused, a NaN and an infinity among them: either would admit
    every plan.  A whole number written as a float, ``15.0``, reads as 15 does, and
    ``2**53 - 1``, the last whole number the bound admits, reads; ``2**53`` does not.
    Setting the Reference clears the table, so each value is read afresh.
    """
    later = (TABLE + ": duration_mth must be -{0} or more, a plan opened at most {0} "
             "months after the valuation date; it is not at point_id [25]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [25]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        off = ("future_horizon_mth must be a whole number of months, 0 or more, below "
               "2**53, not {}")
        for horizon, refusal in ((15, None), (14, later.format(14)), (1, later.format(1)),
                                 (0, no_future), (15.0, None),
                                 *((h, off.format(float(h))) for h in (
                                     -1, math.nextafter(15.0, 14.0),
                                     math.nextafter(15.0, 16.0), math.nan, math.inf,
                                     -math.inf, WHOLE)),
                                 (WHOLE - 1, None), (120, None)):
            model.Data.future_horizon_mth = horizon
            if refusal is None:
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
            else:
                _refused(model.Data.model_point_table, refusal)
    finally:
        _close(model)


def _run_sec(script, *args, check=True):
    """Run ``script``, a ``run_sec.py``, with ``args``; its output, checked ASCII.

    The child writes UTF-8 whatever the console's code page, so that what it says of a
    failure reads as it is.  With ``check=False`` the finished process is returned instead,
    whatever its exit code, for a test that expects the runner to fail.
    """
    done = subprocess.run([sys.executable, str(script), *args], capture_output=True,
                          timeout=600, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if not check:
        return done
    assert done.returncode == 0, done.stderr.decode(errors="replace")
    assert done.stdout.isascii(), "run_sec.py printed a non-ASCII character"
    # Windows ends each printed line with "\r\n"; read them as "\n", as a frame's
    # to_string() writes them.
    return done.stdout.decode("ascii").replace("\r\n", "\n")

CHECKS = ("check_pols_roll_fwd", "check_av_roll_fwd", "check_floor_identity",
          "check_euro_share_min", "check_glide_path_closes", "check_commutation_identity",
          "check_horizon")


def test_the_checks_are_all_named(sec_model):
    """:data:`CHECKS` is every check the model has, so a refusal is asked of each, and
    :data:`FLOORS` the residual of each that has one."""
    cells = sec_model.Projection.cells
    assert set(CHECKS) == {name for name in cells if name.startswith("check_")
                           and not name.endswith("_resid")}
    assert set(FLOORS) == {name for name in cells if name.endswith("_resid")} == {
        f"{check}_resid" for check in CHECKS[:4]}


# A plan paid wholly in capital, which no annuity factor bounds; one opened years ago, on
# the table or on a level mortality.
_CAPITAL = {"exit_form": "capital_single", "annuity_share": 0.0}


def _row_of(point_id, **columns):
    """An edit that writes ``columns`` at ``point_id``."""
    return _then(*(_set(column, [point_id], value) for column, value in columns.items()))


# What the model does not project, refused by proj_len(), as (case, the table's edit, the
# References set, the point, the message, and whether the point projects at the shipped
# References).  Data reads each: these are the rules of the frame.  The least age is the
# law's for opening a plan (art. L. 224-28) and the greatest the anchor contract's [S1], and
# both bind the plans opened from the valuation date on alone; the frame's length is what a
# compiled model's caches will be sized from.  Each bound is refused just past it here and
# accepted at it in the edges test; and each, moved past a committed twin, refuses it, which
# at the shipped bound projects: the Reference is what refuses it.
_FROM_NOW = "on a plan opened from the valuation date on"
NOT_PROJECTED = [
    ("opened now at 17", _row_of(3, age_at_entry=17), {}, 3,
     f"point_id 3: the age at adhesion, 17, is below issue_age_min, 18, {_FROM_NOW}",
     False),
    ("opened later at 17", _row_of(25, age_at_entry=17), {}, 25,
     f"point_id 25: the age at adhesion, 17, is below issue_age_min, 18, {_FROM_NOW}",
     False),
    ("opened now to retire at 81", _row_of(3, retirement_age=81, **_CAPITAL), {}, 3,
     f"point_id 3: the declared age, 81, is above retirement_age_max, 80, {_FROM_NOW}",
     False),
    ("an age below a bound raised to 46", None, {"issue_age_min": 46}, 3,
     f"point_id 3: the age at adhesion, 45, is below issue_age_min, 46, {_FROM_NOW}", True),
    ("an age above a bound lowered to 63", None, {"retirement_age_max": 63}, 3,
     f"point_id 3: the declared age, 64, is above retirement_age_max, 63, {_FROM_NOW}",
     True),
    ("a declared age the holder has at adhesion", _row_of(3, retirement_age=45, **_CAPITAL),
     {}, 3, "point_id 3: the declared age, 45, is at or below the age at adhesion, 45: the "
     "plan has no month", False),
    ("one below it, in force", _row_of(20, retirement_age=51), {}, 20,
     "point_id 20: the declared age, 51, is at or below the age at adhesion, 52: the plan "
     "has no month", False),
    ("a plan at its horizon", _row_of(20, duration_mth=144), {}, 20,
     "point_id 20: duration_mth 144 is at or past the declared horizon, plan month 144, at "
     "which the holder is 64", False),
    ("a plan a month past it", _row_of(20, duration_mth=145), {}, 20,
     "point_id 20: duration_mth 145 is at or past the declared horizon, plan month 144, at "
     "which the holder is 64", False),
    ("a frame of 745 months", _row_of(20, age_at_entry=17, retirement_age=80,
                                      duration_mth=11), {}, 20,
     "point_id 20: the plan has 745 months to its horizon, more than proj_len_max, 744",
     False),
    ("a frame longer than a bound lowered to 227", None, {"proj_len_max": 227}, 3,
     "point_id 3: the plan has 228 months to its horizon, more than proj_len_max, 227",
     True),
    ("a holder of 17 on the mortality table", _row_of(
        16, age_at_entry=10, duration_mth=95), {}, 16,
     "point_id 16: the projection reads the mortality table from age 17 to 63, and it "
     "rates sex M from 18 to 120", False),
    ("a base left blank under a floor", _row_of(1, death_floor_pp_init=_BLANK), {}, 1,
     "point_id 1: death_floor_pp_init is blank, and the plan's garantie plancher is in "
     "force at age 52", False),
    ("the same a year before the floor ceases", _row_of(21, death_floor_pp_init=_BLANK),
     {}, 21, "point_id 21: death_floor_pp_init is blank, and the plan's garantie plancher "
     "is in force at age 68", False),
    ("the same, on a plan yet to be opened", _row_of(25, death_floor_pp_init=_BLANK), {},
     25, "point_id 25: death_floor_pp_init is blank, and the plan's garantie plancher is "
     "in force at age 45", False),
]


@pytest.mark.parametrize("case, edit, refs, point, message, ships", NOT_PROJECTED,
                         ids=[c[0] for c in NOT_PROJECTED])
def test_a_plan_the_frame_does_not_admit_is_refused_by_proj_len(tmp_path, case, edit, refs,
                                                                point, message, ships):
    """``proj_len()`` refuses a plan outside the frame's bounds, naming it (§6.8).

    ``PER_FR_S`` projects any age, and on a plan at its horizon no month at all.  Here the
    frame refuses the point, with every report and check: each bound just past it, and each
    bound moved past a committed twin, which projects at the shipped one, on a model read
    afresh.  A bound off by one, or a refusal lost, lets a point through.  The table reads
    either way.
    """
    model = _read_edited(tmp_path, edit or _same)
    try:
        _set_refs(model, refs)
        assert len(model.Data.model_point_table()) == len(_committed())
        for name in (*ALL_REPORTS, *CHECKS, "proj_years"):
            _refused(_point(model, point).cells[name], message)
    finally:
        _close(model)
    if ships:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) > 0
        finally:
            _close(shipped)


def test_a_mortality_table_that_ends_short_is_refused_to_the_points_that_read_it(tmp_path):
    """The ages a frame reads are asked of the mortality table, of its own sex alone, and of
    a point on the level rate not at all.

    A table of a portfolio of men in their fifties holds M from 50 to 63 and no line of F.
    It is a whole table, so ``Data`` reads it, beside plans of men; and the frame refuses
    each point whose ages run outside it, naming the ages the point reads and those the
    table rates, before one is looked up.  A holder of 58 who retires at 64 reads 58 to 63,
    and projects; so does the anchor cell, on the level rate.  ``PER_FR_S`` meets the same
    table as pandas' ``KeyError``, at whichever age comes first.
    """
    short = {MORT: lambda t: t[(t["sex"] == "M") & t["age"].between(50, 63)]}
    model = _read_edited(tmp_path / "men", lambda t: t[t["sex"] == "M"], short)
    try:
        said = ("point_id {}: the projection reads the mortality table from age {} to {}, "
                "and it rates sex M from 50 to 63")
        for point_id, first, last in ((3, 45, 63), (9, 66, 69), (11, 48, 63), (16, 45, 63),
                                      (22, 69, 69), (25, 45, 63)):
            _refused(_point(model, point_id).result_cf, said.format(point_id, first, last))
        for point_id in (1, 5, 7, 20, 24):
            assert _checks(_point(model, point_id)) == [], point_id
    finally:
        _close(model)
    (tmp_path / "all").mkdir()
    both = _read_edited(tmp_path / "all", _set("mort_basis", [2], "flat"), short)
    try:
        women = _committed().query("sex == 'F'").index.drop(2).tolist()
        assert women == [4, 8, 12, 15, 17, 18]          # and not 2, on the level rate
        _refused(both.Data.model_point_table,
                 f"{TABLE}: sex must be one {MORT} rates where mort_basis is table; it is "
                 f"not at point_id {women}")
    finally:
        _close(both)


def test_a_compartment_or_a_sex_a_table_lacks_is_refused_naming_its_points(tmp_path):
    """An exit table without compartment 2, or factors of one sex, is a whole table, and the
    points that need what it lacks are refused by name.

    ``PER_FR_S`` meets each as the ``KeyError`` of the first month or of the settlement.
    Two points convert nothing and need no factor: the capitals of a man and of a woman.
    """
    for number, (file, keep, message) in enumerate((
            (EXITS, lambda t: t[t["compartment"] != "c2"],
             f"compartment must be one {EXITS} rates; it is not at point_id [11, 24]"),
            (FACTORS, lambda t: t[t["sex"] == "M"],
             f"retirement_age must be an age {FACTORS} rates for the point's sex where a "
             f"share of the plan is converted; it is not at point_id [2, 4, 12, 15, 17, "
             f"18]"))):
        model = _read_edited(tmp_path / str(number), _same, {file: keep})
        try:
            _refused(model.Data.model_point_table, f"{TABLE}: {message}")
        finally:
            _close(model)


@pytest.mark.parametrize("edit, says", [
    pytest.param(_row_of(20, duration_mth=144),
                 "point_id 20: duration_mth 144 is at or past the declared horizon, plan "
                 "month 144, at which the holder is 64",
                 id="a plan at its horizon"),
    pytest.param(_row_of(20, av_uc_pp_init=-100.0), f"{TABLE}: av_uc_pp_init must be a "
                 f"number, 0 or more; it is not at point_id [20]",
                 id="a balance below 0")])
def test_a_point_refused_stops_the_runner_before_it_prints(tmp_path, edit, says):
    """``run_sec.py --block`` asks every point for its frame before it prints a row.

    The runner reads the model beside it, so a copy of it in a directory whose table holds a
    plan at its horizon fails, naming the point, and prints nothing.  So does one whose
    table is itself refused.
    """
    folder = _sec_inputs(tmp_path, edit(_committed()))
    script = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", script)
    done = _run_sec(script, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert says in done.stderr.decode(errors="replace")


# ---------------------------------------------------------------------------
# The domain of each Reference, NaN and infinity outside every one: refused by name, where
# the frame is asked for (D8, "not finite, refused everywhere").  PER_FR_S checks none of
# them: a NaN charge prints a NaN account, and a NaN mort_be_factor is certain death.  An
# infinity is asked in single precision too, beside which numpy casts the largest double to
# an infinity, so that a bare comparison with it lets one through.
# Each case is (id, the References set, the point, the message of the refusal, what the
# reports do), the last one of :func:`_domain`'s: None where every report is held whole and
# finite, "frame" where proj_len() alone is asked, a number past the largest float being met
# in a report; and one text, where that is what the reports refuse the point with.


def _domain(ref, rule, accepted, refused, point=3):
    """The DOMAINS cases of ``ref``: each of ``accepted`` is accepted, and its reports do
    what ``accepted`` maps it to; each of ``refused`` is refused by the domain's ``rule``,
    and NaN and the infinities, in double and in single precision, by it too."""
    message = f"point_id {point}: {ref} must be {rule}, not {{}}"
    if not isinstance(accepted, dict):
        accepted = dict.fromkeys(accepted)
    cases = [(f"{ref}={value!r}", {ref: value}, point, None, report)
             for value, report in accepted.items()]
    return cases + [(f"{ref}={value!r}", {ref: value}, point,
                     message.format(float(value)), None)
                    for value in (*refused, math.nan, math.inf, -math.inf, _SINGLE,
                                  -_SINGLE)]


FRAME_ALONE = "frame"
_SINGLE = np.float32("inf")
_FROM_0_FINITE = "a finite number, 0 or more"
_FROM_1_NEGATIVE = "a finite number, -1 or more"
_FROM_0_WHOLE = "a whole number below 2**53, 0 or more"
_FROM_1_WHOLE = "a whole number below 2**53, 1 or more"
_FROM_0_TO_1 = "a number from 0 to 1"
_NOT_WHOLE = (-1, math.nextafter(5.0, 4.0), math.nextafter(5.0, 6.0), WHOLE, 1e300)
_LARGEST = int(WHOLE - 1)
DOMAINS = [
    *_domain("issue_age_min", _FROM_0_WHOLE, {0: None, 45.0: None, WHOLE - 1: (
        f"point_id 3: the age at adhesion, 45, is below issue_age_min, {_LARGEST}, "
        f"{_FROM_NOW}")}, _NOT_WHOLE),
    *_domain("retirement_age_max", _FROM_0_WHOLE, {64.0: None, WHOLE - 1: None, 0: (
        f"point_id 3: the declared age, 64, is above retirement_age_max, 0, {_FROM_NOW}")},
             _NOT_WHOLE),
    *_domain("proj_len_max", _FROM_1_WHOLE, {228.0: None, WHOLE - 1: None, 1: (
        "point_id 3: the plan has 228 months to its horizon, more than proj_len_max, 1")},
             (0, *_NOT_WHOLE)),
    *[case for ref in ("load_rate", "charge_euro", "charge_uc", "arb_rate",
                       "arrear_charge_rate", "transfer_indemnity")
      for case in _domain(ref, _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1))],
    *[case for ref in ("return_euro", "return_uc")
      for case in _domain(ref, _FROM_1_NEGATIVE, {-1.0: None, BIG: FRAME_ALONE},
                          (math.nextafter(-1.0, -2.0),))],
    *_domain("inflation_rate", _FROM_1_NEGATIVE, {-1.0: None, BIG: FRAME_ALONE},
             (math.nextafter(-1.0, -2.0),)),
    *_domain("mort_be_factor", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("death_floor_cap", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("commute_threshold_mth", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("expense_maint", _FROM_0_FINITE, {0.0: None, BIG: FRAME_ALONE}, (BELOW_0,)),
    *_domain("omega_age", _FROM_0_WHOLE, {45.0: None, WHOLE - 1: None, 0: (
        "point_id 3: the projection reads the mortality table from age 0 to 0, and it "
        "rates sex M from 18 to 120")}, _NOT_WHOLE),
    *_domain("transfer_indemnity_years", _FROM_0_WHOLE, (0, 5, WHOLE - 1), _NOT_WHOLE),
    *_domain("floor_cease_age", _FROM_0_WHOLE, (0, 64, WHOLE - 1), _NOT_WHOLE),
    *_domain("payment_mths", _FROM_1_WHOLE, (1, 12, WHOLE - 1), (0, *_NOT_WHOLE)),
    *_domain("roll_fwd_tol", _FROM_0_FINITE, {0.0: FRAME_ALONE, BIG: None}, (BELOW_0,)),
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


def _whole_and_finite(proj, case):
    """Every monthly report of ``proj`` has a row a month of its frame, and every report is
    in finite floats."""
    for name in ALL_REPORTS:
        frame = proj.cells[name]()
        assert len(frame) == proj.proj_len() > 0 or name not in REPORTS, (case, name)
        assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, name)


@pytest.mark.parametrize("case, refs, point, message, report", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_each_reference_is_held_to_its_domain_at_both_edges(domain_model, case, refs, point,
                                                            message, report):
    """``proj_len()`` holds each Reference to its domain, NaN and the infinities outside it,
    in either precision.

    ``PER_FR_S`` checks none of them, and off its domain each projects a negative charge, a
    transfer that pays more than the account, or a NaN that a comparison loses: a NaN
    ``mort_be_factor`` reads as certain death and a NaN ``death_floor_cap`` as no cap, every
    check passing.  The frame refuses each such Reference, by name, before it projects
    anything, and every report and check with it, at the nearest value outside each edge of
    its domain, and accepts the edge itself (:data:`DOMAINS`): the whole numbers at a
    fraction and at exactly ``2**53`` too.  Each edge accepted projects its reports, in
    finite floats over the whole frame, but where an amount passes the largest float, or a
    tolerance of 0 passes no rounding, where the frame alone is asked; and where a bound at
    its edge refuses the point, the message names the two.  A whole float, ``228.0``, reads
    as the whole number.
    """
    shipped = {ref: getattr(domain_model.Projection, ref) for ref in refs}
    try:
        p = _point(_set_refs(domain_model, refs), point)
        if message is not None or report not in (None, FRAME_ALONE):
            for name in (*ALL_REPORTS, *CHECKS):
                _refused(p.cells[name], message or report)
        else:
            assert p.proj_len() == TERM[point] and type(p.proj_len()) is int
            if report is None:
                _whole_and_finite(p, case)
                assert _checks(p) == [], case
    finally:
        _set_refs(domain_model, shipped)


def test_every_reference_has_a_domain(sec_model):
    """Every number the Projection Space holds as a Reference is held to a domain.

    The default ``point_id`` is not one of them: it names a row, and no formula computes
    with it.
    """
    numbers = {name for name, value in sec_model.Projection.refs.items()
               if isinstance(value, (int, float)) and not isinstance(value, bool)
               and not name.startswith("_")}
    tried = {case.split("=")[0] for case, *_ in DOMAINS}
    assert numbers - {"point_id"} == tried, numbers ^ tried


# --------------------------------------------------------------------------- The edges of
# the in-force interface: extra rows of the committed table, each a committed row under a
# label of its own with columns changed.  The anchor cell a month after a step of its glide
# path is on the level mortality, the plan five months old and the single capital in its
# last plan year on the table; and _NEW is the plan opened now.
_NEW, _LATER, _AT_85 = ("twin", 3, 0), ("future", 3, -15), ("derived", 1, 85)
_YOUNG, _LAST_YEAR, _PAST_FLOOR = ("derived", 3, 5), ("derived", 7, 43), ("derived", 9, 37)
_C3_ROW, _NO_FLOOR = ("derived", 2, 50), ("derived", 11, 100)
_BITING = ("derived", 10, 25)


def _with_rows(rows):
    """The committed table with ``rows`` added, ``{label: (the row it is a copy of, the
    columns changed)}``."""
    table = _committed()
    added = {label: {**table.loc[_label(table, *case)].to_dict(), **columns}
             for label, (case, columns) in rows.items()}
    return pd.concat([table, pd.DataFrame(added).T.rename_axis("point_id")[
        list(table.columns)].infer_objects()])


EDGES = {
    # a duration written as a float
    26: (_AT_85, {"duration_mth": 109.0}),
    # a count of 0
    27: (_AT_85, {"policy_count": 0.0}),
    # the horizon
    28: (_LATER, {"duration_mth": -120}),
    # the least age and the greatest a plan is opened at, and the shortest it can be
    29: (_NEW, {"age_at_entry": 18, "retirement_age": 80}),
    30: (_NEW, {"age_at_entry": 79, "retirement_age": 80}),
    # a base above the money at adhesion, on a transfer that bore a charge its guarantee
    # does not take off [S2], and no base at all
    31: (_NEW, {"death_floor_pp_init": 5235.60}),
    32: (_NEW, {"death_floor_pp_init": 0.0}),
    # a plan opened for a child of 10, now 18, the first age the mortality table rates; one
    # for a newborn, two years in, on a level mortality; and one of 744 months left
    33: (_YOUNG, {"age_at_entry": 10, "duration_mth": 96}),
    34: (_AT_85, {"age_at_entry": 0, "duration_mth": 25, "retirement_age": 60}),
    35: (_LAST_YEAR, {"age_at_entry": 17, "duration_mth": 12, "retirement_age": 80}),
    # one past the age first declared, 64, which now runs to 65; one that retires at 50; one
    # rolled forward a year at a time, now to 83; and the two ends of the ages a conversion
    # is rated at
    36: (_LAST_YEAR, {"age_at_entry": 50, "retirement_age": 65, "duration_mth": 169}),
    37: (_LAST_YEAR, {"age_at_entry": 42, "retirement_age": 50, "duration_mth": 90}),
    38: (_LAST_YEAR, {"age_at_entry": 50, "retirement_age": 83, "duration_mth": 389}),
    39: (_YOUNG, {"retirement_age": 55}),
    40: (_YOUNG, {"retirement_age": 80}),
    # the last month of a plan
    41: (_LAST_YEAR, {"duration_mth": 143}),
    # a compartment 3 plan its employer pays into
    42: (_C3_ROW, {"premium": 2000.0}),
    # a plan of no money and no versement, and a cent of each
    43: (_AT_85, {"premium": 0.0, "av_euro_pp_init": 0.0, "av_uc_pp_init": 0.0,
                  "death_floor_pp_init": 0.0}),
    44: (_AT_85, {"premium": 0.01, "av_euro_pp_init": 0.01, "av_uc_pp_init": 0.01,
                  "death_floor_pp_init": 0.01}),
    # one support alone
    45: (_AT_85, {"av_euro_pp_init": 0.0}),
    46: (_AT_85, {"av_uc_pp_init": 0.0}),
    # a base of 0, one below it, and one far above the balance
    47: (_AT_85, {"death_floor_pp_init": 0.0}),
    48: (_AT_85, {"death_floor_pp_init": -25000.0}),
    49: (_AT_85, {"death_floor_pp_init": 1e6}),
    # a base left blank where no claim reads it: no floor, and past the age it ceases at
    50: (_NO_FLOOR, {"death_floor_pp_init": _BLANK}),
    51: (_PAST_FLOOR, {"death_floor_pp_init": _BLANK}),
    # the level rate at both ends, and left blank where the table is read
    52: (_AT_85, {"mort_rate_flat": 0.0}),
    53: (_AT_85, {"mort_rate_flat": 1.0}),
    54: (_YOUNG, {"mort_rate_flat": _BLANK}),
    # the share converted next to nothing and next to the whole, and left blank where the
    # form says it
    55: (_AT_85, {"annuity_share": ABOVE_0}),
    56: (_AT_85, {"annuity_share": BELOW_1}),
    57: (_LAST_YEAR, {"annuity_share": _BLANK}),
    58: (_C3_ROW, {"annuity_share": _BLANK}),
    # and a thousandth inside the 1e-12 a form's own share is held to
    66: (_LAST_YEAR, {"annuity_share": 0.999e-12}),
    67: (_C3_ROW, {"annuity_share": 1.0 - 0.999e-12}),
    # one instalment of a staged capital, and a great many
    59: (_LAST_YEAR, {"exit_form": "capital_staged", "capital_instalments": 1}),
    60: (_LAST_YEAR, {"exit_form": "capital_staged", "capital_instalments": 1000}),
    # a flag as a tool that writes numbers writes it, on a plan whose floor bites, which a
    # cover lost would show on, and on one with none
    61: (_BITING, {"death_floor_flag": 1}),
    62: (_NO_FLOOR, {"death_floor_flag": 0}),
    64: (_BITING, {"death_floor_flag": "1.0"}),
    65: (_NO_FLOOR, {"death_floor_flag": "0.0"}),
    # a great deal of money
    63: (_AT_85, {"premium": 1e12, "av_euro_pp_init": 1e14, "av_uc_pp_init": 1e14}),
    # the last label a float tells from the next
    int(WHOLE - 1): (_AT_85, {}),
}


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """Each edge of the in-force interface is read, and projects its reports (T5).

    :data:`EDGES`, each a committed row under a label of its own with columns changed, in
    one table: ``Data`` reads it, and each row projects its reports in finite floats over
    the whole frame, every check closing.  The plans that exist and that the bounds of new
    business would refuse are among them: one opened for a child, one that retires at 50,
    one rolled forward past 80, a compartment 3 plan that is still paid into, one of no
    money.  ``109.0`` is a whole number of months, read back as the ``int`` the plan's clock
    counts in, and the row projects what the one it is a copy of does, bit for bit; so do
    the rows whose blank share or rate nothing reads, those whose share is within its
    tolerance of the form's, and the flags written as numbers.  A
    blank base is 0 from the valuation date on, and moves no cash flow: only the base
    ``result_state`` shows.  A count of 0 projects zeros, and a level mortality of 1 empties
    the plan in a month, at the horizon settling nobody.
    """
    table = _with_rows(EDGES)
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("edges"))
    kept = {26: _AT_85, 54: _YOUNG, 57: _LAST_YEAR, 58: _C3_ROW, 61: _BITING, 62: _NO_FLOOR,
            64: _BITING, 65: _NO_FLOOR, 66: _LAST_YEAR, 67: _C3_ROW,
            int(WHOLE - 1): _AT_85}
    blank = {50: _NO_FLOOR, 51: _PAST_FLOOR}
    try:
        assert len(model.Data.model_point_table()) == len(_committed()) + len(EDGES)
        for label in EDGES:
            p = _point(model, label)
            _whole_and_finite(p, label)
            assert _checks(p) == [], label
            if label in (26, 27, 28, 33, 34, 35, 38, 41, 43, 48, 53, 60) or label in blank:
                continue                                                # read again below
            if label not in kept:
                _release(model, _key(model, label))
        assert type(_point(model, 26).duration_mth_init()) is int
        for label, case in kept.items():
            shipped = _point(model, _label(_committed(), *case))
            for name in ALL_REPORTS:
                assert shipped.cells[name]().equals(_point(model, label).cells[name]()), (
                    name, label)
        for label, case in blank.items():
            p, shipped = _point(model, label), _point(model, _label(_committed(), *case))
            assert p.death_floor_pp_init() == 0.0 != shipped.death_floor_pp_init(), label
            assert p.result_cf().equals(shipped.result_cf()), label
            apart = [c for c in p.result_state().columns
                     if not p.result_state()[c].equals(shipped.result_state()[c])]
            assert apart == ["death_floor_pp"], label
        assert (_point(model, 27).result_cf().drop(columns="av_pp") == 0.0).all().all()
        late = _point(model, 28)
        assert late.t_entry() == 120 and late.pols_if(120) == 1.0
        assert (late.result_cf().loc[:119] == 0.0).all().all()
        assert [_point(model, label).proj_len() for label in (33, 34, 35, 38, 41)] == [
            552, 695, 744, 7, 1]
        assert (_point(model, 33).age(0), _point(model, 34).age(0)) == (18, 2)
        assert _point(model, 38).age(0) == 82
        none = _point(model, 43)
        assert not none.is_commuted() and none.annuity_conversion_pp() == 0.0
        assert (none.result_cf()["liability_cf"] == none.result_cf()["expenses"]).all()
        below = _point(model, 48)
        assert max(below.death_floor_pp(t) for t in range(below.proj_len())) < 0.0
        assert all(below.death_benefit_pp(t) == below.claim_pp(
            t, _code(below, "EARLY_RELEASE")) for t in range(below.proj_len()))
        gone = _point(model, 53)
        assert gone.pols_death(0) == gone.policy_count() > 0.0
        assert (gone.pols_if(1), gone.pols_maturity(gone.proj_len() - 1)) == (0.0, 0.0)
        staged = _point(model, 60)
        assert staged.capital_instalment_pp() == staged.capital_leg_pp() / 1000
    finally:
        _close(model)


def test_the_annuity_commutes_up_to_its_threshold_and_no_further(tmp_path):
    """The commutation test from both sides: at the threshold the annuity is commuted, and
    the next float past it it is paid (§6.8, T5).

    The law commutes a monthly *quittance* that does not exceed the threshold (art. A.
    160-2).  On the anchor cell in force, and on the plan paid wholly as an annuity, the
    threshold is set at the very instalment the plan is quoted, over the months it pays for,
    and at the float below it: the first commutes and pays the converted capital less the
    *frais d'arrérages* with the capital leg, handing nothing over, and the second pays the
    capital leg alone and hands over the whole of the converted capital.  Either way
    ``check_commutation_identity`` holds and the two amounts leave in one month.  And the
    shipped threshold bites where the notes put it, between a converted share of 42.06 % and
    one of 42.07 % on the anchor cell.
    """
    rows = {30 + i: (("twin", 1, 0), {"annuity_share": share})
            for i, share in enumerate((0.4206, 0.4207))}
    model = mx.read_model(_sec_inputs(tmp_path, _with_rows(rows)), name=_name("commuted"))
    try:
        assert [_point(model, label).is_commuted() for label in rows] == [True, False]
        shipped = model.Projection.commute_threshold_mth
        assert shipped == 110.0
        for case in (_AT_85, ("twin", 12, 0)):
            key = _row_key(model, *case)
            p = projection(model, key)
            quoted = p.rente_net_pp() / p.payment_mths
            leg, converted = p.capital_leg_pp(), p.annuity_cap_pp()
            last, kind = p.proj_len() - 1, _code(p, "MATURITY")
            for threshold, commuted in ((quoted, True),
                                        (math.nextafter(quoted, 0.0), False)):
                _set_refs(model, {"commute_threshold_mth": threshold})
                p = projection(model, key)
                assert p.is_commuted() is commuted, (case, threshold)
                lump = converted * (1.0 - p.arrear_charge_rate)
                assert p.claim_pp(last, kind) == pytest.approx(
                    leg + (lump if commuted else 0.0), rel=1e-13), case
                assert p.annuity_conversion_pp() == (0.0 if commuted else converted), case
                assert _checks(p) == [], (case, threshold)
            _set_refs(model, {"commute_threshold_mth": shipped})
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell that reads it
# (FRLIB-SEC-PLAN.md §6.1, caps, for every model; USLIB-SEC-PLAN.md §7.1, precised at M3,
# item 9).  Each case is the shipped tables with one fault, read from a copy, refused by its
# Data cell alone, naming the file, the column and its lines, the header line 1, and through
# a projection.  The lines are the shipped files': allocation_grid.csv holds the prudent
# profile's 45 years to the horizon on lines 2 to 46, then the equilibre's to 91, the
# dynamique's to 136 and the offensif's to 181; exit_table.csv compartment 1's 45 plan years
# on lines 2 to 46, 2's to 91 and 3's to 136; mort_table.csv the men's ages 18 to 120 on
# lines 2 to 104 and the women's to 207; and annuity_factor.csv the men's 55 to 80 on lines
# 2 to 27 and the women's to 53.  Each value refused is the next one past what its rule
# accepts, as in MALFORMED.
READERS = {GRID_FILE: "allocation_grid", EXITS: "exit_table", MORT: "mort_table",
           FACTORS: "annuity_factor_table"}
KEYS = {GRID_FILE: ("allocation_profile", "years_to_horizon"),
        EXITS: ("compartment", "duration"), MORT: ("sex", "age"), FACTORS: ("sex", "age")}
VALUES = {GRID_FILE: ("euro_share", "uc_share"),
          EXITS: ("early_release_rate", "transfer_out_rate"), MORT: ("mort_rate",),
          FACTORS: ("annuity_factor",)}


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


def _on(*lines):
    """The rows of a table on ``lines`` of its file, the header line 1."""
    return lambda table: table.index.isin([line - 2 for line in lines])


_NOT_ON = "; it is not on line "
_FROM_1 = {file: (f": the years of each {KEYS[file][0]} must run from 1, one line a year, "
                  f"without a gap or a repeat; ") for file in (GRID_FILE, EXITS)}
_FIRST = {GRID_FILE: "prudent", EXITS: "c1"}
UNREADABLE = [
    *[(f"no {column} column in {file}", file,
       lambda table, column=column: table.drop(columns=column),
       f"{file} has no {column} column")
      for file in READERS for column in (*KEYS[file], *VALUES[file])],
    *[(f"{file} of a header alone", file, lambda table: table.iloc[:0],
       f"{file} holds no line") for file in READERS],
    *[(f"{column} {what}", file, _written(column, value, _on(2, 40)),
       f"{file}: {column} must be a number from 0 to 1" + _NOT_ON + "[2, 40]")
      for file in (GRID_FILE, EXITS, MORT) for column in VALUES[file]
      for what, value in (("past 1", ABOVE_1), ("below 0", BELOW_0), ("blank", _BLANK),
                          ("without end", math.inf), ("in text", "20 %"))],
    *[(f"a factor {what}", FACTORS, _written("annuity_factor", value, _on(2, 40)),
       f"{FACTORS}: annuity_factor must be a finite number above 0" + _NOT_ON + "[2, 40]")
      for what, value in (("of 0", 0.0), ("below 0", BELOW_0), ("that is blank", _BLANK),
                          ("without end", math.inf), ("in text", "vingt-deux"))],
    *[(f"{what} in {file}", file, edit, f"{file}{message}")
      for file in (GRID_FILE, EXITS) for key in (KEYS[file][1],)
      for what, edit, message in (
          ("a name that is a number", _written(KEYS[file][0], _BLANK, _on(3, 50)),
           f": {KEYS[file][0]} must be a name{_NOT_ON}[3, 50]"),
          ("years a billionth off a whole number", _then(
              _written(key, 1.000000001, _on(2)), _written(key, 1.999999999, _on(3))),
           f": {key} must be a whole number below 2**53{_NOT_ON}[2, 3]"),
          ("years of 2**53 either way", _then(
              _written(key, WHOLE, _on(4)), _written(key, -WHOLE, _on(2))),
           f": {key} must be a whole number below 2**53{_NOT_ON}[2, 4]"),
          ("a blank year", _written(key, _BLANK, _on(3)),
           f": {key} must be a whole number below 2**53{_NOT_ON}[3]"),
          ("a text year", _written(key, "two", _on(3)),
           f": {key} must be a whole number below 2**53{_NOT_ON}[3]"),
          ("a year missing", _dropped(_on(3)),
           f"{_FROM_1[file]}no line holds {_FIRST[file]}, {key} 2"),
          ("two years missing", _dropped(_on(3, 4)),
           f"{_FROM_1[file]}no line holds {_FIRST[file]}, {key} 2 to 3"),
          ("a year 0", _written(key, 0, _on(2)),
           f"{_FROM_1[file]}{_FIRST[file]}, {key} 0, below 1, is on lines [2]; no line "
           f"holds {_FIRST[file]}, {key} 1"),
          ("two years twice", _written(key, 5, _on(3, 4)),
           f"{_FROM_1[file]}{_FIRST[file]}, {key} 5, repeats on lines [3, 4, 6]; no line "
           f"holds {_FIRST[file]}, {key} 2 to 3"))],
    *[(f"{what} in {file}", file, edit, f"{file}{message}")
      for file in (MORT, FACTORS) for what, edit, message in (
          ("a line of another sex and one of none", _then(
              _written("sex", "U", _on(8)), _written("sex", _BLANK, _on(40))),
           f": sex must be M or F{_NOT_ON}[8, 40]"),
          ("an age a billionth off a whole number", _then(
              _written("age", 60.000000001, _on(2)), _written("age", 60.999999999, _on(3))),
           f": age must be a whole number below 2**53, 0 or more{_NOT_ON}[2, 3]"),
          ("an age of 2**53 and one below 0", _then(
              _written("age", WHOLE, _on(9)), _written("age", -1, _on(2))),
           f": age must be a whole number below 2**53, 0 or more{_NOT_ON}[2, 9]"),
          ("a blank age", _written("age", _BLANK, _on(5)),
           f": age must be a whole number below 2**53, 0 or more{_NOT_ON}[5]"),
          ("a text age", _written("age", "sixty", _on(8)),
           f": age must be a whole number below 2**53, 0 or more{_NOT_ON}[8]"))],
    ("two ages twice", FACTORS, _repeated(_on(3, 28)),
     f"{FACTORS}: each sex and age must have one line; F, 55 is on lines [28, 55]; M, 56 "
     f"is on lines [3, 54]"),
    ("an age twice", MORT, _repeated(_on(3)),
     f"{MORT}: each sex and age must have one line; M, 19 is on lines [3, 208]"),
    ("ages missing", MORT, _dropped(_on(3, 110, 111)),
     f"{MORT}: the ages of each sex must run from its first to its last without a gap; no "
     f"line holds F, ages 23 to 24; no line holds M, age 19"),
]


@pytest.fixture(scope="module")
def unreadable(tmp_path_factory):
    """One model, and beside it every table of :data:`UNREADABLE`, under names of their own,
    which each case points ``Data``'s Reference to its file at; ``(model, files)``."""
    root = tmp_path_factory.mktemp("unreadable")
    temp_inputs(root, model_path(SEC))
    files = {}
    for number, (case, file, edit, _) in enumerate(UNREADABLE):
        files[case] = f"unreadable_{number:02d}_{file}"
        edit(pd.read_csv(root / file)).to_csv(root / files[case], index=False,
                                              lineterminator="\n")
    assert len(files) == len(UNREADABLE), "two cases under one name"
    model = mx.read_model(root / SEC, name=_name("unreadable"))
    yield model, files
    _close(model)


@pytest.mark.parametrize("case, file, edit, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(unreadable, case, file,
                                                                  edit, message):
    """``Data`` refuses an assumption table before a value of it is read (§6.1, T5).

    ``PER_FR_S`` reads a rate past 1 as certain, a blank one as a NaN its cap loses, and a
    negative one as plans coming back, and meets a missing sex, age or year as a
    ``KeyError`` only where a projection reaches it.  Here the cell that reads the table
    refuses each, naming the file, the column and its lines (:data:`UNREADABLE`), and so
    does a projection of any point, whichever table it is.
    """
    model, files = unreadable
    ref, message = ASKED_FIRST[file][0], message.replace(file, files[case])
    setattr(model.Data, ref, files[case])
    try:
        _refused(model.Data.cells[READERS[file]], message)
        _refused(lambda: _point(model, 3).result_cf(), message)
    finally:
        setattr(model.Data, ref, file)


def _with_edges(columns):
    """An edit of a table that writes each column's two values of ``columns``, ``{column:
    (first, last)}``, on its first line and its last."""
    return _then(*(
        _written(column, value, lambda table, row=row: table.index == row % len(table))
        for column, values in columns.items() for value, row in zip(values, (0, -1))))


# The least and the greatest value each rule of the assumption tables accepts, by column: a
# share or a rate from 0 to 1, and a factor from the least number above 0 to the largest
# float.  They are written on the first line and the last of each table; a profile's two
# shares keep their sum of 1, which the glide path's check holds.
TABLE_EDGES = {GRID_FILE: {"euro_share": (0.0, 1.0), "uc_share": (1.0, 0.0)},
               EXITS: dict.fromkeys(VALUES[EXITS], (0.0, 1.0)),
               MORT: {"mort_rate": (0.0, 1.0)}, FACTORS: {"annuity_factor": (ABOVE_0, BIG)}}


def test_each_assumption_table_is_read_at_the_edges_its_rules_accept(tmp_path):
    """The last value each rule of the assumption tables accepts is read, as it stands.

    Each case of :data:`UNREADABLE` breaks a rule, so a rule drawn tighter than its message
    says, which refuses a rate of exactly 1, passes them all.  So the tables are read here
    at both edges of each column of values (:data:`TABLE_EDGES`).  And they are read as
    short as a table can be, one year or one age for each name: a glide path of one mix,
    exit rates that never change, a mortality held at one age by ``omega_age``.  S's points
    project on them, in finite floats with every check closing.
    """
    model = _read_edited(tmp_path / "edges", _same, {
        file: _with_edges(columns) for file, columns in TABLE_EDGES.items()})
    try:
        for file, columns in TABLE_EDGES.items():
            read = model.Data.cells[READERS[file]]()
            raw = pd.read_csv(pathlib.Path(model.Data.input_dir()) / file).iloc[[0, -1]]
            for column, edges in columns.items():
                for edge, (_, line) in zip(edges, raw.iterrows()):
                    held = read[column].loc[tuple(line[name] for name in KEYS[file])]
                    assert held == line[column] == edge, (column, edge)
        for s_point in S_POINTS:
            p = _point(model, s_point)
            _whole_and_finite(p, s_point)
            assert _checks(p) == [], s_point
            _release(model, _key(model, s_point))
    finally:
        _close(model)
    short = {GRID_FILE: lambda t: t[t["years_to_horizon"] == 1],
             EXITS: lambda t: t[t["duration"] == 1], MORT: lambda t: t[t["age"] == 18]}
    model = _set_refs(_read_edited(tmp_path / "one", _same, short), {"omega_age": 18.0})
    try:
        for s_point in S_POINTS:
            p = _point(model, s_point)
            _whole_and_finite(p, s_point)
            assert _checks(p) == [], s_point
            for cell in ("alloc_euro", "early_release_rate", "transfer_out_rate",
                         "mort_rate"):
                assert len({p.cells[cell](t) for t in range(p.proj_len())}) == 1, cell
            _release(model, _key(model, s_point))
    finally:
        _close(model)


# Each input file as (the Reference that names it, every column of numbers its check reads,
# the one it checks first ahead, and the cells of Data that must refuse it).  The model
# point table asks every other table for the names and ages it holds.
ASKED_FIRST = {
    TABLE: ("model_point_file", tuple(column for column in COLUMNS if column not in (
        *CODES_OF, "allocation_profile", "death_floor_flag")), ("model_point_table",)),
    GRID_FILE: ("allocation_grid_file", ("years_to_horizon", *VALUES[GRID_FILE]),
                ("allocation_grid", "model_point_table")),
    EXITS: ("exit_table_file", ("duration", *VALUES[EXITS]),
            ("exit_table", "model_point_table")),
    MORT: ("mort_table_file", ("age", "mort_rate"), ("mort_table", "model_point_table")),
    FACTORS: ("annuity_factor_file", ("age", "annuity_factor"),
              ("annuity_factor_table", "model_point_table"))}


def test_a_cell_of_data_asked_first_refuses_a_table_in_its_own_words(tmp_path):
    """Whichever cell of ``Data`` is asked first, a malformed file is refused by its check.

    One cell reads and checks each file, whole, and names the file, the column and the
    lines.  A reader that sorted, joined or converted a column ahead of its check would
    raise pandas' ``Unable to parse string``, which names none of them.  So with a text in
    every column of numbers, the keys among them, on line 5 of the file, every cell is asked
    on its own, ``Data`` cleared before each (:data:`ASKED_FIRST`): those that need the file
    refuse it, all in the check's words, and any other reads what it read before.
    """
    folder = _sec_inputs(tmp_path, _committed())
    model = mx.read_model(folder, name=_name("asked_first"))
    data = model.Data
    asked = [name for name, cells in data.cells.items()
             if not cells.parameters and name != "input_dir"]
    assert {*READERS.values(), "model_point_table"} == set(asked)
    try:
        assert {ref for ref, *_ in ASKED_FIRST.values()} == {
            name for name in data.refs if name.endswith("_file")}
        before = {name: data.cells[name]() for name in asked}
        for file, (ref, columns, refusing) in ASKED_FIRST.items():
            bad, table = f"text_{file}", pd.read_csv(folder.parent / file)
            _then(*[_written(column, "none", _on(5)) for column in columns])(table).to_csv(
                folder.parent / bad, index=False)
            setattr(data, ref, bad)
            said = {}
            for name in asked:
                data.clear_all()
                try:
                    got = data.cells[name]()
                except Exception as err:                # compared below, all of them
                    said[name] = _raised(err)
                    continue
                assert got.equals(before[name]), (file, name)
            assert set(said) == set(refusing), (file, said)
            (words,) = set(said.values())
            assert words.startswith(f"ValueError: {bad}: {columns[0]} must be "), words
            assert words.endswith("; it is not on line [5]"), words
            setattr(data, ref, file)
    finally:
        _close(model)


def test_a_table_is_read_at_its_last_year_past_its_end(sec_model, tmp_path):
    """Past the last year to the horizon the glide path holds, and past the last plan year
    the exit table does, the last is read, as in ``PER_FR_S``.

    Copies with a year added past the end at the values there project the committed numbers
    bit for bit.  Copies that end short of what the frame reads do not, and read their last
    year from there on: a glide path of 11 years holds the target of the eleventh further
    out, and exit rates of two plan years the second's.  An age is never read past the last
    a table rates: the frame refuses the plan
    (:func:`test_a_mortality_table_that_ends_short_is_refused_to_the_points_that_read_it`).
    """
    def one_more(key, label):
        return lambda t: pd.concat([t, t.groupby(label, sort=False).tail(1).assign(
            **{key: lambda last: last[key] + 1})])

    longer = {GRID_FILE: one_more("years_to_horizon", "allocation_profile"),
              EXITS: one_more("duration", "compartment")}
    rows = (_NEW, _AT_85, _C3_ROW, ("twin", 12, 0), _LATER)
    model = _read_edited(tmp_path / "longer", _same, longer)
    beside = _read_edited(tmp_path / "beside", _same)
    try:
        for case in rows:
            mine, base = _row(model, *case), _row(beside, *case)
            for report in REPORTS:
                assert mine.cells[report]().equals(base.cells[report]()), (case, report)
    finally:
        _close(beside)
        _close(model)
    short = {GRID_FILE: lambda t: _stepping_grid(t)[t["years_to_horizon"] <= 11],
             EXITS: lambda t: _stepping_exits(t)[t["duration"] <= 2]}
    model = _read_edited(tmp_path / "short", _same, short)
    try:
        p = _row(model, *_NEW)
        assert p.years_to_horizon(0) == 19
        assert {p.alloc_euro(t) for t in range(97)} == {p.alloc_euro(96)} != {
            p.alloc_euro(108)}
        assert p.early_release_rate(0) != p.early_release_rate(12)
        assert {p.early_release_rate(t) for t in range(12, 228)} == {
            p.early_release_rate(12)}
        base = _row(sec_model, *_NEW)
        assert p.av_euro_pp(200) != base.av_euro_pp(200)
    finally:
        _close(model)


# The rows the float keys are read on, by what they are: the anchor cell, the plan opened
# now, one mid-year, the annuity of a compartment 3 plan, one past its floor, and the one
# opened later.
FLOAT_KEYED = (("twin", 1, 0), _NEW, _AT_85, _C3_ROW, _PAST_FLOOR, _LATER)


def test_keys_written_as_floats_and_lines_in_any_order_read_alike(tmp_path):
    """A key written ``55.0`` is the key 55, in every table, on any line.

    ``PER_FR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  Each
    assumption table's keys are written as floats and their lines last to first, the model
    points' whole numbers as floats and their rows last to first, and points of each kind
    project what they do on a copy of the committed tables written as they are, exactly, in
    the three monthly reports (:data:`FLOAT_KEYED`).
    """
    def turned(*columns):
        return lambda table: table.assign(
            **{c: table[c].astype(float) for c in columns}).iloc[::-1]

    model = _read_edited(tmp_path / "turned", turned("duration_mth", *WHOLE_COLUMNS), {
        file: turned(keys[1]) for file, keys in KEYS.items()})
    as_it_is = _read_edited(tmp_path / "as_it_is", _same)
    try:
        assert list(model.Data.model_point_table().index) == list(_committed().index)[::-1]
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case), _row(as_it_is, *case)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0.0, atol=0.0) == [], (case, report)
            for name in ("proj_len", "proj_years", "t_entry", "duration_mth_init",
                         "age_at_entry", "retirement_age", "capital_instalments"):
                assert type(mine.cells[name]()) is int, (case, name)
    finally:
        _close(as_it_is)
        _close(model)


def test_tables_of_whole_numbers_read_as_their_floats_do(tmp_path):
    """A file whose every amount is a whole number, which pandas reads as integers, projects
    what the same amounts written with a decimal point do.

    The compartment 3 plan, the single capital and the plan opened now for an annuity, for
    two plans each, on whole balances, versements and shares; a glide path of nothing or
    all, no exit, a mortality of 0 to 99 and of 1 from 100, and whole factors.  Every column
    of numbers is integers in the one and floats in the other, and the six reports agree bit
    for bit, in floats, with every check closing.
    """
    def whole(table):
        rows = table.loc[[2, 7, 12]].assign(policy_count=2, mort_rate_flat=0)
        return rows.assign(**{c: rows[c].astype("int64") for c in (
            *AMOUNTS, "death_floor_pp_init", "annuity_share")})

    tables = {
        GRID_FILE: lambda t: t.assign(euro_share=(t["years_to_horizon"] <= 5) * 1,
                                      uc_share=(t["years_to_horizon"] > 5) * 1),
        EXITS: lambda t: t.assign(early_release_rate=0, transfer_out_rate=0),
        MORT: lambda t: t.assign(mort_rate=(t["age"] >= 100) * 1),
        FACTORS: lambda t: t.assign(annuity_factor=t["annuity_factor"].astype("int64"))}
    numbers = {TABLE: ("policy_count", *AMOUNTS, "death_floor_pp_init", "annuity_share",
                       "mort_rate_flat"), **VALUES}

    def as_floats(edit, columns):
        return lambda t: edit(t).astype(dict.fromkeys(columns, "float64"))

    ints = _read_edited(tmp_path / "ints", whole, tables)
    floats = _read_edited(tmp_path / "floats", as_floats(whole, numbers[TABLE]), {
        file: as_floats(edit, numbers[file]) for file, edit in tables.items()})
    readers = {TABLE: "model_point_table", **READERS}
    try:
        for file, columns in numbers.items():
            for model, kind in ((ints, "i"), (floats, "f")):
                read = model.Data.cells[readers[file]]()
                assert {read[c].dtype.kind for c in columns} == {kind}, (file, kind)
        for point_id in (2, 7, 12):
            p, q = _point(ints, point_id), _point(floats, point_id)
            assert _checks(p) == [], point_id
            for report in ALL_REPORTS:
                assert p.cells[report]().equals(q.cells[report]()), (point_id, report)
            assert {type(p.cells[c](0)) for c in ("av_euro_pp", "av_uc_pp", "mort_rate",
                                                  "death_floor_pp", "pols_if")} == {float}
    finally:
        _close(floats)
        _close(ints)


# ---------------------------------------------------------------------------
# Every state S reaches

# The inputs on which the states S reaches differ, as (what is set on both models, the
# tables changed in both, the points of S's table): the shipped ones; the splice's, its
# variants among the points; its falling units; and charges at the top of the sampled range,
# 2.30 % on the euro support and 4.80 % on a versement, on returns below the charges, under
# which a balance left alone falls.
EVERY_STATE_SETS = {
    "shipped": ({}, {}, S_POINTS),
    "spliced": (SPLICED_REFS, SPLICED_TABLES, (4, 13, 14, 15, 16, 17, 18)),
    "falling": (FALLING_REFS, SPLICED_TABLES, FALLING),
    "dear": ({"charge_euro": 0.023, "charge_uc": 0.03, "load_rate": 0.048,
              "return_euro": 0.01, "return_uc": 0.02}, {}, S_POINTS)}


# proj_len() is asked of one row in this many by default, so of every month of a plan year
# in turn; its rules read a row's ages, months and flags, and of its state only a blank
# base.
ROWS_ASKED = 1 if SEC_FULL else 7


@pytest.mark.parametrize("held", [pytest.param("exact", marks=FULL_ONLY), "to the cent"])
@pytest.mark.parametrize("inputs", EVERY_STATE_SETS)
def test_every_state_s_reaches_is_accepted_in_force(tmp_path, inputs, held):
    """Every state ``PER_FR_S`` reaches is a valid opening state (T5), exact or as an
    extract bills it.

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a plan in force can
    be, so they must accept each state the S model reaches: a rule exercised only on the
    rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point is restated in force by the generator at every month S projects, into one table
    beside the twins, and ``Data``, whose rules are the ones the amounts meet, reads it
    whole.  Then ``proj_len()`` refuses no row it is asked of, one in :data:`ROWS_ASKED` by
    default and every one with ``FRLIB_SEC_FULL=1``, and one in four of those projects with
    its checks closed (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  It runs on each set of
    inputs on which the states differ (precised at M9), :data:`EVERY_STATE_SETS`; among
    those states are a base below 0, one above the balance and a support sold out.

    *to the cent*, each amount is rounded so, as an extract carries it.  These are the rows
    the default run asks; with the full grid the states are asked *exact* too.
    """
    refs, tables, points = EVERY_STATE_SETS[inputs]
    s = _set_refs(mx.read_model(temp_inputs(
        tmp_path / "s", model_path(TWIN), edits=tables,
        model_points=_s_table_with_variants().loc[list(points)]), name=_name("every_s")),
        refs)
    try:
        states = tuple((p, d) for p in points for d in range(1, TERM[p]))
        table, _ = build_sec_table(dataclasses.replace(SPEC, derived=states, future=()), s)
    finally:
        _close(s)
    assert len(table) == len(points) + len(states) > 300
    assert (table["death_floor_pp_init"] < 0.0).any() == (inputs == "spliced")
    if held != "exact":
        table = table.assign(**{c: table[c].astype(float).round(2) for c in OPENING})
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table, tables),
                                    name=_name("every")), refs)
    found, asked = [], point_keys(model)[::ROWS_ASKED]
    try:
        assert len(model.Data.model_point_table()) == len(table)
        for i, key in enumerate(asked):
            p = projection(model, key)
            try:
                if p.proj_len() < 200 and i % 4 == 0:
                    found += [f"{p.policy_id()}: {name}" for name in _checks(p)]
            except Exception as err:            # reported, so every row is asked
                found.append(_raised(err))
            _release(model, key)
    finally:
        _close(model)
    assert not found and len(asked) >= len(table) // ROWS_ASKED > 40, found[:5]


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """The generated file is what PER_FR_S generates today.

    ``tools/gen_sec_points.py PER_FR_SEC`` writes ``model_point_table_sec.csv`` from the
    spec in ``fr_sec_support.py``.  Text is held exactly and a number by its value, to
    1e-12, so that the comparison does not depend on the machine that wrote the file.  A
    mismatch means S, its tables or the spec changed: regenerate the file and review the
    diff, never edit it by hand.
    """
    assert check_generated(SEC) == []
    assert SPEC.companions == {}


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date and ``duration_mth(t)`` from the plan's first
    versement (V10), and what falls in a month is found on the plan's.

    The anchor cell's twin is valued on its second anniversary: the year's versement and
    rebalancing are month 0's, the charge month 11's.  At 83 it is in the last month of its
    ninth plan year: month 0 bears the year's charge, and month 1 brings the versement and
    the step of the glide path from 20 to 50 %, at attained age 59.  At 85 both are behind
    it, and the next fall at 11 and 12.  The dynamique at 47 is in its 60th month, the last
    whose transfers bear the indemnity; the holder who retires at 70, at 35, in the last his
    floor covers.  The single capital at 43 has five months left, no plan year to open, and
    settles at ``t = 4``.  The plan opened 15 months on has nothing before ``t = 15``,
    though Python's remainder makes ``t = 3``, plan month -12, the opening of a plan year.
    A timing or a kind the model does not know is refused rather than answered with
    another.
    """
    def months(p, flag):
        return [t for t in range(p.proj_len()) if p.cells[flag](t)][:2]

    twin = _row(sec_model, "twin", 1, 0)
    assert (twin.duration_mth(0), twin.plan_year(0), twin.age(0)) == (24, 3, 52)
    assert (months(twin, "is_plan_boy"), months(twin, "is_anniv")) == ([0, 12], [11, 23])
    closing = _row(sec_model, "derived", 1, 83)
    assert (closing.duration_mth(0), closing.plan_year(0), closing.age(0)) == (107, 9, 58)
    assert (months(closing, "is_plan_boy"), months(closing, "is_anniv")) == (
        [1, 13], [0, 12])
    assert (closing.alloc_euro(0), closing.alloc_euro(1), closing.age(1)) == (0.2, 0.5, 59)
    assert closing.mgmt_charge_pp(0) > 0.0 == closing.mgmt_charge_exit_pp(0)
    assert closing.premium_pp(1) == 3000.0 and closing.switch_pp(1) > 0.0
    after = _row(sec_model, "derived", 1, 85)
    assert (after.duration_mth(0), after.proj_len()) == (109, 59)
    assert (months(after, "is_plan_boy"), months(after, "is_anniv")) == ([11, 23], [10, 22])
    fifth, past = (_row(sec_model, "derived", 4, d) for d in (47, 49))
    assert [fifth.transfer_indemnity_rate(t) for t in (0, 1)] == [0.01, 0.0]
    assert past.transfer_indemnity_rate(0) == 0.0
    covered, ceased = (_row(sec_model, "derived", 9, d) for d in (35, 37))
    assert [covered.floor_in_force(t) for t in (0, 1)] == [True, False]
    assert not ceased.floor_in_force(0) and ceased.death_floor_flag()
    last = _row(sec_model, "derived", 7, 43)
    assert (last.proj_len(), last.proj_years()) == (5, 0)
    assert (months(last, "is_plan_boy"), months(last, "is_anniv")) == ([], [4])
    assert [t for t in range(5) if last.pols_maturity(t) > 0.0] == [4]
    later = _row(sec_model, "future", 3, -15)
    assert (later.duration_mth(0), later.t_entry(), later.proj_len()) == (-15, 15, 243)
    assert (later.duration_mth(3), later.duration_mth(3) % 12) == (-12, 0)
    assert (months(later, "is_plan_boy"), months(later, "is_anniv")) == (
        [15, 27], [26, 38])
    assert not later.is_active(14) and later.is_active(15) and not later.is_active(243)
    assert (later.pols_if_init(), later.pols_new_biz(15), later.pols_if(15)) == (0., 1., 1.)
    for refused, message in ((lambda: after.pols_if_at(0, "BEF_NOTHING"), "invalid timing"),
                             (lambda: after.av_euro_pp_at(0, "BOY"), "invalid timing"),
                             (lambda: after.av_uc_pp_at(0, "BOY"), "invalid timing"),
                             (lambda: after.death_floor_pp_at(0, "BOM"), "invalid timing"),
                             (lambda: after.av_at(0, "BEF_CHARGE"), "invalid timing"),
                             (lambda: after.claims(0, "SURRENDER"), "invalid kind"),
                             (lambda: after.claim_pp(0, "LAPSE"), "invalid kind")):
        _refused(refused, message)


def test_the_committed_rows_continue_their_s_points(sec_model, s_model):
    """Each committed row in force, or opened later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small amount only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell, at the
    shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the derived
    rows from their months, and the row opened 15 months on from S's first, all to 1e-9
    relative with no absolute floor but on the residuals, every cell but those expense
    inflation moves (:func:`_continues_s`), which the inflation test holds.
    """
    policies = {policy: label for label, policy in
                s_model.model.Data.model_point_table()["policy_id"].items()}
    table, found, compared = sec_model.Data.model_point_table(), [], []
    for point_id in table.index[table["row_kind"] != "twin"]:
        s_point = policies[table.at[point_id, "source_policy_id"]]
        month = int(table.at[point_id, "source_mth"])
        compared.append((s_point, month))
        found += [f"point {point_id}: {line}" for line in _continues_s(
            s_model.point(s_point), _point(sec_model, point_id), month)]
    assert not found, found[:20]
    assert compared == [*SPEC.derived, *((p, -k) for p, k in SPEC.future)]


# Each history column (FRLIB-SEC-PLAN.md H3, K14; §6.8), as (column, the S point and month
# it is read at, the cells that read it at t = 0, by the timing they take, and the reports
# it shows in).  Each is read on a state S reached under the References of THEN, not
# today's, beside a copy of the row that holds in its place what S reaches at the same month
# under today's.  The base shows in a cash flow only where the floor bites.
THEN = {"load_rate": 0.045, "charge_euro": 0.015, "charge_uc": 0.012, "arb_rate": 0.01,
        "return_euro": 0.015, "return_uc": 0.02, "mort_be_factor": 3.0}
HISTORIES = [
    ("policy_count", (3, 130), (("pols_if_init", None), ("pols_if_at", "BEF_NB"),
                                ("pols_if", None)), REPORTS),
    ("av_euro_pp_init", (3, 130), (("av_euro_pp_at", "BEF_REBAL"), ("av_euro_pp", None)),
     REPORTS),
    ("av_uc_pp_init", (3, 130), (("av_uc_pp_at", "BEF_REBAL"), ("av_uc_pp", None)),
     REPORTS),
    ("death_floor_pp_init", (3, 130), (("death_floor_pp_at", "BEF_REBAL"),
                                       ("death_floor_pp", None)), ("result_state",)),
    ("death_floor_pp_init", (10, 78), (("death_floor_pp_at", "BEF_REBAL"),
                                       ("death_floor_pp", None)), REPORTS),
]


@pytest.fixture(scope="module")
def histories(tmp_path_factory):
    """Each history of :data:`HISTORIES` and its copy that holds today's state in its place.

    S runs to each source month under :data:`THEN`, and the generator writes its state; the
    copies are added under labels ``900 +`` the history's place, and one model reads them
    all, at the shipped References.  Returns ``(sec, [(the row's label, the copy's label,
    the value written on the row, that on the copy)])``.
    """
    sources = tuple(dict.fromkeys(source for _, source, *_ in HISTORIES))
    spec, built = dataclasses.replace(SPEC, derived=sources, future=()), []
    for refs in (THEN, {}):
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("history_s")), refs)
        try:
            built.append(build_sec_table(spec, s)[0].set_index("point_id"))
        finally:
            _close(s)
    (then, today), made = built, []
    table = then
    for i, (column, source, *_) in enumerate(HISTORIES):
        label, copy = _label(then, "derived", *source), 900 + i
        table = pd.concat([table, then.loc[[label]].assign(
            **{column: today.at[label, column], "row_kind": "copy"}).set_axis(
                [copy]).rename_axis("point_id")])
        made.append((label, copy, then.at[label, column], today.at[label, column]))
    sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("histories"), table),
                        name=_name("histories"))
    yield sec, made
    _close(sec)


@pytest.mark.parametrize("place", range(len(HISTORIES)),
                         ids=[f"{c[0]}-point{c[1][0]}" for c in HISTORIES])
def test_each_history_column_is_read_and_never_rebuilt(histories, place):
    """Each history column is the plan's own, read, never rebuilt (K14, D6).

    A model that rebuilt the state in force from today's References, or restarted it as S
    does, would pass every comparison with S at today's.  So each column is read on a state
    S reached under :data:`THEN`, which departs from what today's References reach at the
    same month by more than 1 % of itself, beside a copy that holds today's
    (:data:`HISTORIES`).  Month 0 opens with the value read, to the last bit, in the cell
    that reads it, whatever the References of today; and the reports the column shows in
    part from the copy's, and no other does.  The base is the clearest case: it is every
    versement net of the loading of its day, and moves no cash flow at all until the floor
    bites.
    """
    (column, _, cells, shows), (sec, made) = HISTORIES[place], histories
    label, copy, mine, theirs = made[place]
    assert abs(mine - theirs) > 0.01 * abs(mine) > 0.0, (mine, theirs)
    p, q = _point(sec, label), _point(sec, copy)
    table = sec.Data.model_point_table()
    for x, at_label, written in ((p, label, mine), (q, copy, theirs)):
        read = float(table.at[at_label, column])
        assert read == pytest.approx(written, rel=1e-14, abs=0.0)
        assert x.cells[column]() == read
        name, timing = cells[0]
        assert x.cells[name](*(() if timing is None else (0, _code(x, timing)))) == read
    for name, timing in cells:
        args = () if name.endswith("_init") else (0,) if timing is None else (
            0, _code(p, timing))
        assert p.cells[name](*args) != q.cells[name](*args), name
    for report in REPORTS:
        parts = frame_mismatches(q.cells[report](), p.cells[report](), rtol=1e-6, atol=0.0)
        assert bool(parts) == (report in shows), (report, parts[:3])


def _assumptions(folder, proj):
    """Every input that is an assumption, as one month may see it: the Projection's
    References, and the four assumption tables beside ``folder``'s model as they stand."""
    def by(file):
        name, key = KEYS[file]
        return {who: rows.set_index(key)[list(VALUES[file])].to_dict()
                for who, rows in pd.read_csv(folder.parent / file).groupby(name)}

    return {**{ref: getattr(proj, ref) for ref in CHANGED_REFS},
            **{file: by(file) for file in KEYS}}


def _written_out(pt, before, today, d):
    """The cash flows of S's model point ``pt`` from its month ``d`` on, the product written
    out month by month from S's first.

    ``before`` are the assumptions of every month before ``d`` and ``today`` those from it
    on (:func:`_assumptions`), so that what became of the plan before the valuation date is
    what it was under the first, and everything from it on is under the second.  It is the
    technical notes' processing order and nothing of either model's: one loop over the
    months, its state four plain numbers, the plans, the two supports and the base.  ``d =
    0`` with one set of assumptions throughout is ``PER_FR_S``.
    """
    held, n = 12 * int(pt.duration_ifo), 12 * int(pt.retirement_age - pt.age)
    plans, euro, uc = float(pt.pols_if_init), pt.av_euro_init, pt.av_uc_init
    base, flows = pt.death_floor_init, []
    for m in range(n):
        a = before if m < d else today
        year, k = m // 12, int(pt.retirement_age - pt.age) - m // 12
        months_of_the_year = m % 12 + 1
        premium = charged = 0.0
        if months_of_the_year == 1:             # the plan year opens
            glide = a[GRID_FILE][pt.allocation_profile]
            k = min(k, max(glide["euro_share"]))
            move = glide["euro_share"][k] * (euro + uc) - euro
            cost, net = a["arb_rate"] * abs(move), pt.premium * (1.0 - a["load_rate"])
            euro += move + glide["euro_share"][k] * net
            uc += -move + glide["uc_share"][k] * net
            borne = min(cost, euro if move < 0.0 else uc)       # by the support sold
            if move < 0.0:
                euro, uc = euro - borne, uc - (cost - borne)
            else:
                euro, uc = euro - (cost - borne), uc - borne
            base, premium = base + net, pt.premium
        euro *= (1.0 + a["return_euro"]) ** (1.0 / 12.0)
        uc *= (1.0 + a["return_uc"]) ** (1.0 / 12.0)
        whole = a["charge_euro"] * euro + a["charge_uc"] * uc
        if months_of_the_year == 12:            # and closes: the charge falls on those left
            euro, uc = euro * (1.0 - a["charge_euro"]), uc * (1.0 - a["charge_uc"])
        else:                                   # an exit bears it to date
            charged = months_of_the_year / 12.0 * whole

        account, opens = euro + uc, plans
        covered = pt.death_floor_flag and pt.age + year + 1 < a["floor_cease_age"]
        on_death = account - charged
        if covered:
            on_death = max(on_death, min(base, a["death_floor_cap"]))
        in_force, exits = held // 12 + year + 1, a[EXITS][pt.compartment]
        q = pt.mort_rate_flat if pt.mort_basis == "flat" else min(
            a["mort_be_factor"]
            * a[MORT][pt.sex]["mort_rate"][int(min(pt.age + year, a["omega_age"]))], 1.0)
        rates = [q] + [exits[c][min(in_force, max(exits[c]))] for c in VALUES[EXITS]]
        gone = []
        for rate in rates:
            gone.append(plans * (1.0 - (1.0 - rate) ** (1.0 / 12.0)))
            plans -= gone[-1]
        kept = 1.0 - (a["transfer_indemnity"]
                      if in_force <= a["transfer_indemnity_years"] else 0.0)
        paid = {"pols_if": opens, "av_pp": account, "premiums": premium * opens,
                "claims_death": gone[0] * on_death,
                "claims_early_release": gone[1] * (account - charged),
                "claims_transfer": gone[2] * (account - charged) * kept,
                "claims_maturity": 0.0, "annuity_conversion": 0.0,
                "expenses": a["expense_maint"] / 12.0 * opens * (
                    1.0 + a["inflation_rate"]) ** (max(m - d, 0) / 12.0)}
        if m == n - 1:                          # the horizon settles those left
            share = pt.annuity_share
            paid["claims_maturity"] = plans * (1.0 - share) * account
            if share > 0.0:
                factor = a[FACTORS][pt.sex]["annuity_factor"][int(pt.retirement_age)]
                rente = share * account / factor * (1.0 - a["arrear_charge_rate"])
                if rente / a["payment_mths"] <= a["commute_threshold_mth"]:
                    paid["claims_maturity"] += plans * rente * factor
                else:
                    paid["annuity_conversion"] = plans * share * account
        paid["liability_cf"] = math.fsum(paid[c] for c in OUTGO) - paid["premiums"]
        paid["net_cf"] = -paid["liability_cf"]
        if m >= d:
            flows.append(paid)
    return pd.DataFrame(flows).rename_axis("t")


# The flows a month's net flow is struck from, but the versement.
OUTGO = ("claims_death", "claims_early_release", "claims_transfer", "claims_maturity",
         "annuity_conversion", "expenses")


def _parts(mine, theirs):
    """The largest relative gap between ``mine``'s flows and ``theirs``, with where it is,
    ``(gap, (t, column))``: a net flow's as a share of what it is struck from, and the rest
    floored at 1e-9 of a euro."""
    assert list(mine.index) == list(theirs.index)
    assert list(mine.columns) == list(theirs.columns)
    size = theirs.abs()
    for net in ("liability_cf", "net_cf"):
        size[net] = size["premiums"] + size[list(OUTGO)].sum(axis=1)
    gaps = (mine - theirs).abs() / size.clip(lower=1e-9)
    return gaps.max().max(), (int(gaps.max(axis=1).idxmax()), gaps.max().idxmax())


# The assumptions changed at the valuation date, each Reference that is one, and each
# assumption table, in the test below: every value a plan in force could have seen change
# since it was opened, one at a time and all at once.  The conversion factors fall far
# enough for an annuity the shipped ones commute to be paid, the one way they move a cash
# flow.
CHANGED_REFS = {
    "mort_be_factor": 1.4, "load_rate": 0.045, "charge_euro": 0.012, "charge_uc": 0.0095,
    "arb_rate": 0.01, "arrear_charge_rate": 0.03, "return_euro": 0.01, "return_uc": -0.04,
    "transfer_indemnity": 0.005, "transfer_indemnity_years": 7.0, "floor_cease_age": 55.0,
    "death_floor_cap": 21000.0, "commute_threshold_mth": 60.0, "payment_mths": 3.0,
    "expense_maint": 45.0, "inflation_rate": 0.04, "omega_age": 54.0}
CHANGED_TABLES = {
    GRID_FILE: _stepping_grid, EXITS: _stepping_exits,
    MORT: lambda t: t.assign(mort_rate=(1.6 * t["mort_rate"]).clip(upper=1.0)),
    FACTORS: lambda t: t.assign(annuity_factor=0.65 * t["annuity_factor"])}

# The rows it is asked of.  Each change on its own: a plan in the 30th month of its frame,
# mid-year, whose floor bites, on the level mortality; and one in its fifth year on the
# table.  None and all of them at once: those two; the anchor cell the month its charge
# falls, the month its versement does and past both; the compartment 3 plan; one that a
# changed glide path sells out of each support in turn; the annuity that is not commuted;
# the single capital's last months; the holder past his floor; no floor and no versement; a
# plan of 32 years; and four variants.  With FRLIB_SEC_FULL=1
# every change on each of these, and on more.
CHANGED_ROWS = ((10, 6), (3, 53))
MORE_CHANGED_ROWS = ((1, 23), (1, 24), (1, 85), (2, 50), (4, 150), (6, 125), (7, 43),
                     (9, 30), (11, 100), (12, 200), (13, 30), (16, 13), (17, 60), (18, 6))
STILL_MORE_ROWS = ((1, 1), (1, 143), (2, 107), (4, 47), (5, 11), (5, 40), (8, 77), (9, 35),
                   (9, 36), (10, 29), (12, 1), (12, 340), (15, 20), (16, 90), (17, 120),
                   (18, 40))


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_an_assumption_changed_at_the_valuation_date_reaches_back_over_no_month(tmp_path,
                                                                               grid):
    """A plan in force keeps its history whatever changes at the valuation date (K14).

    ``PER_FR_S`` cannot say what a plan in force is worth once an assumption has changed
    since it was opened: it recomputes the past at today's.  So the product is written out
    here month by month (:func:`_written_out`), each month before the valuation date at the
    assumptions of then and each from it on at today's, and the model, opened with S's state
    under the former and run under the latter, must agree with it in every cash flow of
    every month, to 1e-9 relative.  Every Reference that is an assumption and every
    assumption table is changed in turn (:data:`CHANGED_REFS`, :data:`CHANGED_TABLES`) on
    the rows of :data:`CHANGED_ROWS`, and none and all of them at once on those of
    :data:`MORE_CHANGED_ROWS` too: so a fact of the past that the opening state did not
    carry, or that a formula rebuilt, shows wherever some cash flow reads it, whether or not
    FRLIB-SEC-PLAN.md §6.8 lists it.  That is how its *the three amounts are all* is held: a
    loading, an arbitrage rate, a return, a charge, a glide path or a conversion table
    changed since then leaves nothing else behind.  And an exit in the plan year under way
    bears today's charge for the months before the valuation date as for those after, the
    balances being gross of it.

    Held first with one set of assumptions throughout: the product written out is
    ``PER_FR_S`` on every point and variant, month by month, so the comparison rests on the
    notes' rules and not on the loop's own.  And each change moves some cash flow of some
    row.
    """
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = mx.read_model(s_folder, name=_name("changed_s"))
    sec = None
    try:
        before = _assumptions(s_folder, s.Projection)
        points = s.Data.model_point_table()
        for point_id, pt in points.iterrows() if grid == "core" else ():
            gap, where = _parts(_written_out(pt, before, before, 0),
                                _point(s, point_id).result_cf())
            assert gap < 1e-9, (point_id, gap, where)
            _release(s, _key(s, point_id))
        every = CHANGED_ROWS + MORE_CHANGED_ROWS
        cases = every if grid == "core" else every + STILL_MORE_ROWS
        table, _ = build_sec_table(dataclasses.replace(SPEC, derived=cases, future=()), s)
        folder = _sec_inputs(tmp_path / "sec", table)
        sec = mx.read_model(folder, name=_name("changed"))
        for file, edit in CHANGED_TABLES.items():
            edit(pd.read_csv(folder.parent / file)).to_csv(
                folder.parent / f"changed_{file}", index=False)
        changes = {"nothing": ({}, ())}
        changes.update({ref: ({ref: value}, ()) for ref, value in CHANGED_REFS.items()})
        changes.update({file: ({}, (file,)) for file in CHANGED_TABLES})
        changes["everything"] = (CHANGED_REFS, tuple(CHANGED_TABLES))
        unmoved, found, kept = [], [], None
        for what, (refs, files) in changes.items():
            _set_refs(sec, {**{ref: before[ref] for ref in CHANGED_REFS}, **refs})
            for file in CHANGED_TABLES:
                setattr(sec.Data, ASKED_FIRST[file][0],
                        f"changed_{file}" if file in files else file)
            today = _assumptions(_changed_files(tmp_path / what, folder, files),
                                 sec.Projection)
            frames = {}
            for s_point, d in cases if grid == "full" or what in (
                    "nothing", "everything") else CHANGED_ROWS:
                theirs = frames[s_point, d] = _row(sec, "derived", s_point, d).result_cf()
                gap, where = _parts(_written_out(points.loc[s_point], before, today, d),
                                    theirs)
                if not gap < 1e-9:
                    found.append(f"{what} changed, point {s_point} at {d}: {gap:.2e} apart "
                                 f"at (t, column) {where}")
            if what == "nothing":
                kept = frames
            elif all(frame.equals(kept[case]) for case, frame in frames.items()):
                unmoved.append(what)
        assert not found, found[:20]
        assert unmoved == [], unmoved
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def _changed_files(root, folder, files):
    """A folder holding ``folder``'s four assumption tables, ``files`` among them as they
    are changed, under their own names; a path inside it, as :func:`_assumptions` takes
    one."""
    root.mkdir(parents=True)
    for file in CHANGED_TABLES:
        source = f"changed_{file}" if file in files else file
        shutil.copy(folder.parent / source, root / file)
    return root / SEC


def test_plans_on_a_table_frozen_at_adhesion_read_it_from_a_file_of_their_own(s_model,
                                                                              tmp_path):
    """One factor table converts every plan of a run, and plans on another read that one,
    through ``Data.annuity_factor_file`` (§6.8).

    One contract converts what was deducted from income at the table in force on the day the
    plan was opened [S1], where the model, as ``PER_FR_S`` does, converts at the horizon at
    the one the file holds **[std]**.  Beside a second table, an older one of fewer
    instalments, a model pointed at it projects such a plan: the committed row of the
    annuity that is not commuted, 19 months from its horizon, is worth the same until it
    settles, converts the same capital, and is quoted more a year for it by the ratio of the
    two factors; and the anchor cell, whose annuity the shipped table commutes, is paid the
    same lump sum whichever table converts and commutes it.
    """
    older = {FACTORS: lambda t: t.assign(annuity_factor=0.8 * t["annuity_factor"])}
    model = _read_edited(tmp_path, _same)
    try:
        beside = pathlib.Path(model.Data.input_dir())
        older[FACTORS](pd.read_csv(beside / FACTORS)).to_csv(beside / "older.csv",
                                                             index=False)
        shipped = {case: (_row(model, *case).result_cf(), _row(model, *case).rente_net_pp())
                   for case in (("derived", 6, 125), ("twin", 1, 0))}
        model.Data.annuity_factor_file = "older.csv"
        for case, (flows, quoted) in shipped.items():
            p = _row(model, *case)
            assert p.rente_net_pp() == pytest.approx(quoted / 0.8, rel=1e-13), case
            assert p.is_commuted() is (case[1] == 1), case
            assert frame_mismatches(flows, p.result_cf(), rtol=1e-13, atol=0.0) == [], case
    finally:
        _close(model)


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Expense inflation compounds from the valuation date, for every point (D7).

    ``PER_FR_S`` compounds from its own valuation date too, ``(1 + i)^(t / 12)``, and a plan
    it holds in force is charged today's load in its month 0 whatever its age.  Here the
    factor is the same on every committed point, one opened 15 months on among them, so the
    block's expenses are in the euros of the valuation date; and each month's are a twelfth
    of the load times it, a plan in force.  On the anchor cell valued at 85, S's charge in
    month ``t + 85`` is this model's in month ``t`` times the inflation of the 85 months
    between the two dates; on the twelve twins the two are the same, bit for bit.
    """
    for point_id in sec_model.Data.model_point_table().index:
        p = _point(sec_model, point_id)
        for t in range(p.proj_len()):
            factor = (1.0 + INFLATION) ** (t / 12)
            assert p.inflation_factor(t) == factor, (point_id, t)
            assert p.expenses(t) == pytest.approx(
                30.0 / 12.0 * factor * p.pols_if(t), rel=1e-13, abs=0.0), (point_id, t)
    p, s_proj = _row(sec_model, "derived", 1, 85), s_model.point(1)
    between = (1.0 + INFLATION) ** (85 / 12)
    for t in range(p.proj_len()):
        assert s_proj.expenses(t + 85) == pytest.approx(p.expenses(t) * between, rel=1e-9)
    for s_point in S_POINTS:
        twin, s_proj = _row(sec_model, "twin", s_point, 0), s_model.point(s_point)
        assert [twin.expenses(t) for t in range(twin.proj_len())] == [
            s_proj.expenses(t) for t in range(s_proj.proj_len())], s_point


def test_an_exit_bears_the_plan_years_charge_to_date_from_any_valuation_month(sec_model):
    """A plan that closes before its anniversary bears the year's charge for the plan months
    gone by, those before the valuation date among them; and the anniversary's own exits
    none beside the year's.

    ``f(t) = k / 12 x (c_eu x euro + c_uc x UC)`` on the month's balances before the charge,
    ``k`` the months since the plan year opened: on every committed point, in every month of
    its frame, recomputed here from the two balances and the plan months the table gives.
    In the anniversary month it is nil, and the balance is net of the whole year's.  What
    the three exits are paid is the account less it: the release all of it, the transfer
    less the indemnity on what is left, and the death at least the base, which bears none of
    it, up to the cap.  On the anchor cell at 83 month 0 is an anniversary month, and
    the eleven after it run up from one twelfth to eleven; at 85, valued in the second month
    of its plan year, an exit in month 0 bears two twelfths, of which one is of the month
    before the valuation date; and on every point the month the plan is liquidated bears
    none.  Read on ``t`` the two would bear one.
    """
    kinds = {}
    for point_id, row in _committed().iterrows():
        p = _point(sec_model, point_id)
        before, kinds = _code(p, "BEF_CHARGE"), {k: _code(p, k) for k in KINDS}
        for t in range(p.t_entry(), p.proj_len()):
            month = (int(row["duration_mth"]) + t) % 12 + 1
            year = 0.007 * p.av_euro_pp_at(t, before) + 0.007 * p.av_uc_pp_at(t, before)
            charge = 0.0 if month == 12 else month / 12.0 * year
            levied = year if month == 12 else 0.0
            left = p.av_pp(t) - charge
            keeps = 0.99 if int(row["duration_mth"]) + t < 60 else 1.0
            floor = min(p.death_floor_pp(t), 762245.0)
            on_death = max(left, floor) if p.floor_in_force(t) else left
            assert (p.mgmt_charge_exit_pp(t), p.mgmt_charge_pp(t)) == pytest.approx(
                (charge, levied), rel=1e-13), (point_id, t)
            assert [p.claim_pp(t, kinds[k]) for k in KINDS[:3]] == pytest.approx(
                [on_death, left, left * keeps], rel=1e-13), (point_id, t)
        assert p.mgmt_charge_exit_pp(p.proj_len() - 1) == 0.0 < p.mgmt_charge_pp(
            p.proj_len() - 1), point_id

    def twelfths(p, t):
        year = 0.007 * p.av_pp_at(t, _code(p, "BEF_CHARGE"))
        return p.mgmt_charge_exit_pp(t) / year * 12.0

    closing, after = (_row(sec_model, "derived", 1, d) for d in (83, 85))
    assert [twelfths(closing, t) for t in range(14)] == pytest.approx(
        [0.0, *range(1, 12), 0.0, 1.0], rel=1e-13)
    assert [twelfths(after, t) for t in range(12)] == pytest.approx(
        [*range(2, 12), 0.0, 1.0], rel=1e-13)


def test_a_balance_net_of_the_years_charge_is_charged_twice_and_grossed_up_is_not(
        s_model, tmp_path):
    """What an extract from a contract that charges by the month adds back, and what happens
    where it does not (§6.8, V10).

    One contract takes its charge at the end of every month [S1], where this model takes the
    year's whole at the anniversary, on balances gross of it until then.  So the anchor cell
    at 30, six months into its plan year, is extracted from such a contract: a twelfth of
    0.70 % taken off each month's closing balance since the last anniversary, and nothing
    off the base, in which no charge is.  With the charges taken since the anniversary added
    back to each support, the row's account at the next anniversary is the model's to 5
    thousandths of a per cent, the return those charges would have earned; without, it is
    short by half a year's charge, 0.35 %, which the anniversary levies again, and so is
    every exit's payment.  The base is the model's either way.
    """
    s_proj, d = s_model.point(1), 30
    euro, uc = (s_proj.av_euro_pp_at(24, "BOM"), s_proj.av_uc_pp_at(24, "BOM"))
    base = s_proj.death_floor_pp(23) + s_proj.prem_to_av_pp(24)
    taken = [0.0, 0.0]
    for _ in range(24, d):
        euro *= 1.0 + s_proj.return_euro_mth()
        uc *= 1.0 + s_proj.return_uc_mth()
        off = euro * 0.007 / 12.0, uc * 0.007 / 12.0
        euro, uc = euro - off[0], uc - off[1]
        taken = [a + b for a, b in zip(taken, off)]
    table, _ = build_sec_table(dataclasses.replace(SPEC, derived=((1, d),), future=()),
                               s_model.model)
    rows = table.set_index("point_id")
    label = _label(rows, "derived", 1, d)
    extracts = {
        91: (euro, uc, base),
        92: (euro + taken[0], uc + taken[1], base)}
    rows = pd.concat([rows, *(rows.loc[[label]].assign(
        row_kind="extract", **dict(zip(OPENING, amounts))).set_axis([point]).rename_axis(
            "point_id") for point, amounts in extracts.items())])
    model = mx.read_model(_sec_inputs(tmp_path, rows), name=_name("extracted"))
    try:
        gross, net, restored = (_point(model, point) for point in (label, 91, 92))
        year_end = next(t for t in range(12) if gross.is_anniv(t))
        assert year_end == 5
        short = [1.0 - p.av_pp(year_end) / gross.av_pp(year_end) for p in (net, restored)]
        assert short[0] == pytest.approx(0.0035, rel=0.02)
        assert 0.0 < short[1] < 5e-5
        most = 0.007 / 12.0 * gross.return_uc_mth() * sum(range(11))
        assert most < 0.0002 and "less than 0.02 % of it by the eleventh month" in _page()
        assert {p.death_floor_pp(t) for p in (gross, net, restored)
                for t in range(year_end + 1)} == {base}
        assert ("It does so support by support, and leaves the base as it is, since no "
                "charge is in it.") in _page()
        released = [p.claim_pp(0, _code(p, "EARLY_RELEASE"))
                    for p in (net, restored, gross)]
        assert released[0] < released[1] * 0.9966 and released[1] == pytest.approx(
            released[2], rel=5e-5)
    finally:
        _close(model)


def test_the_money_a_plan_is_opened_with_is_no_versement(sec_model):
    """The money at adhesion comes from another plan: it bears no loading, is in no premium,
    and appears with the plan (§6.8).

    On the three points opened at the valuation date and the one opened 15 months on, the
    month the plan is opened starts on that money, puts it on the year's target mix with an
    arbitrage charge on what moves, and takes the year's versement on top, the only premium
    the month reports.  The base opens on the same money.  Before that month no report shows
    any of it, in any column.
    """
    opened = {3: 0, 11: 0, 12: 0, 25: 15}
    for point_id, entry in opened.items():
        p, row = _point(sec_model, point_id), _committed().loc[point_id]
        money = row["av_euro_pp_init"] + row["av_uc_pp_init"]
        assert (p.t_entry(), p.duration_mth(entry)) == (entry, 0), point_id
        assert p.av_pp_at(entry, _code(p, "BEF_REBAL")) == money > 0.0
        assert p.death_floor_pp_at(entry, _code(p, "BEF_REBAL")) == (
            row["death_floor_pp_init"])
        moved = p.alloc_euro(entry) * money - row["av_euro_pp_init"]
        assert p.switch_pp(entry) == pytest.approx(moved, rel=1e-14, abs=0.0)
        assert p.av_pp_at(entry, _code(p, "BOM")) == pytest.approx(
            money - 0.003 * abs(moved) + 0.975 * row["premium"], rel=1e-14)
        assert p.premiums(entry) == row["premium"] * row["policy_count"]
        for report in REPORTS:
            frame = p.cells[report]()
            assert (frame.loc[:entry - 1] == 0.0).all().all() and len(
                frame.loc[:entry - 1]) == entry, report
            assert (frame.loc[entry] != 0.0).any(), report


def test_the_two_annual_reports_of_a_plan_valued_in_any_month(sec_model, s_model):
    """``result_cf_annual`` sums projection years, ``result_state_annual`` reads plan years,
    and off the anniversary they are not the same years (§6.8, §9 item 11).

    On every committed row restated from S, ``result_cf_annual`` holds in row ``y`` the
    count of month ``12 y``, the balance of its last month and the sum of the flows between,
    of S's own months ``d + 12 y`` to ``d + 12 y + 11``, the last row stopping short at the
    horizon.  ``result_state_annual`` holds S's rows for the plan years that start on the
    frame, from the first whole one after ``d``, and as many as ``proj_years()``: the plan
    year under way has none, its rebalancing and versement being past.  The single capital
    at 43 and the holder of 69 at 37 are in their last eleven months: a report of no rows,
    with its ten columns, where the monthly one still shows the charge the year closes with.
    The plan opened 15 months on has a first projection year of zeros and a second that
    opens on nobody and takes one versement, and its first plan year is the row S gives it.
    """
    table = _committed()
    policies = {row["policy_id"]: p for p, row in table[
        table["row_kind"] == "twin"].iterrows()}
    empty = []
    for point_id, row in table.iterrows():
        s_proj, p = s_model.point(policies[row["source_policy_id"]]), _point(sec_model,
                                                                              point_id)
        d, n = int(row["source_mth"]), p.proj_len()
        years, flows = p.result_cf_annual(), s_proj.result_cf()
        assert list(years.index) == list(range(math.ceil(n / 12))), point_id
        assert years.index.name == "t_year" and list(years.columns) == list(flows.columns)
        for y in years.index:
            months = [m for m in range(d + 12 * y, min(d + 12 * y + 12, d + n)) if m >= 0]
            want = flows.loc[months]
            for column in years.columns:
                if not months:
                    assert years.at[y, column] == 0.0, (point_id, y, column)
                elif column == "pols_if":
                    held = want[column].iloc[0] if d + 12 * y >= 0 else 0.0
                    assert years.at[y, column] == pytest.approx(held, rel=1e-9), (
                        point_id, y)
                elif column == "av_pp":
                    assert years.at[y, column] == pytest.approx(want[column].iloc[-1],
                                                                rel=1e-9), (point_id, y)
                elif column not in INFLATED or d == 0:
                    assert years.at[y, column] == pytest.approx(
                        math.fsum(want[column]), rel=1e-9), (point_id, y, column)
        states, theirs = p.result_state_annual(), s_proj.result_state_annual()
        first = max(0, math.ceil(d / 12))
        assert len(states) == p.proj_years() == len(theirs) - first, point_id
        assert states.index.name == "t_year"
        assert list(states.columns) == list(theirs.columns)
        assert list(states.index) == list(range(p.proj_years()))
        if not len(states):
            empty.append(point_id)
            assert n < 12 and p.result_state()["av_pp"].diff().iloc[1:].min() < 0.0
            continue
        assert frame_mismatches(theirs.iloc[first:].reset_index(drop=True),
                                states.reset_index(drop=True), atol=0.0) == [], point_id
    assert empty == [_label(table, "derived", 7, 43), _label(table, "derived", 9, 37)]
    later = _point(sec_model, 25).result_cf_annual()
    assert (later.loc[0] == 0.0).all() and later.at[1, "pols_if"] == 0.0
    assert later.at[1, "premiums"] == 2400.0 and later.at[2, "pols_if"] > 0.9


def _all_or_nothing(table):
    """A glide path of 0s and 1s, which turns every second year, two profiles a year ahead
    of the others: each switch sells one support out."""
    ahead = table["allocation_profile"].isin(["prudent", "offensif"]).astype(int)
    euro = ((table["years_to_horizon"] + ahead) // 2 % 2).astype(float)
    return table.assign(euro_share=euro, uc_share=1.0 - euro)


# Plans whose switches sell a support out, as (what, the grid, the points of S's table with
# the columns changed, the References): the compartment 3 plan on the dynamique profile, 9
# years from its horizon, which arrives with EUR 8,000 in euros where the shipped grid asks
# for none; and on a grid of 0s and 1s, that plan, the one that runs to 70 on both supports,
# with a versement, and the compartment 2 plan, with none, where arbitrage is free, at the
# shipped charge, and at the whole of what is switched.
SOLD_OUT = [
    ("the shipped grid", None, {2: {"allocation_profile": "dynamique"}}, {}),
    *[(f"0s and 1s at {rate}", _all_or_nothing, {2: {}, 9: {}, 11: {}}, {"arb_rate": rate})
      for rate in (0.0, 0.003, 1.0)]]


@pytest.mark.parametrize("what, grid, plans, refs", SOLD_OUT, ids=[c[0] for c in SOLD_OUT])
def test_the_charge_of_a_switch_carries_no_support_below_0(tmp_path, what, grid, plans,
                                                           refs):
    """Where a switch sells a support out, the support it arrives at bears what the other
    cannot of its charge, in ``PER_FR_S`` and here; so every state S reaches opens a plan.

    No support of either model is below 0 at any timing of any month, not by the rounding of
    a switch either, and every check of both holds.  Each plan's flows are those of the
    product written out here (:func:`_written_out`), where the support sold pays as far as
    it can.  And each plan restated in force at every month S projects is read by ``Data``,
    which refuses a balance below 0, and continues S.
    """
    refs = {"inflation_rate": 0.0, **refs}
    edits = {} if grid is None else {GRID_FILE: grid}
    points = _then(*(_row_of(p, **changes) for p, changes in plans.items()))(
        _s_table()).loc[list(plans)]
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), model_points=points,
                           edits=edits)
    s = _Swept(_set_refs(mx.read_model(s_folder, name=_name("sold_out_s")), refs))
    sec = None

    def least(p):
        return min(f(t, _code(p, timing)) for f in (p.av_euro_pp_at, p.av_uc_pp_at)
                   for t in range(p.proj_len()) for timing in AV_TIMINGS)

    try:
        given, rests = _assumptions(s_folder, s.model.Projection), 0
        for p, row in s.model.Data.model_point_table().iterrows():
            s_proj = s.point(p)
            assert least(s_proj) == 0.0 and _checks(s_proj) == [], p
            gap, where = _parts(_written_out(row, given, given, 0), s_proj.result_cf())
            assert gap < 1e-9, (p, gap, where)
            for t in range(s_proj.proj_len()):
                rest = s_proj.arbitrage_charge_rest_pp(t)
                assert 0.0 <= rest <= s_proj.arbitrage_charge_pp(t) * (1.0 + 1e-12) + 1e-9
                rests += rest > 1e-9
        assert (rests == 1) if grid is None else (rests > 0) is (refs["arb_rate"] > 0.0)
        states = tuple((p, d) for p, row in points.iterrows()
                       for d in range(1, 12 * int(row["retirement_age"] - row["age"])))
        table, _ = build_sec_table(dataclasses.replace(SPEC, derived=states, future=()),
                                   s.model)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                                      name=_name("sold_out")), refs)
        assert len(sec.Data.model_point_table()) == len(states) + len(points)
        for p, d in states[::29]:
            row = _row(sec, "derived", p, d)
            assert least(row) >= 0.0 and _checks(row) == [], (p, d)
            assert _compare(s.point(p), row, d) == [], (p, d)
    finally:
        _close(s.model)
        if sec is not None:
            _close(sec)


def test_per_fr_s_projects_what_this_model_refuses(domain_model):
    """What each model says of an input ``model-sec.md`` names as wrong and projected.

    ``PER_FR_S`` refuses none, and projects the anchor cell on each.  On a balance of -100
    its every check is true.  At a ``load_rate`` of 2.5 its versements take the account
    below 0 in the fourth plan year, and one check says so, the euro share's, at that year's
    rebalancing and at none before.  Neither model refuses a ``charge_euro`` of 0.7, which
    leaves every check of both true, nor a ``return_uc`` of 5, which leaves this model's so:
    ``PER_FR_S``'s hold an account of 5e11 euros to 1e-8 of one.
    """
    assert ("`PER_FR_S` projects the anchor cell on a balance of \N{MINUS SIGN}100 with "
            "every check true") in _page()
    s = mx.read_model(model_path(TWIN), name=_name("unrefused_s"))
    shipped = {ref: getattr(domain_model.Projection, ref)
               for ref in ("load_rate", "charge_euro", "return_uc")}
    try:
        for column in ("av_euro_init", "av_uc_init"):
            s.Projection[1].cells[column][()] = -100.0
            assert _checks(s.Projection[1]) == [], column
            del s.Projection[1]
        p = _set_refs(s, {"load_rate": 2.5}).Projection[1]
        assert _checks(p) == ["check_euro_share_min"]
        years = [t for t in range(p.proj_len()) if p.is_plan_boy(t)]
        seen = [t for t in years if p.check_euro_share_min_resid(t)
                < p.euro_share_min_bound(t) - 1e-8]
        assert seen[0] == 36 == next(t for t in years if p.av_pp_at(t, "BOM") < 0.0)
        assert min(p.av_pp(t) for t in range(36)) > 0.0
        for ref, value, least in ("charge_euro", 0.7, 0.0), ("return_uc", 5.0, 5e11):
            for model in s, domain_model:
                p = _set_refs(model, {**shipped, ref: value}).Projection[1]
                rounded = model is s and ref == "return_uc"
                assert (_checks(p) != []) is rounded, (model.name, ref)
                assert p.av_pp(p.proj_len() - 1) > least, (model.name, ref)
    finally:
        _set_refs(domain_model, shipped)
        _close(s)


def test_a_plan_of_two_compartments_is_two_rows_that_add_but_for_what_does_not(tmp_path):
    """Two rows of one age, horizon and profile add to the plan they split, but for the
    amounts ``model-sec.md`` names.

    The anchor cell at 85 is split in two rows, a third and two thirds of each support, of
    the base and of the versement.  The two project the plan's counts, and their flows add
    to its own in every month, but for the maintenance load, which each row bears.  Split
    instead by support, the euro support on one row and the units on the other, both at the
    target of one profile, the two rebalance in opposite senses at the next anniversary,
    where the whole plan moves the difference: they bear an arbitrage charge on more.  And a
    *quittance* is tested row by row: the plan with half its savings converted, whose
    annuity is not commuted, is two rows whose halves are.
    """
    table = _committed()
    anchor, half = _label(table, *_AT_85), _label(table, "derived", 6, 125)
    money = ["premium", *OPENING]
    euro_alone = {"av_uc_pp_init": 0.0, "premium": 0.0}
    split = {91: (anchor, {c: table.at[anchor, c] / 3.0 for c in money}),
             92: (anchor, {c: table.at[anchor, c] / 1.5 for c in money}),
             93: (anchor, euro_alone), 94: (anchor, {"av_euro_pp_init": 0.0}),
             95: (half, {c: table.at[half, c] / 2.0 for c in money})}
    rows = pd.concat([table, *(table.loc[[label]].assign(**changes).set_axis(
        [point]).rename_axis("point_id") for point, (label, changes) in split.items())])
    model = mx.read_model(_sec_inputs(tmp_path, rows), name=_name("two_rows"))
    try:
        whole = _point(model, anchor)
        third, rest, euro, units = (_point(model, point) for point in (91, 92, 93, 94))
        one, two = whole.result_cf(), third.result_cf() + rest.result_cf()
        flows = [c for c in OUTGO if c != "expenses"] + ["premiums", "av_pp"]
        assert frame_mismatches(one, two, columns=flows, atol=0.0) == []
        assert frame_mismatches(2.0 * one, two, columns=["pols_if", "expenses"],
                                atol=0.0) == []
        t = 11
        assert whole.is_plan_boy(t) and euro.switch_pp(t) < 0.0 < units.switch_pp(t)
        assert euro.switch_pp(t) + units.switch_pp(t) == pytest.approx(whole.switch_pp(t),
                                                                       rel=1e-9)
        assert (euro.arbitrage_charge_pp(t) + units.arbitrage_charge_pp(t)
                > 10.0 * whole.arbitrage_charge_pp(t))
        assert not _point(model, half).is_commuted() and _point(model, 95).is_commuted()
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# The caps
#
# mort_rate caps the annual rate at 1, the bound second, min(q, 1.0), and reads no age past
# omega_age; neither binds as shipped, the largest rate a frame meets being 0.026 and the
# oldest age 69, so each is held on a Reference that makes it bind partway through the plan
# opened now.  Each case is (what, the Reference and its value, the first S month it binds
# in).  The other bounds of the model, the two floors a tolerance and a share of a year
# stand on and the greatest and the least a death is paid, are met by the splice's rows
# (IN_FRAME) and by the checks' own tests.
CAPS = [("a mortality of 1", {"mort_be_factor": 100.0}, 168),
        ("the omega age", {"omega_age": 55.0}, 120)]


@pytest.mark.parametrize("what, refs, binds", CAPS, ids=[c[0] for c in CAPS])
def test_each_cap_binds_alike_in_both_models(tmp_path, what, refs, binds):
    """Where a loaded annual mortality passes 1, both models' rate is 1; and past the omega
    age both read its rate (§6.8, caps).

    Under each of :data:`CAPS` two rows built from S by the generator are S's in every cell,
    as T2 compares them: one in force the month before the cap binds and one half a year
    into it.  At a mortality of 1 the plan is empty by the end of the month, and nobody is
    left to settle: ``check_horizon`` of ``PER_FR_S``, which asks for survivors, says False
    of a projection that stops where it should, and this model's, which asks that every
    survivor settle, says True.  It is the one cell the two part in.
    """
    s = _Swept(_set_refs(mx.read_model(model_path(TWIN), name=_name("capped_s")), refs))
    sec, months = None, (binds - 1, binds + 6)
    emptied = "mort_be_factor" in refs
    try:
        table, _ = build_sec_table(dataclasses.replace(
            SPEC, derived=tuple((3, d) for d in months), future=()), s.model)
        s_proj = s.point(3)
        assert (s_proj.mort_rate(binds) == 1.0) is emptied
        assert s_proj.mort_rate(binds - 1) < s_proj.mort_rate(binds) or not emptied
        assert _checks(s_proj) == (["check_horizon"] if emptied else [])
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path, table), name=_name("capped")),
                        refs)
        for d in months:
            p = _row(sec, "derived", 3, d)
            assert _compare(s_proj, p, d, INFLATION_CELLS | {"check_horizon"},
                            INFLATED) == [], d
            capped = {(type(p.mort_rate(t)), p.mort_rate(t))
                      for t in range(max(binds - d, 0), p.proj_len())}
            assert len(capped) == 1 and (capped == {(float, 1.0)}) is emptied, d
            if emptied:
                t = max(binds - d, 0)
                assert p.pols_death(t) == p.pols_if(t) and p.pols_if(t + 1) == 0.0
                assert p.pols_maturity(p.proj_len() - 1) == 0.0
            assert _checks(p) == [], d
    finally:
        if sec is not None:
            _close(sec)
        _close(s.model)


# A NaN that reaches a cap or a floor, as (the Reference that carries it, the row and the
# month it is looked for in, the cells that must stay NaN, the checks that must say so).
# The switch's charge falls in a month that opens a plan year: on the plan opened now, which
# sells units, and on the compartment 3 twin, which sells euros, each support by its one
# step and by its ladder.  And a support already no number meets its floor the month after.
_AMOUNTS = {"check_av_roll_fwd", "check_floor_identity", "check_euro_share_min",
            "check_commutation_identity"}
NAN_BOUNDS = [
    ("mort_be_factor", _YOUNG, 0, ("mort_rate", "mort_rate_mth", "pols_death"),
     {"check_pols_roll_fwd", "check_horizon"}),
    ("return_uc", _YOUNG, 0, ("av_uc_pp", "av_pp", "death_benefit_pp"), _AMOUNTS),
    ("return_uc", _YOUNG, 1, ("av_uc_pp", "av_pp", "death_benefit_pp"), _AMOUNTS),
    ("return_euro", _YOUNG, 1, ("av_euro_pp", "av_pp", "death_benefit_pp"), _AMOUNTS),
    *[("arb_rate", case, 0, (
        "arbitrage_charge_pp", "arbitrage_charge_rest_pp", "av_euro_pp", "av_uc_pp",
        ("av_euro_pp_at", "BOM"), ("av_uc_pp_at", "BOM")), _AMOUNTS)
      for case in (_NEW, ("twin", 2, 0))],
]


def _frame_alone():
    return 12 * (retirement_age() - age_at_entry()) - duration_mth_init()  # noqa: F821


def test_a_nan_that_reaches_a_cap_or_a_floor_stays_nan():
    """A NaN that reaches a cap or a floor stays NaN, and is not read as the bound (H6).

    ``min`` and ``max`` keep their first argument unless a later one compares smaller, or
    larger, in modelx and compiled alike, and no comparison with NaN holds, so with its
    bound first ``min(1.0, q)`` would turn a NaN into certain death, and ``max(floor,
    account)`` an account that is not a number into the *garantie plancher*.  Each is
    written with the value first, as ``PER_FR_S`` writes them.  ``proj_len()`` refuses each
    of these References (the domain test), so its formula is replaced here by one that
    refuses nothing, on a model read for the test; and then the checks of what the NaN runs
    through fail, and no other.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        model.Projection.proj_len.formula = _frame_alone
        for ref, case, t, stays, says in NAN_BOUNDS:
            shipped = getattr(model.Projection, ref)
            assert _checks(_row(model, *case)) == [], case
            _set_refs(model, {ref: math.nan})
            p = _row(model, *case)
            assert p.floor_in_force(t) and p.death_floor_pp(t) > 0.0
            reached = {what: p.cells[what](t) if isinstance(what, str) else (
                p.cells[what[0]](t, _code(p, what[1]))) for what in stays}
            lost = {what: x for what, x in reached.items() if not math.isnan(x)}
            assert not lost, f"{ref} on {case} at {t}: {lost}"
            assert set(_checks(p)) == says, ref
            _set_refs(model, {ref: shipped})
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# The checks themselves


# Five plans between which each side of every max a tolerance takes is the one that binds:
# the anchor cell at 85 for a count of ten million; half a plan of a few cents, whose count
# and amounts are each below the least tolerance; the anchor cell as it is, for one plan;
# the same of ten billion euros; and one whose base, far above the balance, is the largest
# amount.  And the plan whose annuity is not commuted.
SCALES = {31: (_AT_85, {"policy_count": 1e7}),
          32: (_AT_85, {"policy_count": 0.5, "premium": 0.01, "av_euro_pp_init": 0.02,
                        "av_uc_pp_init": 0.03, "death_floor_pp_init": 0.04}),
          33: (_AT_85, {"policy_count": 1.0}),
          34: (_AT_85, {"premium": 1e9, "av_euro_pp_init": 5e9, "av_uc_pp_init": 5e9,
                        "death_floor_pp_init": 9e9}),
          35: (_AT_85, {"death_floor_pp_init": 5e6}),
          36: (("derived", 6, 125), {})}


@pytest.fixture(scope="module")
def scales(tmp_path_factory):
    """One model of :data:`SCALES`, whose cells a test may write by hand, releasing the
    point it wrote in."""
    model = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("scales"),
                                      _with_rows(SCALES)), name=_name("scales"))
    yield model
    _close(model)


def _tolerance(p, resid, t):
    """What the check that holds ``resid`` tolerates of point ``p`` in month ``t``, as its
    docstring states it, written out here."""
    if resid == "check_pols_roll_fwd_resid":
        return 1e-10 * max(p.policy_count(), 1.0)
    amounts = (p.av_pp(t), p.av_pp_at(t, _code(p, "BEF_REBAL")), p.death_floor_pp(t),
               p.prem_to_av_pp(t))
    return max(1e-12 * max(abs(amount) for amount in amounts), 1e-8)


def _scalar_tolerance(p, check):
    """The same of the two checks that have no residual: a glide path's sum of shares, and
    the lump sum an annuity is commuted for."""
    if check == "check_glide_path_closes":
        return 1e-12
    return max(1e-12 * p.annuity_cap_pp() * (1.0 - p.arrear_charge_rate), 1e-8)


def _read_by(cells, args):
    """The calls ``cells(*args)`` read of its own Space, as ``(name, args)``, whose values
    are floats."""
    out = []
    for node in cells.preds(*args):
        read = getattr(node, "obj", None)
        if getattr(read, "parameters", None) is None or read.parent is not cells.parent:
            continue
        if isinstance(read(*node.args), float):
            out.append((read.name, tuple(node.args)))
    return out


@pytest.mark.parametrize("check", CHECKS)
def test_a_check_fails_where_a_number_it_reads_is_not_one(scales, check):
    """Each check returns False where any number it reads is NaN, one at a time (H6).

    A check compares ``abs(resid)`` with its tolerance over the whole frame, which no NaN
    passes, so long as every ``max`` and ``min`` on the way keeps one: ``max(1e-8, x)``
    reads a NaN as 1e-8, and ``any(resid > tol)`` as no fault.  No input the frame accepts
    gives a NaN any more, so each float the residual reads in a month that opens a plan
    year, in one that closes one and in the frame's last, and each float the check reads
    itself but the residuals, the amounts its tolerance is a share of among them, is set to
    one in turn: the residual is NaN there, and the check is the bool False.  With its own
    numbers it is True.
    """
    key, resid = _key(scales, 33), f"{check}_resid"
    p = _fresh(scales, key)
    assert p.cells[check]() is True and p.proj_len() == 59
    months = {t: _read_by(p.cells[resid], (t,)) for t in (
        (11,) if check == "check_euro_share_min" else (11, 22, 58))
        if resid in p.cells}
    own = [node for node in _read_by(p.cells[check], ()) if node[0] != resid]
    if check in ("check_horizon", "check_glide_path_closes"):   # one amount in every month
        own = [node for node in own if not node[1] or node[1][0] in (0, 11, 47, 58, 59)]
    assert all(len(read) >= 2 for read in months.values())
    assert len(own) >= 2 or check == "check_pols_roll_fwd" and own
    faults = [(node, t) for t, read in months.items() for node in read]
    for (name, args), t in dict.fromkeys(faults + [(node, None) for node in own]):
        p = _fresh(scales, key)
        p.cells[name][args] = math.nan
        assert t is None or math.isnan(p.cells[resid](t)), (name, args)
        assert p.cells[check]() is False, (name, args)
    _release(scales, key)


@pytest.mark.parametrize("check", CHECKS[:4])
def test_a_check_holds_its_residual_to_the_tolerance_it_states(scales, check):
    """Within its tolerance a residual passes, and a thousandth past it, it fails.

    The checks close on the numbers the model computes whether their tolerances are right or
    a thousand times too wide.  So on each plan of :data:`SCALES` the residuals are written
    by hand: each month's a thousandth under the tolerance the check states
    (:func:`_tolerance`), of either sign, and the check holds; and one, the first, the last
    or one midway, a thousandth over, and it does not.  ``check_euro_share_min`` is
    one-sided, and measured from its bound in the months that open a plan year alone: far
    above it passes, and in any other month anything does.  On the anchor cell for one plan
    none is as much as a ten thousandth of a cent, or a billionth of a plan.
    """
    share = check == "check_euro_share_min"
    for label in SCALES:
        p = _point(scales, label)
        assert p.cells[check]() is True, label
        resid, bound = p.cells[f"{check}_resid"], [
            p.euro_share_min_bound(t) if share else 0.0 for t in range(p.proj_len())]
        stated = [_tolerance(p, f"{check}_resid", t) for t in range(p.proj_len())]
        measured = [t for t in range(p.proj_len()) if p.is_plan_boy(t) or not share]
        assert label != 33 or max(stated) <= 1e-7
        for sign in (-1.0,) if share else (1.0, -1.0):
            for t in range(p.proj_len()):
                resid[t] = bound[t] + 0.999 * sign * stated[t] if t in measured else -1e9
            assert p.cells[check]() is True, (label, sign)
            for t in (measured[0], measured[len(measured) // 2], measured[-1]):
                resid[t] = bound[t] + 1.001 * sign * stated[t]
                assert p.cells[check]() is False, (label, sign, t)
                resid[t] = bound[t] + (1e9 if share else 0.999 * sign * stated[t])
        assert p.cells[check]() is True, label
        _release(scales, _key(scales, label))


def test_the_checks_without_a_residual_hold_what_they_state(scales):
    """The glide path's shares, the commutation and the horizon, each at its edge.

    The two shares of a rebalancing month may miss 1 by a thousandth less than 1e-12, and
    not by a thousandth more.  The lump sum an annuity is commuted for may miss the
    converted capital less the *frais d'arrérages* by 1e-12 of it, 1e-8 at the least; and
    where the annuity is paid, any lump sum at all, or a capital handed over that is not the
    whole of what is converted, fails, as any handed over does where it is commuted.  And
    the horizon settles every survivor of its month, to the last bit, and nobody in any
    other: a settlement a bit off, one in the month before, a versement after it or a plan
    left in force each fails.
    """
    for label in SCALES:
        key = _key(scales, label)
        p = _fresh(scales, key)
        t = next(t for t in range(p.proj_len()) if p.is_plan_boy(t))
        for by, holds in ((0.999, True), (-0.999, True), (1.001, False), (-1.001, False)):
            p = _fresh(scales, key)
            euro = p.alloc_euro(t)
            p.cells["alloc_uc"][t] = 1.0 - euro + by * _scalar_tolerance(
                p, "check_glide_path_closes")
            assert p.check_glide_path_closes() is holds, (label, by)
        commuted = p.is_commuted()
        assert commuted is (label not in (34, 36)), label
        for by, holds in ((0.999, True), (-0.999, True), (1.001, False), (-1.001, False)):
            p = _fresh(scales, key)
            lump = p.commuted_pp()
            stated = _scalar_tolerance(p, "check_commutation_identity")
            p.cells["commuted_pp"][()] = lump + by * stated
            assert p.check_commutation_identity() is (holds and commuted), (label, by)
        p = _fresh(scales, key)
        p.cells["annuity_conversion_pp"][()] = (
            ABOVE_0 if commuted else math.nextafter(p.annuity_cap_pp(), 0.0))
        assert p.check_commutation_identity() is False, label
        last = p.proj_len() - 1
        for name, args, value in (
                ("pols_maturity", (last,), math.nextafter(p.pols_maturity(last), 0.0)),
                ("pols_maturity", (last - 1,), 1e-300), ("pols_maturity", (0,), 1e-300),
                ("premium_pp", (last + 1,), 1e-300),
                ("pols_if", (last + 1,), 1e-300), ("years_to_horizon", (last + 1,), -1)):
            p = _fresh(scales, key)
            p.cells[name][args] = value
            assert p.check_horizon() is False, (label, name)
        _release(scales, key)


def test_an_infinite_tolerance_passes_nothing(tmp_path):
    """A check whose tolerance is infinite is False, whatever its residuals are.

    Every residual is within an infinite tolerance, an infinite one among them, so a check
    that asked only that would call right a plan whose numbers have run past the largest
    float.  ``check_pols_roll_fwd``'s is a share of a count: at a ``roll_fwd_tol`` of 1e300,
    the anchor cell for 1e10 plans has one past the largest float, and that check alone is
    False, where at 1e297 it holds.  The three in euros run past it with a plan's account:
    at 1e308 euros a year's return is enough, the residuals are no numbers, and the checks
    that read them are False.
    """
    model = mx.read_model(_sec_inputs(tmp_path, _with_rows({
        31: (_AT_85, {"policy_count": 1e10}),
        32: (_YOUNG, {"av_uc_pp_init": 1.5e308}),
        33: (_YOUNG, {"av_uc_pp_init": 1e300})})), name=_name("infinite"))
    try:
        for tolerance, says in ((1e300, ["check_pols_roll_fwd"]), (1e297, [])):
            _set_refs(model, {"roll_fwd_tol": tolerance})
            assert _checks(_point(model, 31)) == says, tolerance
        _set_refs(model, {"roll_fwd_tol": 1e-10})
        p = _point(model, 32)
        assert math.inf in [p.rounding_pp(t) for t in range(p.proj_len())]
        assert set(_checks(p)) >= {"check_av_roll_fwd", "check_floor_identity"}
        assert _checks(_point(model, 33)) == []
    finally:
        _close(model)


# Plans one number of which passes the largest in single precision, 3.4e38, where a
# Reference given as numpy's single computes it, and is an ordinary one in double, as {the
# check whose tolerance it makes infinite: (the anchor cell at 85 with the columns changed,
# the Reference, what else is set)}.  A base of 3.5e38 under an ordinary account; an account
# of 3.38e38 that units returning a half in the year take past it in the frame's one month;
# and a capital of 3.42e38 converted, which its charge brings back below it, commuted under
# a threshold raised.
_NO_MORE = {"premium": 0.0, "death_floor_pp_init": 0.0, "duration_mth": 167}
_PAST = {"death_floor_pp_init": 3.5e38}
PAST_SINGLE = {
    "check_av_roll_fwd": (_PAST, "load_rate", {}),
    "check_euro_share_min": (_PAST, "load_rate", {}),
    "check_floor_identity": (
        {**_NO_MORE, "av_euro_pp_init": 1.6e38, "av_uc_pp_init": 1.78e38}, "return_uc",
        {"return_uc": 0.5}),
    "check_commutation_identity": (
        {**_NO_MORE, "av_euro_pp_init": 1.7e38, "av_uc_pp_init": 1.733e38,
         "exit_form": "annuity", "annuity_share": 1.0}, "arrear_charge_rate",
        {"commute_threshold_mth": 1e300})}


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:invalid value encountered:RuntimeWarning")
def test_a_tolerance_past_single_precision_passes_nothing(tmp_path):
    """No check calls right a plan on a tolerance that is infinite in single precision.

    Beside such a number numpy casts the largest double to an infinity, so a tolerance met
    by it bare is within it, infinite as it is, and everything within the tolerance.  On the
    plans of :data:`PAST_SINGLE`, with the one Reference given as numpy's single, all the
    check compares is within what it states, one tolerance of which is infinite, and the
    check fails: the bound on the tolerance is all that fails it.  Of the capital converted
    no other check says a word.  In double each plan passes every check.  And the count's
    roll-forward strikes its tolerance in double, however ``roll_fwd_tol`` is given: on 1e39
    plans, one given in single would make it an infinity, within which a count lost of ten
    times what it allows would be.
    """
    labels = dict(zip(PAST_SINGLE, itertools.count(41)))
    rows = {label: (_AT_85, PAST_SINGLE[check][0]) for check, label in labels.items()}
    model = mx.read_model(_sec_inputs(tmp_path, _with_rows(
        {**rows, 40: (_AT_85, {"policy_count": 1e39})})), name=_name("past_single"))
    try:
        for check, (_, ref, others) in PAST_SINGLE.items():
            shipped = {name: getattr(model.Projection, name) for name in (ref, *others)}
            _set_refs(model, others)
            assert _checks(_point(model, labels[check])) == [], check
            _set_refs(model, {ref: np.float32(getattr(model.Projection, ref))})
            p = _point(model, labels[check])
            if check == "check_commutation_identity":
                target = p.annuity_cap_pp() * (1.0 - p.arrear_charge_rate)
                stated, compared = [1e-12 * target], [p.commuted_pp() - target]
                assert p.is_commuted() and p.commuted_pp() < math.inf == target
                assert _checks(p) == [check]
            else:
                months = [t for t in range(p.proj_len())
                          if p.is_plan_boy(t) or check != "check_euro_share_min"]
                stated = [_tolerance(p, f"{check}_resid", t) for t in months]
                compared = [p.cells[f"{check}_resid"](t) for t in months]
                if check == "check_euro_share_min":     # one-sided, from its bound
                    compared = [min(x - p.euro_share_min_bound(t), 0.0)
                                for x, t in zip(compared, months)]
            assert math.inf in stated, check
            assert all(abs(x) <= tol for x, tol in zip(compared, stated)), check
            assert p.cells[check]() is False, check
            _set_refs(model, shipped)
        for kind in (float, np.float32):
            _set_refs(model, {"roll_fwd_tol": kind(1e-10)})
            for lost, holds in ((0.0, True), (1e30, False)):
                p = _fresh(model, _key(model, 40))
                p.cells["check_pols_roll_fwd_resid"][5] = lost
                assert p.check_pols_roll_fwd() is holds, (kind, lost)
    finally:
        _close(model)


@pytest.mark.filterwarnings("error::RuntimeWarning")
def test_no_bound_is_met_bare_beside_a_number_in_single_precision(domain_model):
    """Each float Reference may be given as numpy's single, and no formula warns of it.

    A comparison of a number in single precision with the largest double, written bare,
    casts that double to an infinity, and numpy warns of the overflow: so each number is met
    as a double, by ``float()`` of it, and a warning is an error here.  On the anchor cell
    past its step and on the plan opened now every check is asked, and holds in double,
    which allows less than a single rounds; and the cash flows are those of the same number
    in double, to 1e-3.
    """
    refs = {name: value for name, value in domain_model.Projection.refs.items()
            if type(value) is float and not name.startswith("_")}
    assert len(refs) == 18
    cases = [_label(_committed(), *case) for case in (_AT_85, _NEW)]
    try:
        for ref, value in refs.items():
            flows = []
            for kind in (np.float32, float):
                _set_refs(domain_model, {ref: kind(np.float32(value))})
                projs = [_point(domain_model, label) for label in cases]
                failed = [_checks(p) for p in projs]
                assert kind is np.float32 or failed == [[], []], (ref, failed)
                flows.append([float(p.result_cf()["net_cf"].sum()) for p in projs])
            assert flows[0] == pytest.approx(flows[1], rel=1e-3), ref
            _set_refs(domain_model, {ref: value})
    finally:
        _set_refs(domain_model, refs)


# What each check guards, broken, as (what is broken, the cell, the text of its formula, the
# text in its place, and the checks that must say so on each row it shows on, _on_rows): the
# plan opened now, the anchor cell in its anniversary month and past it, the annuity that is
# not commuted, the single capital in its last plan year, and the plan opened 15 months on.
_CLOSING, _PAID = ("derived", 1, 83), ("derived", 6, 125)
_REBALANCED = (_NEW, _CLOSING, _AT_85, _PAID, _LATER)
_ALL = (*_REBALANCED, _LAST_YEAR)
_EUROS = {"check_av_roll_fwd", "check_floor_identity"}


def _on_rows(checks, *rows):
    """``{row: checks}`` on each of ``rows``."""
    return dict.fromkeys(rows, {checks} if isinstance(checks, str) else set(checks))


BROKEN = [
    ("the deaths left on the books", "pols_if_at",
     "* (1.0 - mort_rate_mth(t - 1)) * (1.0 - early_release_rate_mth(t - 1))",
     "* (1.0 - early_release_rate_mth(t - 1))", _on_rows("check_pols_roll_fwd", *_ALL)),
    ("a plan in force opened with nobody", "pols_if_init",
     "return policy_count() if duration_mth_init() > 0 else 0.0", "return 0.0",
     _on_rows("check_pols_roll_fwd", _CLOSING, _AT_85, _PAID, _LAST_YEAR)),
    ("a plan opened from now on with nobody", "pols_new_biz",
     "return policy_count() if duration_mth(t) == 0 else 0.0", "return 0.0",
     _on_rows("check_pols_roll_fwd", _NEW, _LATER)),
    ("a plan opened from now on counted in force too", "pols_if_init",
     "return policy_count() if duration_mth_init() > 0 else 0.0", "return policy_count()",
     _on_rows("check_pols_roll_fwd", _NEW, _LATER)),
    ("a plan opened twice", "pols_if_at", "+ pols_new_biz(t - 1))",
     "+ 2.0 * pols_new_biz(t - 1))", _on_rows("check_pols_roll_fwd", _NEW, _LATER)),
    ("a closing count that forgets the transfers of every month but the last", "pols_if_at",
     "* (1.0 - transfer_out_rate_mth(t))",
     "* (1.0 - transfer_out_rate_mth(t) * (t == proj_len() - 1))",
     _on_rows("check_pols_roll_fwd", *_ALL)),
    ("half the survivors settled", "pols_maturity", 'return pols_if_at(t, "AFT_DECR")',
     'return 0.5 * pols_if_at(t, "AFT_DECR")',
     _on_rows({"check_pols_roll_fwd", "check_horizon"}, *_ALL)),
    ("an arbitrage charge the units forget", "av_uc_pp",
     "bom = max(bom - arbitrage_charge_pp(t), 0.0)", "bom = max(bom, 0.0)",
     _on_rows(_EUROS, *_REBALANCED)),
    ("a switch that debits nobody", "av_uc_pp", "bom = carried - m + ", "bom = carried + ",
     _on_rows(_EUROS, *_REBALANCED)),
    ("a charge struck before the month's return", "mgmt_charge_pp",
     'return (av_euro_pp_at(t, "BEF_CHARGE") * charge_euro',
     'return (av_euro_pp_at(t, "BOM") * charge_euro', _on_rows(_EUROS, *_ALL)),
    ("a base of gross versements", "death_floor_pp", "return carried + prem_to_av_pp(t)",
     "return carried + premium_pp(t)", _on_rows("check_floor_identity", *_REBALANCED)),
    ("a base the arbitrage charge comes off", "death_floor_pp",
     "return carried + prem_to_av_pp(t)",
     "return carried + prem_to_av_pp(t) - arbitrage_charge_pp(t)",
     _on_rows("check_floor_identity", *_REBALANCED)),
    ("a base the management charge comes off", "death_floor_pp",
     "return carried + prem_to_av_pp(t)",
     "return carried + prem_to_av_pp(t) - mgmt_charge_pp(t)",
     _on_rows("check_floor_identity", *_ALL)),
    ("a return credited to the base", "death_floor_pp",
     "return carried + prem_to_av_pp(t)",
     "return carried + prem_to_av_pp(t) + inv_income_pp(t)",
     _on_rows("check_floor_identity", *_ALL)),
    # charged beside the units, the euro support lands (1 - 2 a) arb short of its minimum:
    # on the 30 % of the plan opened now, and not on the 50 % and more of the anchor cell's
    # rows
    ("the euro support charged for a switch it receives", "av_euro_pp_at", "if m < 0.0:",
     "if m >= 0.0:", {**_on_rows(_EUROS, *_REBALANCED), **_on_rows(
         {*_EUROS, "check_euro_share_min"}, _NEW, _LATER)}),
    ("a tenth of the units' target invested nowhere", "alloc_uc",
     'return float(grid.loc[k, "uc_share"])', 'return 0.9 * float(grid.loc[k, "uc_share"])',
     _on_rows({*_EUROS, "check_glide_path_closes"}, *_REBALANCED)),
    ("a commutation above the converted capital", "commuted_pp",
     "return rente_net_pp() * annuity_factor()",
     "return 1.1 * rente_net_pp() * annuity_factor()",
     _on_rows("check_commutation_identity", _NEW, _CLOSING, _AT_85, _LATER)),
    ("a capital commuted and handed over too", "annuity_conversion_pp",
     "if is_commuted():\n        return 0.0",
     "if is_commuted():\n        return annuity_cap_pp()",
     _on_rows("check_commutation_identity", _NEW, _CLOSING, _AT_85, _LATER)),
    ("a capital converted and not handed over", "annuity_conversion_pp",
     "return annuity_cap_pp()", "return 0.0 * annuity_cap_pp()",
     _on_rows("check_commutation_identity", _PAID)),
    ("a versement in any month that opens a year, on the books or not", "premium_pp",
     "if not is_plan_boy(t):", "if duration_mth(t) % 12 != 0:",
     {**_on_rows("check_horizon", *_ALL),
      **_on_rows({"check_horizon", "check_av_roll_fwd"}, _LATER)}),
]


@pytest.mark.parametrize("what, cell, text, broken, says", BROKEN,
                         ids=[c[0] for c in BROKEN])
def test_a_check_fails_where_what_it_guards_is_broken(what, cell, text, broken, says):
    """Each ``check_*`` can fail, on a plan in force too, and no other fails with it.

    The formulas are right, so no input makes a check fail, and one whose residual had
    become 0 by construction, or that no longer read the cell it guards, would pass every
    other test.  So what each guards is broken in turn in the model's own formula
    (:data:`BROKEN`), and the checks that must say so are False on the rows they must say it
    on, and every other check, and every other row, True.  A row says nothing of a fault in
    what it does not do: a rebalancing or a versement where none is to come, a commutation
    where the annuity is paid, a capital lost on its way to the annuity where it is
    commuted.
    """
    model = mx.read_model(model_path(SEC), name=_name("broken"))
    try:
        _break(model, cell, text, broken)
        for case in _ALL:
            p = _row(model, *case)
            failed = {name for name in CHECKS if p.cells[name]() is False}
            assert failed == says.get(case, set()), (case, failed)
    finally:
        _close(model)


def test_each_check_is_broken_by_one_of_the_cases():
    """Every check is among those some case of :data:`BROKEN` makes fail."""
    assert set().union(*(checks for *_, says in BROKEN for checks in says.values())) == (
        set(CHECKS))


# ---------------------------------------------------------------------------
# Outside the months a plan is on the books

# The cells keyed by a month that answer off the books too: the clocks, which run on either
# side of them, the expense's inflation, and the tolerance the checks in euros share, whose
# least is no amount of the plan's.
CLOCKS = {"duration_mth", "duration", "plan_year", "age", "inflation_factor", "rounding_pp"}


def _off_the_books_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, is not 0 off the books.

    Every cell keyed by a month at each month before the plan is opened and at the two after
    the frame, ``proj_len()`` and the one after it, at each timing and kind: 0, and False
    for a flag.  Then whether a cell of a month off the books read an assumption table on
    the way, or an age or a plan year was asked of one, which only a fresh ItemSpace can
    say.  A cell that raises is reported as a fault too, so the scan goes on.  Returns
    ``(faults, the calls made)``.
    """
    faults, made, end = [], 0, p.proj_len()
    flags = ("is_active", "is_plan_boy", "is_anniv", "floor_in_force")
    for name, cells in p.cells.items():
        params = cells.parameters
        if params[:1] != ("t",) or name in CLOCKS:
            continue
        extra = {(): [()],
                 ("timing",): [(_code(p, label),) for label in TIMED.get(name, ())],
                 ("kind",): ([()] if name == "claims" else [])
                 + [(_code(p, kind),) for kind in KINDS]}[params[1:]]
        assert extra, name
        for t in (*range(p.t_entry()), end, end + 1):
            for more in extra:
                made += 1
                try:
                    got = cells(t, *more)
                except Exception as err:        # reported, so the scan goes on
                    faults.append(f"{where}: {name}{(t, *more)} raised {_raised(err)}")
                    continue
                if isinstance(got, bool) is not (name in flags) or got != 0:
                    faults.append(f"{where}: {name}{(t, *more)} = {got!r}, not 0")
    tables = {"mort_table", "exit_table", "allocation_grid"}
    read = sorted({f"{name}{args} -> {node.obj.name}" for name, cells in p.cells.items()
                   if cells.parameters[:1] == ("t",) for args in _cached_args(cells)
                   if not p.is_active(args[0]) for node in cells.preds(*args)
                   if getattr(node.obj, "name", None) in {*tables, *KEYED_READS} - {name}
                   and name not in KEYED_READS})
    if read:
        faults.append(f"{where}: read off the books: {read[:5]}")
    return faults, made


def test_every_cell_is_0_outside_the_months_on_the_books(spliced):
    """Before it is opened and after the frame a plan has no flow, no balance, no rate.

    On every committed point, in every month before the plan is opened and in the two after
    the frame, on a model that evaluates nothing else: every rate, amount, count and flow is
    0 and every flag False, and no table is read, nor an age or a plan year the plan does
    not have (:func:`_off_the_books_faults`).  ``PER_FR_S`` has no such month: asked for one
    past its horizon its account grows on, and its versement alone has stopped.

    The committed table's one point opened later is on the prudent profile, so the same scan
    runs on the splice's future rows, the core's or, with ``FRLIB_SEC_FULL=1``, all of them.
    Each row is made afresh first and released after.

    Several of these zeros change no number a report shows, since the count is 0 there.
    They are held because they are what the docstrings promise a caller, and because the C
    step needs them: an array read at a month the plan does not have would wrap round in a
    compiled model rather than fail (USLIB-SEC-PLAN.md F4, R1).
    """
    faults, made = [], 0
    model = mx.read_model(model_path(SEC), name=_name("books"))
    try:
        for point_id in model.Data.model_point_table().index:
            found, calls = _off_the_books_faults(_point(model, point_id),
                                                 f"point {point_id}")
            faults, made = faults + found, made + calls
            _release(model, _key(model, point_id))
    finally:
        _close(model)
    futures = _selected(FUTURES, CORE_FUTURES)
    for s_point, k in futures:
        sec = spliced.pair(s_point)[1]
        key = _row_key(sec, "future", s_point, -k)
        try:
            found, _ = _off_the_books_faults(_fresh(sec, key),
                                             _case_id("future", s_point, -k))
            faults += found
        finally:
            _release(sec, key)
    assert futures and made > 150 * len(_committed()), made
    assert not faults, (f"{len(faults)} faults off the books, first:\n  "
                        + "\n  ".join(faults[:20]))


# ---------------------------------------------------------------------------
# The block, an extract, and the runner


def test_the_points_sum_row_by_row_into_a_block(sec_model, s_model):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    The plan opened now, the same restated five months on and the same opened 15 months on,
    summed as ``run_sec.py --block`` sums them, are indexed 0..242 and equal S's frame added
    to itself moved five months earlier and fifteen later, in every flow expense inflation
    does not move.  A model whose frames sat on the plan's clock would fail it.
    """
    frames = [_row(sec_model, *case).result_cf() for case in (_NEW, _YOUNG, _LATER)]
    block = pd.concat(frames).groupby(level="t").sum()
    theirs = s_model.point(3).result_cf()
    expected = sum(theirs.set_axis(theirs.index + moved).reindex(
        range(TERM[3] + 15), fill_value=0.0) for moved in (0, -5, 15))
    assert list(block.index) == list(range(TERM[3] + 15))
    assert frame_mismatches(expected.rename_axis("t"), block, atol=0.0, columns=[
        c for c in block if c not in INFLATED]) == []


# The generator's columns, which an extract carries none of.
GENERATED = ("row_kind", "source_policy_id", "source_mth")

# The committed points the default run compares an extract on: the anchor cell, a plan
# opened now, the anchor cell in its anniversary month, the compartment 3 plan, the holder
# past his floor and the plan to be opened.
EXTRACT_POINTS = (1, 3, 13, 15, 22, 25)


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them, and
    with every label changed, :data:`EXTRACT_POINTS`, or with ``FRLIB_SEC_FULL=1`` every
    point, project what the committed table projects, in every report, to 1e-12; and
    ``run_sec.py``, run beside that extract, prints the point without saying where it came
    from.  And a refusal of the projection's names the extract's label.
    """
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    extract = _committed().drop(columns=list(GENERATED)).rename(index=relabel)
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(GENERATED) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for point_id in relabel if SEC_FULL else EXTRACT_POINTS:
            mine, base = _point(model, relabel[point_id]), _point(sec_model, point_id)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=1e-12, atol=1e-12) == [], (point_id, report)
            _release(model, _key(model, relabel[point_id]))
        _set_refs(model, {"proj_len_max": 60})
        _refused(_point(model, relabel[13]).result_cf,
                 f"point_id {relabel[13]}: the plan has 61 months to its horizon, more "
                 f"than proj_len_max, 60")
    finally:
        _close(model)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    assert _run_sec(runner, str(relabel[13])).splitlines()[:5] == [
        f"model point {relabel[13]}: PER-000001-M83 - {ANCHOR[0]}", ANCHOR[1],
        *_standing_lines(sec_model, 13)]


def test_a_column_a_label_alone_reads_is_not_asked_for(tmp_path):
    """A table without ``policy_id`` or ``deduction_elected`` projects, and only the label
    of its name raises, as ``PER_FR_S``'s does.

    No formula but the label's own reads either
    (:func:`test_the_page_names_every_column_no_cell_or_check_reads`), so ``Data`` does not
    ask for them, as ``PER_FR_S`` does not.  On the committed table without the two, points
    in force, opened now and not yet opened project the monthly reports of a copy that has
    them, bit for bit; and each label raises ``KeyError``, naming its column, on each, as
    ``PER_FR_S``'s does on its own table without it.
    """
    points = (1, 11, 13, 22, 25)
    bare = _s_table().drop(columns=list(LABEL_COLUMNS))
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=bare),
                      name=_name("unlabelled_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t.drop(columns=list(LABEL_COLUMNS)))
    whole = _read_edited(tmp_path / "whole", _same)
    try:
        for point_id in points:
            p, base = _point(sec, point_id), _point(whole, point_id)
            for report in ALL_REPORTS:
                assert p.cells[report]().equals(base.cells[report]()), (point_id, report)
        for proj in (*(_point(sec, point_id) for point_id in points), _point(s, 1)):
            for column in LABEL_COLUMNS:
                with pytest.raises(Exception) as excinfo:
                    proj.cells[column]()
                assert _raised(excinfo.value) == f"KeyError: '{column}'"
        assert [_point(whole, p).deduction_elected() for p in (1, 2)] == [True, False]
    finally:
        for model in (sec, whole, s):
            _close(model)


@pytest.mark.parametrize("dropped, origin", [
    pytest.param("row_kind", "", id="row_kind", marks=FULL_ONLY),
    *(pytest.param(column, None, id=column, marks=FULL_ONLY)
      for column in ("source_policy_id", "source_mth", "policy_id"))])
def test_run_sec_does_without_a_column_what_its_page_says(tmp_path, dropped, origin):
    """On the committed table without one of the columns the model does not ask for,
    ``run_sec.py`` does what ``model-sec.md`` says it does.

    Without ``row_kind`` it prints a point without saying where its row came from; and
    without ``source_policy_id`` or ``source_mth``, or ``policy_id``, under which it prints
    each point, it stops at ``KeyError``, naming the column.
    """
    folder = _sec_inputs(tmp_path, _committed().drop(columns=dropped))
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, "14", check=False)
    said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
    if origin is None:
        assert done.returncode != 0 and said == [f"KeyError: '{dropped}'"], said
    else:
        assert done.returncode == 0, said
        head, *_ = done.stdout.decode("ascii").splitlines()
        want = f"model point 14: PER-000001-M85{origin} - M50 at adhesion, "
        assert head.startswith(want), head


# What run_sec.py says of the anchor cell's plan, in two lines.
ANCHOR = (
    "M50 at adhesion, to retire at 64, compartment c1, profile equilibre, versement "
    "3,000.00 EUR a year",
    "  garantie plancher to the horizon; settled as mixed, 30% converted to an annuity; "
    "mortality flat at 0.500%")


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be opened at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "opened at the valuation date, t = 0"
    return (f"in force {d} months: plan year {p.plan_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


def _standing_lines(model, point_id):
    """The three lines ``run_sec.py`` prints of a point's standing: when it is valued, the
    three amounts it opens with, as the committed file holds them, and its frame, with the
    plan years that open on it counted from the plan's months."""
    p, row = _point(model, point_id), _committed().loc[point_id]
    d = int(row["duration_mth"])
    n = 12 * int(row["retirement_age"] - row["age_at_entry"]) - d
    opens = [t for t in range(max(-d, 0), n) if (d + t) % 12 == 0]
    said = ("no plan year opens before the horizon" if not opens else
            f"1 plan year opens on it, at t = {opens[0]}" if len(opens) == 1 else
            f"{len(opens)} plan years open on it, the first at t = {opens[0]}")
    return [f"at the valuation date: {_standing(p)}",
            f"carried in: euro {row['av_euro_pp_init']:,.2f} EUR, UC "
            f"{row['av_uc_pp_init']:,.2f} EUR, garantie plancher base "
            f"{row['death_floor_pp_init']:,.2f} EUR",
            f"proj_len = {n} months from the valuation date (t = 0..{n - 1}); {said}"]


def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are the
    model's.  The anchor cell, the runner's default, with its five lines, each asserted
    whole, so that a longer number cannot pass for the one asserted, and its first twelve
    rows of cash flows and of counts.  Then the lines of the single capital in its last plan
    year, of the holder past his floor, of a capital staged over five years, of the plan
    with no floor and of the one opened later.  And the block: a line for each point, in
    table order, its first twelve rows, which must be the points' frames summed row by row
    but for the account of one plan, as this test sums them, and those frames summed into
    projection years, each year's count the one of its first month.  The block is those six
    points, beside a copy of the runner, or with ``FRLIB_SEC_FULL=1`` the committed table,
    beside the runner itself.  Nothing else runs it on the committed table.
    """
    runner, table = model_path(SEC).parent / "run_sec.py", _committed()
    out = _run_sec(runner)
    assert out.splitlines()[:5] == [
        f"model point 1: PER-000001 (S's PER-000001) - {ANCHOR[0]}", ANCHOR[1],
        *_standing_lines(sec_model, 1)]
    first = _point(sec_model, 1)
    assert first.result_cf().head(12).round(2).to_string() in out
    assert first.result_pols().head(12).round(6).to_string() in out

    def product(life, profile, versement, cover, settled):
        return (f"{life}, profile {profile}, versement {versement} EUR a year",
                f"  garantie plancher {cover}; settled as {settled}; mortality table")

    products = {
        8: ("PER-000008 (S's PER-000008)", product(
            "F47 at adhesion, to retire at 62, compartment c1", "equilibre", "3,600.00",
            "to the horizon", "capital_staged, in 5 instalments")),
        20: ("PER-000007-M43 (S's PER-000007 at its month 43)", product(
            "M52 at adhesion, to retire at 64, compartment c1", "equilibre", "4,000.00",
            "to the horizon", "capital_single")),
        22: ("PER-000009-M37 (S's PER-000009 at its month 37)", product(
            "M54 at adhesion, to retire at 70, compartment c1", "prudent", "1,200.00",
            "ceased", "mixed, 30% converted to an annuity")),
        24: ("PER-000011-M100 (S's PER-000011 at its month 100)", product(
            "M48 at adhesion, to retire at 64, compartment c2", "equilibre", "0.00",
            "not taken", "mixed, 30% converted to an annuity")),
        25: ("PER-000003-F15 (S's PER-000003, opened 15 months on)", product(
            "M45 at adhesion, to retire at 64, compartment c1", "prudent", "2,400.00",
            "to the horizon", "mixed, 30% converted to an annuity"))}
    for point_id, (source, lines) in products.items():
        assert _run_sec(runner, str(point_id)).splitlines()[:5] == [
            f"model point {point_id}: {source} - {lines[0]}", lines[1],
            *_standing_lines(sec_model, point_id)], point_id
    covered = _run_sec(runner, "9").splitlines()[1]
    assert covered.startswith("  garantie plancher to t = 35; "), covered
    if not SEC_FULL:
        table = table.loc[[1, *products]]
        block_runner = _sec_inputs(tmp_path, table).parent / "run_sec.py"
        shutil.copy(runner, block_runner)
    out = _run_sec(runner if SEC_FULL else block_runner, "--block")
    points = [_point(sec_model, point_id) for point_id in table.index]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum().drop(
        columns="av_pp")
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.groupby(years).sum()
    annual["pols_if"] = block["pols_if"].groupby(years).first()
    assert annual.head(12).round(2).to_string() in out
    for wrong in (("--help",), ("1", "2"), ("--block", "1"), ("--build",)):
        done = _run_sec(runner, *wrong, check=False)
        assert done.returncode != 0 and done.stdout == b"", wrong
        assert b"usage: python run_sec.py" in done.stderr, wrong
    done = _run_sec(runner, "99", check=False)
    assert done.returncode != 0 and b"no model point 99 in the table" in done.stderr


def test_run_sec_prints_a_base_left_blank_as_blank(tmp_path):
    """Where no claim reads the base and an extract leaves it blank, the runner says so."""
    label = _label(_committed(), *_NO_FLOOR)
    blank = _set("death_floor_pp_init", [label], _BLANK)(_committed())
    folder = _sec_inputs(tmp_path, blank)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    said = _run_sec(runner, str(label)).splitlines()[3]
    assert said.startswith("carried in: euro ") and said.endswith(
        ", garantie plancher base blank"), said


# run_sec.py run as though it sat at /m/per_assurance, a copy too shallow to have a library
# above it: the source compiled under that name, so that its own __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/per_assurance/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_says_a_product_outside_its_library_cannot_build(tmp_path):
    """``run_sec.py --cython`` outside a library stops, saying it cannot build.

    The runner is the library's as it stands, ``--cython`` and ``_tool()`` included, so that
    the C step changes nothing in it.  ``--cython`` builds with the library's own
    ``build_sec_cy.py``, at the root of the library holding the product, which a product
    directory taken out of its library has none of: beside a copy of the model and its
    inputs alone, in a folder not named ``products``, and at a path too shallow to hold a
    library above the product.  Each must exit nonzero having printed nothing, and say why.
    In its library, at this stage, the tool itself stops, saying the product has no
    ``sample_sec.py``.  None needs modelx-cython, since none gets as far as compiling.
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
    if not (runner.parent / "sample_sec.py").is_file():
        done = _run_sec(runner, "1", "--cython", check=False)
        stderr = done.stderr.decode(errors="replace")
        assert done.returncode != 0 and done.stdout == b"", stderr
        assert "no sample" in stderr and "the build failed" in stderr, stderr


def _runner_on_a_fake(tmp_path, returncode):
    """``run_sec.py``'s ``compiled_model`` on a fake product in a fake library.

    It and the two functions it calls are read from the runner, which runs the model when
    imported, and given empty sources, the library's tool at its root, where ``_tool`` finds
    it, and stand-ins for what they call: a build that returns ``returncode``, and an import
    that gives a package holding one model, whose ``Projection`` is of a class in a module
    of the test's.  Returned with the package's folder, that module, that model and the
    names asked of the import.
    """
    tree = ast.parse((model_path(SEC).parent / "run_sec.py").read_text(encoding="utf-8"))
    found = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name in ("_built", "_tool", "compiled_model")]
    assert len(found) == 3
    here, imported = tmp_path / "products" / "product", []
    for path in (here / SEC / "__init__.py", tmp_path / "build_sec_cy.py"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    class Projection:
        """Stands for the class of the package's space."""

    module = types.SimpleNamespace(__file__=None)
    model = types.SimpleNamespace(Projection=Projection())

    def import_module(name):
        imported.append(name)
        return types.SimpleNamespace(mx_model=model)

    def run(args, **kwargs):
        return types.SimpleNamespace(returncode=returncode)

    space = {"HERE": here, "NAME": SEC, "Path": pathlib.Path,
             "SUFFIXES": tuple(importlib.machinery.EXTENSION_SUFFIXES),
             "sys": types.SimpleNamespace(
                 path=[], modules={Projection.__module__: module}, exit=sys.exit,
                 executable=sys.executable, stderr=io.StringIO()),
             "subprocess": types.SimpleNamespace(run=run, DEVNULL=None),
             "importlib": types.SimpleNamespace(import_module=import_module)}
    exec(compile(ast.Module(found, []), "run_sec.py", "exec"), space)
    return space["compiled_model"], here / f"{SEC}_nomx_cy", module, model, imported


def test_run_sec_stops_at_a_failed_build_and_at_a_package_not_compiled(tmp_path):
    """``run_sec.py --cython`` stops, saying why, where its build fails, and where the
    package it imports is not compiled.

    It would otherwise print the numbers of the model as it was when last built, or those
    of the translated source run uncompiled, and nothing would say so.  On a fake product
    (:func:`_runner_on_a_fake`), a build that returns anything but 0 stops it before it
    imports anything, one that a signal killed among them, whose code is below 0 on Linux
    and macOS; and after one that returns 0 it returns the package's model where the module
    of its ``Projection`` is an extension module, and stops where that is a ``.py`` file.
    """
    for code in (1, 2, -9):
        compiled_model, *_, imported = _runner_on_a_fake(tmp_path / f"failed{code}", code)
        with pytest.raises(SystemExit) as stopped:
            compiled_model(None)
        assert stopped.value.code == "the build failed; build_sec_cy.py printed why", code
        assert imported == [], code
    compiled_model, package, module, model, imported = _runner_on_a_fake(
        tmp_path / "built", 0)
    module.__file__ = str(
        package / f"_mx_classes{importlib.machinery.EXTENSION_SUFFIXES[0]}")
    assert compiled_model(None) is model
    module.__file__ = str(package / "_mx_classes.py")
    with pytest.raises(SystemExit) as stopped:
        compiled_model(None)
    assert stopped.value.code == (
        f"{package} imported without its extension modules, so it would run uncompiled; "
        f"rebuild it with the library's build_sec_cy.py")
    assert imported == [f"{SEC}_nomx_cy"] * 2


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
    read from its source, as the C step's build reads it."""
    source = (model_path(model_name) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    return sorted(node.name for node in ast.parse(source).body
                  if isinstance(node, ast.FunctionDef)
                  and (node.args.defaults or any(node.args.kw_defaults)))


def test_no_cell_takes_a_default_but_the_total_over_the_kinds():
    """No cell has a defaulted parameter but ``claims(t, kind=None)``, the total (R12).

    ``PER_FR_S`` defaults no other parameter, and running in force adds none: a compiled
    model declares a defaulted parameter in its ``.pxd`` as ``long long kind=*``, which the
    C step's typing guard would read as a parameter of that name.  The ``kind=None`` is
    R12's total, which the C step settles.
    """
    assert _defaulted(TWIN) == ["claims"]
    assert _defaulted(SEC) == ["claims"]


# The texts a computed cell may hold at stage "E", beside a column's name read off the model
# point: the timings, the kinds, and the values of the bases and forms its formulas test,
# which the C step makes int References and decoded flags (FRLIB-SEC-PLAN.md §6.8, C).
CODES = frozenset({*TIMINGS, *AV_TIMINGS, *KINDS, "flat"})

# The cells the static check leaves to the C step, each an item of FRLIB-SEC-PLAN.md §6.8's
# C list or a cell that stays Python: the reports and six of the seven checks, which build
# frames and generators; the total over the kinds, which becomes a sum of four; the
# accessors that test a code against a list; the readers of the four assumption tables,
# which become arrays; and the frame, whose reading of the ages the mortality table rates
# becomes two integers of ``Data``'s by sex.  Each is needed: the test takes each away in
# turn and the scan finds its cell.
STATIC_EXEMPT = frozenset({
    *ALL_REPORTS, *(set(CHECKS) - {"check_commutation_identity"}), "claims", "sex",
    "compartment", "exit_form", "annuity_share", "capital_instalments", "mort_basis",
    "alloc_euro", "alloc_uc", "mort_rate", "early_release_rate", "transfer_out_rate",
    "annuity_factor", "proj_len"})


def _static_findings(exempt):
    """What the C step's static check finds in the Projection source, ``exempt`` aside.

    A tuple, a list, a set, a dict, a comprehension, a generator, an f-string or a lambda,
    a text other than a code (:data:`CODES`) or a column read off ``model_point()``, each
    outside a ``raise``.  ``(cells read, findings)``, each finding led by its cell's name.
    """
    source = (model_path(SEC) / "Projection" / "__init__.py").read_text(encoding="utf-8")
    built = (ast.Tuple, ast.List, ast.Set, ast.Dict, ast.GeneratorExp, ast.ListComp,
             ast.SetComp, ast.DictComp, ast.JoinedStr, ast.Lambda)
    cells = [node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)]
    found = []
    for node in cells:
        if node.name in exempt:
            continue
        raises = {id(n) for r in ast.walk(node) if isinstance(r, ast.Raise)
                  for n in ast.walk(r)}
        columns = {id(n) for s in ast.walk(node)
                   if isinstance(s, ast.Subscript) and isinstance(s.value, ast.Call)
                   and getattr(s.value.func, "id", None) == "model_point"
                   for n in ast.walk(s.slice)}
        body = node.body[1:] if ast.get_docstring(node) is not None else node.body
        for inner in (n for statement in body for n in ast.walk(statement)):
            if id(inner) in raises:
                continue
            if isinstance(inner, built):
                found.append(f"{node.name}: {type(inner).__name__} at line {inner.lineno}")
            elif (isinstance(inner, ast.Constant) and isinstance(inner.value, str)
                  and inner.value not in CODES and id(inner) not in columns):
                found.append(f"{node.name}: the text {inner.value!r} at line "
                             f"{inner.lineno}")
    return {node.name for node in cells}, found


def test_no_computed_cell_builds_a_python_object(sec_model):
    """No computed cell builds a tuple, a text or a generator but to raise (§6.8, *C*).

    The C step's static check refuses a Python object in a computed cell, and turns
    ``PER_FR_S``'s own into the C forms FRLIB-SEC-PLAN.md §6.8 lists
    (:data:`STATIC_EXEMPT`).  So that the C step restructures nothing beyond that list, no
    other ``Projection`` cell holds a tuple, a list, a set, a dict, a comprehension, a
    generator or an f-string, or a text other than a timing, a kind or a basis
    (:data:`CODES`) or the name of a column it reads off ``model_point()``, but inside a
    ``raise`` statement, read from the source as the build reads it
    (:func:`_static_findings`).  Every cell of the Space is read, and every exemption is a
    cell of it and needed: with any one taken away, the scan finds that cell, so that no
    exemption is inert.
    """
    read, found = _static_findings(STATIC_EXEMPT)
    assert read == set(sec_model.Projection.cells)
    assert STATIC_EXEMPT <= read, STATIC_EXEMPT - read
    assert not found, found
    inert = [name for name in sorted(STATIC_EXEMPT)
             if not any(f.startswith(f"{name}: ")
                        for f in _static_findings(STATIC_EXEMPT - {name})[1])]
    assert not inert, f"exemptions the scan needs none of: {inert}"


# ---------------------------------------------------------------------------
# The docstrings and the page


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


# What only PER_FR_S's docstrings may say, each said by one of them: a reference into its
# Spaces, which the SEC pages would link to the wrong model; its clock, t counting plan
# months from the valuation date, and what it reads off that t, the plan year, the age, the
# horizon and the two events; the columns it opens with; and its whole-year columns' own
# limits.
STALE = (r"~\.PER_FR_S\.", r"counts \*\*plan months\*\* from the valuation date",
         r"``t % 12 == 0``", r"``t % 12 == 11``", r"duration_ifo \+ t // 12",
         r"proj_years\(\) - t // 12", r"12 x proj_years\(\)", r"age_init\(\)",
         r"av_euro_init", r"av_uc_init", r"death_floor_init",
         r"carried in ``duration_ifo``", r"part-year \*ancienneté\*",
         r"sums (?:this|the) frame into plan years")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only PER_FR_S is.

    Whitespace is collapsed first, as ``test_model_conventions_fr.py`` collapses it, so that
    a phrase split across a line break still matches.  The model docstring names the
    valuation date, BasicTerm_SE, the plan's clock, the SEC table and the product.  The
    symbol map in the Projection docstring maps every cell running in force adds, which are
    exactly the cells ``PER_FR_S`` lacks, and names nothing the model lacks: every name in
    it is a cell or a Reference.  No row of a simple table in any docstring puts text
    between two of its columns (:func:`_table_overruns`), which would drop the table from
    the rendered page.  And no docstring says what any of :data:`STALE` matches, each of
    which some docstring of ``PER_FR_S`` does.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    assert all(flat.values()), [where for where, doc in flat.items() if not doc]
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE,
                   "PER individuel assurantiel"):
        assert phrase in flat["model"], phrase
    s_cells = set(s_model.model.Projection.cells)
    added = set(sec_model.Projection.cells) - s_cells
    assert set(NEW_CELLS) == added, added ^ set(NEW_CELLS)
    assert s_cells - set(sec_model.Projection.cells) == set(SPEC.exempt)
    mapped = _mapped_cells(sec_model.Projection.doc)
    missing = [cells for cells in NEW_CELLS if cells not in mapped]
    assert not missing, f"the symbol map does not map {missing}"
    known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    unknown = sorted(mapped - known)
    assert not unknown, f"the symbol map names what the model lacks: {unknown}"
    overruns = {where: rows for where, rows in ((where, _table_overruns(doc))
                                                for where, doc in _docs(sec_model)) if rows}
    assert not overruns, f"table rows that run into a column gap: {overruns}"
    theirs = [re.sub(r"\s+", " ", doc) for _, doc in _docs(s_model.model)]
    for said in STALE:
        stale = sorted(where for where, doc in flat.items() if re.search(said, doc))
        assert not stale, f"docstrings that describe PER_FR_S, {said!r}: {stale}"
        assert any(re.search(said, doc) for doc in theirs), (
            f"nor does PER_FR_S say {said!r}")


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
    ``Projection`` is here at S's value, and the three this model adds are the bounds of
    what it projects: the least age and the greatest a plan is opened at and for, and the
    longest frame, the months between the two.
    """
    s = s_model.model
    assert sec_model.Data.input_dir() == s.Data.input_dir()
    files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    assert len(files) == 5
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE}

    def numbers(model):
        return {r: v for r, v in model.Projection.refs.items()
                if isinstance(v, (int, float)) and not r.startswith("_")}

    added = {"issue_age_min": 18, "retirement_age_max": 80, "proj_len_max": 12 * (80 - 18)}
    assert numbers(sec_model) == {**numbers(s), **added}
    assert LONGEST == sec_model.Projection.proj_len_max
    assert LATEST == sec_model.Data.future_horizon_mth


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
    """``model-sec.md`` names each column of the table that no cell or check reads, and the
    two that a label alone reads, and no other.

    The columns the model needs are those :data:`MALFORMED` holds ``Data`` refusing the
    table without, each by its name, the case's edit taking that column out and no other.
    The rest of the committed table's are the columns the page names, in the file's order:
    the generator's (:data:`GENERATED`), and the two a label alone reads
    (:data:`LABEL_COLUMNS`).  No formula of either space, the checks' among them, names one
    of the generator's as a string constant, and only the label of its name each of the
    other two, where each column the model needs is one in some formula; and ``run_sec.py``
    names the generator's three and ``policy_id``, its report saying where a row came from
    under the row's policy.  The model projects without them
    (:func:`test_an_in_force_extract_needs_none_of_the_generator_columns`,
    :func:`test_a_column_a_label_alone_reads_is_not_asked_for`).
    """
    committed, needed = _committed(), []
    columns = [committed.index.name, *committed.columns]
    for case, edit, message in MALFORMED:
        found = re.fullmatch(r"\{file\} has no (\w+) column", message)
        if found is not None and case == f"no {found.group(1)} column":
            table = edit(committed.copy())
            left = [table.index.name, *table.columns]
            assert set(columns) - set(left) == {found.group(1)}, case
            needed.append(found.group(1))
    assert needed == list(COLUMNS)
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
    assert _named_in(runner, rest) == sorted([*GENERATED, "policy_id"])


def _bodies(model_name):
    """``{cell: its formula without its docstring}`` of ``model_name``'s Projection, read
    from the source, comments and layout aside."""
    source = (model_path(model_name) / "Projection" / "__init__.py").read_text(
        encoding="utf-8")
    out = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef):
            body = node.body[1:] if ast.get_docstring(node) is not None else node.body
            out[node.name] = ast.dump(node.args), [ast.dump(line) for line in body]
    return out


def test_the_page_lists_every_cell_whose_formula_changed():
    """``model-sec.md``'s table of departures names each cell whose formula is not S's.

    The two sources are compared cell by cell, docstrings, comments and layout aside.  The
    table's first column names every cell the two share whose formula differs, and, marked
    ``new``, every cell this model adds: each once, and no other.  The sentences above the
    table count them, and the cells whose text is S's, and name the ones that are gone.
    """
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    section = page.split("\n## Departures from PER_FR_S\n")[1].split("\n## ")[0]
    cells = [line.split("|")[1] for line in section.splitlines() if line.startswith("| `")]
    parts = [part.strip() for cell in cells for part in cell.split(";")]
    listed = {is_new: [name for part in parts if part.endswith(", new") is is_new
                       for name in re.findall(r"`(\w+)`", part)]
              for is_new in (False, True)}
    theirs, mine = _bodies(TWIN), _bodies(SEC)
    shared = set(theirs) & set(mine)
    changed = {name for name in shared if theirs[name] != mine[name]}
    for is_new, cells in ((False, changed), (True, set(mine) - shared)):
        names = listed[is_new]
        assert len(names) == len(set(names)), [n for n in names if names.count(n) > 1]
        assert set(names) == cells, sorted(set(names) ^ cells)
    said = " ".join(section.split())
    assert (f"Of `PER_FR_S`'s {len(theirs)} cells {len(changed)} have a formula of their "
            f"own here, and {len(shared) - len(changed)} are its text.") in said
    gone = sorted(set(theirs) - shared)
    assert gone == sorted(SPEC.exempt) and len(gone) == 5
    assert ("Five are gone, " + ", ".join(f"`{name}()`" for name in gone[:4])
            + f" and `{gone[4]}()`,") in said
    assert len(set(mine) - shared) == 11 and "and eleven are new." in said


def _page_table(header):
    """The rows of ``model-sec.md``'s one table whose header line starts with ``header``,
    the header's first, each as the text of its cells."""
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    (table,) = [part for part in page.split("\n\n") if part.startswith(header)]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines() if not line.startswith("|---")]


def _page():
    """``model-sec.md``, its whitespace collapsed."""
    return " ".join((model_path(SEC).parent / "model-sec.md").read_text(
        encoding="utf-8").split())


def _money(amount):
    """An amount as the page writes it, the minus sign a real one."""
    return f"{amount:,.2f}".replace("-", "\N{MINUS SIGN}")


def test_the_page_states_what_neither_anniversary_gives(sec_model, tmp_path):
    """The sums ``model-sec.md`` gives the anchor cell 107 months in, and the two ways it
    can be put to ``PER_FR_S``, are the models'.

    The committed row's; and those of ``PER_FR_S`` on the same count, balances and base, on
    a holder of 58 eight years in and on one of 59 nine years in.  The page's numbers are
    read from its table, the months of each frame among them.
    """
    (_, *lines), row = _page_table("| | Months | *Versements*, EUR"), _committed().loc[13]
    held = dict(av_euro_init=row["av_euro_pp_init"], av_uc_init=row["av_uc_pp_init"],
                death_floor_init=row["death_floor_pp_init"],
                pols_if_init=row["policy_count"])
    points = pd.concat([_s_table().loc[[1]].assign(
        age=age, duration_ifo=years, **held).set_axis([point]).rename_axis("point_id")
        for point, (age, years) in enumerate(((58, 8), (59, 9)), start=1)])
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=points),
                      name=_name("anniversaries"))
    try:
        stated = []
        for p in (_point(sec_model, 13), _point(s, 1), _point(s, 2)):
            flows = p.result_cf().sum()
            stated.append([str(p.proj_len()), _money(flows["premiums"]),
                           _money(flows["liability_cf"])])
    finally:
        _close(s)
    assert [line[1:] for line in lines] == stated
    assert [line[0].split(",")[0] for line in lines] == ["`PER_FR_SEC`", "`PER_FR_S`",
                                                         "`PER_FR_S`"]
    lost = _point(sec_model, 13).mgmt_charge_pp(0)
    assert f"the ninth year's charge, EUR {_money(lost)} a plan," in _page()


def test_the_page_states_the_state_each_change_leaves():
    """What ``model-sec.md`` gives the anchor cell 107 months in, as shipped and under each
    change it names, is what ``PER_FR_S`` holds there.

    The table's header states the two balances and the base, and each row the three under
    the References it names, set since S's valuation date.  Each number is read from the
    page.
    """
    (*_, shipped), *lines = _page_table("| What may have changed before")
    stated = [({}, shipped)]
    for _, text in lines:
        value = float(re.search(r" of ([\d.]+?)(?: since|,)", text).group(1))
        refs = re.findall(r"`(\w+)`", text)
        assert refs and all(ref in THEN for ref in refs), text
        stated.append((dict.fromkeys(refs, value), text))
    assert [len(refs) for refs, _ in stated] == [0, 1, 2, 1, 2]
    for refs, text in stated:
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("moved")), refs)
        try:
            p = _point(s, 1)
            held = [p.av_euro_pp_at(83, "BEF_REBAL"), p.av_uc_pp_at(83, "BEF_REBAL"),
                    p.death_floor_pp_at(83, "BEF_REBAL")]
            assert re.findall(r"EUR ([\d,.]+\d)", text) == [_money(x) for x in held], refs
        finally:
            _close(s)


def test_the_page_states_the_other_amounts_it_gives(sec_model):
    """The remaining numbers of ``model-sec.md`` are the model's: the points it describes,
    the charge an extract adds back, the charge of an exit, the two annual reports' rows,
    the ages the factors rate, and the months ``run.py`` prints."""
    page, (p13, p14, p19, p23, p25) = _page(), (
        _point(sec_model, point_id) for point_id in (13, 14, 19, 23, 25))
    released = [p23.claim_pp(t, _code(p23, "EARLY_RELEASE")) for t in range(p23.proj_len())]
    bites = [t for t, x in enumerate(released) if p23.claim_pp(t, _code(p23, "DEATH")) > x]
    assert bites == list(range(5)) and [t for t in bites if p23.av_pp(t) > (
        p23.death_floor_pp(t))] == bites[-1:]
    assert all(p23.claim_pp(t, _code(p23, "DEATH")) == p23.death_floor_pp(t) for t in bites)
    row = _committed().loc[19]
    balance = row["av_euro_pp_init"] + row["av_uc_pp_init"]
    assert row["duration_mth"] % 12 == 5
    years, later = p13.result_cf_annual(), p25.result_cf_annual()
    assert (len(years), p13.proj_len() - 12 * (len(years) - 1)) == (6, 1)
    assert [t for t in range(12, 24) if p25.is_active(t)] == list(range(15, 24))
    assert (p13.plan_year(0), p13.duration_mth(0)) == (9, 107)
    said = [
        f"at attained age {p13.age(0)}, {p13.pols_if(0):.6f} of it in force, and its frame "
        f"has {p13.proj_len()} rows, `PER_FR_S`'s rows 83 to {82 + p13.proj_len()} of "
        f"point 1",
        f"from {100 * p13.alloc_euro(0):.0f} % to {100 * p13.alloc_euro(1):.0f} %",
        f"rows 0 to 14 are zeros, and its frame has {p25.proj_len()} rows",
        f"holds EUR {_money(balance)}, of which five months' charge is EUR "
        f"{_money(balance * 5 / 12 * p19.charge_uc)}",
        f"pays an exit in month 0 net of two twelfths, EUR "
        f"{_money(p14.mgmt_charge_exit_pp(0))}",
        f"EUR {_money(later.at[1, 'premiums'])} of *versement* and nine months of flows",
        "whose floor bites for five months, in the last by the charge a closing plan bears "
        "alone",
        "The charge comes off the account and not off what the *garantie plancher* "
        "guarantees, so a death the floor pays bears none of it."]
    assert [text for text in said if text not in page] == []
    ages = sec_model.Data.annuity_factor_table().index.get_level_values("age")
    assert f"rates for the sex, {min(ages)} to {max(ages)} as shipped" in page
    # the months run.py prints of the twelve run_sec.py does
    printed = re.search(r"rows = \[t for t in \(([\d, ]+), n - 1\)", (
        model_path(TWIN).parent / "run.py").read_text(encoding="utf-8")).group(1)
    first = [t for t in printed.split(", ") if int(t) < 12]
    assert (f"They are `PER_FR_S`'s for its point 1, of which `run.py` prints months "
            f"{', '.join(first[:-1])} and {first[-1]}.") in page


def test_the_page_takes_each_point_from_where_the_table_does():
    """``model-sec.md``'s table of the points names the kind, the S point and the month of
    every row, as the columns the generator wrote have them."""
    origin = {f"PER-{i:06d}": i for i in _s_table().index}
    want = {i: (row["row_kind"], origin[row["source_policy_id"]], row["source_mth"])
            for i, row in _committed().iterrows()}
    said = {}
    for points, kind, source, _ in _page_table("| Point | Kind | From")[1:]:
        named = re.sub(r"S points?|at S month.*|, \d+ months on", "", source).strip()
        ids, sources = ([i for part in text.replace(" and ", ", ").split(", ")
                         for i in range(int(part.split(" to ")[0]),
                                        int(part.split(" to ")[-1]) + 1)]
                        for text in (points, named))
        month = re.search(r"at S month (\d+)|, (\d+) months on", source)
        d = 0 if month is None else int(month[1] or -int(month[2]))
        said |= {i: (kind, s, d) for i, s in zip(ids, sources, strict=True)}
    assert said == want


def _records(yearly, opened):
    """A contract's own record of one support, beside the balance the model would hold.

    ``opened`` is the calendar month the plan was opened in, 0 for January.  No new money, a
    return of 5 % a year, and a charge of 0.70 % a year, which the contract takes at 31
    December, on the balance its calendar year opened with ([S3]), or at the end of every
    month, on what it then holds ([S1]), and the model whole at the plan's own
    anniversaries.  Yields, at the start of each plan month of six years but the first, the
    month, the contract's balance, the model's, the months' charges the contract has taken
    since the plan's last anniversary, and those run up before it and not yet taken.
    """
    rate, credit = 0.007, 1.05 ** (1 / 12)
    held = plan = struck = 10000.0
    borne = []                                      # each month's charge, and if taken
    for p in range(72):
        if p:
            since = p - p % 12
            yield (p, held, plan,
                   [c for q, (c, taken) in enumerate(borne) if taken and q >= since],
                   [c for q, (c, taken) in enumerate(borne) if not taken and q < since])
        held, plan = held * credit, plan * credit
        december = (opened + p) % 12 == 11
        borne.append([rate / 12 * (struck if yearly else held), False])
        if december or not yearly:
            held -= sum(c for c, taken in borne if not taken)
            borne = [[c, True] for c, _ in borne]
        if december:
            struck = held
        if p % 12 == 11:
            plan *= 1.0 - rate


def test_the_page_tells_an_extract_what_to_add_back_and_what_to_take_off():
    """``model-sec.md``'s rule, on a plan opened in any calendar month whose contract levies
    at 31 December [S3] or at the end of every month [S1].

    By the page's rule each record (:func:`_records`) comes within 0.2 % of the plan charged
    at its own anniversaries, in every month of six years; as it stands, or by the rule
    reversed, it misses by more than 0.5 % somewhere.  Then the page's two examples.  Opened
    on a 1 September and valued on 1 November, eight months' charges are taken off,
    January's to August's, and none added back.  Opened on a 1 January, none is ever taken
    off, and none added back where the contract levies at 31 December.
    """
    page = _page()
    assert ("an extract **adds back what has been taken for the plan months since the last "
            "anniversary, and takes off what has run up for the months before it and not "
            "yet been taken**") in page
    for yearly in (True, False):
        worst = dict.fromkeys(("rule", "as it stands", "reversed"), 0.0)
        for opened in range(12):
            for _, held, plan, back, off in _records(yearly, opened):
                for what, sign in (("rule", 1), ("as it stands", 0), ("reversed", -1)):
                    entered = held + sign * (sum(back) - sum(off))
                    worst[what] = max(worst[what], abs(entered / plan - 1.0))
        assert worst["rule"] < 0.002 and min(
            worst["as it stands"], worst["reversed"]) > 0.005, (yearly, worst)
        assert not any(off for *_, off in _records(yearly, 0)), yearly
    november = [(len(back), len(off)) for p, *_, back, off in _records(True, 8)
                if p % 12 == 2 and p > 12]
    assert november == [(0, 8)] * 5
    assert ("For a plan opened on a 1 September and valued on 1 November of a later year, "
            "whose contract levies at 31 December [S3], that is eight twelfths of the "
            "calendar year's charge taken off, January's to August's, and nothing added "
            "back. For a plan whose anniversary is 1 January, valued during the year, "
            "nothing has run up before the anniversary:") in page
    assert not any(back for *_, back, _ in _records(True, 0))
    assert all(back for p, *_, back, _ in _records(False, 0) if p % 12)


def test_a_wrong_opening_base_shows_where_the_page_says(tmp_path):
    """On the anchor cell 107 months in, whose floor does not bite, another opening base
    moves nothing but the base itself, in the three reports the page names, and every check
    holds."""
    model = mx.read_model(_sec_inputs(tmp_path, _with_rows(
        {26: (_CLOSING, {"death_floor_pp_init": 30000.0})})), name=_name("another_base"))
    try:
        p, q = (_point(model, label) for label in (_label(_committed(), *_CLOSING), 26))
        apart = {}
        for name in ALL_REPORTS:
            mine, theirs = (pd.DataFrame(x.cells[name]()).rename_axis(None) for x in (p, q))
            if name == "result_settlement":             # a Series, a line an amount
                mine, theirs = mine.T, theirs.T
            apart[name] = [c for c in mine.columns if not mine[c].equals(theirs[c])]
        assert _checks(q) == []
    finally:
        _close(model)
    shows = [name for name in apart if apart[name]]
    assert shows == ["result_state", "result_state_annual", "result_settlement"]
    assert all(apart[name] == ["death_floor_pp"] for name in shows), apart
    assert ("On point 13 nothing but the base itself would show the difference, "
            "`death_floor_pp` of `result_state()`, `result_state_annual()` and "
            "`result_settlement()`.") in _page()


def _with_ages(ages, like):
    """An edit of a table by sex and age that adds the lines of ``ages``, each a copy of its
    sex's line at the age ``like``."""
    return lambda table: pd.concat(
        [table, *(table[table["age"] == like].assign(age=age) for age in ages)])


# The plans model-sec.md says exist and are refused, in its table's order, each as (the
# table's edit, the points, the refusal, and what lifts it: the References set, and the
# files edited).
REFUSED_THOUGH_THEY_EXIST = [
    (_row_of(3, retirement_age=81, **_CAPITAL), (3,),
     f"point_id 3: the declared age, 81, is above retirement_age_max, 80, {_FROM_NOW}",
     {"retirement_age_max": 81}, {}),
    (_row_of(16, age_at_entry=12, duration_mth=60), (16,),
     "point_id 16: the projection reads the mortality table from age 17 to 63, and it "
     "rates sex M from 18 to 120", {}, {MORT: _with_ages([17], 18)}),
    (_row_of(14, age_at_entry=0, duration_mth=36, retirement_age=67), (14,),
     "point_id 14: the plan has 768 months to its horizon, more than proj_len_max, 744",
     {"proj_len_max": 768}, {}),
    (_then(_row_of(14, retirement_age=81), _row_of(16, retirement_age=54)), (14, 16),
     _RATED.format(file=TABLE) + "[14, 16]", {}, {
         FACTORS: _then(_with_ages([54], 55), _with_ages([81], 80))}),
    (_row_of(14, capital_instalments=5), (14,),
     f"{TABLE}: capital_instalments must be 1 but where exit_form is capital_staged"
     + _AT + "[14]", {}, {}),
]


def test_the_plans_the_page_says_exist_and_are_refused(sec_model, tmp_path):
    """Each plan of ``model-sec.md``'s table is refused, and projects once what the page
    names has lifted the refusal, every check closing.

    The table is read from the page, its ages and months the shipped model's: the latest age
    a plan is opened for, the first the mortality table rates, the longest frame, and the
    ages the factors do.  A holder of 17 projects on the level rate too.  The last refusal
    nothing lifts, and it costs nothing: on a capital staged over five years, one instalment
    for five moves the size of one alone, ``capital_instalment_pp``, the whole capital leg.
    """
    rows = _page_table("| The plan | Why it is refused")[1:]
    shipped = sec_model.Projection
    lived, rated = (table().index.get_level_values("age") for table in (
        sec_model.Data.mort_table, sec_model.Data.annuity_factor_table))
    assert [plan for plan, *_ in rows] == [
        f"opened from the valuation date on, for a declared age past "
        f"{shipped.retirement_age_max}",
        f"of a holder still under {min(lived)}, on the mortality table",
        f"more than {shipped.proj_len_max} months from its horizon: that of a child of 3 "
        f"whose declared age is 67 is {12 * (67 - 3)} from it",
        f"with a share converted to an annuity past {max(rated)}, or before {min(rated)}",
        "paid as a capital in instalments beside an annuity, which [S2] offers"]
    for number, ((*_, says), (edit, points, message, refs, files)) in enumerate(zip(
            rows, REFUSED_THOUGH_THEY_EXIST, strict=True)):
        assert re.findall(r"^an? `([\w.]+)`", says) == [*refs, *files], says
        model = _read_edited(tmp_path / f"refused_{number}", edit)
        try:
            if message.startswith(TABLE):
                _refused(model.Data.model_point_table, message)
            else:
                _refused(_point(model, points[0]).cells["proj_len"], message)
        finally:
            _close(model)
        ways = [(edit, refs, files)] if refs or files else []
        if MORT in files:                               # or a level rate
            ways.append((_then(edit, _set("mort_basis", points, "flat")), {}, {}))
        for way, (rewrite, set_to, edits) in enumerate(ways):
            folder = tmp_path / f"lifted_{number}_{way}"
            model = _set_refs(_read_edited(folder, rewrite, edits), set_to)
            try:
                for point in points:
                    _whole_and_finite(_point(model, point), message)
                    assert _checks(_point(model, point)) == [], message
            finally:
                _close(model)
    assert rows[-1][-1].startswith("nothing: the extract writes 1. Nothing is lost, since "
                                   "the instalments fall after the horizon and move no "
                                   "cash flow;")
    staged = ("twin", 8, 0)
    model = mx.read_model(_sec_inputs(tmp_path / "staged", _with_rows(
        {26: (staged, {"capital_instalments": 1})})), name=_name("instalments"))
    try:
        p, q = (_point(model, label) for label in (_label(_committed(), *staged), 26))
        assert (p.capital_instalments(), q.capital_instalments()) == (5, 1)
        for name in ALL_REPORTS[:-1]:
            assert p.cells[name]().equals(q.cells[name]()), name
        five, one = p.result_settlement(), q.result_settlement()
        assert list(five.index[five != one]) == ["capital_instalment_pp"]
        assert one["capital_instalment_pp"] == one["capital_leg_pp"]
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# What the default run reaches

# Parameters a formula could confuse, each pair equal somewhere a point holds them: the
# count and the count in force, apart on new business alone; the base and the balance it
# opens under; the two clocks, and the frame and the plan's whole length, equal where they
# start together, the age at adhesion and the attained one with them; the plan year of the
# frame's first month and the projection year; the two halves of a settlement; and the plan
# years that start on the frame and those left.  Each pair as (what, how a row's value of
# each is read).
CONFUSABLE = [
    ("policy_count and pols_if_init", lambda p: (p.policy_count(), p.pols_if_init())),
    ("death_floor_pp_init and the balance at the valuation date", lambda p: (
        p.death_floor_pp_init(), p.av_euro_pp_init() + p.av_uc_pp_init())),
    ("duration_mth and t", lambda p: (p.duration_mth(5), 5)),
    ("proj_len and the plan's whole length",
     lambda p: (p.proj_len(), 12 * (p.retirement_age() - p.age_at_entry()))),
    ("age_at_entry and age", lambda p: (p.age_at_entry(), p.age(p.t_entry()))),
    ("the plan year and the projection year",
     lambda p: (p.plan_year(p.t_entry()), p.t_entry() // 12 + 1)),
    ("the capital leg and the capital converted",
     lambda p: (p.capital_leg_pp(), p.annuity_cap_pp())),
    ("the plan years on the frame and those to the horizon",
     lambda p: (p.proj_years(), p.years_to_horizon(p.t_entry()))),
]


def test_parameters_a_formula_could_confuse_differ_on_some_core_row(sec_model, spliced):
    """Each pair of :data:`CONFUSABLE` is equal somewhere and apart on some core row.

    A formula that read one parameter of a pair for the other would pass every comparison
    with S on a row where the two are equal, so each pair that the shipped points hold equal
    somewhere must be apart on some row the default run compares with S: a core T2 or T3
    row, read through the projection as the formulas read it.  And no two of the numbers the
    Projection holds as References are one number there, those the splice sets and those it
    leaves as shipped alike; nor is a compartment's rate of a plan year another's, where the
    shipped table has one transfer rate for all three.
    """
    rows = []
    for case in sorted(CORE_GRID):
        sec = spliced.pair(case[1])[1]
        rows.append(projection(sec, _row_key(sec, *case)))
    shipped = [projection(sec_model, key) for key in point_keys(sec_model)]
    for what, read in CONFUSABLE:
        assert any(len(set(read(p))) == 1 for p in shipped), f"{what} never ship equal"
        assert any(len(set(read(p))) == 2 for p in rows), f"{what} on no core row apart"
    numbers = {ref: value for ref, value in rows[0].refs.items()
               if isinstance(value, (int, float)) and not ref.startswith("_")
               and ref != "point_id"}
    assert len(numbers) == 21
    same = [(a, b) for a, b in itertools.combinations(sorted(numbers), 2)
            if numbers[a] == numbers[b]]
    assert not same, f"References of one value on the splice: {same}"
    exits = rows[0].data.exit_table()
    for column in ("early_release_rate", "transfer_out_rate"):
        apart = exits[column].unstack("compartment").nunique(axis=1)
        assert len(apart) == 45 and (apart == 3).all(), column


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """The default run's rows reach what the full grid's do, as the module docstring says.

    T2 and T3 compare :data:`CORE_GRID` by default and :data:`GRID` in full, so the core
    must hold every branch of the model a row of the grid can take, every opening column at
    a value that is not another's, and both sides of every ``min`` and ``max`` a row of the
    grid meets; otherwise a fault that shows on one leg of CI alone would pass everywhere
    else.  Each name of :data:`AT_VALUATION` and :data:`IN_FRAME` must hold of some core
    row, by the records its case left (:func:`_settle`).  What the table shows is asserted
    on it: every S point and variant restated, and the values each column of a code takes in
    S's table.
    """
    reached = set()
    for case in CORE_GRID:
        reached |= _record_of(spliced, splice_records, case)["branches"]
    missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
    assert not missing, f"no core row reaches: {missing}"
    table = _s_table_with_variants()
    core = {p for _, p, _ in CORE_SPLICES}
    assert core == set(table.index)
    for column in ("sex", "compartment", "allocation_profile", "exit_form", "mort_basis",
                   "death_floor_flag", "capital_instalments"):
        want, got = set(table[column]), set(table.loc[sorted(core), column])
        assert got == want, (column, want - got)
    assert {k for _, k in CORE_FUTURES} >= {1, 12, 15, 25}
    assert CORE_GRID < set(GRID)


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (FRLIB-SEC-PLAN.md V2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each column of
    ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and its
    values at five fixed months, the frame's first and last and the three quartiles between.
    Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of the
    column's own magnitude (``fr_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.
    ``python tools/gen_sec_fingerprint.py PER_FR_SEC --check`` runs the same comparison from
    the command line.  Until the freeze, which is committed alone, the block is empty and
    the test skips.
    """
    if not FINGERPRINT:
        pytest.skip("the Phase 1 fingerprint is frozen in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []

# PER_FR_SEC's fingerprint, frozen from the model as its E step left it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: PER_FR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "av_pp": (6279177.843598871, 70359.58377370407, (
                19604.547266875736, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "premiums": (30500.769496740213, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2099.7539464709926, 20.18901902106997, (
                8.1825650497285, 10.775042168048651, 14.313149248377671, 17.464169844050733,
                20.183736533714566)),
            "claims_early_release": (6750.649759660918, 64.9071271571764, (
                26.306716022225434, 34.64145689275824, 46.01637144006502, 56.1468138486231,
                64.89014410920733)),
            "claims_transfer": (4194.957994450105, 40.40001056307204, (
                16.21029515877342, 21.346193135133582, 28.641876072423386,
                34.94734664614433, 40.3894398392179)),
            "claims_maturity": (47987.47357026209, 47987.47357026209, (
                0.0, 0.0, 0.0, 0.0, 47987.47357026209)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (332.824645078974, 2.5, (
                2.5, 2.4045106298995926, 2.3100966838209502, 2.219389934168599,
                2.1322448165856382)),
            "liability_cf": (30864.890419182862, 48115.069135560814, (
                -2946.8004237692726, 69.16720282584006, 91.28149344468703,
                110.77772027298677, 48115.069135560814)),
            "net_cf": (-30864.890419182862, 48115.069135560814, (
                2946.8004237692726, -69.16720282584006, -91.28149344468703,
                -110.77772027298677, -48115.069135560814)),
        },
        "result_pols": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0502302641992646, 0.000417624589193033, (
                0.000417624589193033, 0.00038130725479152425, 0.00034724435122371886,
                0.0003162243517310117, 0.0002879754278947881)),
            "pols_release": (0.1614888837400999, 0.0013426512841672067, (
                0.0013426512841672067, 0.0012258920776129746, 0.0011163808026515324,
                0.001016652378532093, 0.0009258328845498648)),
            "pols_transfer": (0.10051519601414696, 0.0008357036960136055, (
                0.0008357036960136055, 0.0007630295015957226, 0.0006948666224329434,
                0.0006327928631351803, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (6258937.271639278, 70088.3984486645, (
                19593.111280970057, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "claim_pp_early_release": (6258937.271639278, 70088.3984486645, (
                19593.111280970057, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "claim_pp_transfer": (6250350.792737639, 70088.3984486645, (
                19397.180168160357, 27975.58035500897, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "mgmt_charge_exit_pp": (20240.57195959298, 451.47399588126774, (
                11.435985905677512, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    2: {"rows": 108, "months": (0, 26, 53, 80, 107),
        "result_cf": {
            "pols_if": (97.20030625751002, 1.0, (
                1.0, 0.9507563855752521, 0.9004965590933167, 0.8508878266613704,
                0.8016569904850722)),
            "av_pp": (2571838.456743202, 27549.689194994924, (
                20064.248498926587, 21843.308989768844, 23793.681675869873,
                25731.104095976196, 27443.505053982393)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (984.1430501415423, 13.340340217716303, (
                5.684670861494509, 7.086740152197805, 8.819958505612092, 10.891968460572361,
                13.340340217716303)),
            "claims_early_release": (1842.297458109058, 17.667421914463812, (
                16.108488543457728, 16.65278816601582, 17.14944262757733,
                17.491855240943636, 17.667421914463812)),
            "claims_transfer": (1917.8722331311671, 18.392175363223792, (
                16.76929138626661, 17.335919282328195, 17.852947516339434,
                18.209406588981896, 18.392175363223792)),
            "claims_maturity": (21621.614566455366, 21621.614566455366, (
                0.0, 0.0, 0.0, 0.0, 21621.614566455366)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (262.61790299311184, 2.5, (
                2.5, 2.4705640180921735, 2.4357988392356344, 2.3958750913596067,
                2.349702865433791)),
            "liability_cf": (26628.545210830245, 21673.364206816204, (
                41.06245079121884, 43.546011618634, 46.25814748876449, 48.9891053818575,
                21673.364206816204)),
            "net_cf": (-26628.545210830245, 21673.364206816204, (
                -41.06245079121884, -43.546011618634, -46.25814748876449, -48.9891053818575,
                -21673.364206816204)),
        },
        "result_pols": {
            "pols_if": (97.20030625751002, 1.0, (
                1.0, 0.9507563855752521, 0.9004965590933167, 0.8508878266613704,
                0.8016569904850722)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04079696601718226, 0.0004982718053440229, (
                0.0002834887563966104, 0.0003250040409160588, 0.00037198685369206364,
                0.0004255337450134293, 0.00048610190977702586)),
            "pols_release": (0.07807172130948883, 0.00080331394655509, (
                0.00080331394655509, 0.0007637112875933199, 0.0007232876664381006,
                0.0006833819520186514, 0.0006437742511283212)),
            "pols_transfer": (0.08127438152463644, 0.0008362675125038467, (
                0.0008362675125038467, 0.0007950402722193703, 0.0007529583922086455,
                0.0007114156645174948, 0.0006701831754743318)),
            "pols_maturity": (0.7998569311486926, 0.7998569311486926, (
                0.0, 0.0, 0.0, 0.0, 0.7998569311486926)),
            "claim_pp_death": (2563548.5702331364, 27443.505053982393, (
                20052.54435396888, 21805.083199036748, 23710.40379000433, 25596.01579947232,
                27443.505053982393)),
            "claim_pp_early_release": (2563548.5702331364, 27443.505053982393, (
                20052.54435396888, 21805.083199036748, 23710.40379000433, 25596.01579947232,
                27443.505053982393)),
            "claim_pp_transfer": (2563548.5702331364, 27443.505053982393, (
                20052.54435396888, 21805.083199036748, 23710.40379000433, 25596.01579947232,
                27443.505053982393)),
            "mgmt_charge_exit_pp": (8289.886510065988, 176.77717233455076, (
                11.704144957707175, 38.225790732095476, 83.27788586554456,
                135.08829650387503, 0.0)),
        },
    },
    3: {"rows": 228, "months": (0, 56, 113, 170, 227),
        "result_cf": {
            "pols_if": (172.5752138546179, 1.0, (
                1.0, 0.8714889910329879, 0.752016595793822, 0.6414008864457664,
                0.537169931483524)),
            "av_pp": (8402328.052239388, 71911.48231375782, (
                7362.522755539358, 19033.827695441265, 35451.394714116774,
                53836.25409489251, 71615.58832825864)),
            "premiums": (35029.102284021414, 2400.0, (
                2400.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3754.5272353162327, 42.77689524141933, (
                1.7314098281497652, 5.358931472080034, 13.169030696024318,
                26.49349221176878, 42.324135162897804)),
            "claims_early_release": (7723.315156098529, 52.16833752104265, (
                9.881336216415153, 22.1567245856144, 35.66706420204115, 46.265198205399045,
                51.61617634947885)),
            "claims_transfer": (4801.198781113978, 32.471031752866686, (
                6.088915716269496, 13.653055173477982, 22.200177909998807,
                28.796752807662752, 32.12735120281434)),
            "claims_maturity": (38171.12648417048, 38171.12648417048, (
                0.0, 0.0, 0.0, 0.0, 38171.12648417048)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (504.3675522742319, 2.5, (
                2.5, 2.367871941574446, 2.223953366455712, 2.0645706676799747,
                1.8819749446097453)),
            "liability_cf": (19925.432924952045, 38299.07612183029, (
                -2379.798338239166, 43.53658317274686, 73.26022617452, 103.62001389251056,
                38299.07612183029)),
            "net_cf": (-19925.432924952045, 38299.07612183029, (
                2379.798338239166, -43.53658317274686, -73.26022617452, -103.62001389251056,
                -38299.07612183029)),
        },
        "result_pols": {
            "pols_if": (172.5752138546179, 1.0, (
                1.0, 0.8714889910329879, 0.752016595793822, 0.6414008864457664,
                0.537169931483524)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0886965603370882, 0.0006127192685582084, (
                0.00023530255379067277, 0.00028303368264146785, 0.00037277191200123374,
                0.0004929751809053635, 0.0005909905392231095)),
            "pols_release": (0.23168600171798454, 0.00134289618135726, (
                0.00134289618135726, 0.001170214507763636, 0.0010096171863339613,
                0.0008608753528082507, 0.0007207394026128768)),
            "pols_transfer": (0.14420784475727036, 0.0008358561268713302, (
                0.0008358561268713302, 0.0007283742255334732, 0.0006284139628269059,
                0.000535832887237813, 0.00044860835402977866)),
            "pols_maturity": (0.5354095931876582, 0.5354095931876582, (
                0.0, 0.0, 0.0, 0.0, 0.5354095931876582)),
            "claim_pp_death": (8375252.94134951, 71615.58832825864, (
                7358.227950598626, 18933.9001000402, 35327.31483261736, 53742.040650226445,
                71615.58832825864)),
            "claim_pp_early_release": (8375252.94134951, 71615.58832825864, (
                7358.227950598626, 18933.9001000402, 35327.31483261736, 53742.040650226445,
                71615.58832825864)),
            "claim_pp_transfer": (8367433.6488577435, 71615.58832825864, (
                7284.6456710926395, 18744.561099039798, 35327.31483261736,
                53742.040650226445, 71615.58832825864)),
            "mgmt_charge_exit_pp": (27075.110889877324, 461.43201151327935, (
                4.294804940731291, 99.92759540106664, 124.07988149940871, 94.21344466606189,
                0.0)),
        },
    },
    4: {"rows": 288, "months": (0, 71, 143, 215, 287),
        "result_cf": {
            "pols_if": (209.7282990189987, 1.0, (
                1.0, 0.8506768607150712, 0.7187760498513649, 0.6023654471826809,
                0.49732256728815055)),
            "av_pp": (13612689.653772075, 95966.08810988106, (
                10798.817201293137, 23781.57537244212, 42772.75788869047, 67172.39082888844,
                95621.05767289377)),
            "premiums": (31877.27202401003, 1800.0, (
                1800.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2713.431752837165, 28.835696999805577, (
                0.8481606741016894, 2.3628940888860597, 6.043575942093639,
                13.83153461536058, 28.835696999805577)),
            "claims_early_release": (11879.925501130047, 63.83706741344141, (
                14.49550290052223, 27.170595280377267, 41.28764499292972, 54.33091462733217,
                63.83706741344141)),
            "claims_transfer": (7388.910853448777, 39.73397546271508, (
                8.932182196128165, 16.911738115816934, 25.698584529854752,
                33.81708020338564, 39.73397546271508)),
            "claims_maturity": (47208.7036846462, 47208.7036846462, (
                0.0, 0.0, 0.0, 0.0, 47208.7036846462)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (638.0544739846323, 2.5, (
                2.5, 2.3634458053082823, 2.222599918974688, 2.073072146113266,
                1.9049307809234999)),
            "liability_cf": (37951.7542420368, 47343.01535530309, (
                -1773.224154229248, 48.80867329038854, 75.2524053838528, 104.05260159219165,
                47343.01535530309)),
            "net_cf": (-37951.7542420368, 47343.01535530309, (
                1773.224154229248, -48.80867329038854, -75.2524053838528,
                -104.05260159219165, -47343.01535530309)),
        },
        "result_pols": {
            "pols_if": (209.7282990189987, 1.0, (
                1.0, 0.8506768607150712, 0.7187760498513649, 0.6023654471826809,
                0.49732256728815055)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.047111241870935655, 0.0003109544682337144, (
                7.85878404508944e-05, 9.935818178068055e-05, 0.0001412949793375755,
                0.0002059110066603753, 0.0003015622050369747)),
            "pols_release": (0.28164633847106757, 0.001343106682478818, (
                0.001343106682478818, 0.001142506114706863, 0.0009652790007222466,
                0.0008088280610069694, 0.0006676046988710276)),
            "pols_transfer": (0.17530455510267695, 0.0008359871486544063, (
                0.0008359871486544063, 0.0007111277470463167, 0.0006008166365313963,
                0.0005034371977250231, 0.0004155358289242045)),
            "pols_maturity": (0.49593786455531835, 0.49593786455531835, (
                0.0, 0.0, 0.0, 0.0, 0.49593786455531835)),
            "claim_pp_death": (13568792.906400511, 95621.05767289377, (
                10792.517891259049, 23781.57537244212, 42772.75788869047, 67172.39082888844,
                95621.05767289377)),
            "claim_pp_early_release": (13568792.906400511, 95621.05767289377, (
                10792.517891259049, 23781.57537244212, 42772.75788869047, 67172.39082888844,
                95621.05767289377)),
            "claim_pp_transfer": (13561834.672161002, 95621.05767289377, (
                10684.592712346459, 23781.57537244212, 42772.75788869047, 67172.39082888844,
                95621.05767289377)),
            "mgmt_charge_exit_pp": (43896.74737156508, 615.7823987050701, (
                6.299310034087663, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 72, "months": (0, 17, 35, 53, 71),
        "result_cf": {
            "pols_if": (64.87288870289186, 1.0, (
                1.0, 0.9518236181368812, 0.901880008409623, 0.8526168174839387,
                0.8042347094509488)),
            "av_pp": (4854874.5528659895, 89979.85781309786, (
                46036.79857548028, 54808.70652555424, 63815.387587550314, 79724.42431339389,
                89656.34991960539)),
            "premiums": (32985.6744223373, 6000.0, (
                6000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3913.3304019933585, 79.72041353138508, (
                32.361089730496566, 39.95570814621223, 48.35876062870514, 68.0962035760681,
                79.32913165008769)),
            "claims_early_release": (5773.562016310425, 97.22261087325236, (
                61.75765195106717, 69.77406912028118, 77.24204263620128, 90.89299428281923,
                96.74542511364572)),
            "claims_transfer": (3593.6264114826618, 60.51407107785643, (
                38.4396891443343, 43.42933130689658, 48.07760680670902, 56.57434075372018,
                60.21705732030755)),
            "claims_maturity": (71545.04885782965, 71545.04885782965, (
                0.0, 0.0, 0.0, 0.0, 71545.04885782965)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (170.71730512908096, 2.5, (
                2.5, 2.4404645555456725, 2.375124911159124, 2.3062864964539456,
                2.2344150150474342)),
            "liability_cf": (52010.61057040788, 71783.57488692873, (
                -5864.941569174102, 155.59957312893567, 176.05353498277458,
                217.86982510906145, 71783.57488692873)),
            "net_cf": (-52010.61057040788, 71783.57488692873, (
                5864.941569174102, -155.59957312893567, -176.05353498277458,
                -217.86982510906145, -71783.57488692873)),
        },
        "result_pols": {
            "pols_if": (64.87288870289186, 1.0, (
                1.0, 0.9518236181368812, 0.901880008409623, 0.8526168174839387,
                0.8042347094509488)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05715013959647399, 0.0009173449108795151, (
                0.0007033499081813277, 0.0007315634110535361, 0.0007577915367568715,
                0.000857144820868615, 0.0008848133090542042)),
            "pols_release": (0.08706129355320927, 0.0013422674944207128, (
                0.0013422674944207128, 0.0012775184917741735, 0.0012103983938079278,
                0.0011440940200980524, 0.0010790694156119125)),
            "pols_transfer": (0.05418938309605164, 0.0008354648145457074, (
                0.0008354648145457074, 0.0007951632250987719, 0.0007533857996357047,
                0.0007121161037551549, 0.0006716429720182009)),
            "pols_maturity": (0.8015991837542645, 0.8015991837542645, (
                0.0, 0.0, 0.0, 0.0, 0.8015991837542645)),
            "claim_pp_death": (4839223.816719902, 89656.34991960539, (
                46009.94377631125, 54616.8760527148, 63815.387587550314, 79445.38882829701,
                89656.34991960539)),
            "claim_pp_early_release": (4839223.816719902, 89656.34991960539, (
                46009.94377631125, 54616.8760527148, 63815.387587550314, 79445.38882829701,
                89656.34991960539)),
            "claim_pp_transfer": (4839223.816719902, 89656.34991960539, (
                46009.94377631125, 54616.8760527148, 63815.387587550314, 79445.38882829701,
                89656.34991960539)),
            "mgmt_charge_exit_pp": (15650.736146087196, 577.3707543007112, (
                26.854799169030162, 191.83047283943984, 0.0, 279.0354850968786, 0.0)),
        },
    },
    6: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "av_pp": (6279177.843598871, 70359.58377370407, (
                19604.547266875736, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "premiums": (30500.769496740213, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2099.7539464709926, 20.18901902106997, (
                8.1825650497285, 10.775042168048651, 14.313149248377671, 17.464169844050733,
                20.183736533714566)),
            "claims_early_release": (6750.649759660918, 64.9071271571764, (
                26.306716022225434, 34.64145689275824, 46.01637144006502, 56.1468138486231,
                64.89014410920733)),
            "claims_transfer": (4194.957994450105, 40.40001056307204, (
                16.21029515877342, 21.346193135133582, 28.641876072423386,
                34.94734664614433, 40.3894398392179)),
            "claims_maturity": (24102.19667014671, 24102.19667014671, (
                0.0, 0.0, 0.0, 0.0, 24102.19667014671)),
            "annuity_conversion": (24102.19667014671, 24102.19667014671, (
                0.0, 0.0, 0.0, 0.0, 24102.19667014671)),
            "expenses": (332.824645078974, 2.5, (
                2.5, 2.4045106298995926, 2.3100966838209502, 2.219389934168599,
                2.1322448165856382)),
            "liability_cf": (31081.8101892142, 48331.98890559215, (
                -2946.8004237692726, 69.16720282584006, 91.28149344468703,
                110.77772027298677, 48331.98890559215)),
            "net_cf": (-31081.8101892142, 48331.98890559215, (
                2946.8004237692726, -69.16720282584006, -91.28149344468703,
                -110.77772027298677, -48331.98890559215)),
        },
        "result_pols": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0502302641992646, 0.000417624589193033, (
                0.000417624589193033, 0.00038130725479152425, 0.00034724435122371886,
                0.0003162243517310117, 0.0002879754278947881)),
            "pols_release": (0.1614888837400999, 0.0013426512841672067, (
                0.0013426512841672067, 0.0012258920776129746, 0.0011163808026515324,
                0.001016652378532093, 0.0009258328845498648)),
            "pols_transfer": (0.10051519601414696, 0.0008357036960136055, (
                0.0008357036960136055, 0.0007630295015957226, 0.0006948666224329434,
                0.0006327928631351803, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (6258937.271639278, 70088.3984486645, (
                19593.111280970057, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "claim_pp_early_release": (6258937.271639278, 70088.3984486645, (
                19593.111280970057, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "claim_pp_transfer": (6250350.792737639, 70088.3984486645, (
                19397.180168160357, 27975.58035500897, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "mgmt_charge_exit_pp": (20240.57195959298, 451.47399588126774, (
                11.435985905677512, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 48, "months": (0, 11, 23, 35, 47),
        "result_cf": {
            "pols_if": (44.67726624767566, 1.0, (
                1.0, 0.9673019774299382, 0.9320418809859541, 0.8971425055865516,
                0.8625735325273614)),
            "av_pp": (3583281.031777556, 85418.17075604851, (
                64043.49044447626, 66033.16938000006, 72352.6440623375, 78600.02553240156,
                85088.94546800683)),
            "premiums": (15151.3061990516, 4000.0, (
                4000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3215.7113014098695, 81.3795006290381, (
                53.780219632486705, 53.66921073174425, 61.96743001671112, 70.8899110373196,
                80.74917673518402)),
            "claims_early_release": (4442.939718346373, 99.24594181390852, (
                85.90158150932822, 85.72427021903313, 90.49721498645155, 94.62196040674927,
                98.4772336256079)),
            "claims_transfer": (2765.409892778471, 61.7734488219546, (
                53.467545897658006, 53.35718239345412, 56.32799665478665, 58.89535352064335,
                61.29498335464064)),
            "claims_maturity": (73154.95087765122, 73154.95087765122, (
                0.0, 0.0, 0.0, 0.0, 73154.95087765122)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (115.58518632399628, 2.5, (
                2.5, 2.4581264169536734, 2.411156190752389, 2.3626485718824553,
                2.3124992496691745)),
            "liability_cf": (68543.29077745834, 73397.78477061633, (
                -3804.350652960527, 195.20878976118516, 211.20379784870173,
                226.76987353659467, 73397.78477061633)),
            "net_cf": (-68543.29077745834, 73397.78477061633, (
                3804.350652960527, -195.20878976118516, -211.20379784870173,
                -226.76987353659467, -73397.78477061633)),
        },
        "result_pols": {
            "pols_if": (44.67726624767566, 1.0, (
                1.0, 0.9673019774299382, 0.9320418809859541, 0.8971425055865516,
                0.8625735325273614)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04298323801708217, 0.0009838886969496085, (
                0.0008402354300913739, 0.0008127613930340806, 0.000856463931896135,
                0.0009019069721306441, 0.0009489972674011508)),
            "pols_release": (0.05995331537950675, 0.0013420836281118446, (
                0.0013420836281118446, 0.001298200147348933, 0.001250779652343888,
                0.0012038413443993467, 0.0011573446243100406)),
            "pols_transfer": (0.037316619618027, 0.0008353503710146838, (
                0.0008353503710146838, 0.0008080360657293361, 0.0007785202238947295,
                0.0007493045087671723, 0.0007203636502662659)),
            "pols_maturity": (0.8597468269853838, 0.8597468269853838, (
                0.0, 0.0, 0.0, 0.0, 0.8597468269853838)),
            "claim_pp_death": (3571734.0413733753, 85088.94546800683, (
                64006.13174171698, 66033.16938000006, 72352.6440623375, 78600.02553240156,
                85088.94546800683)),
            "claim_pp_early_release": (3571734.0413733753, 85088.94546800683, (
                64006.13174171698, 66033.16938000006, 72352.6440623375, 78600.02553240156,
                85088.94546800683)),
            "claim_pp_transfer": (3571734.0413733753, 85088.94546800683, (
                64006.13174171698, 66033.16938000006, 72352.6440623375, 78600.02553240156,
                85088.94546800683)),
            "mgmt_charge_exit_pp": (11546.990404181022, 548.0999290179778, (
                37.35870275927782, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (121.61076430734829, 1.0, (
                1.0, 0.9201293634617945, 0.84278428021541, 0.7696356430482445,
                0.7000048729125155)),
            "av_pp": (7917355.392460804, 87669.05446607745, (
                25613.93089772087, 36258.75282206135, 52100.97054325408, 69204.80186155687,
                87331.15364545982)),
            "premiums": (36984.00100969654, 3600.0, (
                3600.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2175.3336197682056, 30.608342800835366, (
                4.601559930794837, 7.178518939347458, 12.447956979278272,
                20.009959554135502, 30.57257053251294)),
            "claims_early_release": (8632.065637464295, 82.16852964086186, (
                34.37869514043922, 44.80360277770076, 58.963566740258294, 71.51594051798452,
                82.07249848004085)),
            "claims_transfer": (5367.291475716333, 51.14399004910953, (
                21.184278377018988, 27.88701495137219, 36.700572394374724,
                44.51352076264492, 51.08421756985378)),
            "claims_maturity": (60968.50382231107, 60968.50382231107, (
                0.0, 0.0, 0.0, 0.0, 60968.50382231107)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (336.6164672368375, 2.5, (
                2.5, 2.423185071482928, 2.341517753498689, 2.2558464496345128,
                2.1645556695148267)),
            "liability_cf": (40495.81001280021, 61134.39766456299, (
                -3537.335466551747, 82.29232173990334, 110.45361386740998,
                138.29526728439944, 61134.39766456299)),
            "net_cf": (-40495.81001280021, 61134.39766456299, (
                3537.335466551747, -82.29232173990334, -110.45361386740998,
                -138.29526728439944, -61134.39766456299)),
        },
        "result_pols": {
            "pols_if": (121.61076430734829, 1.0, (
                1.0, 0.9201293634617945, 0.84278428021541, 0.7696356430482445,
                0.7000048729125155)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.036928319485030864, 0.00036055764742629455, (
                0.0001797555306600751, 0.00019798030490943263, 0.000238919867508879,
                0.0002891412014178599, 0.0003500763388129403)),
            "pols_release": (0.16329946488217484, 0.0013429707927987706, (
                0.0013429707927987706, 0.0012356630962342522, 0.0011317172429889171,
                0.0010333956401038622, 0.0009397848883713634)),
            "pols_transfer": (0.1016421523357231, 0.0008359025671184522, (
                0.0008359025671184522, 0.0007691112567557634, 0.0007044124516626041,
                0.0006432143372318807, 0.000584948388260637)),
            "pols_maturity": (0.6981300632970706, 0.6981300632970706, (
                0.0, 0.0, 0.0, 0.0, 0.6981300632970706)),
            "claim_pp_death": (7891834.15337808, 87331.15364545982, (
                25598.989438030534, 36258.75282206135, 52100.97054325408, 69204.80186155687,
                87331.15364545982)),
            "claim_pp_early_release": (7891834.15337808, 87331.15364545982, (
                25598.989438030534, 36258.75282206135, 52100.97054325408, 69204.80186155687,
                87331.15364545982)),
            "claim_pp_transfer": (7885006.762177579, 87331.15364545982, (
                25342.99954365023, 36258.75282206135, 52100.97054325408, 69204.80186155687,
                87331.15364545982)),
            "mgmt_charge_exit_pp": (25521.239082724962, 562.5430994906635, (
                14.941459690337176, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    9: {"rows": 48, "months": (0, 11, 23, 35, 47),
        "result_cf": {
            "pols_if": (44.01184943835452, 1.0, (
                1.0, 0.9608863892770654, 0.9185619042917554, 0.8765150577633568,
                0.8347329063347612)),
            "av_pp": (2191200.7096631625, 50050.55964711617, (
                41288.88475549541, 42389.81634240005, 44856.74323539878, 47309.03053726288,
                49844.61674071583)),
            "premiums": (4494.726289806025, 1200.0, (
                1200.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3327.6487631900036, 80.63290812290624, (
                59.60713958417693, 58.83721642301312, 65.20607274079919, 71.90902522680094,
                79.07907265778852)),
            "claims_early_release": (2676.8770852401403, 56.8767768510552, (
                55.34731893604212, 54.63241828732031, 55.25772262397363, 55.602497261094896,
                55.78073362168232)),
            "claims_transfer": (1666.163135796561, 35.401696026567464, (
                34.44971866092819, 34.00474451055533, 34.39395141143624, 34.60854878450822,
                34.71948807832442)),
            "claims_maturity": (41250.89437149978, 41250.89437149978, (
                0.0, 0.0, 0.0, 0.0, 41250.89437149978)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (113.8411267486591, 2.5, (
                2.5, 2.4418230007642716, 2.3762840139538177, 2.308325641202465,
                2.237860480042116)),
            "liability_cf": (44540.698192669115, 41422.71152633762, (
                -1048.0958228188529, 149.916202221653, 157.23403079016288,
                164.42839691360652, 41422.71152633762)),
            "net_cf": (-44540.698192669115, 41422.71152633762, (
                1048.0958228188529, -149.916202221653, -157.23403079016288,
                -164.42839691360652, -41422.71152633762)),
        },
        "result_pols": {
            "pols_if": (44.01184943835452, 1.0, (
                1.0, 0.9608863892770654, 0.9185619042917554, 0.8765150577633568,
                0.8347329063347612)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.07291466546604936, 0.0016594107691460787, (
                0.001444503310360945, 0.0013880035701914965, 0.0014536515145250602,
                0.0015199851785202385, 0.0015865118006453116)),
            "pols_release": (0.059019315114987175, 0.0013412719680972395, (
                0.0013412719680972395, 0.0012888099784634996, 0.0012318710329457644,
                0.001175304093735332, 0.0011190924370397966)),
            "pols_transfer": (0.0367352717413735, 0.0008348451711298659, (
                0.0008348451711298659, 0.0008021913620923705, 0.0007667509705496005,
                0.0007315421261327445, 0.0006965544194858585)),
            "pols_maturity": (0.8313307476775902, 0.8313307476775902, (
                0.0, 0.0, 0.0, 0.0, 0.8313307476775902)),
            "claim_pp_death": (2184142.23337185, 49844.61674071583, (
                41264.79957272137, 42389.81634240005, 44856.74323539878, 47309.03053726288,
                49844.61674071583)),
            "claim_pp_early_release": (2184142.23337185, 49844.61674071583, (
                41264.79957272137, 42389.81634240005, 44856.74323539878, 47309.03053726288,
                49844.61674071583)),
            "claim_pp_transfer": (2184142.23337185, 49844.61674071583, (
                41264.79957272137, 42389.81634240005, 44856.74323539878, 47309.03053726288,
                49844.61674071583)),
            "mgmt_charge_exit_pp": (7058.476291312337, 321.1577577356621, (
                24.08518277403899, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 144, "months": (0, 35, 71, 107, 143),
        "result_cf": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "av_pp": (6279177.843598871, 70359.58377370407, (
                19604.547266875736, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "premiums": (30500.769496740213, 3000.0, (
                3000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2115.021437713086, 20.18901902106997, (
                9.156419118057249, 10.775042168048651, 14.313149248377671,
                17.464169844050733, 20.183736533714566)),
            "claims_early_release": (6750.649759660918, 64.9071271571764, (
                26.306716022225434, 34.64145689275824, 46.01637144006502, 56.1468138486231,
                64.89014410920733)),
            "claims_transfer": (4194.957994450105, 40.40001056307204, (
                16.21029515877342, 21.346193135133582, 28.641876072423386,
                34.94734664614433, 40.3894398392179)),
            "claims_maturity": (47987.47357026209, 47987.47357026209, (
                0.0, 0.0, 0.0, 0.0, 47987.47357026209)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (332.824645078974, 2.5, (
                2.5, 2.4045106298995926, 2.3100966838209502, 2.219389934168599,
                2.1322448165856382)),
            "liability_cf": (30880.157910424958, 48115.069135560814, (
                -2945.8265697009438, 69.16720282584006, 91.28149344468703,
                110.77772027298677, 48115.069135560814)),
            "net_cf": (-30880.157910424958, 48115.069135560814, (
                2945.8265697009438, -69.16720282584006, -91.28149344468703,
                -110.77772027298677, -48115.069135560814)),
        },
        "result_pols": {
            "pols_if": (120.27611759241347, 1.0, (
                1.0, 0.9130383235534958, 0.8314748705163448, 0.7571976361402598,
                0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0502302641992646, 0.000417624589193033, (
                0.000417624589193033, 0.00038130725479152425, 0.00034724435122371886,
                0.0003162243517310117, 0.0002879754278947881)),
            "pols_release": (0.1614888837400999, 0.0013426512841672067, (
                0.0013426512841672067, 0.0012258920776129746, 0.0011163808026515324,
                0.001016652378532093, 0.0009258328845498648)),
            "pols_transfer": (0.10051519601414696, 0.0008357036960136055, (
                0.0008357036960136055, 0.0007630295015957226, 0.0006948666224329434,
                0.0006327928631351803, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (6296430.472194084, 70088.3984486645, (
                21925.0, 28258.161974756535, 41219.242870148664, 55227.150434341595,
                70088.3984486645)),
            "claim_pp_early_release": (6258937.271639278, 70088.3984486645, (
                19593.111280970057, 28258.161974756535, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "claim_pp_transfer": (6250350.792737639, 70088.3984486645, (
                19397.180168160357, 27975.58035500897, 41219.242870148664,
                55227.150434341595, 70088.3984486645)),
            "mgmt_charge_exit_pp": (20240.57195959298, 451.47399588126774, (
                11.435985905677512, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 192, "months": (0, 47, 95, 143, 191),
        "result_cf": {
            "pols_if": (150.72088323727976, 1.0, (
                1.0, 0.888266999180816, 0.7819573705280125, 0.6818637554266384,
                0.5864248091017629)),
            "av_pp": (8092333.882110242, 55186.02616432026, (
                30122.22371350945, 35454.83307244075, 41617.9545387456, 48310.11611075168,
                54973.32391774762)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3820.4230307369717, 35.74457065072132, (
                9.00654835666134, 12.085162994212146, 17.591856540091726,
                25.318104413696044, 35.46771140955793)),
            "claims_early_release": (8274.561591767415, 44.3144374697496, (
                40.42483997968337, 42.286031329579465, 43.6891527517856, 44.212635673763955,
                43.25446083616613)),
            "claims_transfer": (5134.783355173227, 27.582544788019256, (
                24.909935062332277, 26.05680801687673, 27.193350098359044,
                27.51918050410633, 26.922785697315962)),
            "claims_maturity": (31987.48168409353, 31987.48168409353, (
                0.0, 0.0, 0.0, 0.0, 31987.48168409353)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (430.3050743712471, 2.5, (
                2.5, 2.381381634900058, 2.25143629016822, 2.108459690436839,
                1.9474716475049214)),
            "liability_cf": (49647.554736142396, 32095.074113684077, (
                76.84132339867699, 82.8093839755684, 90.72579568040459, 99.15838028200318,
                32095.074113684077)),
            "net_cf": (-49647.554736142396, 32095.074113684077, (
                -76.84132339867699, -82.8093839755684, -90.72579568040459,
                -99.15838028200318, -32095.074113684077)),
        },
        "result_pols": {
            "pols_if": (150.72088323727976, 1.0, (
                1.0, 0.888266999180816, 0.7819573705280125, 0.6818637554266384,
                0.5864248091017629)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.08722626965943117, 0.0006689015133533024, (
                0.00029917463361150975, 0.000340860806466637, 0.00042269873027310864,
                0.000524074592486052, 0.0006451804053658017)),
            "pols_release": (0.20233297219076934, 0.0013428103875976825, (
                0.0013428103875976825, 0.0011926732596140369, 0.0010497669391971618,
                0.0009151838006848464, 0.0007868263687472214)),
            "pols_transfer": (0.1259376985515074, 0.0008358027264368175, (
                0.0008358027264368175, 0.0007423531805686029, 0.0006534042914829584,
                0.0005696359835074332, 0.0004897427293572145)),
            "pols_maturity": (0.5845030595982926, 0.5845030595982926, (
                0.0, 0.0, 0.0, 0.0, 0.5845030595982926)),
            "claim_pp_death": (8066244.021946662, 54973.32391774762, (
                30104.652416343237, 35454.83307244075, 41617.9545387456, 48310.11611075168,
                54973.32391774762)),
            "claim_pp_early_release": (8066244.021946662, 54973.32391774762, (
                30104.652416343237, 35454.83307244075, 41617.9545387456, 48310.11611075168,
                54973.32391774762)),
            "claim_pp_transfer": (8046191.682716817, 54973.32391774762, (
                29803.605892179803, 35100.28474171634, 41617.9545387456, 48310.11611075168,
                54973.32391774762)),
            "mgmt_charge_exit_pp": (26089.8601635788, 354.1103345543883, (
                17.571297166213846, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 384, "months": (0, 95, 191, 287, 383),
        "result_cf": {
            "pols_if": (254.3377157009923, 1.0, (
                1.0, 0.8073082168383736, 0.6463545481369809, 0.5105485243031028,
                0.39134278856464794)),
            "av_pp": (49026106.563230194, 293890.3447622324, (
                6898.520662154525, 48945.863310101486, 112124.39835129211,
                195171.26193865517, 292681.07492598443)),
            "premiums": (107378.88280336764, 5000.0, (
                5000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (9623.720338656647, 93.63815524379392, (
                0.38192046396414514, 3.620784756134374, 13.027263459590632,
                37.43498852223622, 92.9420841362329)),
            "claims_early_release": (36004.26649124123, 154.87613788849228, (
                9.260259139031376, 53.07135917494563, 97.32793351103659, 133.79329454438485,
                153.72484646723206)),
            "claims_transfer": (22401.794452858223, 96.39923812235911, (
                5.706205737105488, 33.03309767619772, 60.5796268321376, 83.27668700807273,
                95.68264215490154)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "annuity_conversion": (114196.27844887503, 114196.27844887503, (
                0.0, 0.0, 0.0, 0.0, 114196.27844887503)),
            "expenses": (820.2293517524282, 2.5, (
                2.5, 2.3244272453287094, 2.146493697394361, 1.9555911255009377,
                1.7289426663780652)),
            "liability_cf": (75667.40628001592, 114540.35696429978, (
                -4982.151614659899, 92.04966885260643, 173.08131750015917,
                256.4605612001947, 114540.35696429978)),
            "net_cf": (-75667.40628001592, 114540.35696429978, (
                4982.151614659899, -92.04966885260643, -173.08131750015917,
                -256.4605612001947, -114540.35696429978)),
        },
        "result_pols": {
            "pols_if": (254.3377157009923, 1.0, (
                1.0, 0.8073082168383736, 0.6463545481369809, 0.5105485243031028,
                0.39134278856464794)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.055678946257791254, 0.00032818448772601276, (
                5.5394975191247475e-05, 7.397529660871491e-05, 0.00011618580479491605,
                0.00019180584349555785, 0.0003175541300705447)),
            "pols_release": (0.34155474484940185, 0.0013431378354193764, (
                0.0013431378354193764, 0.001084286915907615, 0.0008680352799406124,
                0.000685517392342515, 0.0005252298820690994)),
            "pols_transfer": (0.21259322210284504, 0.0008360065391155583, (
                0.0008360065391155583, 0.0006748904900688578, 0.0005402894260563895,
                0.00042668519012931144, 0.00032691776254784683)),
            "pols_maturity": (0.39017308678996043, 0.39017308678996043, (
                0.0, 0.0, 0.0, 0.0, 0.39017308678996043)),
            "claim_pp_death": (48868108.222765476, 292681.07492598443, (
                6894.496525101601, 48945.863310101486, 112124.39835129211,
                195171.26193865517, 292681.07492598443)),
            "claim_pp_early_release": (48868108.222765476, 292681.07492598443, (
                6894.496525101601, 48945.863310101486, 112124.39835129211,
                195171.26193865517, 292681.07492598443)),
            "claim_pp_transfer": (48857370.60472418, 292681.07492598443, (
                6825.551559850585, 48945.863310101486, 112124.39835129211,
                195171.26193865517, 292681.07492598443)),
            "mgmt_charge_exit_pp": (157998.34046471596, 1885.7963788909908, (
                4.024137052923472, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 61, "months": (0, 15, 30, 45, 60),
        "result_cf": {
            "pols_if": (45.52191296517247, 0.8059396120628904, (
                0.8059396120628904, 0.7751204930659666, 0.7454798967294631,
                0.7169727563640543, 0.6895557286299564)),
            "av_pp": (3615537.4354053373, 70359.58377370407, (
                45884.6495864297, 53930.124441421896, 59356.8294287247, 64871.016369476725,
                70088.3984486645)),
            "premiums": (11339.50466116143, 2411.5422278874785, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1117.136284906745, 20.18901902106997, (
                15.44386450729861, 17.42713605871744, 18.414926751515907,
                19.322057276939525, 20.183736533714566)),
            "claims_early_release": (3591.5616712562237, 64.9071271571764, (
                49.651589130074974, 56.02775127251523, 59.203470510544236,
                62.119869583742314, 64.89014410920733)),
            "claims_transfer": (2235.4883941375197, 40.40001056307204, (
                30.904537193132548, 34.873238770120544, 36.849895208034354,
                38.66514352549603, 40.3894398392179)),
            "claims_maturity": (47987.47357026209, 47987.47357026209, (
                0.0, 0.0, 0.0, 0.0, 47987.47357026209)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (118.89362392326764, 2.014849030157226, (
                2.014849030157226, 1.9814994235743637, 1.9487018167902879,
                1.9164470731521532, 1.8847262072362014)),
            "liability_cf": (43711.048883324416, 48114.82161695146, (
                98.01483986066336, 110.30962552492758, 116.41699428688479,
                122.02351745933002, 48114.82161695146)),
            "net_cf": (-43711.048883324416, 48114.82161695146, (
                -98.01483986066336, -110.30962552492758, -116.41699428688479,
                -122.02351745933002, -48114.82161695146)),
        },
        "result_pols": {
            "pols_if": (45.52191296517247, 0.8059396120628904, (
                0.8059396120628904, 0.7751204930659666, 0.7454798967294631,
                0.7169727563640543, 0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.01901107020136116, 0.000336580199402157, (
                0.000336580199402157, 0.0003237093774917755, 0.0003113307356233067,
                0.00029942545283913476, 0.0002879754278947881)),
            "pols_release": (0.061120054900436635, 0.0010820958550974602, (
                0.0010820958550974602, 0.0010407165253993385, 0.0010009195406646503,
                0.0009626443920450994, 0.0009258328845498648)),
            "pols_transfer": (0.0380428309146043, 0.0006735267125647289, (
                0.0006735267125647289, 0.0006477710609111165, 0.0006230003050006533,
                0.0005991767824345025, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (3604034.0400293767, 70088.3984486645, (
                45884.6495864297, 53835.746723649405, 59149.08052572416, 64530.44353353697,
                70088.3984486645)),
            "claim_pp_early_release": (3604034.0400293767, 70088.3984486645, (
                45884.6495864297, 53835.746723649405, 59149.08052572416, 64530.44353353697,
                70088.3984486645)),
            "claim_pp_transfer": (3604034.0400293767, 70088.3984486645, (
                45884.6495864297, 53835.746723649405, 59149.08052572416, 64530.44353353697,
                70088.3984486645)),
            "mgmt_charge_exit_pp": (11503.395375960943, 451.47399588126774, (
                0.0, 94.37771777248832, 207.74890300053647, 340.5728359397528, 0.0)),
        },
    },
    14: {"rows": 59, "months": (0, 14, 29, 43, 58),
        "result_cf": {
            "pols_if": (43.912125943813756, 0.8017606378444, (
                0.8017606378444, 0.7731082961021644, 0.7435446461481746, 0.7169727563640543,
                0.6895557286299564)),
            "av_pp": (3520717.81664585, 70359.58377370407, (
                49102.517798043285, 54114.851013387495, 59560.219013874506,
                64871.016369476725, 70088.3984486645)),
            "premiums": (8927.962433273953, 2337.481836835268, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1085.2742187814304, 20.18901902106997, (
                16.422057990026637, 17.4312416794877, 18.419269348907232,
                19.322057276939525, 20.183736533714566)),
            "claims_early_release": (3489.1260266452673, 64.9071271571764, (
                52.79645360820971, 56.04095072758118, 59.2174318387681, 62.119869583742314,
                64.89014410920733)),
            "claims_transfer": (2171.729585119577, 40.40001056307204, (
                32.861988765875985, 34.88145447997318, 36.8585851290403, 38.66514352549603,
                40.3894398392179)),
            "claims_maturity": (47987.47357026209, 47987.47357026209, (
                0.0, 0.0, 0.0, 0.0, 47987.47357026209)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (114.52513993617315, 2.004401594611, (
                2.004401594611, 1.9734195061537698, 1.9407556374628046, 1.9107573262484236,
                1.879130636530269)),
            "liability_cf": (45920.166107470584, 48114.81602138076, (
                104.08490195872334, 110.32706639319584, 116.43604195417844,
                122.0178277124263, 48114.81602138076)),
            "net_cf": (-45920.166107470584, 48114.81602138076, (
                -104.08490195872334, -110.32706639319584, -116.43604195417844,
                -122.0178277124263, -48114.81602138076)),
        },
        "result_pols": {
            "pols_if": (43.912125943813756, 0.8017606378444, (
                0.8017606378444, 0.7731082961021644, 0.7435446461481746, 0.7169727563640543,
                0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.018338783557877946, 0.00033483495701091165, (
                0.00033483495701091165, 0.00032286903456139215, 0.00031052252739431055,
                0.00029942545283913476, 0.0002879754278947881)),
            "pols_release": (0.05895867228897365, 0.0010764849499965024, (
                0.0010764849499965024, 0.001038014846561892, 0.0009983211739864979,
                0.0009626443920450994, 0.0009258328845498648)),
            "pols_transfer": (0.036697525951060087, 0.0006700343283647909, (
                0.0006700343283647909, 0.0006460894604713597, 0.0006213830089371581,
                0.0005991767824345025, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (3509242.9666685737, 70088.3984486645, (
                49045.2315272789, 53988.583027689594, 59317.01478623452, 64530.44353353697,
                70088.3984486645)),
            "claim_pp_early_release": (3509242.9666685737, 70088.3984486645, (
                49045.2315272789, 53988.583027689594, 59317.01478623452, 64530.44353353697,
                70088.3984486645)),
            "claim_pp_transfer": (3509242.9666685737, 70088.3984486645, (
                49045.2315272789, 53988.583027689594, 59317.01478623452, 64530.44353353697,
                70088.3984486645)),
            "mgmt_charge_exit_pp": (11474.849977276659, 451.47399588126774, (
                57.286270764383836, 126.26798569790415, 243.2042276399876,
                340.5728359397528, 0.0)),
        },
    },
    15: {"rows": 58, "months": (0, 14, 28, 42, 57),
        "result_cf": {
            "pols_if": (49.51538813940133, 0.9060640964708123, (
                0.9060640964708123, 0.8802277422600923, 0.8545402056767005,
                0.8289640368456379, 0.8016569904850722)),
            "av_pp": (1482332.8208441935, 27549.689194994924, (
                23550.857490210066, 24532.70863702763, 25555.63595067971,
                26543.104786518787, 27443.505053982393)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (640.5953108341173, 13.340340217716303, (
                8.799348107604528, 9.784428062124974, 10.876868779584582,
                12.051086883002027, 13.340340217716303)),
            "claims_early_release": (1011.3504801880941, 17.667421914463812, (
                17.109367967595954, 17.293506136339392, 17.467606048983637,
                17.578046908594267, 17.667421914463812)),
            "claims_transfer": (1052.83812631836, 18.392175363223792, (
                17.811228912597052, 18.00292080216582, 18.18416264602836,
                18.299134013501106, 18.392175363223792)),
            "claims_maturity": (21621.614566455366, 21621.614566455366, (
                0.0, 0.0, 0.0, 0.0, 21621.614566455366)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (129.07062268034844, 2.2651602411770306, (
                2.2651602411770306, 2.2468502862944457, 2.227156103466407,
                2.205936067375243, 2.1813760379041627)),
            "liability_cf": (24455.46910647629, 21673.195879988674, (
                45.98510522897456, 47.32770528692463, 48.755793578062985, 50.13420387247264,
                21673.195879988674)),
            "net_cf": (-24455.46910647629, 21673.195879988674, (
                -45.98510522897456, -47.32770528692463, -48.755793578062985,
                -50.13420387247264, -21673.195879988674)),
        },
        "result_pols": {
            "pols_if": (49.51538813940133, 0.9060640964708123, (
                0.9060640964708123, 0.8802277422600923, 0.8545402056767005,
                0.8289640368456379, 0.8016569904850722)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.025040699476770945, 0.0004982718053440229, (
                0.0003742867522213294, 0.0003999986141588021, 0.00042736032011757687,
                0.00045641567170417806, 0.00048610190977702586)),
            "pols_release": (0.03976755997447049, 0.0007277595670543899, (
                0.0007277595670543899, 0.0007069783174408855, 0.0006863153232842877,
                0.0006657404568503976, 0.0006437742511283212)),
            "pols_transfer": (0.04139890587087835, 0.0007576137392502173, (
                0.0007576137392502173, 0.0007359800006657783, 0.0007144693686167248,
                0.0006930504794681494, 0.0006701831754743318)),
            "pols_maturity": (0.7998569311486926, 0.7998569311486926, (
                0.0, 0.0, 0.0, 0.0, 0.7998569311486926)),
            "claim_pp_death": (1477445.8958662625, 27443.505053982393, (
                23509.6434896022, 24461.154903502967, 25451.283770547765,
                26403.753486389563, 27443.505053982393)),
            "claim_pp_early_release": (1477445.8958662625, 27443.505053982393, (
                23509.6434896022, 24461.154903502967, 25451.283770547765,
                26403.753486389563, 27443.505053982393)),
            "claim_pp_transfer": (1477445.8958662625, 27443.505053982393, (
                23509.6434896022, 24461.154903502967, 25451.283770547765,
                26403.753486389563, 27443.505053982393)),
            "mgmt_charge_exit_pp": (4886.9249779308875, 176.77717233455076, (
                41.21400060786762, 71.55373352466393, 104.35218013194216,
                139.35130012922363, 0.0)),
        },
    },
    16: {"rows": 223, "months": (0, 55, 111, 166, 222),
        "result_cf": {
            "pols_if": (167.59929619693685, 0.9879878617854676, (
                0.9879878617854676, 0.8627952146108236, 0.7460003021795116,
                0.639511203024815, 0.537169931483524)),
            "av_pp": (8365243.161939058, 71911.48231375782, (
                7499.176723737726, 21529.294003489864, 35803.11505360546, 53999.6032966168,
                71615.58832825864)),
            "premiums": (32629.10228402141, 2331.390933589012, (
                0.0, 2070.708515065977, 0.0, 0.0, 0.0)),
            "claims_death": (3745.858459384948, 42.77689524141933, (
                1.7372772835283474, 6.55097128547593, 13.170113620674638,
                26.480104068875043, 42.324135162897804)),
            "claims_early_release": (7673.841549001511, 52.16833752104265, (
                9.914822395359016, 24.927312966571176, 35.66999720021851, 46.24181868715245,
                51.61617634947885)),
            "claims_transfer": (4770.712962476096, 32.471031752866686, (
                6.109550022883857, 15.51545648784939, 22.202003490062758,
                28.782200741880597, 32.12735120281434)),
            "claims_maturity": (38171.12648417048, 38171.12648417048, (
                0.0, 0.0, 0.0, 0.0, 38171.12648417048)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (488.2479621986746, 2.469969654463669, (
                2.469969654463669, 2.34076807447088, 2.199611383394109, 2.046283306213415,
                1.8680375263963367)),
            "liability_cf": (22220.685133210296, 38299.06218441207, (
                20.231619356234887, -2021.3740062516094, 73.24172569435002,
                103.55040680412151, 38299.06218441207)),
            "net_cf": (-22220.685133210296, 38299.06218441207, (
                -20.231619356234887, 2021.3740062516094, -73.24172569435002,
                -103.55040680412151, -38299.06218441207)),
        },
        "result_pols": {
            "pols_if": (167.59929619693685, 0.9879878617854676, (
                0.9879878617854676, 0.8627952146108236, 0.7460003021795116,
                0.639511203024815, 0.537169931483524)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.08752571420478374, 0.0006127192685582084, (
                0.00023247606699230676, 0.00030445935267459225, 0.00036978965697347083,
                0.0004915227865510939, 0.0005909905392231095)),
            "pols_release": (0.22500386089673646, 0.001326765126819029, (
                0.001326765126819029, 0.001158508141616417, 0.0010015400328974376,
                0.0008583390577764151, 0.0007207394026128768)),
            "pols_transfer": (0.1400486934962904, 0.0008258157075478882, (
                0.0008258157075478882, 0.0007210878559664211, 0.000623386516713555,
                0.0005342542263023336, 0.00044860835402977866)),
            "pols_maturity": (0.5354095931876582, 0.5354095931876582, (
                0.0, 0.0, 0.0, 0.0, 0.5354095931876582)),
            "claim_pp_death": (8338233.108735198, 71615.58832825864, (
                7472.929605204644, 21516.735248654495, 35615.148699574034,
                53873.60422225803, 71615.58832825864)),
            "claim_pp_early_release": (8338233.108735198, 71615.58832825864, (
                7472.929605204644, 21516.735248654495, 35615.148699574034,
                53873.60422225803, 71615.58832825864)),
            "claim_pp_transfer": (8330784.014569573, 71615.58832825864, (
                7398.200309152598, 21516.735248654495, 35615.148699574034,
                53873.60422225803, 71615.58832825864)),
            "mgmt_charge_exit_pp": (27010.053203862244, 461.43201151327935, (
                26.24711853308204, 12.558754835369088, 187.9663540314287,
                125.99907435877255, 0.0)),
        },
    },
    17: {"rows": 241, "months": (0, 60, 120, 180, 240),
        "result_cf": {
            "pols_if": (165.0935872380407, 0.8988054720518982, (
                0.8988054720518982, 0.7825314659205259, 0.6784552045611889,
                0.5841801329720887, 0.49732256728815055)),
            "av_pp": (12933052.236011155, 95966.08810988106, (
                18437.567849618412, 32683.060802320622, 50236.8233800699, 71867.14404774057,
                95621.05767289377)),
            "premiums": (24961.65068570362, 1614.1639873151405, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2656.186975985348, 28.835696999805577, (
                1.6438978403739597, 3.8556849254274153, 8.033696762871914,
                15.772552393723656, 28.835696999805577)),
            "claims_early_release": (11020.649741807869, 63.83706741344141, (
                22.257218908436997, 34.34817724731652, 45.77049523966617,
                56.371374252638674, 63.83706741344141)),
            "claims_transfer": (6859.421970472142, 39.73397546271508, (
                13.714980144780332, 21.379265797013968, 28.488835851289167,
                35.08711931967998, 39.73397546271508)),
            "claims_maturity": (47208.7036846462, 47208.7036846462, (
                0.0, 0.0, 0.0, 0.0, 47208.7036846462)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (487.362964760364, 2.2470136801297453, (
                2.2470136801297453, 2.1388518731295263, 2.027397782074476,
                1.908549647891685, 1.7763712498029525)),
            "liability_cf": (43270.67465196831, 47342.88679577197, (
                39.86311057372104, 61.72197984288743, 84.32042563590173, 109.13959561393399,
                47342.88679577197)),
            "net_cf": (-43270.67465196831, 47342.88679577197, (
                -39.86311057372104, -61.72197984288743, -84.32042563590173,
                -109.13959561393399, -47342.88679577197)),
        },
        "result_pols": {
            "pols_if": (165.0935872380407, 0.8988054720518982, (
                0.8988054720518982, 0.7825314659205259, 0.6784552045611889,
                0.5841801329720887, 0.49732256728815055)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04317901395966254, 0.0003109544682337144, (
                8.916023272603074e-05, 0.00011797196562304981, 0.00015991649595541635,
                0.0002194681951358206, 0.0003015622050369747)),
            "pols_release": (0.22169772897737325, 0.001207166752685205, (
                0.001207166752685205, 0.0010509473838777568, 0.0009110945350462659,
                0.0007843831141417249, 0.0006676046988710276)),
            "pols_transfer": (0.13799086455954296, 0.0007513743358533391, (
                0.0007513743358533391, 0.000654139033254069, 0.0005670907102496321,
                0.0004882219793842369, 0.0004155358289242045)),
            "pols_maturity": (0.49593786455531835, 0.49593786455531835, (
                0.0, 0.0, 0.0, 0.0, 0.49593786455531835)),
            "claim_pp_death": (12891407.05029913, 95621.05767289377, (
                18437.567849618412, 32683.060802320622, 50236.8233800699, 71867.14404774057,
                95621.05767289377)),
            "claim_pp_early_release": (12891407.05029913, 95621.05767289377, (
                18437.567849618412, 32683.060802320622, 50236.8233800699, 71867.14404774057,
                95621.05767289377)),
            "claim_pp_transfer": (12891222.674620636, 95621.05767289377, (
                18253.192171122228, 32683.060802320622, 50236.8233800699, 71867.14404774057,
                95621.05767289377)),
            "mgmt_charge_exit_pp": (41645.18571202428, 615.7823987050701, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 239, "months": (0, 59, 119, 178, 238),
        "result_cf": {
            "pols_if": (163.29802399525815, 0.8947072529866529, (
                0.8947072529866529, 0.780708407537771, 0.6768171028199377,
                0.5841801329720887, 0.49732256728815055)),
            "av_pp": (12894339.83329099, 95966.08810988106, (
                20357.437057503113, 34578.36572489808, 52203.64450425789, 71867.14404774057,
                95621.05767289377)),
            "premiums": (23347.48669838848, 1570.4255971221633, (
                0.0, 1405.275133567988, 1218.2707850758877, 0.0, 0.0)),
            "claims_death": (2652.5886089745322, 28.835696999805577, (
                1.9568018407014032, 4.439072677841364, 9.124741344675956,
                15.772552393723656, 28.835696999805577)),
            "claims_early_release": (10973.987625371701, 63.83706741344141, (
                24.434024914091477, 36.23373363176035, 47.41886325221661,
                56.371374252638674, 63.83706741344141)),
            "claims_transfer": (6830.516699813914, 39.73397546271508, (
                15.208420213041567, 22.552888805537098, 29.51482618602708,
                35.08711931967998, 39.73397546271508)),
            "claims_maturity": (47208.7036846462, 47208.7036846462, (
                0.0, 0.0, 0.0, 0.0, 47208.7036846462)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (481.4371245448392, 2.236768132466632, (
                2.236768132466632, 2.1306990236252816, 2.019498175194197,
                1.9028833476834333, 1.7710973745365635)),
            "liability_cf": (44799.74704496271, 47342.8815218967, (
                43.836015100301076, -1339.918739429224, -1130.1928561177738,
                109.13392931372573, 47342.8815218967)),
            "net_cf": (-44799.74704496271, 47342.8815218967, (
                -43.836015100301076, 1339.918739429224, 1130.1928561177738,
                -109.13392931372573, -47342.8815218967)),
        },
        "result_pols": {
            "pols_if": (163.29802399525815, 0.8947072529866529, (
                0.8947072529866529, 0.780708407537771, 0.6768171028199377,
                0.5841801329720887, 0.49732256728815055)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04299339869016829, 0.0003109544682337144, (
                9.62344836034185e-05, 0.00012845209873827736, 0.00017489329153014702,
                0.0002194681951358206, 0.0003015622050369747)),
            "pols_release": (0.21928615576795696, 0.0012016524724434091, (
                0.0012016524724434091, 0.0010484845524959096, 0.0009088740997175752,
                0.0007843831141417249, 0.0006676046988710276)),
            "pols_transfer": (0.13648983397320819, 0.0007479420936671023, (
                0.0007479420936671023, 0.0006526060981481792, 0.0005657086492239377,
                0.0004882219793842369, 0.0004155358289242045)),
            "pols_maturity": (0.49593786455531835, 0.49593786455531835, (
                0.0, 0.0, 0.0, 0.0, 0.49593786455531835)),
            "claim_pp_death": (12852706.474565972, 95621.05767289377, (
                20333.68671426936, 34558.19501155856, 52173.19237829708, 71867.14404774057,
                95621.05767289377)),
            "claim_pp_early_release": (12852706.474565972, 95621.05767289377, (
                20333.68671426936, 34558.19501155856, 52173.19237829708, 71867.14404774057,
                95621.05767289377)),
            "claim_pp_transfer": (12852706.474565972, 95621.05767289377, (
                20333.68671426936, 34558.19501155856, 52173.19237829708, 71867.14404774057,
                95621.05767289377)),
            "mgmt_charge_exit_pp": (41633.35872501646, 615.7823987050701, (
                23.750343233753632, 20.17071333952388, 30.452125960817103, 0.0, 0.0)),
        },
    },
    19: {"rows": 19, "months": (0, 4, 9, 13, 18),
        "result_cf": {
            "pols_if": (13.41303185945065, 0.7225856127169829, (
                0.7225856127169829, 0.7151115097367357, 0.7058775025984201,
                0.6985762208499185, 0.6895557286299564)),
            "av_pp": (1285591.9540526993, 70359.58377370407, (
                64258.761797210725, 65076.44088453235, 68602.47583363423, 69475.27846773187,
                70088.3984486645)),
            "premiums": (2128.6701307922017, 2128.6701307922017, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (377.4909117313107, 20.18901902106997, (
                19.323466007100148, 19.321588117577313, 20.188056442544518,
                20.186134209341677, 20.183736533714566)),
            "claims_early_release": (1213.62264223198, 64.9071271571764, (
                62.124398611505896, 62.118361249615326, 64.90403249434584,
                64.89785256877381, 64.89014410920733)),
            "claims_transfer": (755.3926619957388, 40.40001056307204, (
                38.66796251899494, 38.66420469616663, 40.39808435840824, 40.394237799958894,
                40.3894398392179)),
            "claims_maturity": (24102.19667014671, 24102.19667014671, (
                0.0, 0.0, 0.0, 0.0, 24102.19667014671)),
            "annuity_conversion": (24102.19667014671, 24102.19667014671, (
                0.0, 0.0, 0.0, 0.0, 24102.19667014671)),
            "expenses": (33.98144550832757, 1.8064640317924572, (
                1.8064640317924572, 1.798441722929708, 1.7884639176317694,
                1.7805215453040524, 1.7706431616559646)),
            "liability_cf": (48456.21087096858, 48331.62730393722, (
                121.92229116939345, 121.90259578628897, 127.27863721293038,
                127.25874612337844, 48331.62730393722)),
            "net_cf": (-48456.21087096858, 48331.62730393722, (
                -121.92229116939345, -121.90259578628897, -127.27863721293038,
                -127.25874612337844, -48331.62730393722)),
        },
        "result_pols": {
            "pols_if": (13.41303185945065, 0.7225856127169829, (
                0.7225856127169829, 0.7151115097367357, 0.7058775025984201,
                0.6985762208499185, 0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.005601611920136142, 0.000301769519667726, (
                0.000301769519667726, 0.00029864815048101387, 0.0002947918020432693,
                0.00029174260725246874, 0.0002879754278947881)),
            "pols_release": (0.018009024450667068, 0.0009701805008352049, (
                0.0009701805008352049, 0.0009601453868707781, 0.0009477473353285095,
                0.0009379442600128173, 0.0009258328845498648)),
            "pols_transfer": (0.011209320299691149, 0.0006038674672338382, (
                0.0006038674672338382, 0.0005976213317488595, 0.0005899044378543531,
                0.0005838027297114936, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (1280982.4286275832, 70088.3984486645, (
                64033.85613092049, 64696.82831270591, 68482.42150092537, 69191.58774732196,
                70088.3984486645)),
            "claim_pp_early_release": (1280982.4286275832, 70088.3984486645, (
                64033.85613092049, 64696.82831270591, 68482.42150092537, 69191.58774732196,
                70088.3984486645)),
            "claim_pp_transfer": (1280982.4286275832, 70088.3984486645, (
                64033.85613092049, 64696.82831270591, 68482.42150092537, 69191.58774732196,
                70088.3984486645)),
            "mgmt_charge_exit_pp": (4609.525425116409, 451.47399588126774, (
                224.90566629023755, 379.61257182643874, 120.05433270885992,
                283.69072040990517, 0.0)),
        },
    },
    20: {"rows": 5, "months": (0, 1, 2, 3, 4),
        "result_cf": {
            "pols_if": (4.341321051821303, 0.8739735981694365, (
                0.8739735981694365, 0.8711095339240973, 0.8682548553902013,
                0.8654095318102056, 0.8625735325273614)),
            "av_pp": (425146.88407623844, 85418.17075604851, (
                84611.67875874575, 84879.62971204934, 85148.45938138799, 85418.17075604851,
                85088.94546800683)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (404.3172515862217, 80.97780633620695, (
                80.97780633620695, 80.92058708411929, 80.86340909879353, 80.80627233191791,
                80.74917673518402)),
            "claims_early_release": (493.08297685679554, 98.75605765260077, (
                98.75605765260077, 98.68627621477636, 98.6165451036143, 98.54686426019622,
                98.4772336256079)),
            "claims_transfer": (306.9086300067903, 61.46853122417542, (
                61.46853122417542, 61.42509730638107, 61.38169471330834, 61.33832340828483,
                61.29498335464064)),
            "claims_maturity": (73154.95087765122, 73154.95087765122, (
                0.0, 0.0, 0.0, 0.0, 73154.95087765122)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (10.885538809115047, 2.1849339954235916, (
                2.1849339954235916, 2.1810138515244555, 2.177100741031465,
                2.1731946513254905, 2.1692955698100436)),
            "liability_cf": (74370.14527491014, 73397.64156693647, (
                243.38732920840675, 243.21297445680116, 243.03874965674763,
                242.86465465172446, 73397.64156693647)),
            "net_cf": (-74370.14527491014, 73397.64156693647, (
                -243.38732920840675, -243.21297445680116, -243.03874965674763,
                -242.86465465172446, -73397.64156693647)),
        },
        "result_pols": {
            "pols_if": (4.341321051821303, 0.8739735981694365, (
                0.8739735981694365, 0.8711095339240973, 0.8682548553902013,
                0.8654095318102056, 0.8625735325273614)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0047762905534767496, 0.0009615395385636154, (
                0.0009615395385636154, 0.000958388515445013, 0.0009552478184194059,
                0.0009521174136475644, 0.0009489972674011508)),
            "pols_release": (0.0058249000140402725, 0.0011726404851150655, (
                0.0011726404851150655, 0.0011687976714498817, 0.00116496745091708,
                0.0011611497822482048, 0.0011573446243100406)),
            "pols_transfer": (0.0036255806165355264, 0.0007298842216604964, (
                0.0007298842216604964, 0.0007274923470010404, 0.0007251083106592473,
                0.000722732086948477, 0.0007203636502662659)),
            "pols_maturity": (0.8597468269853838, 0.8597468269853838, (
                0.0, 0.0, 0.0, 0.0, 0.8597468269853838)),
            "claim_pp_death": (423261.6122439666, 85088.94546800683, (
                84216.8242578716, 84434.01165606108, 84651.76003499657, 84870.07082703053,
                85088.94546800683)),
            "claim_pp_early_release": (423261.6122439666, 85088.94546800683, (
                84216.8242578716, 84434.01165606108, 84651.76003499657, 84870.07082703053,
                85088.94546800683)),
            "claim_pp_transfer": (423261.6122439666, 85088.94546800683, (
                84216.8242578716, 84434.01165606108, 84651.76003499657, 84870.07082703053,
                85088.94546800683)),
            "mgmt_charge_exit_pp": (1885.2718322718138, 548.0999290179778, (
                394.85450087414677, 445.618055988259, 496.69934639143, 548.0999290179778,
                0.0)),
        },
    },
    21: {"rows": 13, "months": (0, 3, 6, 9, 12),
        "result_cf": {
            "pols_if": (11.121875447543564, 0.8765150577633568, (
                0.8765150577633568, 0.8659857595046296, 0.8554402453849652,
                0.845023148929018, 0.8347329063347612)),
            "av_pp": (639804.942671761, 50050.55964711617, (
                47309.03053726288, 48902.46209860198, 49329.82325090803, 49760.98722618019,
                49844.61674071583)),
            "premiums": (1047.7058716379622, 1047.7058716379622, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1030.1550988714828, 80.63290812290624, (
                71.90902522680094, 80.34827677142685, 79.92309864038208, 79.50003402329826,
                79.07907265778852)),
            "claims_early_release": (731.5293535269354, 56.8767768510552, (
                55.602497261094896, 56.67600381384524, 56.37609200061234,
                56.077671016182805, 55.78073362168232)),
            "claims_transfer": (455.3243211353232, 35.401696026567464, (
                34.60854878450822, 35.276729275159404, 35.09005577791374, 34.90431021419466,
                34.71948807832442)),
            "claims_maturity": (41250.89437149978, 41250.89437149978, (
                0.0, 0.0, 0.0, 0.0, 41250.89437149978)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (28.05186750155911, 2.191287644408392, (
                2.191287644408392, 2.1746416598196636, 2.15776217651808, 2.1410137111040832,
                2.124395246621967)),
            "liability_cf": (42448.249140897125, 41422.5980611042, (
                164.31135891681245, 174.47565152025115, 173.54700859542623,
                172.6230289647798, 41422.5980611042)),
            "net_cf": (-42448.249140897125, 41422.5980611042, (
                -164.31135891681245, -174.47565152025115, -173.54700859542623,
                -172.6230289647798, -41422.5980611042)),
        },
        "result_pols": {
            "pols_if": (11.121875447543564, 0.8765150577633568, (
                0.8765150577633568, 0.8659857595046296, 0.8554402453849652,
                0.845023148929018, 0.8347329063347612)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.02099254345062901, 0.0016594107691460787, (
                0.0015199851785202385, 0.0016459116637410967, 0.0016258686266597123,
                0.001606069663026676, 0.0015865118006453116)),
            "pols_release": (0.01491084182076009, 0.001175304093735332, (
                0.001175304093735332, 0.0011609918654113059, 0.001146853923793751,
                0.0011328881465118266, 0.0011190924370397966)),
            "pols_transfer": (0.009280924814377646, 0.0007315421261327445, (
                0.0007315421261327445, 0.0007226337950942812, 0.000713833944974491,
                0.0007051412547504272, 0.0006965544194858585)),
            "pols_maturity": (0.8313307476775902, 0.8313307476775902, (
                0.0, 0.0, 0.0, 0.0, 0.8313307476775902)),
            "claim_pp_death": (637896.4815684325, 49844.61674071583, (
                47309.03053726288, 48816.88278992943, 49157.16886952986, 49499.74204324274,
                49844.61674071583)),
            "claim_pp_early_release": (637896.4815684325, 49844.61674071583, (
                47309.03053726288, 48816.88278992943, 49157.16886952986, 49499.74204324274,
                49844.61674071583)),
            "claim_pp_transfer": (637896.4815684325, 49844.61674071583, (
                47309.03053726288, 48816.88278992943, 49157.16886952986, 49499.74204324274,
                49844.61674071583)),
            "mgmt_charge_exit_pp": (1908.4611033285362, 321.1577577356621, (
                0.0, 85.57930867255345, 172.65438137817813, 261.245182937446, 0.0)),
        },
    },
    22: {"rows": 11, "months": (0, 2, 5, 7, 10),
        "result_cf": {
            "pols_if": (9.37227216341524, 0.8695297411953298, (
                0.8695297411953298, 0.862456222180383, 0.8519536888895373,
                0.845023148929018, 0.8347329063347612)),
            "av_pp": (543876.2617503459, 50050.55964711617, (
                48760.847512680586, 49044.49540496766, 49473.12033629412, 49760.98722618019,
                49844.61674071583)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (877.6131655217756, 80.49047426557296, (
                80.49047426557296, 80.20631525739566, 79.7818427742454, 79.50003402329826,
                79.07907265778852)),
            "claims_early_release": (619.0500794147853, 56.77630696961136, (
                56.77630696961136, 56.57586711354563, 56.276453049665506,
                56.077671016182805, 55.78073362168232)),
            "claims_transfer": (385.3140763242475, 35.33916076350194, (
                35.33916076350194, 35.21440139335285, 35.02803770922003, 34.90431021419466,
                34.71948807832442)),
            "claims_maturity": (41250.89437149978, 41250.89437149978, (
                0.0, 0.0, 0.0, 0.0, 41250.89437149978)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (23.60432427083486, 2.1738243529883245, (
                2.1738243529883245, 2.1625609908881827, 2.1457752772651943,
                2.134657247466629, 2.118088121606047)),
            "liability_cf": (43156.476017031426, 41422.591753979184, (
                174.7797663516746, 174.15914475518233, 173.2321088103961,
                172.61667250114235, 41422.591753979184)),
            "net_cf": (-43156.476017031426, 41422.591753979184, (
                -174.7797663516746, -174.15914475518233, -173.2321088103961,
                -172.61667250114235, -41422.591753979184)),
        },
        "result_pols": {
            "pols_if": (9.37227216341524, 0.8695297411953298, (
                0.8695297411953298, 0.862456222180383, 0.8519536888895373,
                0.845023148929018, 0.8347329063347612)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.017813147502962694, 0.0016526474336273648, (
                0.0016526474336273648, 0.0016392033471367795, 0.0016192420003680748,
                0.001606069663026676, 0.0015865118006453116)),
            "pols_release": (0.012565023873337428, 0.0011657431374373299, (
                0.0011657431374373299, 0.0011562599583595549, 0.0011421796393900393,
                0.0011328881465118266, 0.0011190924370397966)),
            "pols_transfer": (0.007820822141439653, 0.000725591119635461, (
                0.000725591119635461, 0.000719688523854479, 0.0007109245396817955,
                0.0007051412547504272, 0.0006965544194858585)),
            "pols_maturity": (0.8313307476775902, 0.8313307476775902, (
                0.0, 0.0, 0.0, 0.0, 0.8313307476775902)),
            "claim_pp_death": (541996.1621097416, 49844.61674071583, (
                48703.95985724912, 48930.05824902274, 49271.105094920924, 49499.74204324274,
                49844.61674071583)),
            "claim_pp_early_release": (541996.1621097416, 49844.61674071583, (
                48703.95985724912, 48930.05824902274, 49271.105094920924, 49499.74204324274,
                49844.61674071583)),
            "claim_pp_transfer": (541996.1621097416, 49844.61674071583, (
                48703.95985724912, 48930.05824902274, 49271.105094920924, 49499.74204324274,
                49844.61674071583)),
            "mgmt_charge_exit_pp": (1880.0996406044476, 321.1577577356621, (
                56.887655431460686, 114.43715594492454, 202.01524137320104,
                261.245182937446, 0.0)),
        },
    },
    23: {"rows": 119, "months": (0, 29, 59, 88, 118),
        "result_cf": {
            "pols_if": (96.03963042478625, 0.9370825744794483, (
                0.9370825744794483, 0.8690408313461806, 0.8038474092958261,
                0.7454798967294631, 0.6895557286299564)),
            "av_pp": (5724700.898613606, 70359.58377370407, (
                27393.96102468821, 36291.874122071735, 48934.96917305798, 59356.8294287247,
                70088.3984486645)),
            "premiums": (21774.337237030304, 2732.004284158487, (
                0.0, 0.0, 2411.5422278874785, 0.0, 0.0)),
            "claims_death": (1876.7993308315006, 20.18901902106997, (
                10.869710842622464, 13.117728549928923, 16.418201618016077,
                18.414926751515907, 20.183736533714566)),
            "claims_early_release": (6032.378554375881, 64.9071271571764, (
                34.426189453881705, 42.173127585593605, 52.784055480881484,
                59.203470510544236, 64.89014410920733)),
            "claims_transfer": (3752.3566362311085, 40.40001056307204, (
                21.213544547627876, 26.24973365112783, 32.85427182481018,
                36.849895208034354, 40.3894398392179)),
            "claims_maturity": (47987.47357026209, 47987.47357026209, (
                0.0, 0.0, 0.0, 0.0, 47987.47357026209)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (261.25885702414666, 2.342706436198621, (
                2.342706436198621, 2.2683182527876817, 2.1938496801028298,
                2.124188159624691, 2.0544513578479076)),
            "liability_cf": (38135.92971169442, 48114.991342102076, (
                68.85215128033067, 83.80890803943804, -2307.291849283668,
                116.59248062971919, 48114.991342102076)),
            "net_cf": (-38135.92971169442, 48114.991342102076, (
                -68.85215128033067, -83.80890803943804, 2307.291849283668,
                -116.59248062971919, -48114.991342102076)),
        },
        "result_pols": {
            "pols_if": (96.03963042478625, 0.9370825744794483, (
                0.9370825744794483, 0.8690408313461806, 0.8038474092958261,
                0.7454798967294631, 0.6895557286299564)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04010851120240209, 0.00039134872520692936, (
                0.00039134872520692936, 0.00036293282018292055, 0.00033570644408105325,
                0.0003113307356233067, 0.0002879754278947881)),
            "pols_release": (0.1289477331207832, 0.0012581751219955433, (
                0.0012581751219955433, 0.0011668187882006862, 0.001079286756365523,
                0.0010009195406646503, 0.0009258328845498648)),
            "pols_transfer": (0.08026067410977458, 0.0007831233709624197, (
                0.0007831233709624197, 0.0007262606347427394, 0.0006717782509794833,
                0.0006230003050006533, 0.0005762642710234093)),
            "pols_maturity": (0.6877656560464883, 0.6877656560464883, (
                0.0, 0.0, 0.0, 0.0, 0.6877656560464883)),
            "claim_pp_death": (5707355.472194085, 70088.3984486645, (
                27775.0, 36143.682302739944, 48906.423774373696, 59149.08052572416,
                70088.3984486645)),
            "claim_pp_early_release": (5706176.627834466, 70088.3984486645, (
                27362.00140349274, 36143.682302739944, 48906.423774373696,
                59149.08052572416, 70088.3984486645)),
            "claim_pp_transfer": (5703117.755370875, 70088.3984486645, (
                27088.381389457812, 36143.682302739944, 48906.423774373696,
                59149.08052572416, 70088.3984486645)),
            "mgmt_charge_exit_pp": (18524.27077914053, 451.47399588126774, (
                31.95962119546958, 148.19181933179294, 28.545398684283818,
                207.74890300053647, 0.0)),
        },
    },
    24: {"rows": 92, "months": (0, 22, 45, 68, 91),
        "result_cf": {
            "pols_if": (62.32655390600148, 0.7712335635442555, (
                0.7712335635442555, 0.7249756741033478, 0.6778032838194643,
                0.6316913029376471, 0.5864248091017629)),
            "av_pp": (4491443.738132018, 55186.02616432026, (
                42417.50336641668, 45480.36912234732, 48641.03261379646, 51842.39221896379,
                54973.32391774762)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (2504.1959614852863, 35.74457065072132, (
                19.23945988200679, 23.150382405286322, 27.66944655324016, 32.90310090780894,
                35.46771140955793)),
            "claims_early_release": (4045.6642300015883, 44.3144374697496, (
                43.78757410372488, 44.18000972854888, 44.195602670528906,
                43.918180539385425, 43.25446083616613)),
            "claims_transfer": (2518.1345221290653, 27.582544788019256, (
                27.25461029938982, 27.49887320367494, 27.50857868669804, 27.335903396332995,
                26.922785697315962)),
            "claims_maturity": (31987.48168409353, 31987.48168409353, (
                0.0, 0.0, 0.0, 0.0, 31987.48168409353)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (166.32706958944658, 1.9280839088606387, (
                1.9280839088606387, 1.8726978108283905, 1.8117482260220719,
                1.747225589359566, 1.678441955805479)),
            "liability_cf": (41221.803467298916, 32094.805083992378, (
                92.20972819398213, 96.70196314833854, 101.18537613648918,
                105.90441043288693, 32094.805083992378)),
            "net_cf": (-41221.803467298916, 32094.805083992378, (
                -92.20972819398213, -96.70196314833854, -101.18537613648918,
                -105.90441043288693, -32094.805083992378)),
        },
        "result_pols": {
            "pols_if": (62.32655390600148, 0.7712335635442555, (
                0.7712335635442555, 0.7249756741033478, 0.6778032838194643,
                0.6316913029376471, 0.5864248091017629)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.05101559704496515, 0.0006689015133533024, (
                0.0004549003969994871, 0.0005099115738142858, 0.0005695143336973932,
                0.0006350460342766475, 0.0006451804053658017)),
            "pols_release": (0.08364926547285392, 0.0010353193366960175, (
                0.0010353193366960175, 0.0009731112815946679, 0.000909668690294549,
                0.0008476424900597547, 0.0007868263687472214)),
            "pols_transfer": (0.052065641428144335, 0.0006444116997719762, (
                0.0006444116997719762, 0.0006056916671149026, 0.0005662032246135605,
                0.0005275963835095809, 0.0004897427293572145)),
            "pols_maturity": (0.5845030595982926, 0.5845030595982926, (
                0.0, 0.0, 0.0, 0.0, 0.5845030595982926)),
            "claim_pp_death": (4476670.704180715, 54973.32391774762, (
                42293.78564826463, 45400.77847638322, 48584.28474241369, 51812.15082350273,
                54973.32391774762)),
            "claim_pp_early_release": (4476670.704180715, 54973.32391774762, (
                42293.78564826463, 45400.77847638322, 48584.28474241369, 51812.15082350273,
                54973.32391774762)),
            "claim_pp_transfer": (4476670.704180715, 54973.32391774762, (
                42293.78564826463, 45400.77847638322, 48584.28474241369, 51812.15082350273,
                54973.32391774762)),
            "mgmt_charge_exit_pp": (14773.03395130254, 354.1103345543883, (
                123.71771815204865, 79.59064596410781, 56.74787138276253, 30.24139546106221,
                0.0)),
        },
    },
    25: {"rows": 243, "months": (0, 60, 121, 181, 242),
        "result_cf": {
            "pols_if": (172.5752138546179, 1.0, (
                0.0, 0.8957824206171865, 0.7661813333949233, 0.6489308810959621,
                0.537169931483524)),
            "av_pp": (8402328.052239388, 71911.48231375782, (
                0.0, 16068.701625940113, 32556.854599919374, 51231.264036422814,
                71615.58832825864)),
            "premiums": (35029.102284021414, 2400.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (3754.5272353162336, 42.77689524141933, (
                0.0, 4.281217454330164, 11.272827116307603, 23.233211508345846,
                42.324135162897804)),
            "claims_early_release": (7723.315156098529, 52.16833752104265, (
                0.0, 19.21574432912712, 33.275559674781064, 44.338080144618615,
                51.61617634947885)),
            "claims_transfer": (4801.198781113978, 32.471031752866686, (
                0.0, 11.840812323648072, 20.711638632501916, 27.597260649840322,
                32.12735120281434)),
            "claims_maturity": (38171.12648417048, 38171.12648417048, (
                0.0, 0.0, 0.0, 0.0, 38171.12648417048)),
            "annuity_conversion": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (515.7412418024919, 2.5563759974098996, (
                0.0, 2.4483947185430557, 2.2929522133190856, 2.1232482194283717,
                1.9244142304508713)),
            "liability_cf": (19936.8066144803, 38299.11856111613, (
                0.0, 37.78616882564841, 67.55297763690966, 97.29180052223316,
                38299.11856111613)),
            "net_cf": (-19936.8066144803, 38299.11856111613, (
                -0.0, -37.78616882564841, -67.55297763690966, -97.29180052223316,
                -38299.11856111613)),
        },
        "result_pols": {
            "pols_if": (172.5752138546179, 1.0, (
                0.0, 0.8957824206171865, 0.7661813333949233, 0.6489308810959621,
                0.537169931483524)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.0886965603370882, 0.0006127192685582084, (
                0.0, 0.0002679953774837781, 0.00034848662041254416, 0.000456425475634873,
                0.0005909905392231095)),
            "pols_release": (0.23168600171798454, 0.00134289618135726, (
                0.0, 0.0012028659394321545, 0.001028676055594355, 0.0008710388278209025,
                0.0007207394026128768)),
            "pols_transfer": (0.14420784475727036, 0.0008358561268713302, (
                0.0, 0.0007486973894460163, 0.0006402767358868745, 0.0005421589182278204,
                0.00044860835402977866)),
            "pols_maturity": (0.5354095931876582, 0.5354095931876582, (
                0.0, 0.0, 0.0, 0.0, 0.5354095931876582)),
            "claim_pp_death": (8375252.941349512, 71615.58832825864, (
                0.0, 15974.96753312213, 32347.94811623656, 50902.5300921891,
                71615.58832825864)),
            "claim_pp_early_release": (8375252.941349512, 71615.58832825864, (
                0.0, 15974.96753312213, 32347.94811623656, 50902.5300921891,
                71615.58832825864)),
            "claim_pp_transfer": (8367433.648857744, 71615.58832825864, (
                0.0, 15815.217857790909, 32347.94811623656, 50902.5300921891,
                71615.58832825864)),
            "mgmt_charge_exit_pp": (27075.110889877324, 461.43201151327935, (
                0.0, 93.734092817984, 208.90648368281597, 328.73394423371303, 0.0)),
        },
    },
}
# END generated fingerprint: PER_FR_SEC
