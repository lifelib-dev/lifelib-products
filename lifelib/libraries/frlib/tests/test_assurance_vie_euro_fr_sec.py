"""In-force tests for Euro_FR_SEC: the splice, future business, counts, regeneration.

``Euro_FR_SEC`` is ``Euro_FR_S`` taught to run in force at a valuation date
(FRLIB-SEC-PLAN.md §6.5, milestone M11, after USLIB-SEC-PLAN.md's Phase 1 and uklib's), and
represented so that it compiles under modelx-cython (milestone M12, the C step, after their
Phase 2).  ``Euro_FR_S`` opens every point at a valuation date already, with its account and
its PPB, and restarts the rest.  Here a contract in force brings the state it has: beside
its count and its account, the floor of its guarantee, the levies withheld and the
participation credited since issue, and its PPB vintage by vintage, each with the years left
before art. A132-16 has it out.  All of it is measured at one instant, the 31 December of
the valuation date, after that day's revalorisation and levy.  ``t`` counts months from
there and ``y = t // 12`` the insurer's financial years, on which the fund declares its
rate; the policy clock, ``duration_mth(t) = duration_mth_init() + t``, runs from the
contract's own issue, so that its anniversary, which moves its mortality and its surrender
rate, may fall in any month.  A contract may also be issued at the valuation date, or on a
1 January of the ten years after it, as in ``basiclife/BasicTerm_SE``.

The worked example is not restated here.  On the twins of S's eleven points the model is
``Euro_FR_S``: ``test_model_conventions_fr.py`` asserts it cell by cell on the one issued
at the valuation date (T1), and this module on all eleven, bit for bit, so every golden of
``test_assurance_vie_euro_fr.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at year ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  its three reports, to the end of its frame, or to the close that finds its account empty,
  from where S's numbers follow the sign of a rounding.  The years straddle the product's
  events: the surrender table's step at eight years, the dotations, each forced release, the
  start of the withdrawals, a PPB spent, the dynamic surrenders, an account nearly drawn out
  and a floor below 0.  Five variants of S's points, in a copy of S's table, add a
  guaranteed rate the insurer tops up, a withdrawal the balance caps, new business that
  draws, an account its fixed charge outweighs, and one on the `garantie nette` that bears
  its management charge as far as it goes.  T2 and T3 set ``depletion_threshold`` to 0,
  at which an emptied account is credited by S's rule; the twins, the mid-year rows and the
  committed ones are compared at the half a cent the model ships.  The comparison itself is
  held: it sees an error that an absolute floor would pass, balances read a unit in the last
  place off part no row from S, the one floor it has passes the dust of an emptied PPB
  alone, and it leaves out no cell that agrees.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, to the end of its frame whatever its account does, with zeros
  before issue and no rate evaluated there.
* The two dates: a contract valued 1, 6 or 11 months into its policy year has the account,
  the PPB and the rate of the same contract valued on its anniversary, bit for bit, and
  decrements each month at S's rates of the policy year the month falls in.
* The opening state is all a year reads of the years before: every read that crosses a
  31 December is found, and none is of the rate last declared.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, year or age, the vintages carried before the valuation date among them,
  which this model names by their age; none on the books reads a month or a year before
  issue, and none reads beyond ``t + 1`` but the dynamic surrenders, which read the rate
  their year will declare; on the committed points no recursion runs backward over the
  frame; the policy clock is a closed form; each chain, called cold, runs one cell a month
  back to ``t_entry()``; and no cell a chain recurses through builds text, whose code a
  compiled frame would hold at every level of the chain.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` holds the cells it names, the annual frame is the monthly one by financial
  year, multiplying ``policy_count`` by 2.5 multiplies every flow and every counted cell by
  2.5 and moves no per-policy value, a point restated a year on continues its own flows,
  and the checks close on ten million policies.
* T5, validation: each malformed row of the table and each malformed vintage is refused as
  it is read, naming its point or its line, on an extract's labels too; each assumption
  table, malformed or holding a value that is not a number in its range, is refused before a
  value of it is read, naming its lines, whichever cell of ``Data`` is asked first; the
  future horizon is a Reference that bounds future business; a point the contract does not
  issue, one the frame cannot carry and any point under a Reference off its domain are
  refused by the frame.  Each rule is asked at the next value past what it accepts.  The
  edges of the interface, of each table's rules and of each bound are accepted, and so is
  every state ``Euro_FR_S`` reaches, on the shipped inputs and the splice's, as an
  administration holds it, with every credit, levy and charge rounded to the cent since
  issue, and, in the full grid, exactly.
* T6, regeneration: the committed ``model_point_table_sec.csv``, ``ppb_vintages_sec.csv``
  and ``fin_rate_table_sec.csv`` are what the generator makes of ``Euro_FR_S`` and its
  inputs as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each history column and the vintages read rather than
  recomputed, and the product written out month by month in this module, with every
  assumption and every term of the contract changed at the valuation date in turn, which the
  model must agree with (FRLIB-SEC-PLAN.md H3, K14); expense inflation on the valuation
  clock; the two caps and a NaN that reaches a bound; the checks, which close on a contract
  of any size, hold each residual to the tolerance they state, and fail where a number they
  read is not one or is infinite and where what they guard is broken; an account its
  withdrawals have emptied, which is credited nothing up to the threshold, so that a cent on
  the opening balance moves its flows by cents; the values off the books; the block; an
  in-force extract, and a table without the column a label alone reads; the runner, and what
  stops it; the cells' defaulted parameters; the docstrings; the shared input tables; the
  columns the page names; and what the default grid reaches.
* The C step's representation, in modelx: the claims' total, a code of its own, is S's total
  to the last bit; the three sums S takes with ``sum`` over three terms or more, the year's
  mean account, the PPB's ledger and what the older vintages give of a release, are S's bits
  too, written out as ``sum`` compensates from Python 3.12: Python 3.11's ``sum`` adds left
  to right, and there S's sums part from these, so their bits skip, naming 3.11, and the
  rest is held; each decode is S's reading of its text, on every value a column can hold and
  whatever the order of a file's keys; each array holds NaN where no file does, no reader
  reads one there, and each is held from its first key; each ``Data`` vector is the int64 or
  float64 its docstring states, of the shape and from the source it states, and each code
  the value the *Codes* table states; each parameterless cell returns a Python number, and a
  float Reference set to an int leaves every cell its type; the spec's sizes and the
  sample's recursion limit are what their comments derive; the runner rebuilds exactly when
  a source is newer, stops where its build fails or its package is not compiled, and
  collects each point it releases, in both its passes; a power past the largest float raises
  Python's own error; and a cash flow that is not a finite number is refused in the month it
  is met.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module before its C step changed anything
  (USLIB-SEC-PLAN.md §5.4), and refrozen once in between, when a contract closed during the
  year came to bear that year's charge in both models, which moved the claims and the net
  cash flow of the points on the `garantie nette` and nothing else.
* Compiled, the tests marked ``cython``, after the fingerprint: C4 on the splice grid, on
  contracts valued inside their policy year, at the longest frame and the oldest ages, where
  a bound decides, at the threshold of an emptied account and a float either side of it, on
  contracts of any size and past the largest float, and on keys written as floats, each with
  the model's ``also``, every code no swept cell reads, every year and every vintage, which
  a test holds to what each cell takes in modelx, row by row; each label, on a policy's name
  that is a number or a blank, and where its column is missing; the refusals, message for
  message, and where the engines part; the deepest cold call of each chain on a 1 MiB stack
  and on the main thread; a Reference set late; and the runner.
  ``test_compiled_conventions_fr.py`` holds C3, C4 on the committed points, with the same
  ``also``, and the release, and, without a compiler, each cell to one Python type, the
  computed cells to no text, and the sample to a value of every cell.

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``fr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (FRLIB-SEC-PLAN.md V6).  T2 and T3 over every S point at
every year, 223 cases, run by default on a core, chosen so that between them they reach
every branch, every opening-state column, a vintage of every age and both sides of every
``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, the rules test's scan
of their rows, the longer form of the tests that name the variable, and the test that moves
a row's state a unit, which tries the comparison and not the model, carry the ``sec_full``
marker or run on more, and are skipped, with the reason shown, or left out, unless
``FRLIB_SEC_FULL=1`` is set.  They are never dropped: one leg of the CI matrix sets it, and
``FRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/frlib/tests/test_assurance_vie_euro_fr_sec.py`` runs them alone.  Each
splice row is released once it has been read (``_release``), as ``run_sec.py --block``
releases its points.

Every test keeps four rules.  Each model is read under a name of its own, and its points
released as it is closed (``_close``): ``conftest.py`` reads S under its default name, and
reading a model under a name in use renames the open one; and a model closed alone keeps
what its points hold until the collector's next full pass.  No test writes inside the
library tree: every changed input goes through ``fr_sec_support.temp_inputs`` into a
temporary directory, because a CSV added beside the models, even briefly, would fail a
concurrent ``test_every_csv_beside_the_model_is_actually_read``.  No test indexes
``Projection`` by hand, but on a table ``Data`` refuses, which has no keys to give: the keys
come from ``fr_registry.point_keys`` and the ItemSpaces from ``fr_registry.projection``, and
a generated row is found by what it is, its kind, its S policy and its month (``_row``), so
neither a renumbered table nor the C step's positions can point a test at the wrong row.
And a timing or a kind is passed through ``_code``, which gives the model's int Reference of
its name where the model has one, as at stage ``"EC"`` it does, and the string at stage
``"E"``; every comparison with S passes ``fr_sec_support.codes``, ``{}`` at stage ``"E"``,
and the spec's ``twin_arg_map``, which turns S's ``claims(t, None)``, its total, into
``claims(t, ALL)``, and names a vintage by its age, where S names it by the year it was
carried in.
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
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, _EURO_CODED, _euro_c4_also, block_sum_faults,
    build_sec_table, check_generated, codes, compiled_case, compiled_mismatches, exact_here,
    fingerprint_mismatches, frame_mismatches, full_sweep, label_mismatches, reporting_cells,
    run_compiled, runner_add, sweep, temp_inputs, twin_mismatches)

SEC, TWIN = "Euro_FR_SEC", "Euro_FR_S"
TABLE, VINTAGES = "model_point_table_sec.csv", "ppb_vintages_sec.csv"
PATHS, S_PATHS = "fin_rate_table_sec.csv", "fin_rate_table.csv"
SPEC = SEC_SPECS[SEC]

# S's eleven points: the worked example's anchor cell, 100,000 five years in force with a
# PPB of 4,000 in eight equal vintages, paying 2,400 a year and drawing 3,000 a year from
# year 5 on (1); the same on the garantie brute (2); with a target of 2.90 %, which empties
# the PPB two years sooner (3); neither paying nor drawing (4); without a PPB (5); with its
# PPB in four vintages (6); on the low path (7) and the high one (8); 5,000 issued at the
# valuation date, with an entry charge (9), the one point of new business; 250,000 twelve
# years in force on the garantie brute, drawing 6,000 a year from the first (10); and the
# anchor cell for 250 policies (11).
S_POINTS = tuple(range(1, 12))

# T2's valuation dates, in years from S's (FRLIB-SEC-PLAN.md §6.5): 1 to 3, about the
# surrender table's step at eight years and through the anchor cell's three dotations; 4,
# where the four-vintage point's first release is forced; 5 and 6, where the withdrawals
# start and point 3's PPB runs out; 7 to 9, where the others' run out and the anchor cell's
# taux servi falls short of the market rate; 16, on the high path, where every vintage is
# one of S's own dotations; 20 and 30, where what an emptied PPB leaves is the dust of a
# subtraction; and 35, 36 and 39, where point 10's account is nearly spent.  And 45 on point
# 10, whose floor its withdrawals have by then brought below 0.
SPLICE_YEARS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 20, 30, 35, 36, 39)
LATE_SPLICES = ((10, 45),)

# T3's: issued one, two and ten years after the valuation date, the last of them the
# horizon's edge, past every year in which a PPB attributed at the valuation date is due.
FUTURE_MTHS = (12, 24, 120)

# The longest frame the splice asks of S: the latest valuation date and SEC's 40 years.
S_YEARS = 85
YEARS = 40              # SEC's frame, proj_years, and FRAME its months
FRAME = 12 * YEARS

# Five more S points, in the splice's copy of S's table and never in the committed one,
# each one of S's points changed so as to reach what S's own points cannot:
#
# 12, S point 7, on the low path, with a guaranteed rate of 2 % and a PPB of 12,000: a rate
#   the allocation meets while the PPB lasts and the insurer tops up from then on;
# 13, S point 5, drawing a million a year: a withdrawal capped at the balance, an account
#   emptied, and a year that has no base to credit;
# 14, S point 1 issued at the valuation date, with an entry charge, a guaranteed rate of
#   half a percent, a PPB in four vintages and withdrawals from its second year: new
#   business that draws, one that no rate is served on before its issue, and one whose equal
#   vintages are fewer than eight;
# 15, S point 10 issued at the valuation date with 1,000 on the low path: an account the
#   fixed charge outweighs, whose compte technique loses every year, whose allocation is
#   nothing, and which its withdrawals empty in year 35;
# 16, S point 10 on the garantie nette with 987.50 on the low path, drawing 100 a year: an
#   account that bears its management charge once its PPB is spent, until in year 9 the
#   withdrawals leave less than the charge, which takes that and empties it.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps
# the generated ids apart.
VARIANTS = {
    12: (7, {"policy_id": "FR-AVE-9012", "tmg_rate": 0.02, "ppb_pp_init": 12000.0}),
    13: (5, {"policy_id": "FR-AVE-9013", "wd_pp": 1e6}),
    14: (1, {"policy_id": "FR-AVE-9014", "duration_init": 0, "wd_start_year": 1,
             "prem_charge_rate": 0.02, "tmg_rate": 0.005, "ppb_vintages_init": 4}),
    15: (10, {"policy_id": "FR-AVE-9015", "duration_init": 0, "av_pp_init": 1000.0,
              "ppb_pp_init": 40.0, "wd_pp": 30.0, "scenario_id": "low"}),
    16: (10, {"policy_id": "FR-AVE-9016", "guarantee_form": "net", "av_pp_init": 987.5,
              "ppb_pp_init": 40.0, "wd_pp": 100.0, "scenario_id": "low"}),
}
NEW_BUSINESS = (9, 14, 15)      # the S points issued at S's valuation date, which T3 moves

# For each point its withdrawals empty, the first of S's years it opens with no account:
# from then on it is no contract in force.  What rounding leaves of the account is SPENT at
# most, of either sign, and S credits a base above 0 and none at or below it.  So a balance
# handed on a unit in the last place off, as pandas 3.0 reads some of those S computes
# (fr_sec_support, "Floats in CSV"), can change all that S's rule makes of the account from
# there on, and a row in force is compared with S up to the close that finds it empty
# (_compared_to).  A year before that close, on points 10 and 13, the last instalment
# already takes all there is, for an instant: the year's interest is credited the same day
# (_shared).
EMPTIED = {10: 68, 13: 7, 15: 35, 16: 10}
SPENT = 1e-9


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


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each of
# its valuation dates, while it has an account.  T3's cases, as (S point, k).
SPLICES = tuple(("derived", p, 12 * y) for p in (*S_POINTS, *VARIANTS)
                for y in (*SPLICE_YEARS, *(late for q, late in LATE_SPLICES if q == p))
                if y < EMPTIED.get(p, S_YEARS))
FUTURES = tuple((p, k) for p in NEW_BUSINESS for k in FUTURE_MTHS)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with FRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 12): "the anchor cell a year on: dotation, forced release and target",
    ("derived", 1, 24): "the surrender table's step at eight years, at t = 0",
    ("derived", 1, 36): "past it: the three youngest vintages its own, all eight open",
    ("derived", 1, 360): "an attained age past omega, in the first year",
    ("derived", 2, 60): "the garantie brute, the year its withdrawals start",
    ("derived", 3, 60): "a higher target, the PPB in its last year",
    ("derived", 4, 36): "neither paying nor drawing: the technical limb",
    ("derived", 5, 12): "no PPB at the valuation date, one of its own in the frame",
    ("derived", 6, 48): "four vintages, the first release forced at t = 0",
    ("derived", 7, 72): "the low path, one vintage about to run out",
    ("derived", 8, 96): "the high path: a forced release of a vintage S carried itself",
    ("derived", 8, 192): "the same, no vintage of the opening ones left",
    ("derived", 9, 12): "a contract a year old",
    ("derived", 9, 84): "the surrender table's step at eight years, on a young contract",
    ("derived", 10, 420): "a drawdown on the garantie brute, the account nearly spent",
    ("derived", 10, 540): "the same, its floor below 0",
    ("derived", 11, 60): "250 policies",
    ("derived", 12, 12): "a guaranteed rate the allocation meets, and then does not",
    ("derived", 12, 60): "a guaranteed rate the insurer tops up from t = 0",
    ("derived", 13, 72): "a withdrawal capped in the first year, the account then empty",
    ("derived", 14, 12): "an entry charge, the withdrawals starting at t = 0",
    ("derived", 15, 84): "a small account its fixed charge outweighs, without a PPB",
    ("derived", 16, 60): "one that bears its management charge, and at the last a part",
}
CORE_FUTURES = {
    (9, 12): "issued a year on",
    (9, 24): "two years on",
    (9, 120): "ten years on, the horizon's edge",
    (14, 12): "a PPB attributed in four vintages, the withdrawals counted from issue",
    (14, 24): "the same, two years on",
    (15, 12): "a small account on the low path",
}

SEC_FULL = os.environ.get("FRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "FRLIB_SEC_FULL=1 (FRLIB-SEC-PLAN.md V6)"))

# The frame, in years, of the tests that set the model beside itself, or beside the product
# written out: past the last year a vintage any row opens with is due, and well into the
# withdrawals.  With FRLIB_SEC_FULL=1, SEC's own.
SHORT_YEARS = YEARS if SEC_FULL else 12

# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation runs from the valuation date in each (D7), so a point opened at S's year
# 5 has its fixed charge inflated from there, and S's own is 1.015^5 higher, by design; the
# charge enters the compte technique, and so the taux servi and every balance.  At 0 both
# factors are 1, and the clock itself is asserted on its own, at the shipped rate.  The
# other two make a cap meet: at the shipped 4 a market rate stands too little above the taux
# servi for the surrender rate to reach lapse_cap, and at the shipped 0.8 no table rate is
# past 1.  The identity does not depend on the values, only on both models having the same.
SPLICED_REFS = {"expense_inflation": 0.0, "lapse_dyn_a": 60.0, "mort_be_factor": 1.25}

# What the splice sets in SEC alone.  S credits any base above 0, and SEC none at or below
# depletion_threshold, half a cent as shipped; at 0 the two credit alike, which point 15
# shows past the close that finds it empty, issued one year on and two.  A release that
# meets no base above 0 S's ledger of participation counts all the same and SEC's does not;
# 15's PPB is spent long before its account.  Where no account runs out, as on the twins and
# every committed row, the two are one rule at the shipped value, which stays.
S_DEPLETION = {"depletion_threshold": 0.0}


def _stepping(paths):
    """*fin_rate_table.csv* with every path stepping every year, over 60.

    From year 13 on S's base path is flat, and its reference rate is flat throughout, on
    which a path read a year off is the same number.  Here each rate rises by a millionth a
    year, the reference rate by two; and the sixty years end inside the frame of every row
    valued past S's year 20, so that the last year is read past it too.
    """
    out = []
    for _, path in paths.groupby("scenario_id", sort=False):
        path = path.set_index("y").reindex(range(60)).ffill()
        step = 1e-6 * (path.index.to_numpy() + 1)
        out.append(path.assign(r_fin=path["r_fin"] + step,
                               ref_rate=path["ref_rate"] + 2.0 * step).reset_index())
    return pd.concat(out, ignore_index=True)[list(paths.columns)]


def _stepping_lapse(lapses):
    """*lapse_table.csv* with each rate a hundredth of a point above the year before's.

    S's rates are level but for the eighth year's, so that a policy year read one off is
    the same number at every other."""
    return lapses.assign(lapse_rate_base=(
        lapses["lapse_rate_base"] + 1e-4 * lapses["policy_duration"]))


# The S cells T2 and T3 do not compare, each with why.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {
    # a generated row's own name
    "policy_id",
    # the clocks that count from each model's own valuation date, and the frame, which on S
    # runs on to the end of the point's latest row
    "duration_init", "duration_mth", "proj_year", "proj_len",
    # the columns restated at the row's date
    "av_pp_init", "ppb_pp_init", "ppb_vintages_init", "wd_start_year", "scenario_id",
    # the reports, which _compare holds row by row over the months both frames have
    "result_cf", "result_cf_annual", "result_pb"}

# The cells that are a balance, held at the start of a month or a year: S has one more of
# each than of the flows inside its frame, the one its last month or year closes on.
BALANCES = frozenset({"av_pp", "guar_floor_pp", "soc_levy_cum_pp", "pb_cum_pp", "pols_if",
                      "ppb_pp", "ppb_vintage_pp", "ppb_ledger_pp"})

# The cells an emptied PPB leaves its dust in, a few 1e-13 of either sign where the exact
# value is 0: S's subtraction from issue and SEC's from the valuation date leave different
# dust, or one none.  The last is the participation credited, which in a year whose own is
# nothing is the PPB's release alone.  These alone are held at an absolute floor, DUST, and
# the floor's own test shows that both sides of every pair it passes are dust.
PPB_CELLS = frozenset({"ppb_pp", "ppb_vintage_pp", "ppb_vintage_release_pp",
                       "ppb_ledger_pp", "ppb_discr_rel_pp", "ppb_forced_pp",
                       "ppb_release_pp", "pb_credited_pp"})
DUST = 2e-11

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# checks' residuals: a comparison with S holds them at the harness's absolute floor, 1e-9 a
# policy, and every other cell but PPB_CELLS at none (_cells_apart).
RESIDUALS = frozenset({
    "check_av_roll_fwd_resid", "check_ppb_roll_fwd_resid", "check_ppb_clock_resid",
    "check_pols_roll_fwd_resid", "check_decrements_compound_resid",
    "check_pb_allocation_resid", "check_cliquet_resid", "check_guar_floor_resid"})

# The cells a rate reads its table by, and those only a year on the books has: none may be
# evaluated before issue (R1, D4).
KEYED_BY_MONTH = ("age", "duration", "policy_year")
KEYED_BY_YEAR = ("ref_rate", "inflation_factor")

# The year's closing statement, what the 31 December strikes: the two accounts, the minimum,
# the PPB's movement, the taux servi and what it credits.  A month reads none of it before
# the year's last but the dynamic surrenders, which S sets by the gap between the market
# rate and the rate the year will be credited at (WITHIN_YEAR, as (reader, cell read)).
DECLARED = frozenset({
    "fin_acct_pp", "tech_acct_pp", "insurer_tech_share_pp", "pb_acct_pp", "pb_min_pp",
    "ts_stat", "pb_target_pp", "ppb_dotation_pp", "ppb_discr_rel_pp", "ppb_forced_pp",
    "ppb_release_pp", "pb_credited_pp", "ts_raw", "ts_guar", "ts_net",
    "insurer_topup_pp", "int_credited_pp", "soc_levy_pp"})
WITHIN_YEAR = frozenset({("lapse_dyn_add", "ts_net")})

# The cells a row's opening state fills at t = 0: the count, the account, the floor, the two
# ledgers, the PPB and its vintages.
STATE_CELLS = ("pols_if_at", "av_pp", "guar_floor_pp", "soc_levy_cum_pp", "pb_cum_pp",
               "ppb_pp", "ppb_vintage_pp")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz", "pols_death",
    "pols_lapse", "av", "av_at", "premiums", "withdrawals", "claims", "expenses",
    "int_credited", "soc_levy", "net_cf", "liability_cf", "check_av_roll_fwd_resid",
    "check_pols_roll_fwd_resid", "result_cf", "result_cf_annual", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the month's
# deaths and surrenders in processing order, then the rates and the per-policy amounts,
# which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_death", "pols_lapse", "mort_rate",
               "mort_rate_mth", "lapse_rate", "lapse_rate_mth", "prem_to_av_mth_pp",
               "withdrawals_mth_pp", "av_pp", "guar_floor_pp", "soc_levy_cum_pp",
               "pb_cum_pp", "ppb_pp"]
OUTFLOWS = RESULT_POLS[2:4]
PER_POLICY = RESULT_POLS[4:]

# The four reports, S's three timings of the count with BEF_NB, the one running in force
# adds, the timings of the account within a month, and the kinds of claim with ALL, the
# total S's claims(t) defaults to.
REPORTS = ("result_cf", "result_cf_annual", "result_pb", "result_pols")
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
AV_TIMINGS = ("BEF_PREM", "AFT_PREM", "AFT_WD", "AFT_INT")
KINDS = ("DEATH", "LAPSE", "ALL")

INFLATION = 0.015       # the shipped expense_inflation, which the inflation test reads

# The edges the domains are tried at: the largest float and the first whole number a double
# does not hold exactly, the floats next to 0 and to 1, and those next to 5, which are no
# whole numbers.
BIG = 1.7976931348623157e308
WHOLE = 2.0 ** 53
BELOW_0, ABOVE_0 = math.nextafter(0.0, -1.0), math.nextafter(0.0, 1.0)
ABOVE_1 = math.nextafter(1.0, 2.0)
BELOW_5, ABOVE_5 = math.nextafter(5.0, 4.0), math.nextafter(5.0, 6.0)
# And what stands for the next float where a rule adds amounts up: some ten times what a
# double tells apart at the size of an account.
HAIR = 1e-10

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached.  A backward recursion
# over the frame, through t + 1, opens a chain as long as the frame, 480 months.
CALL_DEPTH = 40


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


class _Swept:
    """The points of an S model, swept one at a time (:func:`_sweep_s`).

    S's frame is 40 years or, on the splice's inputs, as many as ``years`` gives a point,
    and the tests ask for its points one after another, so the point swept last is released
    when another is asked for, and one is held at a time.  What ``keep`` takes of a point is
    kept past its release, so that a test of a few of its cells need not sweep it again.
    """

    def __init__(self, model, years=None, keep=None):
        self.model, self.years, self.held = model, years, None
        self.keep, self.kept = keep, {}

    def point(self, s_point):
        """The ItemSpace of S point ``s_point``, every cell the splice compares read."""
        if self.held != s_point:
            self.release()
            if self.years is not None:
                _set_refs(self.model, {"proj_years": self.years[s_point]})
            _sweep_s(_point(self.model, s_point))
            self.held = s_point
            if self.keep is not None:
                self.kept[s_point] = self.keep(_point(self.model, s_point))
        return _point(self.model, s_point)

    def values(self, s_point):
        """What ``keep`` took of S point ``s_point``, which is swept now if it never was."""
        if s_point not in self.kept:
            self.point(s_point)
        return self.kept[s_point]

    def release(self):
        """Release the point held, if one is."""
        if self.held is not None:
            _release(self.model, _key(self.model, self.held))
            self.held = None


def _code(proj, label):
    """The argument that selects timing or kind ``label``: the model's int Reference of
    that name where it has one, as at stage ``"EC"``, else the string, as at ``"E"``."""
    value = proj.refs.get(label) if label in proj.refs else None
    return value if isinstance(value, int) and not isinstance(value, bool) else label


def _committed():
    """The committed SEC table as the file holds it, unvalidated, indexed by point_id."""
    return pd.read_csv(model_path(SEC).parent / TABLE, index_col="point_id")


def _vintages():
    """The committed vintages as the file holds them, unvalidated."""
    return pd.read_csv(model_path(SEC).parent / VINTAGES)


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed by
    ``edits``, as :func:`fr_sec_support.temp_inputs` takes them; its SEC folder."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None):
    """Euro_FR_SEC read from a copy whose SEC table is ``edit(_committed())``, the vintages
    written again with it, as in the copy the ``rewritten`` fixture reads."""
    return mx.read_model(_sec_inputs(tmp_path, edit(_committed()),
                                     {VINTAGES: _vintages(), **(edits or {})}),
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


def _with_rows(added):
    """The committed table and its vintages with a row more for each of ``added``, as
    ``{label: ((row_kind, S point, month), the columns changed, the vintages changed)}``.

    The row is that committed row under a label of its own, and its vintages with it: each
    age's amount as the last item gives it, and as committed where it does not; and with
    ``"cents"`` in its place, every one to the cent.
    """
    committed, held = _committed(), _vintages()
    rows, lines = [committed], []
    for label, (case, changes, vintages) in added.items():
        assert label > committed.index.max()
        source = _label(committed, *case)
        rows.append(committed.loc[[source]].assign(**changes).set_axis(
            pd.Index([label], name="point_id")))
        own = dict(zip(*(held.loc[held["point_id"] == source, c]
                         for c in ("age", "ppb_vintage_pp_init"))))
        own = ({a: round(v, 2) for a, v in own.items()} if vintages == "cents"
               else {**own, **vintages})
        lines += [{"point_id": label, "age": a, "ppb_vintage_pp_init": v}
                  for a, v in own.items()]
    return pd.concat(rows), pd.concat([held, pd.DataFrame(lines)], ignore_index=True)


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


def _did(call):
    """``("ok", value)`` or ``("raised", "Type: message")``, as the compiled runner reports
    a call, modelx's ``FormulaError`` unwrapped to the error it carries."""
    try:
        return ("ok", call())
    except Exception as err:            # the outcome, compared or asserted by the caller
        return ("raised", _raised(err))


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


def _sweep_s(proj):
    """Evaluate on an S point what the splice compares: the sweep, and the cells it leaves.

    :func:`fr_sec_support.sweep` reaches S's account at a timing within the month nowhere,
    nor its claims of both kinds together, its count at ``"BEF_DECR"``, its month clock, the
    residual of its PPB roll-forward, its policy's name, on a point that never draws the
    withdrawal it would, or on one of the `garantie brute` the base of the charge an exit
    would bear; and a cell S never evaluates is compared nowhere.  They are evaluated here
    over the frame, so the splice and the future comparison see them too.  A point of this
    model's is swept so where T4 asks, at its own codes, the claims' total among them.
    """
    sweep(proj)
    for cells in proj.cells.values():
        if not cells.parameters:
            cells()
    total = codes(proj).get("ALL")              # S's is its kind's default, None
    for t in range(proj.proj_len()):
        proj.claims(t, total)
        proj.duration_mth(t)
        proj.pm_ytd_pp(t)
        proj.pols_if_at(t, _code(proj, "BEF_DECR"))
        for timing in AV_TIMINGS:
            proj.av_at(t, _code(proj, timing))
    for y in range(proj.proj_len() // 12):
        proj.check_ppb_roll_fwd_resid(y)


def _compared_to(s_proj, month, frame):
    """The last month and the last year of S's whose opening balances the row of
    :func:`_shared` is held to: those its frame closes on.

    But a row in force whose account runs out inside the frame is held to S up to the close
    that finds it empty (:data:`EMPTIED`): what is keyed by the year up to that close, and
    what is keyed by the month to the month before it, whose claims are struck on an account
    still.  A contract issued later opens on the amounts S's own table states, which every
    reader gives alike, so it is S's to the last bit there, and is held to its frame's end.
    That S's account stands in every year of the frame before the one named, and in none
    from it on, is asserted here.
    """
    end = month + frame
    year = EMPTIED.get(s_proj.point_id, S_YEARS + 1)
    stands = {y: abs(s_proj.av_pp(12 * y)) > SPENT
              for y in range(max(month, 0) // 12, end // 12 + 1)}
    assert stands == {y: y < year for y in stands}, (s_proj.point_id, month, stands)
    if month < 0 or 12 * year > end:
        return end, end // 12
    return 12 * year - 1, year


def _shared(s_proj, month, frame):
    """S's arguments on the clock of the row whose ``t = 0`` is S month ``month`` and whose
    frame is ``frame`` months.

    The function :func:`fr_sec_support.twin_mismatches` takes as its ``arg_map``: given a
    cell and S's arguments it returns the row's, or ``None`` where the row's frame does not
    reach.  The month is left as S's, which ``t_offset`` moves.  A financial year is moved
    by the years between the two valuation dates, and so is a vintage, which S names by the
    year it was carried in and this model by its age, the same on either clock: the spec's
    ``twin_arg_map`` then names it so (R15), and names S's ``claims(t, None)``, its total,
    ``claims(t, ALL)`` (R12).  A flow is compared in the months, or the years, of S's frame
    that the row's covers, and a balance (:data:`BALANCES`) at the one they close on too, as
    far as the row is held to S (:func:`_compared_to`).  On a row in force one amount short
    of that is left out: what an instalment that takes the whole account leaves of it,
    before the year's interest is credited the same day.  It is a rounding again
    (:data:`SPENT`), and the balance the month closes on, struck on it, is compared.
    """
    first, years = max(month, 0), month // 12
    last, last_year = _compared_to(s_proj, month, frame)

    def moved(name, args):
        flow, out = name not in BALANCES, []
        if (month >= 0 and name in ("av_pp_at", "av_at")
                and abs(s_proj.av_pp_at(*args)) <= SPENT):
            return None
        for param, v in zip(s_proj.cells[name].parameters, args):
            if param == "t" and not first <= v <= last - flow:
                return None
            if param == "y" and not first // 12 <= v <= last_year - flow:
                return None
            out.append(v - years if param in ("y", "v") else v)
        return SPEC.twin_arg_map(name, tuple(out))

    return moved


def _floored(columns, left_out=()):
    """``columns`` in the two lots a report is compared in, each with its absolute floor:
    :data:`DUST` on the PPB's (:data:`PPB_CELLS`), where there are any, and none on the
    rest."""
    lots = (([c for c in columns if c not in (*PPB_CELLS, *left_out)], 0.0),
            ([c for c in columns if c in PPB_CELLS], DUST))
    return [(lot, atol) for lot, atol in lots if lot]


def _reports_apart(s_proj, sec_proj, month):
    """Where S's three reports and SEC's row part, over the months or years both hold.

    ``result_cf`` row ``t`` against S row ``t + month``, and ``result_cf_annual`` and
    ``result_pb`` year for year, frames of the same length ending together, to 1e-9 relative
    with no absolute floor but :data:`DUST` on ``result_pb``'s PPB columns; and both frames
    cut where the row is held to S no further (:func:`_compared_to`).
    """
    found, (last, last_year) = [], _compared_to(s_proj, month, sec_proj.proj_len())
    for report, step, until in (("result_cf", 1, last), ("result_cf_annual", 12, last_year),
                                ("result_pb", 12, last_year)):
        theirs, mine = s_proj.cells[report](), sec_proj.cells[report]()
        offset, n = month // step, sec_proj.proj_len() // step
        theirs = theirs[(theirs.index >= offset) & (theirs.index < offset + n)]
        assert len(theirs) == n + min(offset, 0) > 0, f"{report}: S ends inside the frame"
        if until < offset + n:
            assert len(mine) == n, f"{report}: a frame of {len(mine)} rows"
            theirs, mine = theirs[theirs.index < until], mine[mine.index < until - offset]
        for columns, atol in _floored(theirs.columns):
            found += [f"{report}: {line}" for line in frame_mismatches(
                theirs, mine, t_offset=offset, columns=columns, atol=atol)]
    return found


def _cells_apart(s_proj, sec_proj, month, exempt, arg_map):
    """Where the cells of SEC's row part from S's from S month ``month`` on, ``exempt`` left
    out and S's arguments given by ``arg_map``.

    S's timing and kind strings are mapped onto SEC's codes (``fr_sec_support.codes``), and
    the cells compare in three passes.  Each but :data:`PPB_CELLS` and :data:`RESIDUALS`
    compares to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised
    at M11): a floor of 1e-9 passes an error of 1 % in any value below 1e-7.  The PPB's
    cells compare at the floor of :data:`DUST`, and the residuals, whose exact value is 0,
    at the harness's 1e-9 a policy: the fund's adds up the amounts of all of them, 25
    million euros on point 11, whose unit in the last place is 4e-9.
    """
    found = []
    for left, atol in (
            (PPB_CELLS | RESIDUALS, 0.0),
            (set(s_proj.cells) - PPB_CELLS, DUST),
            (set(s_proj.cells) - RESIDUALS, 1e-9 * max(s_proj.pols_if_init(), 1.0))):
        found += twin_mismatches(s_proj, sec_proj, t_offset=month, exempt=exempt | left,
                                 arg_map=arg_map, atol=atol, codes=codes(sec_proj))
    return found


def _compare(s_proj, sec_proj, month):
    """Where SEC's row departs from S's point from S month ``month`` on.

    First the reports (:func:`_reports_apart`).  Then every cell of S's but
    :data:`SPLICE_EXEMPT` (:func:`_cells_apart`), at every argument S cached that the row's
    frame reaches, moved onto SEC's clock and its vintages' ages (:func:`_shared`).  The
    oldest vintage S keys is as many years before its valuation date as it has equal
    vintages, and SEC's always eight before the contract's first year on the books, so that
    cell is compared where the two are the same year: a row in force, of a point with eight.
    Every cell not left out must have been compared somewhere, so that one S never evaluated
    does not pass for one that agrees.  Returns the mismatch lines, empty when the row is
    S's.
    """
    skip, moved = SPLICE_EXEMPT, _shared(s_proj, month, sec_proj.proj_len())
    if s_proj.ppb_vintages_init() != 8 or month < 0:
        skip = skip | {"ppb_vintage_first"}
    unread = [name for name, cells in s_proj.cells.items() if name not in skip and all(
        moved(name, args) is None for args in _cached_args(cells))]
    assert not unread, f"S cells the row is compared with nowhere: {unread}"
    return (_reports_apart(s_proj, sec_proj, month)
            + _cells_apart(s_proj, sec_proj, month, skip, moved))


def _excused(s_proj, sec_proj, month):
    """The pairs of the PPB's cells the floor of :data:`DUST` passed and nothing else would.

    Each as (the cell, S's arguments, S's value, SEC's), of every argument :func:`_compare`
    holds them at: the pairs more than 1e-9 apart relative to the larger.
    """
    moved, out = _shared(s_proj, month, sec_proj.proj_len()), []
    for name in sorted(PPB_CELLS):
        for args in _cached_args(s_proj.cells[name]):
            mine = moved(name, args)
            if mine is None:
                continue
            a, b = s_proj.cells[name](*args), sec_proj.cells[name](*mine)
            if not abs(a - b) <= 1e-9 * max(abs(a), abs(b)):
                out.append((name, args, a, b))
    return out


def _case_id(kind, s_point, month):
    """A case's id: ``point2-y1``, or ``point9-k12`` if issued 12 months later."""
    return f"point{s_point}-k{-month}" if kind == "future" else (
        f"point{s_point}-y{month // 12}")


def _case(case, core, case_id):
    """One parametrized case: run by default if it is in ``core``, else on the full grid."""
    return pytest.param(*case, id=case_id, marks=() if case in core else FULL_ONLY)


def _selected(cases, core):
    """The cases this run makes rows for: the core, or every one under FRLIB_SEC_FULL."""
    return [case for case in cases if SEC_FULL or case in core]


# What the cells of a month or a year on the books read of ``Data``: the arrays of the three
# assumption tables, the first and the last of the ages and the years each holds, and the
# versement, which a year on the books alone has.
READ_ON_THE_BOOKS = {
    "mort_table_array", "mort_age_first", "lapse_table_array", "lapse_last_year",
    "r_fin_array", "ref_rate_array", "fin_rate_first", "fin_rate_last", "prem_gross_pp"}

# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


@pytest.fixture(scope="module")
def sec_read():
    """Euro_FR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """Euro_FR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def rewritten(tmp_path_factory):
    """Euro_FR_SEC on a copy of the committed tables, read and written again unchanged.

    What an edited copy is compared with where the two must agree to the last bit.  A
    computed float comes back from a CSV as it was wherever the reader can produce it, and
    up to two units in the last place off where it cannot (``fr_sec_support``, *Floats in
    CSV*).  So a copy need not be the committed model bit for bit; but two copies written
    from the same tables are alike to the last bit, whatever the reader, and only an edit
    can part them.
    """
    model = _read_edited(tmp_path_factory.mktemp("rewritten"), lambda t: t)
    yield model
    _close(model)


@pytest.fixture(scope="module")
def s_model():
    """Euro_FR_S read in place, as committed, its points swept one at a time (_Swept), the
    values of its sums kept (:func:`_s_sums`).

    The in-force tests read S's months off it (USLIB-SEC-PLAN.md §4, *Carried into Phase
    1*).
    """
    model = _Swept(mx.read_model(model_path(TWIN), name=_name("s")), keep=_s_sums)
    yield model
    _close(model.model)


@pytest.fixture(scope="module")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, with :data:`SPLICED_REFS` set in both, and
    :data:`S_DEPLETION` in SEC.

    S is read from a copy of the product directory whose table has the variants appended and
    whose paths and surrender rates step every year (:func:`_stepping`,
    :func:`_stepping_lapse`), and gives up its states over a frame of :data:`S_YEARS`.  Each
    point is then swept over the frame of its latest row, whose own 40 years are to be
    compared whole.  SEC runs on the same surrender table, and on three tables the generator
    builds from the registered spec, its rows replaced by the cases this run selects, the
    core or the full grid (:func:`_selected`), out of this S model: the model points, their
    vintages, and the paths re-based to each valuation date.  So each row opens with the
    state of the very run it is compared with.  Each S point is swept when a case asks for
    it, one at a time (:class:`_Swept`); each SEC row is projected by the case that compares
    it and released once compared (:func:`_settle`).
    """
    root = tmp_path_factory.mktemp("spliced")
    s = _set_refs(mx.read_model(temp_inputs(
        root / "s", model_path(TWIN), model_points=_s_table_with_variants(),
        edits={S_PATHS: _stepping, "lapse_table.csv": _stepping_lapse}),
        name=_name("s_spliced")), {**SPLICED_REFS, "proj_years": S_YEARS})
    spec = dataclasses.replace(
        SPEC, derived=tuple((p, d) for _, p, d in _selected(SPLICES, CORE_SPLICES)),
        future=tuple(_selected(FUTURES, CORE_FUTURES)))
    table, companions = build_sec_table(spec, s)
    assert set(companions) == {VINTAGES, PATHS}
    for key in point_keys(s):
        _release(s, key)
    latest = {p: YEARS + max((d // 12 for q, d in spec.derived if q == p), default=0)
              for p in (*S_POINTS, *VARIANTS)}
    sec = _set_refs(mx.read_model(_sec_inputs(
        root / "sec", table, {**companions, "lapse_table.csv": _stepping_lapse}),
        name=_name("sec_spliced")), {**SPLICED_REFS, **S_DEPLETION})
    swept = _Swept(s, latest)
    yield swept, sec
    _close(sec)
    _close(s)


@pytest.fixture(scope="module")
def splice_records():
    """What each splice row was found to do once compared, by case (:func:`_settle`)."""
    return {}


# ---------------------------------------------------------------------------
# The splice's records
#
# Each T2 and T3 case compares its row with S, then records what the rules test, the
# floor's test and the core grid's reach need of the row, and releases it (_settle).  So
# each of those tests reads the records, and computes any case no earlier test has recorded,
# which keeps it whole when run alone.


def _cached_args(cells):
    """The argument tuple of every key ``cells`` has cached (fr_sec_support._args)."""
    n = len(cells.parameters)
    return [() if n == 0 else (key,) if n == 1 else tuple(key)
            for key in list(cells.keys())]


def _whole(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _calls(proj):
    """Every cached call of ``proj`` and what it read: ``(name, arguments by parameter,
    [(cell read, its arguments by parameter), ...])``, from modelx's dependency graph.

    A precedent that is a Reference, or a cell of ``Data``, has no month and no year of its
    own and is left out.
    """
    for name, cells in proj.cells.items():
        for args in _cached_args(cells):
            read = []
            for node in cells.preds(*args):
                params = getattr(node.obj, "parameters", None)
                if params:
                    read.append((node.obj.name, dict(zip(params, node.args))))
            yield name, dict(zip(cells.parameters, args)), read


def _tables_read(proj, k):
    """The calls of ``proj`` at a month before ``k``, or at a year before ``k // 12``, that
    read a cell of ``Data``, and the names of those the calls from ``k`` on read."""
    before, after, held = [], set(), set(proj.model.Data.cells)
    for name, cells in proj.cells.items():
        for args in _cached_args(cells):
            at = dict(zip(cells.parameters, args))
            if "t" not in at and "y" not in at:
                continue
            tables = {node.obj.name for node in cells.preds(*args)
                      if getattr(node.obj, "parent", None) is proj.model.Data
                      and node.obj.name in held}
            if at.get("t", k) < k or at.get("y", k // 12) < k // 12:
                before += [f"{name}{args} -> {table}" for table in sorted(tables)]
            else:
                after |= tables
    return before, after


def _rule_breaches(proj):
    """R1 and R2's look-ahead on one row, once it has run whole.

    The row's reports and checks are run (:func:`fr_sec_support.sweep`), and then every
    monthly cell at every month of the frame and the month after it, as C4's sweep runs them
    (:func:`fr_sec_support.full_sweep`): no report of a row need read every
    state, and a base at ``t == 0`` would hide in a cell the reports leave unread
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M4).  Then every cached call is held to the
    rules, a call keyed by a month ``t`` standing at the financial year ``t // 12``:

    * ``negative``: a call with a negative argument, a month, a year, an age or a code;
    * ``early``: a read of a month before ``t_entry()``, or of a year before ``y_entry()``,
      by a call at or after it;
    * ``ahead``: a read beyond the month after the one asked about, ``t + 1``; or, from a
      call keyed by a year, beyond the instant that closes it, month ``12(y + 1)`` or year
      ``y + 1``; or, from one keyed by a month, of a year after the one under way;
    * ``declared``: a read of the year's closing statement (:data:`DECLARED`) in a month
      before its last, but for the dynamic surrenders', :data:`WITHIN_YEAR`, which are
      counted in ``within``;
    * ``raised``: a call the full sweep found raising.

    ``calls`` counts the calls keyed by a month or a year that were read.
    """
    sweep(proj)
    raised = [f"{name}{args}: {text}" for (name, args), text in full_sweep(proj).items()]
    t_entry, y_entry = proj.t_entry(), proj.y_entry()
    out = {"negative": [], "early": [], "ahead": [], "declared": [], "raised": raised,
           "within": 0, "calls": 0}
    for name, at, read in _calls(proj):
        call = f"{name}{tuple(at.values())}"
        if any(_whole(v) and v < 0 for v in at.values()):
            out["negative"].append(call)
        t, y = at.get("t"), at.get("y")
        if t is None and y is None:
            continue
        out["calls"] += 1
        on_books = t >= t_entry if t is not None else y >= y_entry
        last_mth = t + 1 if t is not None else 12 * (y + 1)
        last_year = t // 12 if t is not None else y + 1
        for cell, args in read:
            u, z = args.get("t"), args.get("y")
            line = f"{call} -> {cell}{tuple(args.values())}"
            if on_books and ((u is not None and u < t_entry)
                             or (z is not None and z < y_entry)):
                out["early"].append(line)
            if (u is not None and u > last_mth) or (z is not None and z > last_year):
                out["ahead"].append(line)
            if t is not None and cell in DECLARED and t % 12 != 11 and z == t // 12:
                if (name, cell) in WITHIN_YEAR:
                    out["within"] += 1
                elif 0 <= t < proj.proj_len():
                    out["declared"].append(line)
    return out


def _table_rate(x, t):
    """The mortality table's rate at row ``x``'s attained age in month ``t``, times
    ``mort_be_factor``, before the cap at 1."""
    age = min(x.age(t), x.omega_age)
    return float(x.data.mort_table().loc[(x.sex(), age), "mort_rate"]) * x.mort_be_factor


def _drawn(x, y, whole):
    """How many vintages year ``y``'s release draws on, ``whole`` or in part."""
    out = 0
    for a in range(1, 10):
        release, held = x.ppb_vintage_release_pp(y, a), x.ppb_vintage_pp(y, a)
        out += release > CENT and (release == held if whole else release < held - CENT)
    return out


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some financial year of its frame.  At the valuation date, every opening column apart
# from what S restarts it at, a vintage of each age other than an equal eighth of the
# balance, and the events that fall in month 0 or its year.  Later in the frame, both sides
# of each min and max the full grid reaches: the release the target asks for and the one the
# eight years force, the vintages they draw on, the two limbs of the insurer's share, the
# guaranteed rate and the charge that comes off it, the withdrawal's cap, the surrender
# rate's, and the caps on the mortality rate and its age.  And what the splice's own paths
# and variants are there for, each of which the splice could lose without a word.  An amount
# counts from CENT up, above the dust an emptied PPB or account leaves.
CENT = 1e-6
AT_VALUATION = {
    "a floor below the account": lambda x: x.guar_floor_pp_init() < x.av_pp_init(),
    "a floor below 0": lambda x: x.guar_floor_pp_init() < 0.0,
    "levies withheld": lambda x: x.soc_levy_cum_pp_init() > 0.0,
    "participation credited": lambda x: x.pb_cum_pp_init() > 0.0,
    "no PPB in force": lambda x: x.duration_mth_init() > 0 and x.ppb_pp_init() < CENT,
    "unequal vintages": lambda x: len({round(held, 6) for held in (
        x.ppb_vintage_pp_init(a) for a in range(1, 9)) if held > CENT}) > 1,
    **{f"a vintage aged {a} of its own": lambda x, a=a: (
        x.duration_mth_init() > 0 and x.ppb_vintage_pp_init(a) > CENT
        and abs(x.ppb_vintage_pp_init(a) - x.ppb_pp_init() / 8.0) > CENT)
       for a in range(1, 9)},
    "fewer than eight vintages attributed at issue": lambda x: (
        x.duration_mth_init() < 0 and x.ppb_vintages_init() < 8),
    "a release forced in the first year": lambda x: (
        x.ppb_forced_pp(0) > max(x.ppb_discr_rel_pp(0), CENT)),
    "withdrawals under way": lambda x: (
        x.duration_mth_init() > 0 and x.wd_start_year() == 0 and x.wd_prog_pp() > 0.0),
    "withdrawals to start": lambda x: 0 < x.wd_start_year() < YEARS and x.wd_prog_pp() > 0,
    "the surrender table's step at t = 0": lambda x: x.policy_year(0) == 8,
    "past the surrender table's last year": lambda x: (
        x.policy_year(0) > x.data.lapse_last_year()),
    "a surrender gap at t = 0": lambda x: x.lapse_dyn_add(0) > 0.0,
    "the garantie nette": lambda x: x.guarantee_form() == "net",
    "the garantie brute": lambda x: x.guarantee_form() == "gross",
    "an entry charge": lambda x: x.prem_charge_rate() > 0.0,
    "a count other than 1": lambda x: x.policy_count() not in (0.0, 1.0),
}
IN_FRAME = {
    "a dotation": lambda x, y: x.ppb_dotation_pp(y) > CENT,
    "a target the PPB meets": lambda x, y: (
        CENT < x.ppb_discr_rel_pp(y) < x.ppb_pp(y) - CENT),
    "a target the PPB cannot meet": lambda x, y: (
        x.ppb_discr_rel_pp(y) == x.ppb_pp(y) > CENT),
    "a release forced past the target's": lambda x, y: (
        x.ppb_forced_pp(y) > x.ppb_discr_rel_pp(y) + CENT),
    "a vintage due inside the target's release": lambda x, y: (
        CENT < x.ppb_forced_pp(y) < x.ppb_discr_rel_pp(y)),
    "a dotation beside a forced release": lambda x, y: (
        x.ppb_dotation_pp(y) > CENT and x.ppb_forced_pp(y) > CENT),
    "a vintage drawn whole": lambda x, y: _drawn(x, y, True) > 0,
    "a vintage drawn in part": lambda x, y: _drawn(x, y, False) > 0,
    "a release across vintages": lambda x, y: (
        _drawn(x, y, True) + _drawn(x, y, False) > 1),
    "a vintage of the frame's own due": lambda x, y: (
        y >= x.y_entry() + 8 and x.ppb_vintage_pp(y, 8) > CENT),
    "a PPB spent": lambda x, y: y > x.y_entry() and abs(x.ppb_pp(y)) < CENT,
    "the versements' limb of the insurer's share": lambda x, y: (
        0.045 * x.prem_gross_pp(y) > 0.10 * max(x.tech_acct_pp(y), 0.0)),
    "the technical limb of it": lambda x, y: (
        0.10 * x.tech_acct_pp(y) > 0.045 * x.prem_gross_pp(y)),
    "a technical loss": lambda x, y: x.tech_acct_pp(y) < 0.0,
    "no statutory minimum": lambda x, y: x.pm_avg_pp(y) > CENT and x.pb_min_pp(y) == 0.0,
    "a guaranteed rate the insurer tops up": lambda x, y: (
        x.tmg_rate() > 0.0 and x.insurer_topup_pp(y) > CENT),
    "a charge the insurer bears": lambda x, y: (
        x.guarantee_form() == "gross" and x.tmg_rate() == 0.0
        and x.insurer_topup_pp(y) > CENT),
    "a charge the account bears": lambda x, y: (
        x.int_credited_pp(y) < -CENT and x.insurer_topup_pp(y) < CENT),
    "a charge the account bears in part": lambda x, y: (
        x.int_credited_pp(y) < -CENT and x.insurer_topup_pp(y) > CENT),
    "a guaranteed rate the allocation meets": lambda x, y: (
        x.tmg_rate() > 0.0 and x.ts_raw(y) > x.ts_guar(y)),
    "a year that credits nothing": lambda x, y: (
        x.pm_avg_pp(y) > CENT and x.ts_net(y) == 0.0),
    "a withdrawal capped": lambda x, y: CENT < x.withdrawals_pp(y) < x.wd_prog_pp(),
    "a withdrawal of nothing": lambda x, y: (
        x.withdrawals_pp(y) < CENT < x.wd_prog_pp() and y >= x.wd_start_year()),
    "an account emptied": lambda x, y: x.pm_avg_pp(y) < CENT,
    "a floor falling below 0": lambda x, y: x.guar_floor_pp(12 * y) < 0.0,
    "a mortality rate past 1": lambda x, y: _table_rate(x, 12 * y) > 1.0,
    "an age past omega": lambda x, y: x.age(12 * y) > x.omega_age,
    "a surrender rate past its cap": lambda x, y: (
        x.lapse_rate_base(12 * y) + x.lapse_dyn_add(12 * y) > x.lapse_cap),
    "a surrender gap below the cap": lambda x, y: (
        x.lapse_dyn_add(12 * y) > 0.0 and x.lapse_rate(12 * y) < x.lapse_cap),
    "no surrender gap": lambda x, y: x.lapse_dyn_add(12 * y) == 0.0,
    "the surrender table's step inside the frame": lambda x, y: (
        y > 0 and x.policy_year(12 * y) == 8),
    "a path past its last year": lambda x, y: (
        y > x.data.fin_rate_table().loc[x.scenario_id()].index.max()),
    "withdrawals started inside the frame": lambda x, y: (
        0 < y == x.wd_start_year() and x.withdrawals_pp(y) > 0.0),
    "new business": lambda x, y: x.pols_new_biz(12 * y) > 0.0,
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.y_entry(), x.proj_len() // 12)
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, y) for y in frame)}


def _settle(records, case, spliced):
    """Record what the rules, the floor and the core's reach need of a row; release it.

    ``case`` is the row's (row_kind, S point, source_mth) in ``spliced``'s SEC model.  A T2
    or T3 case calls this once it has compared the row, whatever the comparison found, so
    the row is released either way.  The record is :func:`_rule_breaches`'s, with the pairs
    :func:`_excused` finds, the checks that do not hold and the row's :func:`_branches`; a
    row that raises is recorded as raising, which the rules test reports.
    """
    s, sec = spliced
    key = _row_key(sec, *case)
    try:
        proj = projection(sec, key)
        record = _rule_breaches(proj)
        record["excused"] = _excused(s.point(case[1]), proj, case[2])
        record["checks"] = _checks(proj)
        record["branches"] = _branches(proj)
        record["failed"] = None
    except Exception as err:                    # recorded, and reported by the rules test
        record = {"negative": [], "early": [], "ahead": [], "declared": [], "raised": [],
                  "within": 0, "calls": 0, "excused": [], "checks": [], "branches": set(),
                  "failed": _raised(err)}
    finally:
        _release(sec, key)
    records[case] = record
    return record


def _record_of(spliced, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now."""
    if case not in records:
        _settle(records, case, spliced)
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
    nowhere else, because on a twin the two clocks start together and the opening state is
    S's own.  For the same reason it is the test that catches a policy month passed as ``t``
    (R1a) and a look-back that stops at the wrong month.  The reports are compared over the
    row's 40 years, SEC row ``t`` against S row ``t + d`` and year against year; then every
    cell of S's but :data:`SPLICE_EXEMPT`, at every argument S cached that those years
    reach, moved onto SEC's clock: the crediting statement, the balances and the vintages,
    the rates, the counts and the claims among them.  Each compares to 1e-9 relative with no
    absolute floor, but the residuals, which keep the harness's 1e-9 a policy, and the PPB's
    cells, which keep :data:`DUST` (:func:`_compare`).  An S cell this model lacked would
    fail it.

    Points 10, 13, 15 and 16 draw their account out inside the frame of some row, and such a
    row is compared up to the close that finds it empty (:data:`EMPTIED`).  What SEC makes
    of an emptied account is
    :func:`test_a_cent_on_the_opening_account_moves_an_emptied_contract_by_cents`'s.

    The row is then recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced
    sec_proj = _row(sec, kind, s_point, month)
    try:
        assert sec_proj.proj_len() == FRAME
        assert _compare(s.point(s_point), sec_proj, month) == []
    finally:
        _settle(splice_records, (kind, s_point, month), spliced)


# ---------------------------------------------------------------------------
# T3 -- future new business


@pytest.mark.parametrize(
    "s_point, k",
    [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
     for case in FUTURES])
def test_future_new_business_is_the_s_projection_k_months_on(spliced, splice_records,
                                                             s_point, k):
    """Issued k months after the valuation date, the point is S's projection k months on.

    SEC rows ``k ..`` are S rows ``0 ..`` in the three reports, to the end of SEC's frame,
    which is the valuation date's and not the contract's; and every cell of S's but
    :data:`SPLICE_EXEMPT` agrees at every argument S cached that those months reach, moved
    ``k`` later.  Each compares as the splice compares (:func:`_compare`).  An S cell this
    model lacked would fail it.  Before issue every column of the four reports is an exact
    zero, and the policies arrive in month ``k`` as new business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no cell
    a table is read by (:data:`KEYED_BY_MONTH`) has been evaluated at a month before issue,
    and none only a year on the books has (:data:`KEYED_BY_YEAR`) in a year before it; and
    no call at one has read a table: the rates ``result_pols`` and ``result_pb`` show there
    answer 0.0 before they read.  A recursion based at ``t == 0`` rather than at
    ``t_entry()``, or a rate that reads its table before asking whether the contract is on
    the books, still gives the right numbers.

    Point 15, issued one year on or two, runs its account out before its frame ends, and is
    S's there too: ``depletion_threshold`` is at 0, S's rule (:data:`S_DEPLETION`).

    The rows before issue are asserted present before they are asserted zero, in each
    report: a frame that opened at issue would have none, its zeros would hold of nothing,
    and the comparisons with S, which start at issue, would not see it.  The row is then
    recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced
    sec_proj = _row(sec, "future", s_point, -k)
    try:
        assert _compare(s.point(s_point), sec_proj, -k) == []
        assert sec_proj.proj_len() == FRAME
        for report in REPORTS:
            frame = sec_proj.cells[report]()
            n = k if frame.index.name == "t" else k // 12
            assert list(frame.index[:n + 1]) == list(range(n + 1)), report
            assert (frame.loc[:n - 1] == 0.0).all().all(), report
            assert (frame.loc[n] != 0.0).any(), report
        assert sec_proj.pols_new_biz(k) == sec_proj.policy_count() == 1.0
        early = {name: sorted(t for t in sec_proj.cells[name].keys() if t < k)
                 for name in KEYED_BY_MONTH}
        early.update({name: sorted(y for y in sec_proj.cells[name].keys() if y < k // 12)
                      for name in KEYED_BY_YEAR})
        assert not any(early.values()), f"read before issue: {early}"
        assert all(len(sec_proj.cells[name]) for name in early)
        before, after = _tables_read(sec_proj, k)
        assert not before, f"a table read before issue: {before[:5]}"
        assert after == READ_ON_THE_BOOKS
    finally:
        _settle(splice_records, ("future", s_point, -k), spliced)


# ---------------------------------------------------------------------------
# The comparison itself


def test_the_comparison_sees_an_error_an_absolute_floor_would_pass(tmp_path):
    """T2 and T3 compare with no absolute floor, in the three reports and cell by cell.

    The anchor cell restated three years on holds a billionth of every amount in S, its
    fixed charge too, so that its account is a ten-thousandth of a euro, below the shipped
    ``depletion_threshold``.  With the splice's References, the threshold at 0 among them
    (:data:`S_DEPLETION`), the row is S's; and with its surrender value and its opening
    floor each one part in a million too high, errors of 1e-10 in amounts that move no rate,
    :func:`_compare` names them in each report and cell by cell.  At the harness's default
    floor of 1e-9 not one of the four would show it, which the test asserts too
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11).
    """
    tiny, refs = 1e-9, {**SPLICED_REFS, "expense_maint": 24.0 * 1e-9}
    points = _s_table()
    amounts = ["av_pp_init", "ppb_pp_init", "prem_gross_pp", "wd_pp"]
    s = _set_refs(mx.read_model(temp_inputs(
        tmp_path / "s", model_path(TWIN),
        model_points=points.assign(**{c: points[c] * tiny for c in amounts})),
        name=_name("small_s")), {**refs, "proj_years": YEARS + 3})
    sec = None
    try:
        spec = dataclasses.replace(SPEC, derived=((1, 36),), future=())
        table, companions = build_sec_table(spec, s)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table, companions),
                                      name=_name("small")), {**refs, **S_DEPLETION})
        sp = _point(s, 1)
        _sweep_s(sp)
        assert _compare(sp, _row(sec, "derived", 1, 36), 36) == []
        _release(sec, _row_key(sec, "derived", 1, 36))
        for name, stated in (("cv_pp", "return av_pp(t + 1)"),
                             ("guar_floor_pp", "return guar_floor_pp_init()")):
            cells = sec.Projection.cells[name]
            assert cells.formula.source.count(stated) == 1, name
            cells.formula = cells.formula.source.replace(
                stated, stated.replace("return ", "return (1.0 + 1e-6) * "))
        p = _row(sec, "derived", 1, 36)
        assert 0.0 < p.cv_pp(0) - sp.cv_pp(36) < 1e-9
        assert 0.0 < p.guar_floor_pp(0) - sp.guar_floor_pp(36) < 1e-9
        found = _compare(sp, p, 36)
        named = ("result_cf: ", "result_cf_annual: ", "result_pb: ", "guar_floor_pp(")
        unseen = [where for where in named
                  if not any(line.startswith(where) for line in found)]
        assert not unseen, (unseen, found[:5])
        floored = twin_mismatches(sp, p, t_offset=36, exempt=SPLICE_EXEMPT,
                                  arg_map=_shared(sp, 36, FRAME), codes=codes(p))
        for report, offset in (("result_cf", 36), ("result_cf_annual", 3),
                               ("result_pb", 3)):
            theirs = sp.cells[report]()
            theirs = theirs[theirs.index >= offset]
            floored += frame_mismatches(theirs, p.cells[report](), t_offset=offset)
        assert not floored, f"seen at the default floor, so the test proves less: {floored}"
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


# The amounts a row in force opens with beside its vintages, each a balance S computed, or
# its count.
OPENING = ("policy_count", "av_pp_init", "guar_floor_pp_init", "soc_levy_cum_pp_init",
           "pb_cum_pp_init")

# The month of S's whose instalment takes the whole account, a year before the close that
# finds it empty (EMPTIED), by S point.
UNCOMPARED = {10: {803}, 13: {71}}


def _move_a_unit(row, towards):
    """Set each amount ``row`` opens with to the next float ``towards`` an infinity, but one
    of a whole number of cents, a short decimal, which every reader gives as it is.

    ``row`` is an ItemSpace that has evaluated nothing.  Returns the names of the cells set.
    """
    names = set()
    for name, args in (*((name, ()) for name in OPENING),
                       *(("ppb_vintage_pp_init", (age,)) for age in range(1, 9))):
        held = row.cells[name](*args)
        if held != round(held, 2):
            row.cells[name][args] = math.nextafter(held, towards)
            names.add(name)
    return names


@FULL_ONLY[0]
@FULL_ONLY[1]
def test_a_state_read_a_unit_off_parts_no_row_from_s(spliced):
    """A row in force is S's still where a reader hands its state on a unit off (T2).

    pandas 3.0 reads some of the balances S computes a unit or two in the last place off
    (``fr_sec_support``, *Floats in CSV*).  That is far inside 1e-9 of any amount; but what
    is left of an account that has been emptied is a rounding, which such a unit changes
    whole.  So the splice leaves it out, from the close that finds an account empty on
    (:func:`_compared_to`) and at the instalment that empties one for an instant before
    (:func:`_shared`), or it would pass with one reader and fail with another.  And the
    residual of a fund is a rounding of its total, which on the 250 policies of point 11 is
    past the 1e-9 one policy is held to (:func:`_compare`).  Here every amount a row opens
    with that a reader could give so is moved to the next float, all up and then all down
    (:func:`_move_a_unit`), on every row this run makes of those five points.  Each is S's
    as far as it is compared.  Before the close one instalment of point 10's is left out and
    one of point 13's, and nothing else; and what is left out is not S's to 1e-9, at a close
    and at an instalment alike, or it need not be.  Point 15, issued a year on, opens on the
    amounts S's table states, and is compared past that close, to the end of its frame, with
    nothing left out.
    """
    s, sec = spliced
    rows = [case for case in _selected(SPLICES, CORE_SPLICES) if case[1] in (*EMPTIED, 11)]
    names, closed, paid = set(), set(), set()

    def apart(a, b):
        return abs(a - b) > 1e-9 * max(abs(a), abs(b))

    for case, towards in itertools.product(rows, (math.inf, -math.inf)):
        s_point, month = case[1:]
        s_proj, key = s.point(s_point), _row_key(sec, *case)
        empty = 12 * EMPTIED.get(s_point, S_YEARS)
        try:
            row = projection(sec, key)
            names |= _move_a_unit(row, towards)
            assert _compare(s_proj, row, month) == [], (case, towards)
            if empty <= month + FRAME and apart(
                    row.av_pp(empty - month), s_proj.av_pp(empty)):
                closed.add(s_point)
            for t in UNCOMPARED.get(s_point, set()) & {*range(month, month + FRAME)}:
                if apart(row.av_pp_at(t - month, _code(row, "AFT_WD")),
                         s_proj.av_pp_at(t, "AFT_WD")):
                    paid.add(s_point)
        finally:
            _release(sec, key)
    assert names == {*OPENING, "ppb_vintage_pp_init"}, names
    assert {10, 13} <= closed and 10 in paid, (closed, paid)

    for s_point, month, until, instalments in (
            (10, 420, (815, 68), UNCOMPARED[10]), (13, 12, (83, 7), UNCOMPARED[13]),
            (15, 84, (419, 35), set()), (15, -12, (FRAME - 12, YEARS - 1), set()),
            (16, 60, (119, 10), set())):
        s_proj = s.point(s_point)
        assert _compared_to(s_proj, month, FRAME) == until, (s_point, month)
        moved = _shared(s_proj, month, FRAME)
        for name in ("av_pp_at", "av_at"):
            assert {(t, timing) for t in range(max(month, 0), until[0])
                    for timing in ("BEF_PREM", "AFT_PREM", "AFT_WD", "AFT_INT")
                    if moved(name, (t, timing)) is None} == {
                        (t, "AFT_WD") for t in instalments}, (s_point, month, name)


def test_the_floor_on_the_ppb_passes_the_dust_of_an_emptied_one_alone(spliced,
                                                                      splice_records):
    """:data:`DUST` excuses a difference between two zeros, and nothing larger (T2).

    ``ppb_pp`` is ``Q + D - R`` year after year, and ends on a few 1e-13 of either sign once
    the last vintage is drawn, dust that depends on the year the recursion opens in.  So the
    PPB's cells compare at an absolute floor, and a floor can hide an error.  Over the rows
    this run compares, every pair the floor passes and the 1e-9 relative would not
    (:func:`_excused`) is two numbers within :data:`DUST` of 0, neither of them an amount.
    There are such pairs, or the floor would be no use; every cell of :data:`PPB_CELLS` has
    one, or it would stand in the list for nothing; and the largest is within a thousandth
    of the floor, which stands no higher than the dust asks.
    """
    larger, passed, dust = [], set(), 0.0
    for case in _selected(GRID, CORE_GRID):
        for name, args, a, b in _record_of(spliced, splice_records, case)["excused"]:
            passed.add(name)
            dust = max(abs(a), abs(b), dust)
            if not max(abs(a), abs(b)) <= DUST:
                larger.append(f"{_case_id(*case)}: {name}{args} is {a} in S and {b} here")
    assert not larger, larger[:10]
    assert passed == PPB_CELLS, f"never needed: {sorted(PPB_CELLS - passed)}"
    assert dust > DUST / 1000.0, f"a floor of {DUST} for a dust of {dust}"


def test_every_cell_the_comparison_leaves_out_departs_from_s(spliced):
    """Each cell T2 leaves out is one it must.

    A cell exempted without need is compared nowhere, and an error in it passes.  So each S
    cell of :data:`SPLICE_EXEMPT`, and the oldest vintage's year where :func:`_compare`
    leaves it out, departs from S on one of two rows of the splice: the four-vintage point
    restated four years on, whose vintages S keys as it does no other point's, and the
    anchor cell three years on, whose S frame runs on past the row's, as its reports show.
    Each month, year and vintage is moved onto the row's clock as T2 moves them
    (:func:`_shared`): left where it is, a year of any cell would depart.  The conventions
    hold the spec's own exemptions so on the twins (T1).
    """
    s, sec = spliced
    names, needless = None, None
    for s_point, month in ((6, 48), (1, 36)):
        key = _row_key(sec, "derived", s_point, month)
        s_proj, row = s.point(s_point), projection(sec, key)
        try:
            names = {*(SPLICE_EXEMPT & set(s_proj.cells)), "ppb_vintage_first"}
            same = {name for name in names if not twin_mismatches(
                s_proj, row, t_offset=month, exempt=set(s_proj.cells) - {name}, atol=0.0,
                arg_map=_shared(s_proj, month, FRAME), codes=codes(row), limit=1)}
            needless = same if needless is None else needless & same
        finally:
            _release(sec, key)
    assert len(names) >= 14, names
    assert not needless, f"left out, and S's: {needless}"


# ---------------------------------------------------------------------------
# The points S itself opens in force


def test_every_twin_is_s_bit_for_bit(sec_model, s_model):
    """The twins of S's eleven points compute S's numbers to the last bit, ten in force.

    T1 compares a twin with S where both open a contract at issue, and S point 9 alone is
    new business: the other ten are in force at S's own valuation date, where S gives them a
    floor equal to the account, ledgers of 0 and equal vintages, and their twins open with
    those (FRLIB-SEC-PLAN.md §6.5).  So this test compares each as T1 would, every cell of
    S's at every argument S has cached, its vintages by their age and its claims' total
    under its code, first as the splice does (:func:`_cells_apart`), on any Python, and then
    for equality: the account and the count are one cell a month here and a chain of timings
    in S, and no other cell need round otherwise where ``sum()`` compensates, as the sums
    written out here do (:func:`_hold_the_sums_bits`).  Left out are the row, the input
    directory, S's count, which D5 gives another meaning, and on a point in force the two
    that S and SEC state differently: S's ``duration_mth(t)`` is ``t``, and its vintages are
    a count of equal ones.  The oldest of those is the year S's count reaches back to, four
    on point 6.

    SEC is read as committed, ``depletion_threshold`` at half a cent: no account of the
    eleven runs out, so the threshold, at any value under their least base, is S's rule.
    """
    apart = []
    for s_point in S_POINTS:
        theirs, twin = s_model.point(s_point), _row(sec_model, "twin", s_point, 0)
        left_out = set(TWIN_EXEMPT_DEFAULT)
        if s_point in NEW_BUSINESS:
            assert twin.duration_mth_init() == 0
        else:
            assert twin.duration_mth_init() == 12 * theirs.duration_init() > 0
            left_out |= {"duration_mth", "ppb_vintages_init"}
        if theirs.ppb_vintages_init() != 8:
            left_out |= {"ppb_vintage_first"}
        compared = [name for name in theirs.cells
                    if name not in left_out and len(theirs.cells[name])]
        unread = sorted(set(theirs.cells) - set(compared) - left_out)
        assert not unread, f"S point {s_point}: never evaluated, {unread}"
        assert _cells_apart(theirs, twin, 0, left_out, SPEC.twin_arg_map) == [], s_point
        if s_point not in NEW_BUSINESS:
            assert twin.pols_if_init() == theirs.pols_if_init() == twin.policy_count()
        apart += [f"S point {s_point}: {line}" for line in twin_mismatches(
            theirs, twin, exempt=left_out, rtol=0.0, atol=0.0, codes=codes(twin),
            arg_map=SPEC.twin_arg_map)]
    _hold_the_sums_bits()
    assert not apart, f"{len(apart)} values apart, first: {apart[:10]}"


def test_the_map_names_every_vintage_and_total_s_can_key():
    """The spec's ``twin_arg_map`` moves every key S's ledger can take to the age of the
    vintage it names, those carried before the valuation date among them and those past the
    ninth age, and S's claims total to its code, and skips none.

    ``fr_sec_support.twin_mismatches`` leaves out, without a word, a key its map answers
    ``None`` for, so a map that dropped a vintage would compare it nowhere and pass.
    """
    for name in ("ppb_vintage_pp", "ppb_vintage_release_pp"):
        for y, v in itertools.product(range(YEARS + 1), range(-8, YEARS + 1)):
            assert SPEC.twin_arg_map(name, (y, v)) == (y, y - v), (name, y, v)
    for t, kind in itertools.product((0, FRAME), (None, *KINDS)):
        assert SPEC.twin_arg_map("claims", (t, kind)) == (t, kind or "ALL"), (t, kind)


# The rates read on the contract's own clock: its age and its policy year, and what the two
# tables give at them.  Every other per-policy cell is the financial year's.
ON_CONTRACT = ("duration", "age", "policy_year", "mort_rate", "mort_rate_mth",
               "lapse_rate_base", "lapse_rate", "lapse_rate_mth")

# The S points valued inside a policy year, and how many months into it.
MID_YEAR = (1, 7, 9, 10)
MTHS_IN = (1, 6, 11)


def _mid_year_rows(cases):
    """The twins of ``cases``, ``(S point, m)``, in force ``m`` months more than whole
    years.

    S holds a point in force whole years, and opens on its anniversary, so no row the
    generator writes is valued inside its policy year.  Each here is the twin's row with
    ``m`` months added to its ``duration_mth``, labelled ``100 *`` its ``point_id`` ``+ m``,
    and the twin's vintages, or, on the new-business point, S's equal ones, aged 1 to 8.
    Returns the rows and their vintages, in the columns of the two files.
    """
    table, held, rows, vintages = _committed(), _vintages(), [], []
    for p, m in cases:
        label = 100 * p + m
        row = table.loc[[p]].assign(duration_mth=int(table.at[p, "duration_mth"]) + m,
                                    ppb_vintages_init=0, policy_id=f"FR-AVE-{label}")
        rows.append(row.set_axis([label]).rename_axis("point_id"))
        mine = held[held["point_id"] == p]
        if mine.empty and table.at[p, "ppb_pp_init"] > 0.0:
            mine = pd.DataFrame({"age": range(1, 9), "ppb_vintage_pp_init":
                                 table.at[p, "ppb_pp_init"] / 8.0})
        vintages.append(mine.assign(point_id=label)[list(held.columns)])
    return pd.concat(rows), pd.concat(vintages)


@pytest.fixture(scope="module")
def mid_year(tmp_path_factory):
    """Each S point of :data:`MID_YEAR` valued :data:`MTHS_IN` months into a policy year.

    SEC's table holds each point's twin three times over (:func:`_mid_year_rows`), and S's
    each point twice, as shipped, in force ``d`` years, and again in force ``d + 1``,
    labelled ``100 +`` its own.  The surrender rates step every policy year.
    """
    root, table = tmp_path_factory.mktemp("mid_year"), _s_table()
    after = table.loc[list(MID_YEAR)]
    after = after.assign(duration_init=after["duration_init"] + 1,
                         policy_id=after["policy_id"] + "-AFTER")
    s = mx.read_model(temp_inputs(
        root / "s", model_path(TWIN), model_points=pd.concat(
            [table, after.set_axis([100 + p for p in MID_YEAR]).rename_axis("point_id")]),
        edits={"lapse_table.csv": _stepping_lapse}), name=_name("mid_s"))
    rows, vintages = _mid_year_rows([(p, m) for p in MID_YEAR for m in MTHS_IN])
    sec = mx.read_model(_sec_inputs(root / "sec", rows, {
        VINTAGES: vintages, "lapse_table.csv": _stepping_lapse}), name=_name("mid"))
    yield s, sec
    _close(sec)
    _close(s)


@pytest.mark.parametrize("s_point", MID_YEAR)
def test_a_point_valued_inside_its_policy_year(mid_year, s_point):
    """The two years step apart: the financial year on 31 December, the contract's when due.

    A contract issued in May and valued at the year's close has its anniversaries inside the
    financial year.  The crediting, the PPB, the path and the expenses run on the financial
    year, and every one of those cells is S's of the same point, bit for bit, whatever the
    month of issue.  The attained age and the policy year step on the contract's own clock,
    ``duration_mth(t) // 12`` (V10), so a rate is S's of the point in force ``d`` years
    until the anniversary, ``12 - m`` months into each financial year, and S's of the same
    point in force ``d + 1`` from then on, bit for bit too.  The count and the flows, which
    no S point has, are built here from S's amounts and those rates, month by month.  The
    dynamic surrender term stays on the financial year (FRLIB-SEC-PLAN.md §6.5), and the
    check that twelve monthly decrements compound to the annual ones holds in each month,
    where one that took the twelve months of a financial year at one rate would fail.  SEC
    stands at its shipped ``depletion_threshold``, no account here running out.

    The bits of what is struck on the mean account, a cell of the financial year and the two
    surrender rates the dynamic term reaches, are S's where ``sum()`` compensates, as the
    sum written out here does (:func:`_hold_the_sums_bits`).  So one that parts is first
    held to the splice's tolerance (:func:`_cells_apart`), a rate to 1e-12, on any Python,
    and the bits last; every other rate is held to the bit on any.
    """
    s, sec = mid_year
    before, after = _point(s, s_point), _point(s, 100 + s_point)
    for proj in (before, after):
        sweep(proj)
    left_out = (set(TWIN_EXEMPT_DEFAULT) | COUNTED | RESIDUALS | set(ON_CONTRACT)
                | {"policy_id", "duration_init", "duration_mth", "ppb_vintages_init"})
    count, amounts, apart = float(before.pols_if_init()), before.result_cf(), []
    for m in MTHS_IN:
        x = _point(sec, 100 * s_point + m)
        sweep(x)
        bits = twin_mismatches(before, x, exempt=left_out, rtol=0.0, atol=0.0,
                               codes=codes(x), arg_map=SPEC.twin_arg_map)
        assert not bits or _cells_apart(before, x, 0, left_out, SPEC.twin_arg_map) == [], m
        apart += [f"{m} months in, {line}" for line in bits]
        pols, frame, checked = count, x.result_cf(), 0
        for t in range(FRAME):
            due = after if t % 12 + m >= 12 else before
            for name in ON_CONTRACT:
                mine, theirs = x.cells[name](t), due.cells[name](t)
                if name in ("lapse_rate", "lapse_rate_mth") and mine != theirs:
                    apart.append(f"{m} months in, {name}({t}): S {theirs}, SEC {mine}")
                    theirs = pytest.approx(theirs, rel=1e-12, abs=0.0)
                assert mine == theirs, (m, name, t)
            checked += due is after
            q, w = due.mort_rate_mth(t), due.lapse_rate_mth(t)
            want = {
                "pols_if": pols, "premiums": pols * before.prem_to_av_mth_pp(t),
                "withdrawals": pols * before.withdrawals_mth_pp(t),
                "claims_death": pols * q * before.db_pp(t),
                "claims_lapse": pols * (1.0 - q) * w * before.cv_pp(t),
                "expenses": pols * before.expenses_mth_pp(t),
                "int_credited": pols * before.int_credited_mth_pp(t),
                "soc_levy": pols * before.soc_levy_mth_pp(t)}
            for column, value in want.items():
                assert frame.at[t, column] == pytest.approx(value, rel=1e-12, abs=0.0), (
                    m, column, t)
            pols *= (1.0 - q) * (1.0 - w)
        assert checked == YEARS * m and set(want) < set(frame.columns) == set(amounts)
        assert _checks(x) == [], m
        steps = [t for t in range(1, 24) if x.age(t) != x.age(t - 1)]
        assert steps == [12 - m, 24 - m], (m, steps)
    _hold_the_sums_bits()
    assert not apart, f"{len(apart)} values apart, first: {apart[:10]}"


# ---------------------------------------------------------------------------
# What a projection reads of its past


def test_the_opening_state_is_all_a_year_reads_of_the_years_before(sec_model):
    """Nothing crosses a 31 December but the columns a row opens with (K14).

    A row restated at a later date opens with the account, the PPB and its vintages, the
    floor, the two ledgers and the count, and is right only if a projection reads nothing
    else of its past: a rate last declared, a payment last made, or an inflation accrued
    would be history the row does not hold.  So over three committed points, each instant
    ``12 Y`` of the frame is taken as a valuation date, and every read is found that crosses
    it, from a call standing in financial year ``Y`` or later to one of a month or a year
    before (:func:`_calls`).  Each is made by a cell of :data:`STATE_CELLS`, at the instant
    itself, month ``12 Y`` or year ``Y``, the balance that a row valued then would open
    with; and every one of those cells makes one, at every ``Y`` inside the frame.
    """
    for case in (("derived", 1, 36), ("derived", 8, 108), ("derived", 10, 84)):
        x = _row(sec_model, *case)
        other, made = [], {name: set() for name in STATE_CELLS}
        for name, at, read in _calls(x):
            t, y = at.get("t"), at.get("y")
            if t is None and y is None:
                continue
            for cell, args in read:
                u, z = args.get("t"), args.get("y")
                stands = t // 12 if t is not None else y
                behind = u // 12 if u is not None else z
                if behind is None or behind >= stands:
                    continue
                if (name in STATE_CELLS and behind == stands - 1
                        and t in (None, 12 * stands)):
                    made[name].add(stands)
                else:
                    other.append(f"{name}{tuple(at.values())} -> "
                                 f"{cell}{tuple(args.values())}")
        assert not other, f"{case}: history no row opens with, {sorted(set(other))[:10]}"
        for name, years in made.items():
            assert years - {YEARS} == set(range(1, YEARS)), (case, name, sorted(years))
        assert x.ts_net(0) > 0.0 and len(x.cells["ts_net"]) >= YEARS


# ---------------------------------------------------------------------------
# D11's R1 and R2, and D3's closed-form clock


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(spliced,
                                                                        splice_records,
                                                                        grid):
    """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

    Each is a rule of how the model computes, not of what, so no number shows a breach,
    and on a twin the two clocks start together and hide it from T1 too.  The splice's rows
    are points in force at every valuation date T2 names, the variants among them, and
    points issued later, and on each the reports, the checks and the full sweep are run
    first (:func:`_rule_breaches`):

    * R1: no cell holds a negative argument, a month, a year, a code or a vintage's age,
      where S names the vintages by the years they were carried in, which for every one a
      contract brings are below 0.  modelx evaluates a negative month or year without
      complaint, and a compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).
    * R1's look-back stops at ``t_entry()``, and at ``y_entry()`` for the years: no cell
      evaluated from then on read a month, or a year, before it.  On a point issued later a
      recursion based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
      argument goes negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, or by a financial year after its own; and none evaluated at year ``y`` read
      beyond the instant that closes it.
    * The year's closing statement is struck on 31 December: no month before its last reads
      any of it but the dynamic surrenders, which every row on the books shows doing so.
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``FRLIB_SEC_FULL=1``.  The checks hold on
    every one of them too.
    """
    cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
    found = {what: [] for what in ("negative", "early", "ahead", "declared", "raised")}
    failed, idle, broken = [], [], []
    for case in cases:
        record, where = _record_of(spliced, splice_records, case), _case_id(*case)
        for what, lines in found.items():
            lines += [f"{where}: {line}" for line in record[what]]
        broken += [f"{where}: {check}" for check in record["checks"]]
        if record["failed"]:
            failed.append(f"{where}: {record['failed']}")
        elif record["calls"] < 40 * FRAME or not record["within"]:
            idle.append(f"{where}: {record['calls']} calls read, {record['within']} of the "
                        f"dynamic surrenders'")
    assert cases, f"the {grid} grid has no rows"
    assert not failed, f"rows that raised: {failed[:10]}"
    assert not idle, f"rows the scan read too little of: {idle[:10]}"
    assert not found["raised"], f"calls that raised: {found['raised'][:10]}"
    assert not found["negative"], f"called at a negative: {found['negative'][:10]}"
    assert not found["early"], f"read before issue from the books: {found['early'][:10]}"
    assert not found["ahead"], f"read too far ahead: {found['ahead'][:10]}"
    assert not found["declared"], f"read before it is struck: {found['declared'][:10]}"
    assert not broken, f"checks that do not hold: {broken[:10]}"


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.  The point has been in force five years.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.  A
      forward recursion, through ``t - 1``, finds the month before already cached and stays
      shallow, which is why D3 is asserted on its own.  A backward recursion over the frame,
      through ``t + 1``, keeps every step within the look-ahead but opens a chain as long as
      the frame, which a compiled model would run on the C stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 60 + 500
    assert record["keys"] == [500]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"
    assert record["swept"] == len(_committed())


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the first month's rates, the
# year's crediting statement, the vintages' array and Data's first reads of its tables.  A
# cold net_cf in the last month runs 11 cells beyond the count's chain, the count at the
# frame's end 17 and the account 5.  Any chain of two cells a month runs a frame's length
# beyond.
CHAIN_OVERHEAD = 17

# Each chain of the model and the call that heads it, made cold on a read of its own: (the
# cell, the timing it takes or None, the month or year it is asked at, the chain it opens
# from a contract's first month or year).  The count, the account, the floor and the two
# ledgers run one cell a month; so does the base an exit is charged on, back to its
# 1 January and on through the account.  The PPB's balance runs one a year, and a year of
# the account's months beside it, which its first statement reads; and its ledger, which
# adds the oldest vintage first, one a year through that one's nine ages, and then the
# account back from the year that vintage was carried in.
CHAIN_HEADS = (
    ("net_cf", None, FRAME - 1, lambda entry: FRAME - 1 - entry),
    ("pols_if", None, FRAME, lambda entry: FRAME - entry),
    ("pols_if_at", "BEF_NB", FRAME, lambda entry: FRAME - entry),
    ("av_pp", None, FRAME, lambda entry: FRAME - entry),
    ("guar_floor_pp", None, FRAME, lambda entry: FRAME - entry),
    ("soc_levy_cum_pp", None, FRAME, lambda entry: FRAME - entry),
    ("pb_cum_pp", None, FRAME, lambda entry: FRAME - entry),
    ("pm_ytd_pp", None, FRAME - 1, lambda entry: FRAME - 1 - entry),
    ("ts_net", None, YEARS - 1, lambda entry: FRAME - 12 - entry),
    ("ppb_pp", None, YEARS, lambda entry: YEARS - entry // 12 + 12),
    ("ppb_ledger_pp", None, YEARS, lambda entry: 9 + 12 * (YEARS - 9) - entry))

# The heads asked of the points but the first: the deepest, and one of each kind of chain.
FEW_HEADS = ("net_cf", "guar_floor_pp", "ppb_pp")

# The rows they are asked on, by label, and each one's t_entry(): S point 1's twin and S
# point 10's, in force, on either guarantee, and S point 9's, issued at the horizon's edge.
COLD_ROWS = {1: 0, 10: 0, 9: 120}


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


def _cold_rows():
    """The rows of :data:`COLD_ROWS` and their vintages: the twins of S points 1 and 10 as
    committed, and S point 9's issued 120 months after the valuation date."""
    rows = _committed().loc[list(COLD_ROWS)].assign(duration_mth=[60, 144, -120])
    rows.at[9, "scenario_id"] = "base"
    held = _vintages()
    return rows, held[held["point_id"].isin(COLD_ROWS)]


@pytest.fixture(scope="module")
def cold_calls(tmp_path_factory):
    """Each chain called cold: ``{(label, cell): (proj_len, t_entry, args, deepest,
    recursed)}``, the last two as :func:`_cold_stack` gives them.

    Each of :data:`CHAIN_HEADS` is called on S point 1's twin, and :data:`FEW_HEADS` on the
    two other rows of :data:`COLD_ROWS`, each on a read of its own, on which nothing is
    cached, with modelx's recursion limit where the module leaves it.
    """
    rows, held = _cold_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows, {VINTAGES: held})
    calls = {}
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        for label, (cell, timing, at, _) in itertools.product(COLD_ROWS, CHAIN_HEADS):
            if label != 1 and cell not in FEW_HEADS:
                continue
            fresh = mx.read_model(folder, name=_name("cold"))
            try:
                p = _point(fresh, label)
                args = (at,) if timing is None else (at, _code(p, timing))
                calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                      *_cold_stack(p, cell, args))
            finally:
                _close(fresh)
    return calls


def test_every_chain_runs_one_cell_a_month_from_a_cold_start(cold_calls):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so a
    chain of two cells a month, which gives the same numbers, needs twice the stack on every
    platform (F7); ``Euro_FR_S``'s account runs four cells a month and its count three.  On
    a model just read, nothing is cached, so modelx's stack trace counts how deep a call
    runs, against one cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more:
    each of :data:`CHAIN_HEADS` at the end of the frame, ``net_cf``, the deepest call a
    report makes, among them (:func:`cold_calls`).  The frame is the valuation date's, 480
    months at ``proj_years_max``, so a contract in force runs the longest chain, on either
    guarantee, and one issued 120 months on, the horizon's edge, one that stops there: those
    two are asked :data:`FEW_HEADS`.
    """
    chains, found = {cell: chain for cell, _, _, chain in CHAIN_HEADS}, []
    for (label, cell), (months, entry, args, deepest, _) in cold_calls.items():
        assert (months, entry) == (FRAME, COLD_ROWS[label]), label
        chain = chains[cell](entry)
        if not chain <= deepest <= chain + CHAIN_OVERHEAD:
            found.append(f"point {label}: {cell}{args} cold runs {deepest} cells deep, "
                         f"where one cell a month back to t_entry() {entry} is {chain} and "
                         f"{CHAIN_OVERHEAD} more are allowed")
    assert not found, found
    assert len(cold_calls) == len(CHAIN_HEADS) + 2 * len(FEW_HEADS)


# The builtins that make text of what they are given, and the methods that make text of
# what they are called on, or join or format it (_text_faults), as uklib's and jplib's have
# them (UKLIB-SEC-PLAN.md, M10).
TEXT_CALLS = frozenset({"str", "repr", "ascii", "format", "chr", "hex", "oct", "bin"})
TEXT_METHODS = frozenset({"format", "format_map", "join", "hex", "__str__", "__repr__",
                          "__format__", "__mod__", "__add__"})

# The cells the chains recurse through, one a chain: the count, the account, the floor, the
# two ledgers, the base an exit is charged on, and the PPB, its balance, its vintages and
# what each gives up, which the ones older than it are taken off.  Each must be among those
# the test below checks.
CHAIN_CELLS = frozenset({"pols_if_at", "av_pp", "guar_floor_pp", "soc_levy_cum_pp",
                         "pb_cum_pp", "pm_ytd_pp", "ppb_pp", "ppb_vintage_pp",
                         "ppb_vintage_release_pp"})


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
    numbers, ``t % 12``, builds none.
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
    each level: a refusal formatted inside a recursive cell takes the C stack of its whole
    chain (UKLIB-SEC-PLAN.md K12).  So every refusal of this model whose message is
    formatted sits in a cell no chain recurses through: ``proj_len()``, which every report
    reads first; ``net_cf``, which heads the count's chain; and ``ppb_vintage_pp_init``,
    which stands at the foot of the vintages'.  A cell the stack held twice or more at any
    point of the calls of :func:`cold_calls` is one a chain recurses through, or one of a
    year's statement, which the next year's opens: none of them may raise other than one
    exception on one string constant, nor build text anywhere in its formula
    (:func:`_text_faults`).  :data:`CHAIN_CELLS` must be among them, or the test would check
    less than it says.
    """
    recursed = frozenset().union(*(held for *_, held in cold_calls.values()))
    assert CHAIN_CELLS <= recursed, sorted(CHAIN_CELLS - recursed)
    found = {name: faults for name in sorted(recursed)
             if (faults := _text_faults(sec_model.Projection.cells[name].formula.source))}
    assert not found, found
    assert _text_faults(sec_model.Projection.cells["net_cf"].formula.source), (
        "the scan finds no text in net_cf, whose refusal is formatted")


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths and surrenders alone.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, BEF_DECR)``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, BEF_NB)``, is the two outflows of month ``t``, to 1e-12 of the
    point's count, and the count after deaths, ``BEF_LAPSE``, is the first less the deaths.
    And S's end-of-month count, ``pols_if_at(t, AFT_DECR)``, is exactly the count carried
    into the next month before its new business, in every month: the two are one product in
    one order.  The euro fund has no term, so what the last month leaves is what is still in
    force at the horizon, above 0 and ``pols_if(proj_len())``; a month later is outside the
    frame, and holds nothing.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        near = 1e-12 * max(p.policy_count(), 1.0)
        bef_nb, bef_decr, bef_lapse, aft = (_code(p, c) for c in TIMINGS)
        for t in range(p.proj_len()):
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert abs(moved - p.pols_death(t) - p.pols_lapse(t)) <= near, (point_id, t)
            assert abs(p.pols_if_at(t, bef_lapse) - p.pols_if_at(t, bef_decr)
                       + p.pols_death(t)) <= near, (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        end = p.proj_len()
        assert p.pols_if(end) == p.pols_if_at(end, bef_nb) > 0.0, point_id
        assert p.pols_if(end + 1) == p.pols_if_at(end + 1, bef_nb) == 0.0, point_id
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end)), point_id
        carried = (pols["pols_if"] - pols[OUTFLOWS].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= near).all(), point_id


def test_result_pols_holds_the_cells_it_names(sec_model):
    """``result_pols()`` is each month's counts, rates and balances, S having no such
    report.

    On every committed point each column is the cells of its name, exactly, at the month of
    the row, and ``ppb_pp``, a financial-year balance, at the year of it, so that it steps
    each January; and ``pols_new_biz`` holds the count in the issue month of a contract not
    yet in force and 0 in every other.  T1 compares none of it, since S has no frame to set
    beside it.
    """
    months = range(FRAME)
    for key, row in zip(point_keys(sec_model), _committed().itertuples()):
        p = projection(sec_model, key)
        pols = p.result_pols()
        for column in RESULT_POLS:
            cell = p.cells[column]
            want = [cell(t // 12 if column == "ppb_pp" else t) for t in months]
            assert list(pols[column]) == want, (row.Index, column)
        issue = -row.duration_mth if row.duration_mth <= 0 else None
        assert list(pols["pols_new_biz"]) == [
            row.policy_count if t == issue else 0.0 for t in months], row.Index


def test_result_cf_annual_is_the_frame_by_financial_year(sec_model):
    """``result_cf_annual()`` sums the twelve months of each financial year.

    On every committed point its rows are the 40 financial years from the valuation date,
    ``y`` from 0, each the sum of its twelve months, its ``pols_if`` the count in the first
    of them.  On a point issued later the years before issue are rows of zeros, as the
    months are, so that row ``y`` is the same calendar year on every point, and a block's
    annual frame is the points' frames summed.
    """
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        df, annual = p.result_cf(), p.result_cf_annual()
        assert annual.index.name == "y" and list(annual.index) == list(range(YEARS))
        assert list(annual.columns) == list(df.columns), point_id
        for y in annual.index:
            months = df.loc[12 * y:12 * y + 11]
            assert len(months) == 12
            assert annual.at[y, "pols_if"] == months["pols_if"].iloc[0], (point_id, y)
            flows = months.drop(columns="pols_if").sum()
            assert ((annual.loc[y, flows.index] - flows).abs()
                    <= 1e-12 * flows.abs()).all(), (point_id, y)
    later = _row(sec_model, "future", 9, -24).result_cf_annual()
    assert (later.loc[:1] == 0.0).all().all() and later.at[2, "pols_if"] == 1.0


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5


def _switched_on(table):
    """The table with every contract term S's points ship at 0 in force on every point: a
    guaranteed rate of 2 %, an entry charge, and `versements` and `rachats partiels`, the
    last from the second financial year where a point has none."""
    draws = table["wd_pp"].where(table["wd_pp"] > 0.0, 1000.0)
    start = table["wd_start_year"].where(table["wd_start_year"] < YEARS, 1)
    return table.assign(tmg_rate=0.02, prem_charge_rate=0.02, wd_pp=draws,
                        wd_start_year=start,
                        prem_gross_pp=table["prem_gross_pp"].where(
                            table["prem_gross_pp"] > 0.0, 1200.0))


def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table with :func:`_switched_on`'s terms on every point, so that the TMG's
    cost, an entry charge and the withdrawals reach every count, is read as it stands and
    again with every count multiplied by :data:`COUNT_FACTOR`, each over :data:`SHORT_YEARS`
    years.  On every point the cash flows of ``result_cf`` and ``result_cf_annual`` and the
    counts of ``result_pols`` are 2.5 times the first's, element by element, to 1e-12
    relative: a scaled count is a computed float, which may come back from the CSV within
    two ulps (``fr_sec_support``'s module docstring).  ``result_pb``, the crediting
    statement of one policy, and ``result_pols``'s rates and balances are the first's
    exactly.  Every other cell of :data:`COUNTED` is 2.5 times the first's too, at every
    argument the sweep of the first cached: the count at each timing, the account of the
    point, the claims of each kind and their total among them, and the two residuals, a
    rounding about 0
    on that many policies, to 1e-9 of the point's account.  And every cell outside
    :data:`COUNTED` agrees bit for bit at every argument that sweep cached.  So a flow that
    dropped the count, or read it as whole policies, which a table of counts of 1 hides from
    every comparison with S and a count doubled hides here, fails, and so does a charge
    spread over the policies in force (USLIB-SEC-PLAN.md §5.2, T4, precised at M11).  Each
    counted cell but the residuals is nonzero on some point.
    """
    table = _switched_on(_committed())
    frame = {"proj_years": SHORT_YEARS}
    base = _set_refs(mx.read_model(_sec_inputs(tmp_path / "base", table),
                                   name=_name("counted")), frame)
    scaled = _set_refs(mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled")), frame)
    counted, nonzero, topped = sorted(COUNTED - set(REPORTS)), set(), 0
    try:
        for key, scaled_key in zip(point_keys(base), point_keys(scaled)):
            one, many = projection(base, key), projection(scaled, scaled_key)
            _sweep_s(one)
            topped += sum(one.insurer_topup_pp(y) > 0.0 for y in range(SHORT_YEARS))
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                held = (list(b.columns) if report == "result_pb"
                        else PER_POLICY if report == "result_pols" else [])
                flows = [c for c in b.columns if c not in held]
                want = COUNT_FACTOR * b[flows]
                bad = ((d[flows] - want).abs() > 1e-12 * want.abs()).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                assert d[held].equals(b[held]), (key, report)
            for name in counted:
                floor = 1e-9 * one.av_pp_init() * many.policy_count()
                for args in _cached_args(one.cells[name]):
                    want = COUNT_FACTOR * one.cells[name](*args)
                    got = many.cells[name](*args)
                    assert abs(got - want) <= (floor if name in RESIDUALS else 0.0) + (
                        1e-12 * abs(want)), (key, name, args, got, want)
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
    assert topped > 2 * SHORT_YEARS, f"the guarantee cost the insurer {topped} years alone"


def _year_on(p):
    """The columns that restate ``p``, a point on the books at ``t = 0``, a year on: what
    this model carries into its month 12, a 31 December close, before that month's own event
    (D6); and its vintages then, as rows of the companion."""
    start, late = p.wd_start_year(), p.scenario_id() + "-ON"
    columns = dict(
        duration_mth=p.duration_mth(12), policy_count=p.pols_if_at(12, _code(p, "BEF_NB")),
        av_pp_init=p.av_pp(12), ppb_pp_init=p.ppb_pp(1), ppb_vintages_init=0,
        guar_floor_pp_init=p.guar_floor_pp(12), soc_levy_cum_pp_init=p.soc_levy_cum_pp(12),
        pb_cum_pp_init=p.pb_cum_pp(12), wd_start_year=max(start - 1, 0), scenario_id=late)
    held = [(a, p.ppb_vintage_pp(1, a)) for a in range(1, 9)]
    return columns, [(a, v) for a, v in held if v > 1e-9]


def _a_year_on(paths):
    """The paths with a copy of each re-based a year on, its first year dropped."""
    moved = paths[paths["y"] >= 1]
    return pd.concat([paths, moved.assign(
        y=moved["y"] - 1, scenario_id=moved["scenario_id"] + "-ON")])


def test_a_point_restated_a_year_on_continues_its_own_flows(tmp_path):
    """The state a point carries into a year is the state its year opens with (T4, D6).

    Each committed point on the books at ``t = 0``, and two more valued inside their policy
    year (:func:`_mid_year_rows`), is restated at the next 31 December, opened with what
    this model carries into its month 12 (:func:`_year_on`): its count,
    ``pols_if_at(12, "BEF_NB")``; the account, the floor and the two ledgers; the PPB and
    its vintages, each a year older; the withdrawals a year nearer; and its path re-based.
    The restatement must continue the point's own frames, its row ``t`` the point's row
    ``t + 12``, in the four reports and over the years both have, one fewer than
    :data:`SHORT_YEARS`, to 1e-9 relative with no absolute floor but :data:`DUST` on the
    PPB's columns.  Scaling every count alike cannot see a flow weighted by the count a
    point opened with rather than the one in force in its month, and the splice sees only
    S's states: this sees both, on this model's own, in force less than a whole number of
    years among them.  It runs at an inflation of 0, since expense inflation, on the
    valuation clock, would step a year apart by design (D7).
    """
    table, held = _committed(), _vintages()
    extra, extra_held = _mid_year_rows(((1, 6), (9, 11)))
    table, held = pd.concat([table, extra]), pd.concat([held, extra_held])
    refs = {"expense_inflation": 0.0, "proj_years": SHORT_YEARS}
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path / "base", table, {VINTAGES: held}),
                                    name=_name("year_on")), refs)
    rows, vintages, pairs, frames = [], [held], [], {}
    try:
        for label in table.index[table["duration_mth"] >= 0]:
            p, moved = _point(model, label), 5000 + label
            columns, open_vintages = _year_on(p)
            rows.append(table.loc[[label]].assign(**columns).set_axis([moved]).rename_axis(
                "point_id"))
            vintages.append(pd.DataFrame(open_vintages, columns=held.columns[1:]).assign(
                point_id=moved)[list(held.columns)])
            pairs.append((label, moved))
            frames[label] = {r: p.cells[r]() for r in REPORTS}
            _release(model, _key(model, label))
    finally:
        _close(model)
    assert len(pairs) == 21, pairs
    assert {table.at[label, "duration_mth"] % 12 for label, _ in pairs} == {0, 6, 11}
    companions = {VINTAGES: pd.concat(vintages[1:]), PATHS: _a_year_on}
    restated = _set_refs(mx.read_model(_sec_inputs(
        tmp_path / "on", pd.concat(rows), companions), name=_name("year_on")), refs)
    found, compared = [], 0
    try:
        for label, moved in pairs:
            p = _point(restated, moved)
            for report, frame in frames[label].items():
                step = 12 if report in ("result_cf", "result_pols") else 1
                mine = p.cells[report]().iloc[:len(frame) - step]
                compared += len(mine)
                for columns, atol in _floored(frame.columns, ("pols_new_biz",)):
                    found += [f"point {label} restated as {moved}, {report}: {line}"
                              for line in frame_mismatches(frame, mine, t_offset=step,
                                                           atol=atol, columns=columns)]
            _release(restated, _key(restated, moved))
    finally:
        _close(restated)
    assert not found, found[:20]
    assert compared == len(pairs) * 2 * 13 * (SHORT_YEARS - 1)


def test_the_checks_close_on_ten_million_policies(tmp_path):
    """``check_pols_roll_fwd`` and ``check_av_roll_fwd`` scale their tolerances with the
    count, and close at 1e7.

    A residual is rounding on that many policies, so the first check holds it to 1e-10 times
    ``max(policy_count(), 1)`` and the second to 1e-9 times the fund of them all.
    ``Euro_FR_S`` scales by ``pols_if_init()``, which here is 0 on a point issued at the
    valuation date, the count entering as new business.  So every committed point is
    projected from a copy where each counts ten million policies, over :data:`SHORT_YEARS`
    years, the count being largest as it opens: both checks close on each, and on some point
    issued at the valuation date or later the largest residual of each exceeds what S's
    scale would allow it, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4,
    precised at M10).
    """
    table = _committed()
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                                    name=_name("ten_million")), {"proj_years": SHORT_YEARS})
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            p = projection(model, key)
            assert p.policy_count() == 1e7
            assert p.check_pols_roll_fwd() is True, point_id
            assert p.check_av_roll_fwd() is True, point_id
            if p.pols_if_init() == 0.0:
                for check, unscaled in (("check_pols_roll_fwd_resid", 1e-10),
                                        ("check_av_roll_fwd_resid", 1e-9)):
                    if max(abs(p.cells[check](t)) for t in range(p.proj_len())) > unscaled:
                        past.add(check)
            _release(model, key)
    finally:
        _close(model)
    assert past == {"check_pols_roll_fwd_resid", "check_av_roll_fwd_resid"}, past


# Contracts whose amounts run far past the euros Euro_FR_S bounds a residual in, and one of
# a cent, as _with_rows takes them; and the paths three of them are on: one that returns
# nothing, one that returns ten billion times the fund in its fourth year, and one that
# returns nothing until the frame's last year.
_THIRD = 1e9 / 3.0
_NIL = {"scenario_id": "nil", "guarantee_form": "gross"}
_ALL_8 = dict.fromkeys(range(1, 9), 0.0)
EXTREMES = {
    # a euro at issue, and a billion a year paid in, on a guaranteed rate of 2 %
    101: (("twin", 9, 0), {"av_pp_init": 1.0, "guar_floor_pp_init": 1.0,
                           "prem_gross_pp": 1e9, "tmg_rate": 0.02}, {}),
    # a cent, its floor at what it was before levies, and 1e13 a year paid in and drawn out
    102: (("derived", 1, 96), {
        **_NIL, "av_pp_init": 0.01, "soc_levy_cum_pp_init": 0.04,
        "guar_floor_pp_init": 0.05, "prem_gross_pp": 1e13, "wd_pp": 1e13}, {}),
    # a euro beside a PPB of eleven billion, given up whole within eight years: three
    # vintages whose sum rounds down alike whether sum compensates, as from Python 3.12 on,
    # or not, so that the balance closes below 0 on every version
    103: (("derived", 1, 60), {
        **_NIL, "av_pp_init": 1.0, "guar_floor_pp_init": 1.0, "soc_levy_cum_pp_init": 0.0,
        "pb_cum_pp_init": 0.0, "ppb_pp_init": 1.1e10, "prem_gross_pp": 0.0, "wd_pp": 0.0,
        "ts_target": 0.0}, {**_ALL_8, 8: 333333333.33, 5: 10333333333.37, 2: 333333333.3}),
    # the anchor cell, and ten billion times its fund in one year
    104: (("derived", 1, 60), {"scenario_id": "rich"}, {}),
    # a hundred policies issued on a thousand billion each, drawn out in four years
    105: (("twin", 9, 0), {
        **_NIL, "policy_count": 100.0, "av_pp_init": 1e12, "guar_floor_pp_init": 1e12,
        "prem_gross_pp": 0.0, "wd_pp": 3e11, "wd_start_year": 0}, {}),
    # levies withheld of a third of that beside the anchor cell's account
    106: (("derived", 1, 96), {
        **_NIL, "soc_levy_cum_pp_init": 1000.0 * _THIRD,
        "guar_floor_pp_init": 1000.0 * _THIRD}, {}),
    # a cent, nothing paid in and nothing drawn
    107: (("twin", 9, 0), {"av_pp_init": 0.01, "guar_floor_pp_init": 0.01,
                           "ppb_pp_init": 0.0, "prem_gross_pp": 0.0}, {}),
    # a hundred euros, credited a billion times that in one year, all of it levied
    108: (("derived", 1, 60), {
        "av_pp_init": 100.0, "guar_floor_pp_init": 100.0, "soc_levy_cum_pp_init": 0.0,
        "pb_cum_pp_init": 0.0, "ppb_pp_init": 1e11, "prem_gross_pp": 0.0, "wd_pp": 0.0,
        "soc_levy_rate": 1.0}, {**_ALL_8, 5: 1e11}),
}

# Two whose amounts pass the largest float: an account in the frame's last month, and a fund
# of ten billion policies as it opens.
OVERFLOWING = {
    111: (("derived", 1, 96), {"scenario_id": "late", "guarantee_form": "gross",
                               "av_pp_init": 1.5e308, "ts_target": 0.3,
                               "prem_gross_pp": 0.0, "wd_pp": 0.0}, {}),
    112: (("derived", 1, 96), {"av_pp_init": 1e300, "policy_count": 1e10}, {}),
}


def _extreme_paths(paths):
    """The committed paths with the three more :data:`EXTREMES` and :data:`OVERFLOWING` are
    on."""
    base = paths[paths["scenario_id"] == "base"]
    returns = {"nil": 0.0, "rich": base["r_fin"].where(base["y"] != 3, 1e10),
               "late": 0.4 * (base["y"] >= SHORT_YEARS - 1)}
    return pd.concat([paths, *(base.assign(scenario_id=name, r_fin=r_fin)
                               for name, r_fin in returns.items())])


@pytest.fixture(scope="module")
def extremes(tmp_path_factory):
    """Euro_FR_SEC with the contracts of :data:`EXTREMES` and :data:`OVERFLOWING` beside the
    committed points, over :data:`SHORT_YEARS` years."""
    table, held = _with_rows({**EXTREMES, **OVERFLOWING})
    model = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("extremes"), table, {
        VINTAGES: held, PATHS: _extreme_paths}), name=_name("extremes"))
    yield _set_refs(model, {"proj_years": SHORT_YEARS})
    _close(model)


def _past_s_bounds(p):
    """What ``Euro_FR_S`` would refuse of point ``p``'s rounding, by its own bounds: 1e-9 of
    the account the point opens with, for the fund and the allocation; and for the rest a
    fixed 1e-9, 1e-8 or 1e-6 of a euro."""
    months, years = range(p.proj_len()), range(p.proj_len() // 12)
    fund, account = (max(p.av_pp_init() * n, 1.0) for n in (p.pols_if_init(), 1.0))
    furthest = {
        "the fund": max(abs(p.check_av_roll_fwd_resid(t)) for t in months) / (1e-9 * fund),
        "the PPB below 0": max(-p.ppb_pp(y) for y in years) / 1e-9,
        "the PPB and its vintages": max(
            abs(p.ppb_ledger_pp(y) - p.ppb_pp(y)) for y in years) / 1e-8,
        "the PPB's roll-forward": max(abs(
            p.ppb_pp(y + 1) - p.ppb_pp(y) - p.ppb_dotation_pp(y) + p.ppb_release_pp(y))
            for y in years) / 1e-8,
        "the allocation": max(
            abs(p.check_pb_allocation_resid(y)) for y in years) / (1e-9 * account),
        "the ratchet": max(abs(p.check_cliquet_resid(y)) for y in years) / 1e-8,
        "the floor": max(p.check_guar_floor_resid(t) for t in months) / 1e-6}
    return {what for what, times in furthest.items() if times > 1.0}


def test_the_checks_close_on_contracts_of_any_size(extremes):
    """Every check closes on a contract of a cent and on one of a thousand billion.

    Rounding grows with the amounts, and ``Euro_FR_S``'s bounds do not, or grow with the
    account the point opens with alone, so its checks fail a contract that pays in much more
    than it opens with, though nothing is wrong.  Here each tolerance is a share of the
    largest amount the identity has reached, S's bound at the least.  On the contracts of
    :data:`EXTREMES` every check closes; and on one or another of them each comparison S's
    checks make fails by S's own bound (:func:`_past_s_bounds`), so that the share is what
    closes it.
    """
    past = set()
    for label in EXTREMES:
        p = _point(extremes, label)
        assert _checks(p) == [], label
        past |= _past_s_bounds(p)
        _release(extremes, _key(extremes, label))
    assert past == {"the fund", "the PPB below 0", "the PPB and its vintages",
                    "the PPB's roll-forward", "the allocation", "the ratchet",
                    "the floor"}, past


def test_an_account_past_the_largest_float_fails_a_check(extremes):
    """No check calls a contract right whose account, or fund, is past the largest float.

    A tolerance that is a share of an infinite amount is infinite, and every residual is
    within it, so each comparison asks that its tolerance be a finite number too.  The
    account that passes the largest float as the frame's last year is credited fails the
    fund's check and the floor's, in the last month and at its close; the fund of ten
    billion policies fails its own from the first (:data:`OVERFLOWING`).
    """
    p, q = (_point(extremes, label) for label in OVERFLOWING)
    try:
        last = p.proj_len()
        assert p.av_pp(last - 1) < p.av_pp(last) == math.inf
        assert _checks(p) == ["check_av_roll_fwd", "check_guar_floor"]
        assert q.av(0) == math.inf and _checks(q) == ["check_av_roll_fwd"]
    finally:
        for label in OVERFLOWING:
            _release(extremes, _key(extremes, label))


# Three contracts whose amounts pass the largest number in single precision, 3.4e38, as a
# frame of one year closes, and are ordinary ones in double: an account of 3e38 credited a
# third of that, so that it and the fund handed on pass it; a PPB of 3e38 that the year's
# dotation takes past it and the release of the vintage due brings back below; and a PB
# credited since issue of 3.3e38, which the year's takes past it.  The assets return a half.
PAST_SINGLE = {
    121: (("derived", 1, 96), {
        **_NIL, "scenario_id": "half", "av_pp_init": 3e38, "ts_target": 0.3}, {}),
    122: (("derived", 1, 96), {
        **_NIL, "scenario_id": "half", "av_pp_init": 1e38, "ts_target": 0.0,
        "ppb_pp_init": 3e38}, {8: 2e38, 1: 1e38}),
    123: (("derived", 1, 96), {
        **_NIL, "scenario_id": "half", "av_pp_init": 1e38, "ts_target": 0.3,
        "pb_cum_pp_init": 3.3e38}, {}),
}
# The check each contract's amount is a tolerance of.  The fifth such check, of the year's
# allocation, has none: whichever amount of its own is infinite, the mean account, the
# statutory minimum or the release, the rate the year credits is no number or infinite, and
# the residual, which holds it with either sign, is no number either, and fails.
SINGLE_CHECKS = {"check_av_roll_fwd": 121, "check_guar_floor": 121,
                 "check_ppb_roll_fwd": 122, "check_cliquet": 123}


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:invalid value encountered:RuntimeWarning")
def test_an_account_past_single_precision_fails_its_check(tmp_path):
    """No check calls a contract right whose amounts are past the largest number in single
    precision, in which a Reference given so computes.

    Beside such a number numpy casts the largest double to an infinity, so a tolerance met
    by it bare is within it, infinite as it is, and every residual within the tolerance.  On
    the contracts of :data:`PAST_SINGLE`, with ``expense_maint`` given as numpy's single,
    everything the check compares is within what it states, one tolerance of which is
    infinite, and the check fails (:data:`SINGLE_CHECKS`): the bound on the tolerance is all
    that fails it.  And in double each contract passes every check.
    """
    def paths(table):
        base = table[table["scenario_id"] == "base"]
        return pd.concat([table, base.assign(scenario_id="half", r_fin=0.5)])

    table, held = _with_rows(PAST_SINGLE)
    model = mx.read_model(_sec_inputs(tmp_path, table, {VINTAGES: held, PATHS: paths}),
                          name=_name("past_single"))
    try:
        _set_refs(model, {"proj_years": 1.0})
        for label in PAST_SINGLE:
            assert _checks(_point(model, label)) == [], label
        shipped = model.Projection.expense_maint
        _set_refs(model, {"expense_maint": np.float32(shipped)})
        for check, label in SINGLE_CHECKS.items():
            p = _point(model, label)
            if check == "check_ppb_roll_fwd":
                stated = [max(1e-12 * p.ppb_pp(y), 1e-8) for y in (0, 1, 1)]
                compared = [*(p.ppb_ledger_pp(y) - p.ppb_pp(y) for y in (0, 1)),
                            p.ppb_pp(1) - p.ppb_pp(0) - p.ppb_dotation_pp(0)
                            + p.ppb_release_pp(0)]
            else:
                stated = _tolerances(p, check)
                compared = [p.cells[f"{check}_resid"](at) for at in range(len(stated))]
            assert math.inf in stated, check
            assert all(abs(x) <= tol for x, tol in zip(compared, stated)), check
            assert p.cells[check]() is False, check
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 11 the twins of S's points, 9 the one issued at
# the valuation date; 12, 13 and 14, the anchor cell at 36, 60 and 96; 15, the four-vintage
# point at 48; 16, the low path at 72; 17, the high one at 108; 18, the new business a year
# on; 19, the drawdown at 84; and 20 and 21, issued 12 and 24 months on.  A {file} in a
# message is the table's filename: every case is read by one model, from a file of its own
# (the malformed fixture).  Each value refused is the next one past what its rule accepts:
# the next float, or the next whole number, on each side of the rule that has one, so that a
# rule drawn wider by anything lets it by.


def _drop(column):
    """The table without ``column``, or, for its label, under another name."""
    if column == "point_id":
        return lambda table: table.rename_axis("point")
    return lambda table: table.drop(columns=column)


def _relabel(old, new):
    return lambda table: table.rename(index={old: new})


# The columns a formula or a check reads, in the order Data asks for them; and the one a
# label alone returns, which Data does not ask for.
COLUMNS = ("point_id", "policy_count", "duration_mth", "sex", "issue_age", "av_pp_init",
           "ppb_pp_init", "ppb_vintages_init", "guar_floor_pp_init",
           "soc_levy_cum_pp_init", "pb_cum_pp_init", "prem_gross_pp", "prem_charge_rate",
           "wd_pp", "wd_start_year", "fee_rate", "tmg_rate", "ts_target", "soc_levy_rate",
           "guarantee_form", "avance_on", "scenario_id")
LABEL_COLUMNS = ("policy_id",)
RATES = ("prem_charge_rate", "fee_rate", "tmg_rate", "ts_target", "soc_levy_rate")

_BLANK = float("nan")
_AT = "; it is not at point_id "
_ID = ("{file}: point_id must be a whole number below 2**53; it is not on line ")
_COUNT = "{file}: policy_count must be a number, 0 or more" + _AT
_MONTHS = "{file}: duration_mth must be a whole number of months below 2**53" + _AT
_ADVANCE = ("{file}: avance_on must be 0: the terms of an avance are unpublished, and no "
            "point electing one is projected" + _AT)
_WHOLE = " must be a whole number below 2**53, 0 or more" + _AT
_RATE = " must be a number from 0 to 1" + _AT
_FROM_0 = " must be a number, 0 or more" + _AT
_ACCOUNT = "{file}: av_pp_init must be a number above 0" + _AT
_PPB = "{file}: ppb_pp_init must be a number, 0 or more to a cent" + _AT
_FINITE = "{file}: guar_floor_pp_init must be a finite number" + _AT
_NOT_YET = " on a contract not yet in force, duration_mth 0 or less"
_SPLIT = ("{file}: ppb_vintages_init must be from 1 to 8" + _NOT_YET + ", the equal "
          "vintages its PPB is split across" + _AT)
_LISTED = ("{file}: ppb_vintages_init must be 0 on a contract in force, whose vintages are "
           "in ppb_vintages_sec.csv" + _AT)
_FLOOR = ("{file}: guar_floor_pp_init must be at most av_pp_init plus "
          "soc_levy_cum_pp_init, the account before levies, to two cents" + _AT)
_SCENARIO = ("{file}: scenario_id must be a scenario_id of fin_rate_table_sec.csv" + _AT)
_OPEN = ("{file}: the path of scenario_id must be open by the first financial year the "
         "contract is on the books, 0 or -duration_mth / 12" + _AT)

MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in COLUMNS],
    ("no column, of two missing, but the first", _then(_drop("scenario_id"), _drop("sex")),
     "{file} has no sex column"),
    ("a text point_id", _relabel(12, "anchor"), _ID + "[13]"),
    ("a point_id a float off a whole number", _then(
        _relabel(5, ABOVE_5), _relabel(6, BELOW_5)), _ID + "[6, 7]"),
    ("a point_id of 2**53, and of -2**53", _then(
        _relabel(1, 2 ** 53), _relabel(2, -2 ** 53)), _ID + "[2, 3]"),
    ("a repeated point_id", _relabel(13, 12),
     "{file}: point_id [12] appears more than once"),
    ("a blank count", _set("policy_count", [14], _BLANK), _COUNT + "[14]"),
    ("a text count", _set("policy_count", [1, 15], "two"), _COUNT + "[1, 15]"),
    ("a negative count", _set("policy_count", [19], BELOW_0), _COUNT + "[19]"),
    ("an infinite count", _set("policy_count", [13], math.inf), _COUNT + "[13]"),
    ("a duration a float off a whole number", _then(
        _set("duration_mth", [13], ABOVE_5), _set("duration_mth", [17], BELOW_5)),
     _MONTHS + "[13, 17]"),
    ("a blank duration", _set("duration_mth", [13, 17], _BLANK), _MONTHS + "[13, 17]"),
    ("a text duration", _set("duration_mth", [16], "six"), _MONTHS + "[16]"),
    ("an infinite duration", _set("duration_mth", [16], math.inf), _MONTHS + "[16]"),
    ("a duration of 2**53, and of -2**53", _then(
        _set("duration_mth", [18], WHOLE), _set("duration_mth", [21], -WHOLE)),
     _MONTHS + "[18, 21]"),
    ("issued past the horizon, a month and a year", _then(
        _set("duration_mth", [9], -121), _set("duration_mth", [20], -132)),
     "{file}: duration_mth must be -120 or more, a contract issued at most 120 months "
     "after the valuation date" + _AT + "[9, 20]"),
    *[(f"issued {k} months on, off a 1 January", _set("duration_mth", [21], -k),
       "{file}: duration_mth must be a multiple of 12 on a contract issued after the "
       "valuation date, which is issued on a 1 January" + _AT + "[21]")
      for k in (1, 6, 23)],
    ("an unknown sex", _set("sex", [8], "X"),
     "{file}: sex must be M or F" + _AT + "[8]"),
    ("a blank sex", _set("sex", [8, 9], _BLANK),
     "{file}: sex must be M or F" + _AT + "[8, 9]"),
    ("an unknown guarantee", _set("guarantee_form", [2, 13], "brute"),
     "{file}: guarantee_form must be net or gross" + _AT + "[2, 13]"),
    ("a blank guarantee", _set("guarantee_form", [10], _BLANK),
     "{file}: guarantee_form must be net or gross" + _AT + "[10]"),
    ("an advance", _set("avance_on", [4, 14], 1), _ADVANCE + "[4, 14]"),
    ("an advance a float off 0", _then(
        _set("avance_on", [4], ABOVE_0), _set("avance_on", [5], BELOW_0)),
     _ADVANCE + "[4, 5]"),
    ("a blank advance", _set("avance_on", [21], _BLANK), _ADVANCE + "[21]"),
    ("a text advance", _set("avance_on", [21], "no"), _ADVANCE + "[21]"),
    *[(f"{column} {what}", _set(column, points, value),
       f"{{file}}: {column}" + _WHOLE + str(points))
      for column, points in (("issue_age", [7]), ("wd_start_year", [1, 12]),
                             ("ppb_vintages_init", [9]))
      for what, value in (("a float past 5", ABOVE_5), ("a float short of 5", BELOW_5),
                          ("blank", _BLANK), ("in text", "five"), ("below 0", -1),
                          ("of 2**53", WHOLE))],
    *[(f"{column} {what}", _set(column, [3, 18], value),
       f"{{file}}: {column}" + _RATE + "[3, 18]")
      for column in RATES
      for what, value in (("above 1", ABOVE_1), ("below 0", BELOW_0), ("blank", _BLANK),
                          ("in text", "2.3%"))],
    *[(f"an account {what}", _set("av_pp_init", [13], value), _ACCOUNT + "[13]")
      for what, value in (("of 0", 0.0), ("of -1000", -1000.0), ("that is blank", _BLANK),
                          ("without end", math.inf), ("in text", "100k"))],
    ("no initial versement on new business", _set("av_pp_init", [9, 20], 0.0),
     _ACCOUNT + "[9, 20]"),
    *[(f"{column} {what}", _set(column, [6, 19], value),
       f"{{file}}: {column}" + _FROM_0 + "[6, 19]")
      for column in ("prem_gross_pp", "wd_pp", "soc_levy_cum_pp_init", "pb_cum_pp_init")
      for what, value in (("below 0", BELOW_0), ("blank", _BLANK), ("infinite", math.inf),
                          ("in text", "some"))],
    *[(f"a PPB {what}", _set("ppb_pp_init", [5], value), _PPB + "[5]")
      for what, value in (("more than a cent below 0", math.nextafter(-0.01, -1.0)),
                          ("that is blank", _BLANK), ("without end", math.inf),
                          ("in text", "none"))],
    *[(f"a floor {what}", _set("guar_floor_pp_init", [19], value), _FINITE + "[19]")
      for what, value in (("that is blank", _BLANK), ("without end", math.inf),
                          ("of minus infinity", -math.inf), ("in text", "net"))],
    ("a floor a float off the versement at issue", _then(
        _set("guar_floor_pp_init", [9], math.nextafter(5000.0, 0.0)),
        _set("guar_floor_pp_init", [20], math.nextafter(5000.0, 6000.0))),
     "{file}: guar_floor_pp_init must be av_pp_init" + _NOT_YET + _AT + "[9, 20]"),
    *[(f"{column} at issue", _set(column, [9, 21], ABOVE_0),
       f"{{file}}: {column} must be 0" + _NOT_YET + _AT + "[9, 21]")
      for column in ("soc_levy_cum_pp_init", "pb_cum_pp_init")],
    ("a PPB below 0 at issue", _set("ppb_pp_init", [20], BELOW_0),
     "{file}: ppb_pp_init must be 0 or more" + _NOT_YET + _AT + "[20]"),
    *[(f"a PPB split across {n} at issue", _set("ppb_vintages_init", [9, 20], n),
       _SPLIT + "[9, 20]") for n in (0, 9)],
    ("equal vintages in force, one and eight", _then(
        _set("ppb_vintages_init", [1], 1), _set("ppb_vintages_init", [18], 8)),
     _LISTED + "[1, 18]"),
    ("a floor past the account before levies, on either garantie", _then(
        _set("av_pp_init", [13, 19], 1e5), _set("soc_levy_cum_pp_init", [13, 19], 1000.0),
        _set("guar_floor_pp_init", [13, 19], 101000.02 + HAIR)), _FLOOR + "[13, 19]"),
    ("a scenario the file lacks", _set("scenario_id", [7, 16], "lower"),
     _SCENARIO + "[7, 16]"),
    ("a blank scenario", _set("scenario_id", [8], _BLANK), _SCENARIO + "[8]"),
    ("a path that opens a year after the issue", _set("scenario_id", [20], "base-F24"),
     _OPEN + "[20]"),
    ("a path that opens after the valuation date, in force",
     _set("scenario_id", [1, 9], "base-F12"), _OPEN + "[1, 9]"),
    # Two faults, of which the first rule's is named.
    ("a count and a duration", _then(_set("duration_mth", [2], _BLANK),
                                     _set("policy_count", [3], _BLANK)), _COUNT + "[3]"),
    ("an advance on an account of 0", _then(_set("av_pp_init", [2], 0.0),
                                            _set("avance_on", [3], 1)), _ADVANCE + "[3]"),
    ("a floor and a scenario", _then(
        _set("scenario_id", [2], "lower"), _set("guar_floor_pp_init", [3], 2e5)),
     _FLOOR + "[3]"),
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
    """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5)."""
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
    extract each label is another, and each case's message names the extract's; a label that
    is itself at fault is named by its line, which no relabelling moves.
    """
    model, files, relabel = malformed_extract
    model.Data.model_point_file = files[case]
    _refused(model.Data.model_point_table,
             _relabelled(message, relabel).format(file=files[case]))


# The malformed vintages, each the committed file with one fault, as (case, the edit, the
# message).  The file is read by its lines, so a refusal names the lines, the header line 1,
# but for the last rule, which holds each point's ppb_pp_init to its vintages and names the
# points.  The rows are, by point: 1 on lines 2 to 9, one an age; 6 on 34 to 37, its four;
# 16 on 91, one vintage; 17 on 92 to 99; and 18 on 100 to 105.


def _line(line, **columns):
    """An edit that writes each of ``columns`` on ``line`` of the file."""
    def edit(held):
        out = held.astype(object)
        for column, value in columns.items():
            out.at[line - 2, column] = value
        return out
    return edit


def _more(**columns):
    """An edit that adds a row at the end of the file, on line 107."""
    return lambda held: pd.concat([held, pd.DataFrame([columns])], ignore_index=True)


_WHOLE_KEY = " must be a whole number below 2**53; it is not on line "
_NO_POINT = "ppb_vintages_sec.csv: point_id "
_AGES = ("ppb_vintages_sec.csv: age must be from 1 to 8, the financial years since the one "
         "the vintage was carried in; it is not on line ")
_TWICE = "ppb_vintages_sec.csv: each point_id and age must have one row; "
_AMOUNT = ("ppb_vintages_sec.csv: ppb_vintage_pp_init must be a number, 0 or more; it is "
           "not on line ")
_SUM = (f"{TABLE}: ppb_pp_init must be the sum of the point's vintages in "
        "ppb_vintages_sec.csv, to half a cent an amount and half a cent more; it is not at "
        "point_id ")

MALFORMED_VINTAGES = [
    *[(f"no {column} column", lambda held, column=column: held.drop(columns=column),
       f"ppb_vintages_sec.csv has no {column} column")
      for column in ("point_id", "age", "ppb_vintage_pp_init")],
    *[(f"{column} {what}", _line(91, **{column: value}),
       f"ppb_vintages_sec.csv: {column}" + _WHOLE_KEY + "[91]")
      for column in ("point_id", "age")
      for what, value in (("blank", _BLANK), ("in text", "ten"),
                          ("a float past 5", ABOVE_5), ("a float short of 5", BELOW_5),
                          ("of 2**53", WHOLE), ("of -2**53", -WHOLE))],
    ("two points of none", _then(_line(3, point_id=99), _line(92, point_id=40)),
     _NO_POINT + f"[40, 99] on line [3, 92] is no point of {TABLE}"),
    ("a contract issued at the valuation date, and one later",
     _then(_line(2, point_id=9), _line(9, point_id=21)),
     _NO_POINT + "[9, 21] on line [2, 9] is a contract not yet in force, whose vintages "
     "are ppb_vintages_init equal ones"),
    *[(f"an age of {age}", _then(_line(9, age=age), _line(106, age=age)),
       _AGES + "[9, 106]") for age in (0, 9, -1)],
    ("an age twice", _line(3, age=1), _TWICE + "point_id 1 age 1 is on line [2, 3]"),
    ("two ages twice, one three times", _then(
        _line(4, age=1), _line(3, age=1), _more(point_id=16, age=7,
                                                ppb_vintage_pp_init=1.0)),
     _TWICE + "point_id 1 age 1 is on line [2, 3, 4]; point_id 16 age 7 is on line "
              "[91, 107]"),
    *[(f"a vintage {what}", _then(_line(34, ppb_vintage_pp_init=value),
                                  _line(105, ppb_vintage_pp_init=value)),
       _AMOUNT + "[34, 105]")
      for what, value in (("below 0", BELOW_0), ("that is blank", _BLANK),
                          ("without end", math.inf), ("in text", "a third"))],
    ("a balance without its vintages", lambda held: held[held["point_id"] != 6],
     _SUM + "[6]"),
    # Points 1 and 2 have eight vintages of 500 and a balance of 4,000, nine amounts: 4.5
    # cents, and half a cent more.
    ("nine amounts more than five cents apart, either way", _then(
        _line(2, ppb_vintage_pp_init=500.05 + HAIR),
        _line(17, ppb_vintage_pp_init=499.95 - HAIR)), _SUM + "[1, 2]"),
    # Point 5 has no PPB, a balance of 0 and here one vintage, and point 16 one vintage of
    # its balance, two amounts each: a cent, and half a cent more.
    ("two amounts more than a cent and a half apart", _then(
        _line(91, ppb_vintage_pp_init=22.672241377711543 + 0.015 + HAIR),
        _more(point_id=5, age=8, ppb_vintage_pp_init=0.015 + HAIR)), _SUM + "[5, 16]"),
    ("two faults, the first rule's named", _then(_line(9, age=9), _line(2, point_id=99)),
     _NO_POINT + f"[99] on line [2] is no point of {TABLE}"),
]


@pytest.fixture(scope="module")
def malformed_vintages(tmp_path_factory):
    """One model, and beside it every file of :data:`MALFORMED_VINTAGES`, under names of
    their own, which each case points ``Data.ppb_vintages_file`` at; ``(model, files)``."""
    root = tmp_path_factory.mktemp("malformed_vintages")
    temp_inputs(root, model_path(SEC))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED_VINTAGES):
        files[case] = f"vintages_{number:02d}_sec.csv"
        edit(_vintages()).to_csv(root / files[case], index=False, lineterminator="\n")
    assert len(files) == len(MALFORMED_VINTAGES), "two cases under one name"
    model = mx.read_model(root / SEC, name=_name("malformed_vintages"))
    yield model, files
    _close(model)


@pytest.mark.parametrize("case, edit, message", MALFORMED_VINTAGES,
                         ids=[c[0] for c in MALFORMED_VINTAGES])
def test_a_malformed_vintage_is_refused_naming_its_line(malformed_vintages, case, edit,
                                                        message):
    """``Data.ppb_vintages()`` refuses the file, naming the fault, and the projection with
    it (D6, T5)."""
    model, files = malformed_vintages
    model.Data.ppb_vintages_file = files[case]
    message = message.replace(VINTAGES, files[case])
    _refused(model.Data.ppb_vintages, message)
    _refused(_point(model, 1).result_cf, message)


def test_a_vintage_of_an_extract_is_refused_naming_its_label(tmp_path):
    """The refusals of the vintages name the extract's labels and its lines (T5).

    The committed table is relabelled :data:`EXTRACT_LABELS`, and its vintages with it, in
    the reverse order of the committed file: a balance that is not its vintages' sum names
    the point by its label, and a vintage of no point its line in the file as it stands.
    """
    table, held = _committed(), _vintages()
    relabel = dict(zip(table.index, EXTRACT_LABELS))
    held = held.assign(point_id=held["point_id"].map(relabel))[::-1].reset_index(drop=True)
    folder = _sec_inputs(tmp_path, table.rename(index=relabel), {VINTAGES: held})
    path = folder.parent / VINTAGES
    model = mx.read_model(folder, name=_name("extract_vintages"))
    try:
        assert len(model.Data.ppb_vintages()) == 18
        line = len(held) + 2                    # one line past the file's last
        for edit, message in (
                (lambda h: h.assign(ppb_vintage_pp_init=h["ppb_vintage_pp_init"].where(
                    h["point_id"] != relabel[16], 1.0)), _SUM + f"[{relabel[16]}]"),
                (lambda h: pd.concat([h, pd.DataFrame([{
                    "point_id": 16, "age": 1, "ppb_vintage_pp_init": 1.0}])]),
                 _NO_POINT + f"[16] on line [{line}] is no point of {TABLE}")):
            edit(held).to_csv(path, index=False, lineterminator="\n")
            model.Data.ppb_vintages.clear()
            _refused(model.Data.ppb_vintages, message)
    finally:
        _close(model)


# Data.future_horizon_mth's values, and what the committed table, whose future points are
# issued 12 and 24 months on, does at each: None where it reads, or the refusal's kind, a
# contract issued "later" than the horizon, "none" at all to be issued, or the horizon "off"
# its domain, a whole number of months, 0 or more, below 2**53, whichever type it is written
# in.
HORIZONS = [(24, None), (23, "later"), (11, "later"), (0, "none"), (24.0, None),
            *((value, "off") for value in (-1, BELOW_5, ABOVE_5, math.nan, math.inf,
                                           -math.inf, WHOLE)),
            (WHOLE - 1, None), (120, None)]


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a contract issued later than it, and 0 refuses
    all.

    The committed table's two future points are the new-business one issued 12 and 24
    months on.  They read at the shipped 120 months and at 24, the shortest horizon that
    admits both; the later is refused at 23, by name, and both at 11.  At 0 the model takes
    no future new business, D4's fallback for a product that cannot support it, and the
    message says so.  A horizon that is not a whole number of months, 0 or more, below
    ``2**53``, is itself refused, a NaN and an infinity among them: either would admit every
    contract.  A whole number written as a float, ``24.0``, reads as 24 does, and
    ``2**53 - 1``, the largest whole number the compiled model holds exactly, reads;
    ``2**53`` does not.  Setting the Reference clears the table, so each value is read
    afresh.
    """
    message = {
        "later": TABLE + ": duration_mth must be -{0} or more, a contract issued at most "
                         "{0} months after the valuation date; it is not at point_id {1}",
        "none": TABLE + ": duration_mth must be 0 or more: this model takes no future new "
                        "business; it is not at point_id {1}",
        "off": "future_horizon_mth must be a whole number of months, 0 or more, below "
               "2**53, not {2}"}
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        for horizon, kind in HORIZONS:
            model.Data.future_horizon_mth = horizon
            if kind is None:
                assert len(model.Data.model_point_table()) == len(_committed()), horizon
                continue
            beyond = [p for p, k in ((20, 12), (21, 24)) if horizon < k]
            _refused(model.Data.model_point_table,
                     message[kind].format(horizon, beyond, float(horizon)))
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


CHECKS = ("check_av_roll_fwd", "check_ppb_roll_fwd", "check_ppb_clock",
          "check_pols_roll_fwd", "check_decrements_compound", "check_pb_allocation",
          "check_cliquet", "check_guar_floor")


def test_the_checks_are_all_named(sec_model):
    """:data:`CHECKS` is every check the model has, so a refusal is asked of each, and
    :data:`RESIDUALS` the residual of each and no other cell, since T2 floors them."""
    cells = sec_model.Projection.cells
    assert set(CHECKS) == {name for name in cells if name.startswith("check_")
                           and not name.endswith("_resid")}
    assert RESIDUALS == {f"{check}_resid" for check in CHECKS} < set(cells)


# What the model does not project, refused by proj_len(), as (case, the table's edit, the
# References set, the point, the message, and whether the point projects at the shipped
# References).  Data reads any whole age, as Euro_FR_S does, so each reads.  The contract
# opens at 18 (product-spec.md, the issue ages), and the frame is 40 years at most, which
# the compiled caches are sized from.  Each bound is refused just past it here, and
# accepted at it in the edges test; and each bound, moved past a committed twin, refuses it,
# which at the shipped bound projects: the Reference is what refuses it.
NOT_PROJECTED = [
    ("an issue age of 17", _set("issue_age", [9], 17), {}, 9,
     "point_id 9: the issue age, 17, is below issue_age_min, 18", False),
    ("an issue age below a bound raised to 46", None, {"issue_age_min": 46}, 9,
     "point_id 9: the issue age, 45, is below issue_age_min, 46", True),
    ("a frame of 41 years", None, {"proj_years": 41}, 1,
     "point_id 1: the frame, proj_years 41, is longer than proj_years_max, 40", True),
    ("a frame past a bound lowered to 39", None, {"proj_years_max": 39}, 1,
     "point_id 1: the frame, proj_years 40, is longer than proj_years_max, 39", True),
    ("issued as the frame ends", None, {"proj_years": 2}, 21,
     "point_id 21: the contract is issued 24 months after the valuation date, at or past "
     "the end of the frame, month 24", True),
    ("issued past the frame", None, {"proj_years": 1}, 21,
     "point_id 21: the contract is issued 24 months after the valuation date, at or past "
     "the end of the frame, month 12", True),
    ("an age past the mortality table's last", None, {"omega_age": 121}, 1,
     "point_id 1: omega_age, 121, is not an age mort_table.csv rates for sex M, 18 to 120",
     True),
    ("an age before its first", None, {"omega_age": 17}, 9,
     "point_id 9: omega_age, 17, is not an age mort_table.csv rates for sex F, 18 to 120",
     True),
    ("an issue age admitted that the table does not rate", _set("issue_age", [9], 17),
     {"issue_age_min": 17}, 9,
     "point_id 9: the attained age, 17, is below 18, the first mort_table.csv rates for "
     "sex F", False),
    ("a future issue at an age the table does not rate", _set("issue_age", [20], 17),
     {"issue_age_min": 0}, 20,
     "point_id 20: the attained age, 17, is below 18, the first mort_table.csv rates for "
     "sex F", False),
]


@pytest.mark.parametrize("case, edit, refs, point, message, ships", NOT_PROJECTED,
                         ids=[c[0] for c in NOT_PROJECTED])
def test_a_point_the_frame_does_not_admit_is_refused_by_proj_len(tmp_path, case, edit,
                                                                 refs, point, message,
                                                                 ships):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.5).

    ``Euro_FR_S`` projects any issue age its table reaches, and past it raises the table's
    ``KeyError``, and it takes any number of years.  Here the frame refuses the point, with
    every report and check: each bound just past it, and each bound moved past a committed
    twin, which projects at the shipped one, on a model read afresh.  A bound off by one, or
    a refusal lost, lets a point through.  The table reads either way.
    """
    model = _read_edited(tmp_path, edit or (lambda t: t))
    try:
        _set_refs(model, refs)
        assert len(model.Data.model_point_table()) == len(_committed())
        for name in (*REPORTS, *CHECKS):
            _refused(_point(model, point).cells[name], message)
    finally:
        _close(model)
    if ships:
        shipped = mx.read_model(model_path(SEC), name=_name("bound"))
        try:
            assert len(_point(shipped, point).result_cf()) == FRAME
        finally:
            _close(shipped)


def test_a_contract_in_force_needs_no_rate_below_its_attained_age(rewritten, tmp_path):
    """A table that begins at a contract's attained age projects it, however young it was
    issued, and one that begins a year later refuses it, naming the age it has.

    ``Euro_FR_S`` reads the table at the attained age alone, so the frame asks for no other:
    point 1, issued at 55 and five years in force, on men rated from 60 on is the shipped
    point 1, bit for bit.
    """
    shipped = _point(rewritten, 1)
    assert (shipped.issue_age(), shipped.duration_init(), shipped.sex()) == (55, 5, "M")
    for first in (60, 61):
        model = _read_edited(tmp_path / str(first), lambda t: t, {
            MORT: lambda t: t[(t["sex"] == "F") | (t["age"] >= first)]})
        try:
            p = _point(model, 1)
            if first == 60:
                for name in REPORTS:
                    assert p.cells[name]().equals(shipped.cells[name]()), name
            else:
                _refused(p.result_cf, "point_id 1: the attained age, 60, is below 61, the "
                                      "first mort_table.csv rates for sex M")
        finally:
            _close(model)


def test_a_sex_rated_at_one_age_is_read_at_it_at_every_later_one(rewritten, tmp_path):
    """A table that rates one age of a sex, ``omega_age`` set to it, projects a contract of
    that age at its rate throughout, as ``Euro_FR_S`` reads it: a run of one age is a run.
    """
    shipped = _point(rewritten, 1)
    model = _read_edited(tmp_path, lambda t: t, {
        MORT: lambda t: t[(t["sex"] == "F") | (t["age"] == shipped.age(0))]})
    try:
        p = _point(_set_refs(model, {"omega_age": float(shipped.age(0))}), 1)
        assert {p.mort_rate(t) for t in range(p.proj_len())} == {shipped.mort_rate(0)}
        assert _checks(p) == []
    finally:
        _close(model)


def test_a_sex_the_mortality_table_lacks_is_refused_by_proj_len(tmp_path):
    """A table without one sex reads, and refuses the points of that sex, naming them.

    Each sex runs over its own ages, so a table that holds men alone is a whole one, and
    projects them; a woman's point is refused by the frame rather than by the ``KeyError``
    of its first month, and ``run_sec.py --block``, run beside the table, asks every point
    for its frame first: it fails naming the point, and prints nothing before.
    """
    men = {"mort_table.csv": lambda rates: rates[rates["sex"] == "M"]}
    model = _read_edited(tmp_path, lambda t: t, men)
    message = "point_id 9: mort_table.csv rates no age for sex F"
    try:
        assert _checks(_point(model, 1)) == []
        for name in (*REPORTS, *CHECKS):
            _refused(_point(model, 9).cells[name], message)
    finally:
        _close(model)
    shutil.copy(model_path(SEC).parent / "run_sec.py", tmp_path / "run_sec.py")
    done = _run_sec(tmp_path / "run_sec.py", "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert message in done.stderr.decode(errors="replace")


# ---------------------------------------------------------------------------
# The domain of each Reference, NaN and infinity outside every one: refused by name, where
# the frame is asked for (D8, "not finite, refused everywhere").  Euro_FR_S checks none of
# them: a NaN expense prints a NaN account, and a count of years written 40.5 a KeyError.
# Each case is (id, the References set, the point, the message of the refusal, what the
# reports do), the last one of :func:`_domain`'s: None where every report is held whole and
# finite, "frame" where proj_len() alone is asked, a number past the largest float being
# met in a report; and one text, where that is what the reports refuse the point with.  Each
# is refused at a value written as an int too, which the message prints as the float it is,
# as the compiled model, which holds a C double, does.  And each a finite number is asked of
# is refused at an infinity in single precision, beside which numpy casts the largest double
# to an infinity too, so that a bare comparison with it lets one through.


def _domain(ref, rule, accepted, refused, point=1):
    """The DOMAINS cases of ``ref``: each of ``accepted`` is accepted, and its reports do
    what ``accepted`` maps it to; each of ``refused`` is refused by the domain's ``rule``,
    and NaN and the infinities by it too."""
    message = f"point_id {point}: {ref} must be {rule}, not {{}}"
    if not isinstance(accepted, dict):
        accepted = dict.fromkeys(accepted)
    cases = [(f"{ref}={value!r}", {ref: value}, point, None, report)
             for value, report in accepted.items()]
    return cases + [(f"{ref}={value!r}", {ref: value}, point,
                     message.format(float(value)), None)
                    for value in (*refused, math.nan, math.inf, -math.inf)]


FRAME_ALONE = "frame"
_FROM_0_FINITE = "a finite number, 0 or more"
_FROM_0_WHOLE = "a whole number below 2**53, 0 or more"
_FROM_1_WHOLE = "a whole number below 2**53, 1 or more"
_NOT_WHOLE = (-1, BELOW_5, ABOVE_5, WHOLE, 1e300)
_SINGLE = np.float32("inf")
_LARGEST = int(WHOLE - 1)
DOMAINS = [
    *_domain("issue_age_min", _FROM_0_WHOLE, {0: None, 55.0: None, WHOLE - 1: (
        f"point_id 1: the issue age, 55, is below issue_age_min, {_LARGEST}")}, _NOT_WHOLE),
    *_domain("proj_years_max", _FROM_1_WHOLE, {40.0: None, WHOLE - 1: None, 1: (
        "point_id 1: the frame, proj_years 40, is longer than proj_years_max, 1")},
             (0, *_NOT_WHOLE)),
    *_domain("proj_years", _FROM_1_WHOLE, {1: None, 40.0: None, WHOLE - 1: (
        f"point_id 1: the frame, proj_years {_LARGEST}, is longer than proj_years_max, "
        f"40")}, (0, *_NOT_WHOLE)),
    *_domain("omega_age", _FROM_0_WHOLE, {
        18: None, 120.0: None,
        0: "point_id 1: omega_age, 0, is not an age mort_table.csv rates for sex M, 18 to "
           "120",
        WHOLE - 1: f"point_id 1: omega_age, {_LARGEST}, is not an age mort_table.csv rates "
                   f"for sex M, 18 to 120"}, _NOT_WHOLE),
    *_domain("mort_be_factor", _FROM_0_FINITE, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("expense_maint", _FROM_0_FINITE, {0.0: None, BIG: FRAME_ALONE},
             (BELOW_0, -1, _SINGLE)),
    *_domain("expense_prop_rate", _FROM_0_FINITE, {0.0: None, BIG: FRAME_ALONE},
             (BELOW_0, -1, _SINGLE)),
    *_domain("expense_inflation", "a finite number, -1 or more", {
        -1.0: None, BIG: FRAME_ALONE}, (math.nextafter(-1.0, -2.0), -2, _SINGLE)),
    *_domain("lapse_dyn_a", _FROM_0_FINITE, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
    *_domain("lapse_dyn_tol", "a finite number", (BIG, -BIG), (_SINGLE, -_SINGLE)),
    *_domain("lapse_cap", "a number from 0 to 1", (0.0, 1.0), (BELOW_0, ABOVE_1, 2)),
    *_domain("depletion_threshold", _FROM_0_FINITE, (0.0, BIG), (BELOW_0, -1, _SINGLE)),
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
    """Every report of ``proj`` has a row a month, or a year, of its frame, in finite
    floats."""
    for name in REPORTS:
        frame = proj.cells[name]()
        assert len(frame) == proj.proj_len() // (
            12 if name in ("result_cf_annual", "result_pb") else 1) > 0, (case, name)
        assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, name)


@pytest.mark.parametrize("case, refs, point, message, report", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_each_reference_is_held_to_its_domain_at_both_edges(domain_model, case, refs, point,
                                                            message, report):
    """``proj_len()`` holds each Reference to its domain, NaN and the infinities outside it.

    ``Euro_FR_S`` checks none of them, and off its domain each projects a negative expense
    or surrender rate, a power that changes sign each year, or a NaN that a comparison
    loses: a NaN ``lapse_cap`` reads as no cap at all, and a NaN ``lapse_dyn_tol`` as no
    dynamic surrender, every check passing.  The frame refuses each such Reference, by name,
    before it projects anything, and every report and check with it, at the nearest value
    outside each edge of its domain, and accepts the edge itself (:data:`DOMAINS`): the
    whole numbers at a fraction and at exactly ``2**53`` too.  Each edge accepted projects
    its reports, in finite floats over the whole frame, but where an amount passes the
    largest float, where the frame alone is asked; and where one bound refuses another, or
    the mortality table the age, the message names the two.  A whole float, ``40.0``, reads
    as the whole number.  ``mort_age_cap()``, which takes ``omega_age``'s ``int`` where no
    report asks it before the frame, is asked on its own.
    """
    shipped = {ref: getattr(domain_model.Projection, ref) for ref in refs}
    try:
        p = _point(_set_refs(domain_model, refs), point)
        if message is not None or report not in (None, FRAME_ALONE):
            for name in (*REPORTS, *CHECKS, "mort_age_cap"):
                _refused(p.cells[name], message or report)
        else:
            assert p.proj_len() == 12 * int(p.proj_years)
            assert type(p.proj_len()) is int
            if report is None:
                _whole_and_finite(p, case)
                assert _checks(p) == [], case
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
    assert numbers - {"idx", *TIMINGS, *AV_TIMINGS, *KINDS} == tried, numbers ^ tried


# ---------------------------------------------------------------------------
# The edges of the in-force interface: extra rows of the committed table, each a committed
# row under a label of its own with columns changed, and its vintages with it, as
# _with_rows takes them.  The anchor cell at 60 opens 120 months after issue, 10 closes
# behind it, with six vintages of ages 3 to 8, and at 96 with none.
_AT_60, _AT_96, _NEW = ("derived", 1, 60), ("derived", 1, 96), ("twin", 9, 0)


def _held(column, case=_AT_60):
    """The committed value of ``column`` on the row of ``case``."""
    table = _committed()
    return table.at[_label(table, *case), column]


def _off_by(by, case=_AT_60):
    """The vintages of the row of ``case``, each ``by`` above the committed one."""
    held = _vintages()
    held = held[held["point_id"] == _label(_committed(), *case)]
    return {a: v + by for a, v in zip(held["age"], held["ppb_vintage_pp_init"])}


_ACCOUNT_BEFORE_LEVIES = _held("av_pp_init") + _held("soc_levy_cum_pp_init")
EDGES = {
    # a duration written as a float
    22: (_AT_60, {"duration_mth": 120.0}, {}),
    # an extract to the cent, the balance the sum of its vintages before rounding
    23: (_AT_60, {"av_pp_init": 124354.88, "ppb_pp_init": 1756.88,
                  "guar_floor_pp_init": 108674.44, "soc_levy_cum_pp_init": 2566.47,
                  "pb_cum_pp_init": 18246.92}, "cents"),
    # a count of 0
    24: (_AT_60, {"policy_count": 0.0}, {}),
    # every vintage half a cent up and the balance half a cent down, 3.5 cents apart; and
    # seven amounts four cents apart, the rule's bound but for a hair
    25: (_AT_60, {"ppb_pp_init": _held("ppb_pp_init") - 0.005}, _off_by(0.005)),
    26: (_AT_60, {"ppb_pp_init": _held("ppb_pp_init") + 0.04 - HAIR}, {}),
    # a balance a cent either side of 0, with no vintage
    27: (_AT_96, {"ppb_pp_init": -0.01}, {}),
    28: (_AT_96, {"ppb_pp_init": 0.01}, {}),
    # a floor two cents over the account before levies but for a hair, and nothing credited
    29: (_AT_60, {"guar_floor_pp_init": _ACCOUNT_BEFORE_LEVIES + 0.02 - HAIR,
                  "pb_cum_pp_init": 0.0}, {}),
    # more credited than the account holds over its floor, as where the garantie was brute
    # until lately; here twice the account
    30: (_AT_60, {"pb_cum_pp_init": 2.0 * _ACCOUNT_BEFORE_LEVIES}, {}),
    # a ledger of nothing credited beside an account that has earned: an insurer top-up is
    # no participation
    31: (_AT_60, {"pb_cum_pp_init": 0.0}, {}),
    # a floor far below 0, and one of a contract that has paid out what it paid in
    32: (("derived", 10, 84), {"guar_floor_pp_init": -20000.0}, {}),
    33: (_AT_60, {"guar_floor_pp_init": 0.0}, {}),
    # the horizon, on S's own path, open from its first year
    34: (("future", 9, -24), {"duration_mth": -120, "scenario_id": "base"}, {}),
    # the youngest issue age, and an age the mortality table ends at
    35: (_NEW, {"issue_age": 18}, {}),
    36: (_NEW, {"issue_age": 120}, {}),
    # a contract older than every table, by as many months as a float still tells apart
    37: (_AT_60, {"duration_mth": WHOLE - 1}, {}),
    # one vintage at issue, and a PPB of 0 split across eight
    38: (_NEW, {"ppb_vintages_init": 1}, {}),
    39: (_NEW, {"ppb_pp_init": 0.0}, {}),
    # a vintage of 0 euros beside the others
    40: (_AT_60, {}, {1: 0.0, 2: 0.0}),
    # each of the five rates at both ends; a guaranteed rate of 1 doubles the account each
    # year
    41: (_NEW, {"prem_charge_rate": 1.0}, {}),
    42: (_AT_60, {"fee_rate": 0.0}, {}),
    43: (_AT_60, {"fee_rate": 1.0}, {}),
    44: (_AT_60, {"tmg_rate": 1.0}, {}),
    45: (_AT_60, {"ts_target": 0.0}, {}),
    46: (_AT_60, {"ts_target": 1.0}, {}),
    47: (_AT_60, {"soc_levy_rate": 0.0}, {}),
    48: (_AT_60, {"soc_levy_rate": 1.0}, {}),
    # neither paying nor drawing; a withdrawal past the account; one that starts after every
    # year there is
    49: (_AT_60, {"prem_gross_pp": 0.0, "wd_pp": 0.0}, {}),
    50: (_AT_60, {"wd_pp": 1e7}, {}),
    51: (_AT_60, {"wd_start_year": WHOLE - 1}, {}),
    # an account of a cent
    52: (_NEW, {"av_pp_init": 0.01, "guar_floor_pp_init": 0.01}, {}),
    # accounts their withdrawals empty, on a target of 0, so that the PPB is given more
    # until then and gives it up after, to nobody: in eight years, in five without a
    # versement, and each year its versements
    53: (_AT_60, {"wd_pp": 20000.0, "ts_target": 0.0}, {}),
    54: (_AT_60, {"prem_gross_pp": 0.0, "wd_pp": 30000.0, "ts_target": 0.0}, {}),
    55: (_AT_60, {"wd_pp": 1e7, "ts_target": 0.0}, {}),
    # a versement a year that dwarfs the account
    56: (_AT_60, {"prem_gross_pp": 1e7}, {}),
    # the last label a float tells from the next, on its vintages' lines too
    int(WHOLE - 1): (_AT_60, {}, {}),
}


def test_the_edges_of_the_in_force_interface_are_accepted(rewritten, tmp_path):
    """Each edge of the in-force interface is read, and projects its reports (T5).

    :data:`EDGES`, each a committed row under a label of its own with columns changed, in
    one table: ``Data`` reads it, and each row projects its four reports in finite floats
    over the whole frame, of twelve years by default and of forty with
    ``FRLIB_SEC_FULL=1``, every check closing.  So a row ``Data`` accepts fails no check for
    a rounding ``Data`` allowed, the balance a little off its vintages, of which the
    projection reads the vintages, and the floor over the account and its levies; nor for
    what its account comes to, emptied or doubled each year.  The three whose withdrawals
    empty it end there, what their PPB releases credited to nobody (``pb_unalloc_pp``).
    ``120.0`` is a whole number of months, read back as the ``int`` the policy clock counts
    in, and the row projects what the committed one does bit for bit; so do the two whose
    control total alone moved, and the one with two vintages of 0.  An extract to the cent
    projects it to 1e-5 relative but for its PPB.  A count of 0 projects zeros, and the
    contract issued ten years on opens there.
    """
    table, held = _with_rows(EDGES)
    model = mx.read_model(_sec_inputs(tmp_path, table, {VINTAGES: held}),
                          name=_name("edges"))
    _set_refs(model, {"proj_years": SHORT_YEARS})
    try:
        assert len(model.Data.model_point_table()) == len(_committed()) + len(EDGES)
        for label in EDGES:
            p = _point(model, label)
            _whole_and_finite(p, label)
            assert p.proj_len() == (FRAME if SEC_FULL else 144), label
            assert _checks(p) == [], label
            if label in (53, 54, 55):
                assert p.pm_avg_pp(SHORT_YEARS - 1) <= p.depletion_threshold, label
                assert sum(p.pb_unalloc_pp(y) for y in range(SHORT_YEARS)) > 100.0, label
            if label not in (22, 23, 24, 26, 34, 36, 40, 50):           # read again below
                _release(model, _key(model, label))
        shipped = _row(rewritten, *_AT_60)
        assert type(_point(model, 22).duration_mth_init()) is int
        for name in REPORTS:
            billed = _point(model, 23).cells[name]()
            whole = shipped.cells[name]().iloc[:len(billed)]
            for label in (22, 26, 40):
                assert frame_mismatches(whole, _point(model, label).cells[name](),
                                        rtol=0.0, atol=0.0) == [], (name, label)
            clean = [c for c in billed if "ppb" not in c]
            assert clean and frame_mismatches(whole, billed, columns=clean, rtol=1e-5,
                                              atol=0.0) == [], name
        none = _point(model, 24)
        assert (none.result_cf() == 0.0).all().all() and none.av_pp(0) > 0.0
        late = _point(model, 34)
        assert late.t_entry() == 120 and late.pols_if(120) == 1.0
        assert (late.result_cf().loc[:119] == 0.0).all().all()
        assert _point(model, 36).age(140) == 131 and _point(model, 36).mort_rate(140) == 0.8
        drawn = _point(model, 50)
        assert 0.0 < drawn.withdrawals_pp(0) < 1e7 and drawn.av_pp(12) < drawn.av_pp(0)
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell that gives its extent,
# reading the file as it stands (FRLIB-SEC-PLAN.md §6.1, caps, for every model;
# USLIB-SEC-PLAN.md §7.1, precised at M3, item 9).  Each case is the shipped tables with one
# fault, read from a copy, refused by its Data cell alone, naming the file, the column and
# its lines, the header line 1, and through a projection of the anchor cell, which reads all
# three.  The lines are the shipped files': mort_table.csv holds men aged 18 to 120 on lines
# 2 to 104 and women on lines 105 to 207; lapse_table.csv the contract's years 1 to 9 on
# lines 2 to 10; and fin_rate_table_sec.csv S's base path, y 0 to 39, on lines 2 to 41 and
# its low one on lines 82 to 121.  Each value refused is the next one past what its rule
# accepts, as in MALFORMED.
MORT, LAPSE = "mort_table.csv", "lapse_table.csv"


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


def _of(sex, *ages):
    return lambda table: (table["sex"] == sex) & table["age"].isin(ages)


def _on(path, *years):
    return lambda table: (table["scenario_id"] == path) & table["y"].isin(years)


_MORT_RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
_MORT_AGES = (f"{MORT}: the ages of each sex must run from its first to its last, one row "
              f"an age, none below 0; ")
_MORT_WHOLE = f"{MORT}: age must be a whole number below 2**53; it is not on line "
_LAPSE_RATE = f"{LAPSE}: lapse_rate_base must be a number from 0 to 1; it is not on line "
_LAPSE_YEARS = (f"{LAPSE}: the durations must run from 1, one row a year, without a gap or "
                f"a repeat; ")
_LAPSE_WHOLE = (f"{LAPSE}: policy_duration must be a whole number below 2**53; it is not "
                f"on line ")
_PATH_YEARS = (f"{PATHS}: the years of each scenario_id must run from its first to its "
               f"last, one row a year, none below 0; ")
_PATH_WHOLE = f"{PATHS}: y must be a whole number below 2**53; it is not on line "
_PATH_NAMED = f"{PATHS}: each line must name its scenario_id in text; it does not on line "
_PATH_RATE = " must be a finite number, -1 or more; it is not on line "
UNREADABLE = [
    *[(f"no {column} column in {file}", file,
       lambda table, column=column: table.drop(columns=column), cell,
       f"{file} has no {column} column")
      for file, cell, columns in (
          (MORT, "mort_age_first", ("sex", "age", "mort_rate")),
          (LAPSE, "lapse_last_year", ("policy_duration", "lapse_rate_base")),
          (PATHS, "fin_rate_first", ("scenario_id", "y", "r_fin", "ref_rate")))
      for column in columns],

    ("a mortality line of no sex", MORT, _written("sex", _BLANK, _of("M", 60)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [44]"),
    ("a mortality line of another sex", MORT, _written("sex", "U", _of("F", 18, 120)),
     "mort_age_first", f"{MORT}: sex must be M or F; it is not on line [105, 207]"),
    ("a mortality age a float off a whole number", MORT, _then(
        _written("age", ABOVE_5, _of("F", 60)), _written("age", BELOW_5, _of("F", 61))),
     "mort_age_first", _MORT_WHOLE + "[147, 148]"),
    ("a mortality age of 2**53, and of -2**53", MORT, _then(
        _written("age", WHOLE, _of("M", 120)), _written("age", -WHOLE, _of("F", 18))),
     "mort_age_first", _MORT_WHOLE + "[104, 105]"),
    ("a blank mortality age", MORT, _written("age", _BLANK, _of("M", 60)),
     "mort_age_first", _MORT_WHOLE + "[44]"),
    ("a text mortality age", MORT, _written("age", "sixty", _of("M", 60)),
     "mort_age_first", _MORT_WHOLE + "[44]"),
    ("a mortality age twice", MORT, _repeated(_of("F", 60)), "mort_age_first",
     _MORT_AGES + "F, age 60, repeats on lines [147, 208]"),
    ("a mortality age of 0 twice", MORT, _written("age", 0, _of("M", 18, 19)),
     "mort_age_first", _MORT_AGES + "M, age 0, repeats on lines [2, 3]; no line holds M, "
                                    "ages 1 to 19"),
    ("gaps in the mortality ages", MORT, _dropped(
        lambda t: _of("M", 60, 61)(t) | _of("F", 90)(t)), "mort_age_first",
     _MORT_AGES + "no line holds M, ages 60 to 61; no line holds F, age 90"),
    ("a mortality age below 0", MORT, _written("age", -1, _of("M", 18)), "mort_age_first",
     _MORT_AGES + "M, age -1, below 0, is on lines [2]; no line holds M, ages 0 to 18"),
    ("a blank mortality rate", MORT, _written("mort_rate", _BLANK, _of("M", 60)),
     "mort_age_first", _MORT_RATE + "[44]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", ABOVE_1, _at("age", 18)),
     "mort_age_first", _MORT_RATE + "[2, 105]"),
    ("a negative mortality rate", MORT, _written("mort_rate", BELOW_0, _of("M", 61)),
     "mort_age_first", _MORT_RATE + "[45]"),
    ("a text mortality rate", MORT, _written("mort_rate", "high", _of("M", 62)),
     "mort_age_first", _MORT_RATE + "[46]"),
    ("an infinite mortality rate", MORT, _written("mort_rate", math.inf, _of("M", 62)),
     "mort_age_first", _MORT_RATE + "[46]"),

    ("a blank surrender rate", LAPSE,
     _written("lapse_rate_base", _BLANK, _at("policy_duration", 2)), "lapse_last_year",
     _LAPSE_RATE + "[3]"),
    ("a surrender rate past 1", LAPSE,
     _written("lapse_rate_base", ABOVE_1, _at("policy_duration", 8, 9)), "lapse_last_year",
     _LAPSE_RATE + "[9, 10]"),
    ("a negative surrender rate", LAPSE,
     _written("lapse_rate_base", BELOW_0, _at("policy_duration", 9)), "lapse_last_year",
     _LAPSE_RATE + "[10]"),
    ("a text surrender rate", LAPSE,
     _written("lapse_rate_base", "4%", _at("policy_duration", 1)), "lapse_last_year",
     _LAPSE_RATE + "[2]"),
    ("durations a float off a whole number, and of 2**53 either way", LAPSE,
     lambda t: t.assign(policy_duration=[1, 2, 3, 4, ABOVE_5, BELOW_5, 7, WHOLE, -WHOLE]),
     "lapse_last_year", _LAPSE_WHOLE + "[6, 7, 9, 10]"),
    ("a duration missing", LAPSE, _dropped(_at("policy_duration", 8)), "lapse_last_year",
     _LAPSE_YEARS + "no line holds policy_duration 8"),
    ("two durations missing", LAPSE, _dropped(_at("policy_duration", 2, 3)),
     "lapse_last_year", _LAPSE_YEARS + "no line holds durations 2 to 3"),
    ("two durations twice, the first of them", LAPSE,
     _repeated(_at("policy_duration", 1, 8)), "lapse_last_year", _LAPSE_YEARS
     + "policy_duration 1, repeats on lines [2, 11]; policy_duration 8, repeats on lines "
     "[9, 12]"),
    ("a duration 0", LAPSE, _written("policy_duration", 0, _at("policy_duration", 1)),
     "lapse_last_year", _LAPSE_YEARS + "policy_duration 0, below 1, is on lines [2]; no "
     "line holds policy_duration 1"),
    ("no duration", LAPSE, _dropped(lambda t: t["policy_duration"] > 0), "lapse_last_year",
     _LAPSE_YEARS + "no line holds one"),

    ("a path line of no scenario", PATHS, _written("scenario_id", _BLANK, _on("base", 5)),
     "fin_rate_first", _PATH_NAMED + "[7]"),
    ("path years a float off a whole number, and of 2**53 either way", PATHS, _then(
        _written("y", ABOVE_5, _on("base", 5)), _written("y", BELOW_5, _on("base", 6)),
        _written("y", WHOLE, _on("low", 38)), _written("y", -WHOLE, _on("low", 39))),
     "fin_rate_first", _PATH_WHOLE + "[7, 8, 120, 121]"),
    ("a path year missing", PATHS, _dropped(_on("base", 5)), "fin_rate_first",
     _PATH_YEARS + "no line holds base, y 5"),
    ("path years missing", PATHS, _dropped(_on("low", 5, 6, 9)), "fin_rate_first",
     _PATH_YEARS + "no line holds low, y 5 to 6; no line holds low, y 9"),
    ("two path years twice, the first of them", PATHS, _repeated(_on("base", 0, 5)),
     "fin_rate_first", _PATH_YEARS + "base, y 0, repeats on lines [2, 476]; base, y 5, "
     "repeats on lines [7, 477]"),
    ("a path year below 0", PATHS, _written("y", -1, _on("base", 0)), "fin_rate_first",
     _PATH_YEARS + "base, y -1, below 0, is on lines [2]; no line holds base, y 0"),
    *[(f"{column} {what}", PATHS, _written(column, value, _on("base", 0, 39)),
       "fin_rate_first", f"{PATHS}: {column}" + _PATH_RATE + "[2, 41]")
      for column in ("r_fin", "ref_rate")
      for what, value in (("below -1", math.nextafter(-1.0, -2.0)), ("blank", _BLANK),
                          ("infinite", math.inf), ("in text", "2,2 %"))],
]


@pytest.mark.parametrize("case, file, edit, cell, message", UNREADABLE,
                         ids=[c[0] for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(tmp_path, case, file,
                                                                  edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§6.1, T5).

    ``Euro_FR_S`` caps a blank mortality rate at 1 and projects a certain death; reads a
    surrender rate of 8.0 as the cap, and a negative one as contracts coming back; carries a
    blank asset return into every balance; and meets a gap in an age, a duration or a year
    as a ``KeyError`` only where a projection reaches it.  Here the cell that gives the
    table's extent refuses each, naming the file, the column and its lines
    (:data:`UNREADABLE`), and so does a projection of the anchor cell, whichever table it
    is.
    """
    model = _read_edited(tmp_path, lambda t: t, edits={file: edit})
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, 1).result_cf(), message)
    finally:
        _close(model)


# The least and the greatest value each rule of the assumption tables accepts, by column: a
# rate from 0 to 1, and a return from the loss of the whole fund up to the largest float.
# They are written on the first line and the last of each table.
TABLE_EDGES = {MORT: {"mort_rate": (0.0, 1.0)}, LAPSE: {"lapse_rate_base": (0.0, 1.0)},
               PATHS: {"r_fin": (-1.0, BIG), "ref_rate": (-1.0, BIG)}}


def _with_edges(columns):
    """An edit of a table that writes each column's two values of ``columns``, ``{column:
    (first, last)}``, on its first line and its last."""
    return _then(*(
        _written(column, value, lambda table, row=row: table.index == row % len(table))
        for column, values in columns.items() for value, row in zip(values, (0, -1))))


def _from_age_0(table):
    """``table``, each sex of which runs from 18, with its first line at every age below."""
    first = table.groupby("sex").head(1)
    return pd.concat([*(first.assign(age=age) for age in range(18)), table],
                     ignore_index=True)


def test_each_assumption_table_is_read_at_the_edges_its_rules_accept(rewritten, tmp_path):
    """The last value each rule of the assumption tables accepts is read, as it stands.

    Each case of :data:`UNREADABLE` breaks a rule, so a rule drawn tighter than its message
    says, which refuses a rate of exactly 1, passes them all.  So the tables are read here
    at both edges of each column of values (:data:`TABLE_EDGES`), by ``Euro_FR_S``'s reader
    and in the array the projection reads.  And a mortality table may begin at age 0: with
    the ages from 0 to 17 added for each sex, each is held from age 0 and the points project
    what the committed table projects, bit for bit.
    """
    readers = {MORT: "mort_table", LAPSE: "lapse_table", PATHS: "fin_rate_table"}
    model = _read_edited(tmp_path / "edges", lambda t: t, {
        file: _with_edges(columns) for file, columns in TABLE_EDGES.items()})
    try:
        data = model.Data
        mort, lapses = data.mort_table_array(), data.lapse_table_array()
        end = data.fin_rate_last()[-1] - data.fin_rate_first()[-1]
        held = {"mort_rate": (mort[0, 0], mort[1, -1]), "lapse_rate_base": lapses[[1, -1]],
                **{column: (path[0, 0], path[-1, end]) for column, path in (
                    ("r_fin", data.r_fin_array()), ("ref_rate", data.ref_rate_array()))}}
        for columns in TABLE_EDGES.values():
            for column, edges in columns.items():
                assert tuple(held[column]) == edges, column
        for file, reader in readers.items():
            read = model.Data.cells[reader]()           # its check is asked first
            ends = model.Data.cells[f"{reader}_rows"]().iloc[[0, -1]]
            for column, edges in TABLE_EDGES[file].items():
                for edge, (_, line) in zip(edges, ends.iterrows()):
                    key = tuple(line[name] for name in read.index.names)
                    held = read[column].loc[key if len(key) > 1 else key[0]]
                    assert held == line[column] == edge, (column, key)
    finally:
        _close(model)
    model = _read_edited(tmp_path / "young", lambda t: t, {MORT: _from_age_0})
    try:
        assert list(model.Data.mort_age_first()) == [0, 0]
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case).result_cf(), _row(rewritten, *case).result_cf()
            assert mine.equals(base), case
    finally:
        _close(model)


# Each input file as (the Reference that names it, every column of numbers its check reads,
# the keys among them and the one it checks first ahead, the readers and the extents of Data
# that must refuse it, the shapes of the vectors that must, as Data's docstring states them,
# and the cell that gives it as it stands, if one does).  The paths are checked as the model
# point table is read, whose scenario_id names one, so every vector of the points refuses
# them too.
ASKED_FIRST = {
    TABLE: ("model_point_file", tuple(column for column in COLUMNS if column not in (
        "sex", "guarantee_form", "scenario_id")), {"model_point_table", "ppb_vintages"},
        ("[point]", "[point, age]"), None),
    VINTAGES: ("ppb_vintages_file", ("point_id", "age", "ppb_vintage_pp_init"),
               {"ppb_vintages"}, ("[point, age]",), None),
    MORT: ("mort_table_file", ("age", "mort_rate"), {"mort_sex_count", "mort_table"},
           ("[sex]", "[sex, age]"), "mort_table_rows"),
    LAPSE: ("lapse_table_file", ("policy_duration", "lapse_rate_base"),
            {"lapse_last_year", "lapse_table"}, ("[policy year]",), "lapse_table_rows"),
    PATHS: ("fin_rate_file", ("y", "r_fin", "ref_rate"),
            {"scenario_count", "fin_rate_table", "model_point_table", "ppb_vintages"},
            ("[scenario]", "[scenario, year]", "[point]", "[point, age]"),
            "fin_rate_table_rows")}


def test_a_cell_of_data_asked_first_refuses_a_table_in_its_own_words(rewritten, tmp_path):
    """Whichever cell of ``Data`` is asked first, a malformed file is refused by its check.

    One cell checks each file, whole, before a value of it is read, and names the file, the
    column and the lines or the points.  A reader or a vector that sorted, joined or
    converted a column ahead of it would raise pandas' ``Unable to parse string``, which
    names none of them; and no projection would show it, each asking the checks first.  So
    with a text in every column of numbers, the keys among them, on line 5 of the file,
    every cell is asked on its own, ``Data`` cleared before each (:data:`ASKED_FIRST`):
    those that need the file, the vectors made of it among them, refuse it, all in the
    check's words; and any other is the committed model's, type and value, but the file as
    it stands.
    """
    folder = _sec_inputs(tmp_path, _committed(), {VINTAGES: _vintages()})
    model = mx.read_model(folder, name=_name("asked_first"))
    data, asked = model.Data, sorted(set(model.Data.cells) - {"input_dir"})
    shapes = {name: shape for name, (_, shape, _) in _vectors().items()}
    try:
        for file, (ref, columns, readers, of, as_it_stands) in ASKED_FIRST.items():
            refusing = readers | {name for name, shape in shapes.items() if shape in of}
            bad, table = f"text_{file}", pd.read_csv(folder.parent / file)
            _then(*[_written(column, "none", lambda t: t.index == 3)
                    for column in columns])(table).to_csv(folder.parent / bad, index=False)
            setattr(data, ref, bad)
            said = {}
            for name in asked:
                data.clear_all()
                try:
                    got = data.cells[name]()
                except Exception as err:                # compared below, all of them
                    said[name] = _raised(err)
                    continue
                if name != as_it_stands:
                    mine = rewritten.Data.cells[name]()
                    assert type(got) is type(mine) and (
                        got.equals(mine) if hasattr(got, "equals")
                        else np.asarray(got).dtype == np.asarray(mine).dtype
                        and np.array_equal(got, mine, equal_nan=True)), (file, name)
            assert set(said) == refusing, (file, set(said) ^ refusing)
            (words,) = set(said.values())
            assert words.startswith(f"ValueError: {bad}: {columns[0]} must be "), words
            assert words.endswith("; it is not on line [5]"), words
            setattr(data, ref, file)
    finally:
        _close(model)


def test_a_table_is_read_to_its_end_and_no_further(rewritten, tmp_path):
    """Past a path's last year and the surrender table's last duration the last is read, as
    in ``Euro_FR_S``, and past the mortality table's last age nothing is.

    The base path is flat from year 13 on, and the surrender table from its ninth duration:
    copies that end there, as one whose durations stop at eight does not, project the
    committed numbers bit for bit, on the anchor cell and on rows in force at 96 and at 156
    months and issued two years on.  A copy whose women stop at 110 refuses theirs under the
    shipped ``omega_age`` of 120, naming the table's ages, where ``Euro_FR_S`` raises a
    ``KeyError`` as S point 10 turns 111, in the frame's thirtieth year; it projects them
    under 110, at that age's rate from there on, and the men's points under either.
    """
    rows = (("twin", 1, 0), ("derived", 1, 36), ("derived", 1, 96), ("future", 9, -24))
    short = {PATHS: lambda t: t[(t["y"] <= 13) | ~t["scenario_id"].str.match("base$")]}
    level = {LAPSE: lambda t: pd.concat([t, t[t["policy_duration"] == 9].assign(
        policy_duration=10)])}
    cut = {LAPSE: lambda t: t[t["policy_duration"] < 9]}
    for tag, edits, same in (("short", short, True), ("level", level, True),
                             ("cut", cut, False)):
        model = _read_edited(tmp_path / tag, lambda t: t, edits)
        try:
            for case in rows[1:] if tag == "cut" else rows:
                mine, base = _row(model, *case), _row(rewritten, *case)
                apart = frame_mismatches(base.result_cf(), mine.result_cf(), rtol=0.0,
                                         atol=0.0)
                assert (apart == []) is same, (tag, case, apart[:2])
        finally:
            _close(model)

    model = _read_edited(tmp_path / "110", lambda t: t, {
        MORT: lambda t: t[(t["sex"] == "M") | (t["age"] <= 110)]})
    try:
        for omega, refused in ((120, True), (110, False)):
            _set_refs(model, {"omega_age": omega})
            assert _checks(_point(model, 1)) == [], omega
            p = _point(model, 10)
            if refused:
                _refused(p.result_cf, "point_id 10: omega_age, 120, is not an age "
                                      "mort_table.csv rates for sex F, 18 to 110")
        assert _checks(p) == [] and (p.age(347), p.age(348)) == (110, 111)
        assert p.mort_rate(335) < p.mort_rate(347) == p.mort_rate(348) == p.mort_rate(479)
    finally:
        _close(model)


# The rows the float keys are read on, by what they are: the anchor cell and new business,
# the two a companion's vintages open, and the two issued later.
FLOAT_KEYED = (("twin", 1, 0), ("twin", 9, 0), ("derived", 1, 60), ("derived", 6, 48),
               ("future", 9, -12), ("future", 9, -24))


def test_keys_written_as_floats_and_lines_in_any_order_read_alike(rewritten, tmp_path):
    """A key written ``55.0`` is the key 55, in every table and every extent, on any line.

    ``Euro_FR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  And a
    table is read by its keys, so the extents are the least and the greatest key and not the
    first line's and the last's.  Each assumption table's keys, and the vintages', are
    written as floats and their lines last to first, the model points' ages, counts and
    durations as floats and their rows last to first, and points of each kind project what
    the committed tables project, exactly, in the four reports (:data:`FLOAT_KEYED`).
    """
    def turned(*columns):
        return lambda table: table.assign(
            **{c: table[c].astype(float) for c in columns}).iloc[::-1]

    edits = {MORT: turned("age"), LAPSE: turned("policy_duration"), PATHS: turned("y"),
             VINTAGES: turned("point_id", "age")}
    model = _read_edited(tmp_path, turned(
        "duration_mth", "issue_age", "ppb_vintages_init", "wd_start_year", "avance_on"),
        edits=edits)
    try:
        assert list(model.Data.model_point_table().index) == list(_committed().index)[::-1]
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case), _row(rewritten, *case)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0.0, atol=0.0) == [], (case, report)
            for name in ("proj_len", "t_entry", "duration_mth_init", "issue_age",
                         "wd_start_year", "ppb_vintages_init", "ppb_vintage_first"):
                assert type(mine.cells[name]()) is int, (case, name)
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# Every state S reaches

# The S years a point is restated at by the every-state test, by default: every year to the
# tenth, by when each of S's PPBs is spent, two of the dust it leaves, and the last; with
# FRLIB_SEC_FULL=1, every year of S's frame.
EVERY_STATE_YEARS = tuple(range(1, YEARS)) if SEC_FULL else (*range(1, 11), 20, 30, 39)


def _states(points):
    """Each ``(S point, month)`` of :data:`EVERY_STATE_YEARS` on each of ``points`` while it
    still has an account: an emptied one is no contract in force."""
    return [(p, 12 * y) for p in points for y in EVERY_STATE_YEARS
            if y < EMPTIED.get(p, YEARS)]


def _restated(root, table, companions, edits):
    """A copy of the product directory whose SEC table is ``table``, beside ``companions``
    and ``edits``; its SEC folder."""
    return _sec_inputs(root, table, {**edits, **companions})


def _to_the_cent(s, state):
    """An S point's state at a 31 December, as a system holding every amount to the cent
    comes to it: ``(account, floor, levies, PB credited, {S's year of a vintage: left})``.

    What it pays and what it is paid are to the cent each month; the year's charge, its
    interest, the levy on it, the participation and what the PPB is given or gives up are
    each rounded once, at the 31 December; and each balance is the sum of what it has held,
    so that it parts from the exact one by up to half a cent for each of them.
    """
    y_end = state // 12
    cents = lambda amount: round(amount, 2)                               # noqa: E731
    av = floor = cents(s.av_pp_init())
    levies = credited = 0.0
    n = s.ppb_vintages_init()
    held = {v: cents(s.ppb_pp_init() / n) for v in range(-n, 0)} if s.ppb_pp_init() else {}
    for y in range(y_end):
        paid = sum(cents(s.prem_to_av_mth_pp(12 * y + k))
                   - cents(s.withdrawals_mth_pp(12 * y + k)) for k in range(12))
        levy = cents(s.soc_levy_pp(y))
        av += paid + cents(s.int_credited_pp(y)) - levy
        floor += paid - (cents(s.fee_pp(y)) if s.guarantee_form() == "net" else 0.0)
        levies += levy
        credited += cents(s.pb_credited_pp(y))
        for v in list(held):
            held[v] = max(held[v] - cents(s.ppb_vintage_release_pp(y, v)), 0.0)
        held[y] = cents(s.ppb_dotation_pp(y))
    return av, floor, levies, credited, held


def _as_billed(s, table, companions):
    """The generator's rows out of ``s`` as an administration system holds them, each amount
    to the cent (:func:`_to_the_cent`): the balances, and one line a vintage left, the PPB
    their sum (D6)."""
    of_policy = {policy: p for p, policy in
                 s.Data.model_point_table()["policy_id"].items()}
    table, lines = table.astype({"av_pp_init": float}).copy(), []
    for at, row in table.iterrows():
        if row["duration_mth"] <= 0:
            continue
        d = int(row["source_mth"])
        av, floor, levies, credited, held = _to_the_cent(
            _point(s, of_policy[row["source_policy_id"]]), d)
        own = [(d // 12 - v, left) for v, left in held.items()
               if 1 <= d // 12 - v <= 8 and round(left, 2) > 0.0]
        lines += [{"point_id": row["point_id"], "age": a,
                   "ppb_vintage_pp_init": round(left, 2)}
                  for a, left in own]
        for column, amount in (("av_pp_init", av), ("guar_floor_pp_init", floor),
                               ("soc_levy_cum_pp_init", levies),
                               ("pb_cum_pp_init", credited),
                               ("ppb_pp_init", sum(left for _, left in own))):
            table.at[at, column] = round(amount, 2)
    return table, {**companions, VINTAGES: pd.DataFrame(lines)}


def _refused_in_force(folder, refs, checked):
    """What ``Data`` and each row of the table in ``folder`` refuse, read with ``refs`` set
    first, and the checks that do not hold on the rows ``checked`` picks: ``Data``'s
    refusal, or each row's ``proj_len()``'s, by the line that names it; and how many rows
    were asked.  Each row is released once asked."""
    model = _set_refs(mx.read_model(folder, name=_name("every")), refs)
    try:
        try:
            model.Data.model_point_table()
            model.Data.ppb_vintages()
        except Exception as err:                # reported, with the rows' states
            return [f"Data: {_raised(err)}"], 0
        found, asked = [], 0
        for key in point_keys(model):
            p = projection(model, key)
            try:
                p.proj_len()
                if checked(p):
                    found += [f"{p.policy_id()}: {name}" for name in _checks(p)]
            except Exception as err:            # reported, so every row is asked
                found.append(_raised(err))
            asked += 1
            _release(model, key)
        return found, asked
    finally:
        _close(model)


@pytest.fixture(scope="module")
def every_state(spliced, tmp_path_factory):
    """Every state of :func:`_states`, restated in force by the generator beside the twins,
    as ``{(inputs, held): (folder, rows, the References, the states)}``.

    Out of S's eleven points as shipped, and out of the splice's five variants on its own
    inputs, whose guaranteed rate, emptied account and late withdrawals reach states no
    shipped point does; and each as a system billing to the cent holds it
    (:func:`_as_billed`) and, with ``FRLIB_SEC_FULL=1``, exactly.
    """
    root, out = tmp_path_factory.mktemp("every_state"), {}
    shipped = mx.read_model(model_path(TWIN), name=_name("every_s"))
    try:
        for tag, s, points, refs, edits in (
                ("shipped", shipped, S_POINTS, {}, {}),
                ("spliced", spliced[0].model, VARIANTS, SPLICED_REFS,
                 {LAPSE: _stepping_lapse})):
            states = _states(points)
            spec = dataclasses.replace(SPEC, derived=tuple(states), future=())
            exact = build_sec_table(spec, s)
            for held, tables in ((("exact", exact),) if SEC_FULL else ()) + (
                    ("to the cent", _as_billed(s, *exact)),):
                folder = _restated(root / f"{tag}_{held[:2]}", *tables, edits)
                out[tag, held] = folder, tables[0], refs, states
    finally:
        _close(shipped)
    for key in list(spliced[0].model.Projection.itemspaces):
        _release(spliced[0].model, key)
    spliced[0].held = None
    return out


@pytest.mark.parametrize("held", [pytest.param("exact", marks=FULL_ONLY), "to the cent"])
@pytest.mark.parametrize("inputs", ["shipped", "spliced"])
def test_every_state_s_reaches_is_accepted_in_force(every_state, inputs, held):
    """Every state ``Euro_FR_S`` reaches is a valid opening state (T5), exact or billed.

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a contract in force
    can be, so they must accept each state the S model reaches: a rule exercised only on the
    rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force at the years of :data:`EVERY_STATE_YEARS`, or with
    ``FRLIB_SEC_FULL=1`` at every year of its frame, into one table beside the twins:
    ``Data`` reads it with its vintages, and no row's ``proj_len()`` refuses it
    (USLIB-SEC-PLAN.md §5.2, T5, precised at M10).  And the checks close on the row of
    each point's last state, its oldest account and longest ledger, so a state ``Data``
    accepts fails none.

    *to the cent*, each row is as an administration system comes to it, every amount rounded
    as it is billed or credited, so that a balance parts from the exact one by the sum of
    those roundings (:func:`_to_the_cent`), which no rule may refuse: these are the rows the
    default run asks.  With the full grid the checks close on every one of them, and the
    states are asked *exact* too, on which the rules test runs the checks at each year of
    the splice, and T2 makes the default run's.
    """
    folder, rows, refs, states = every_state[inputs, held]
    twins = rows[rows["row_kind"] == "twin"]
    reached = {p: max(d for q, d in states if q == p) for p in dict(states)}
    assert reached.keys() == {*(S_POINTS if inputs == "shipped" else VARIANTS)}
    assert len(rows) == len(twins) + len(states) and len(states) > 10 * len(reached)
    late = {f"{twins.set_index('point_id').at[p, 'policy_id']}-M{d}" for p, d in states
            if d == reached[p] or SEC_FULL and held == "to the cent"}
    assert len(late) >= len(reached) and late <= set(rows["policy_id"])
    found, asked = _refused_in_force(folder, refs, lambda p: p.policy_id() in late)
    assert not found and asked == len(rows), (len(found), found[:5])


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """The three generated files are what Euro_FR_S and its tables generate today.

    ``tools/gen_sec_points.py Euro_FR_SEC`` writes ``model_point_table_sec.csv`` and its two
    companions, ``ppb_vintages_sec.csv`` and ``fin_rate_table_sec.csv``, from the spec in
    ``fr_sec_support.py``.  Text is held exactly and a number by its value, to 1e-12, so
    that the comparison does not depend on the machine that wrote the files.  A
    mismatch means S, its tables or the spec changed: regenerate the files and review the
    diff, never edit them by hand.
    """
    assert check_generated(SEC) == []
    assert set(SPEC.companions) == {VINTAGES, PATHS}


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` and ``y`` count from the valuation date; ``duration_mth(t)`` from issue (V10).

    On the twin of the new-business point the two coincide, and its contracts enter as new
    business at ``t = 0``.  The anchor cell's twin is five completed years in force there,
    in policy year 6 at attained age 60, and passes the surrender table's step in the twelve
    months from ``t = 24``; restated three years on it is past it, in policy year 9 at 63.
    The contract issued 24 months on has nothing in force and no year on the books before
    ``t = 24``, though Python's remainder makes ``t = 0``, policy month -24, an anniversary:
    its first statement is struck at ``t = 35``, the 31 December of its first year, and its
    PPB's eight equal vintages, one to eight years old at its issue, fall due from that year
    to the eighth.  A code no timing or no kind has, or one of the count's timings asked of
    the account or one of the account's of the count, is refused rather than answered with
    another's value.
    """
    new = _row(sec_model, "twin", 9, 0)
    assert [new.duration_mth(t) for t in (0, 1, 480)] == [0, 1, 480]
    assert (new.t_entry(), new.pols_if_init(), new.pols_new_biz(0), new.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    anchor = _row(sec_model, "twin", 1, 0)
    assert (anchor.duration_mth(0), anchor.duration(0), anchor.policy_year(0),
            anchor.age(0)) == (60, 5, 6, 60)
    assert anchor.pols_new_biz(0) == 0.0 and anchor.pols_if(0) == anchor.pols_if_init()
    assert [t for t in range(FRAME) if anchor.policy_year(t) == 8] == list(range(24, 36))
    assert [t for t in range(48) if anchor.lapse_rate_base(t) == 0.08] == list(
        range(24, 36))
    old = _row(sec_model, "derived", 1, 36)
    assert (old.duration_init(), old.policy_year(0), old.age(0)) == (8, 9, 63)
    fut = _row(sec_model, "future", 9, -24)
    assert (fut.duration_mth(0), fut.t_entry(), fut.y_entry(), fut.proj_len()) == (
        -24, 24, 2, FRAME)
    assert (fut.duration_init(), fut.duration(24), fut.policy_year(24), fut.age(24)) == (
        0, 0, 1, 45)
    assert not fut.is_active(23) and fut.is_active(24)
    assert not fut.is_active_year(1) and fut.is_active_year(2)
    assert (fut.pols_if_init(), fut.pols_new_biz(24), fut.pols_if(24)) == (0.0, 1.0, 1.0)
    assert [t for t in range(60) if fut.int_credited(t) > 0.0] == [35, 47, 59]
    assert fut.ppb_vintage_first() == -6
    assert [fut.ppb_vintage_pp(2, a) for a in range(8, 0, -1)] == [25.0] * 8
    assert [y for y in range(YEARS) if fut.ppb_forced_pp(y) > CENT][0] == 2
    count, account = (tuple(_code(old, label) for label in labels)
                      for labels in (TIMINGS, AV_TIMINGS))
    for name, known in (("pols_if_at", count), ("av_pp_at", account), ("av_at", account)):
        for code in {-1, *count, *account, len(count) + len(account)} - {*known}:
            _refused(lambda: old.cells[name](0, code), "invalid timing")
    kinds = [_code(old, kind) for kind in KINDS]
    for name, unknown in (("claims", (-1, len(kinds))), ("claim_pp", (-1, kinds[2]))):
        for code in unknown:
            _refused(lambda: old.cells[name](0, code), "invalid kind")


def test_the_committed_rows_continue_their_s_points(tmp_path):
    """Each committed row in force, or issued later, is its S point from its month on.

    The spec's rows, twins aside, as ``tools/gen_sec_points.py`` writes them but for one
    thing: out of S at an expense inflation of 0, as T2's are.  The charge enters the taux
    servi and every balance, and runs from the valuation date in each model (D7), so at the
    shipped rate a row's future is not S's, by design, and at 0 it is, whatever the state it
    opens with.  At every other shipped Reference, then, each row is compared with its S
    point frame by frame and cell by cell, as T2 compares (:func:`_compare`): the derived
    rows from their months, and the two issued later from S's issue.  T6 holds the committed
    rows to the same spec, at the shipped inflation, and the product written out below holds
    what the model makes of them there.
    """
    still = {"expense_inflation": 0.0}
    last = max(d for _, d in SPEC.derived) // 12 + SHORT_YEARS
    s = _set_refs(mx.read_model(model_path(TWIN), name=_name("rows_s")),
                  {**still, "proj_years": last})
    sec = None
    try:
        table, companions = build_sec_table(SPEC, s)
        committed = _committed().reset_index()
        same = ["point_id", "policy_id", "duration_mth", "scenario_id", "row_kind",
                "source_mth"]
        assert table[same].equals(committed[same])
        sec = _set_refs(mx.read_model(_sec_inputs(
            tmp_path, table.set_index("point_id"), companions), name=_name("rows")),
            {**still, "proj_years": SHORT_YEARS})
        cases = [*(("derived", p, d) for p, d in SPEC.derived),
                 *(("future", p, -k) for p, k in SPEC.future)]
        assert len(cases) == (committed["row_kind"] != "twin").sum() == 10
        swept = _Swept(s)
        for case in sorted(cases, key=lambda case: case[1]):
            assert _compare(swept.point(case[1]), _row(sec, *case), case[2]) == [], case
            _release(sec, _row_key(sec, *case))
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


# Each history column, the vintages among them (FRLIB-SEC-PLAN.md H3, K14; §6.5), as
# (column, the S point and month it is read at, what the copy holds instead, the cell it
# opens, the reports it shows in).  Each is read on a state S reached under the References
# of THEN, not today's.  S, valuing the contract afresh, opens on a floor equal to the
# account, two ledgers of 0 and a PPB in equal vintages, which are what the copy holds; and
# in place of the account and the PPB, which are S's own columns, what S reaches at the same
# month under today's References.  The rows are those on which Data accepts the replaced
# column beside the rest: the drawdown on the garantie brute, whose floor stands well under
# its account, and the high path, where the eight years' rule decides the release.
THEN = {"expense_prop_rate": 0.001, "expense_maint": 60.0}
_BRUTE, _HIGH = (10, 84), (8, 108)
HISTORIES = [
    ("av_pp_init", _BRUTE, "today's", "av_pp", ("result_cf", "result_pb", "result_pols")),
    ("guar_floor_pp_init", _BRUTE, "the account", "guar_floor_pp",
     ("result_pb", "result_pols")),
    ("soc_levy_cum_pp_init", _BRUTE, 0.0, "soc_levy_cum_pp", ("result_pols",)),
    ("pb_cum_pp_init", _BRUTE, 0.0, "pb_cum_pp", ("result_pols",)),
    ("ppb_pp_init", _HIGH, "today's", "ppb_pp", ("result_cf", "result_pb", "result_pols")),
    ("ppb_vintage_pp_init", _HIGH, "equal", "ppb_forced_pp",
     ("result_cf", "result_pb", "result_pols")),
]


@pytest.fixture(scope="module")
def histories(tmp_path_factory):
    """Each history of :data:`HISTORIES` and its copy that holds S's restart in its place.

    S runs to each source month under :data:`THEN`, and the generator writes its state; the
    copies are added under labels ``900 +`` the history's place, and one model reads them
    all, at the shipped References.  Returns ``(sec, {column: (the row's label, the copy's
    label, the column's value, the value in its place)})``, a value of the vintages being
    the eight by age.
    """
    root = tmp_path_factory.mktemp("histories")
    s = _set_refs(mx.read_model(model_path(TWIN), name=_name("history_s")), {})
    sources = (_BRUTE, _HIGH)
    try:
        todays = {(p, d): {c: SPEC.state[c](_point(s, p), d)
                           for c in ("av_pp_init", "ppb_pp_init")} for p, d in sources}
        todays_ledger = {(p, d): {a: _point(s, p).ppb_vintage_pp(d // 12, d // 12 - a)
                                  for a in range(1, 9)} for p, d in sources}
        _set_refs(s, THEN)
        spec = dataclasses.replace(SPEC, derived=sources, future=())
        table, companions = build_sec_table(spec, s)
    finally:
        _close(s)
    table, held, made = table.set_index("point_id"), companions[VINTAGES], {}
    for i, (column, source, instead, _, _) in enumerate(HISTORIES):
        label, copy = _label(table, "derived", *source), 900 + i
        row = table.loc[[label]].assign(row_kind="copy")
        mine = {a: held.set_index(["point_id", "age"])["ppb_vintage_pp_init"].get(
            (label, a), 0.0) for a in range(1, 9)}
        theirs = dict(mine)
        value = row.at[label, column] if column in row else mine
        if instead == "equal":
            other = theirs = {a: row.at[label, "ppb_pp_init"] / 8.0 for a in range(1, 9)}
        elif instead == "today's":
            other = todays[source][column]
            if column == "ppb_pp_init":
                theirs = todays_ledger[source]
        else:
            other = row.at[label, "av_pp_init"] if instead == "the account" else instead
        if column in row:
            row[column] = other
        table = pd.concat([table, row.set_axis([copy]).rename_axis("point_id")])
        held = pd.concat([held, pd.DataFrame([
            {"point_id": copy, "age": a, "ppb_vintage_pp_init": v}
            for a, v in theirs.items() if v > 1e-9])], ignore_index=True)
        made[column] = label, copy, value, other
    sec = mx.read_model(_sec_inputs(root, table, {**companions, VINTAGES: held}),
                        name=_name("histories"))
    _set_refs(sec, {"proj_years": SHORT_YEARS})
    yield sec, made
    _close(sec)


@pytest.mark.parametrize("column, source, instead, cell, shows", HISTORIES,
                         ids=[c[0] for c in HISTORIES])
def test_each_history_column_is_read_and_never_rebuilt(histories, column, source, instead,
                                                       cell, shows):
    """Each history column is the point's own, read, never rebuilt (K14, D6).

    A model that rebuilt a history from today's References, restarted it as S does, or
    dropped it, would pass every comparison with S at the valuation date S opens at.  So
    each column is read on a state S reached under :data:`THEN`, which departs from what
    stands in its place in the copy (:data:`HISTORIES`) by half a percent of itself or more.
    Month 0 opens with the value read, to the last bit, in the cell the column is there for,
    but for the PPB, which is the sum of its vintages; the reports it shows in part from the
    copy's from the first line on, and no other report does.  The three contractual ledgers
    feed no rate and no balance, so each month's parts from the copy's by what the two
    columns do, to the frame's end; and the vintages are read one by one, the oldest of them
    the release the eight years force in the first year.
    """
    sec, made = histories
    label, copy, mine, theirs = made[column]
    p, q = _point(sec, label), _point(sec, copy)
    if column == "ppb_vintage_pp_init":
        assert sum(mine.values()) == pytest.approx(p.ppb_pp_init(), rel=1e-12)
        assert min(abs(mine[a] - theirs[a]) for a in mine) > 0.01 * p.ppb_pp_init() / 8.0
        for x, held in ((p, mine), (q, theirs)):
            assert [x.ppb_vintage_pp(0, a) for a in range(1, 9)] == pytest.approx(
                [held[a] for a in range(1, 9)], rel=1e-12, abs=0.0)
            assert x.ppb_forced_pp(0) == x.ppb_vintage_pp(0, 8) == x.ppb_release_pp(0) > 0
        assert p.ppb_pp(0) == pytest.approx(q.ppb_pp(0), rel=1e-12)
    else:
        assert abs(mine - theirs) > 0.005 * abs(mine) > 0.0, (mine, theirs)
        for x, written in ((p, mine), (q, theirs)):
            read = x.cells[column]()
            assert read == pytest.approx(written, rel=1e-12)
            assert x.cells[cell](0) == (
                pytest.approx(read, rel=1e-12) if column == "ppb_pp_init" else read)
    for report in REPORTS:
        a, b = q.cells[report](), p.cells[report]()
        parts = frame_mismatches(a, b, rtol=1e-6, atol=0.0)
        if report == "result_cf_annual":                # result_cf by the year
            assert bool(parts) == ("result_cf" in shows), (report, parts[:3])
        else:
            assert bool(parts) == (report in shows), (report, parts[:3])
    if column in ("guar_floor_pp_init", "soc_levy_cum_pp_init", "pb_cum_pp_init"):
        assert [p.cells[cell](t) - q.cells[cell](t) for t in range(p.proj_len() + 1)] == (
            pytest.approx([mine - theirs] * (p.proj_len() + 1), rel=1e-9))


# ---------------------------------------------------------------------------
# The product written out


# The assumptions changed at the valuation date: each Reference that is one, each assumption
# table, and the contract's own terms, every value a point in force could have seen change
# since issue, one at a time and all at once.  Each of the two rates of the paths is changed
# on its own.  omega_age, 90, falls inside every frame of the older points; and a
# depletion_threshold of 8,000 is above the account of the youngest for years.
CHANGED_REFS = {
    "omega_age": 90, "mort_be_factor": 1.1, "expense_maint": 60.0,
    "expense_inflation": 0.05, "expense_prop_rate": 0.001, "lapse_dyn_a": 10.0,
    "lapse_dyn_tol": -0.005, "lapse_cap": 0.06, "depletion_threshold": 8000.0}
CHANGED_TABLES = {
    "mortality": (MORT, lambda t: t.assign(mort_rate=t["mort_rate"] * 0.7)),
    "surrenders": (LAPSE, lambda t: t.assign(lapse_rate_base=t["lapse_rate_base"] * 0.6)),
    "asset returns": (PATHS, lambda t: t.assign(r_fin=t["r_fin"] + 0.004)),
    "market rates": (PATHS, lambda t: t.assign(ref_rate=t["ref_rate"] + 0.006)),
    "no return": (PATHS, lambda t: t.assign(r_fin=0.0))}
CHANGED_TERMS = {
    "prem_gross_pp": 3000.0, "prem_charge_rate": 0.01, "wd_pp": 4200.0, "wd_start_year": 4,
    "fee_rate": 0.007, "tmg_rate": 0.015, "ts_target": 0.027, "soc_levy_rate": 0.186,
    "guarantee_form": "gross"}
# Two terms that empty every account in its fifth year, by when none has a PPB to cover the
# charge of a path that earns nothing: the withdrawals leave nothing for it to take.
DRAWN_LATE = {"wd_pp": 1e6, "wd_start_year": 4}
# Four terms at once that empty the account of all but the high path's row inside the short
# frame, on a target so low that its PPB has releases to give up long after, and a
# guaranteed rate below that target, which is what an emptied contract is served: the months
# past that close, in which the splice holds no row in force to S (EMPTIED).
DRAWN_OUT = {"wd_pp": 1e6, "wd_start_year": 0, "tmg_rate": 0.0005, "ts_target": 0.001}

# The rows it is asked of: the anchor cell in the year its withdrawals start, the four
# vintages in the year of their first forced release, the high path's own dotations, a
# contract a year old, the drawdown on the garantie brute, and new business that draws from
# its second year.  With FRLIB_SEC_FULL=1 more of each point's.
CHANGED_ROWS = ((1, 60), (6, 48), (8, 108), (9, 12), (10, 84), (14, 12))
MORE_CHANGED_ROWS = ((1, 12), (1, 36), (2, 84), (3, 72), (4, 24), (5, 36), (7, 72),
                     (9, 96), (10, 36), (11, 60), (12, 12), (12, 60), (14, 84), (15, 84),
                     (15, 240))


def _assumptions(folder, proj, paths):
    """Every input that is an assumption, as one year may see it: the Projection's
    References, S's rule for the one ``Euro_FR_S`` lacks, and the tables beside
    ``folder``'s model as dicts, the paths from S's file."""
    def read(file, key, column):
        return pd.read_csv(folder.parent / file).set_index(key)[column].to_dict()

    return {**{ref: getattr(proj, ref) for ref in CHANGED_REFS if ref not in S_DEPLETION},
            **S_DEPLETION,
            "mort": read(MORT, ["sex", "age"], "mort_rate"),
            "lapse": read(LAPSE, "policy_duration", "lapse_rate_base"),
            "r_fin": read(paths, ["scenario_id", "y"], "r_fin"),
            "ref_rate": read(paths, ["scenario_id", "y"], "ref_rate")}


def _written_out(pt, before, today, d, years, terms=None):
    """S's model point ``pt`` from month ``d`` of S's, ``years`` years of it, the product
    written out month by month from S's valuation date: ``(the months, the years)``.

    ``before`` are the assumptions of every year before ``d`` and ``today`` those from it on
    (:func:`_assumptions`), and ``terms`` the contract's own from it on where they changed,
    as this model's table states them, the year the withdrawals start counted from the
    valuation date.  So what the account has earned, the PPB been given, the State withheld
    and the block lost before the valuation date is what it was under the first, and
    everything from it on is under the second.  It is the technical notes' order of the
    31 December and nothing of either model's: one loop over the years, its states plain
    numbers, a dict for the vintages.  ``d = 0`` with one set of assumptions throughout is
    ``Euro_FR_S``.
    """
    last_year = max(y for scenario, y in before["r_fin"] if scenario == pt.scenario_id)
    share, account, floor, withheld, credited = 1.0, pt.av_pp_init, pt.av_pp_init, 0.0, 0.0
    split = pt.ppb_vintages_init
    ppb = {-i: pt.ppb_pp_init / split for i in range(1, split + 1)}
    months, statements = [], []
    for y in range(d // 12 + years):
        a, since = (before, y) if 12 * y < d else (today, y - d // 12)
        if 12 * y == d and terms:
            pt = pt._replace(**terms)
            if "wd_start_year" in terms:
                pt = pt._replace(wd_start_year=y + pt.wd_start_year)
        path = pt.scenario_id, min(y, last_year)
        # The movements of the year, and the base they leave to the 31 December.
        paid = pt.prem_gross_pp * (1.0 - pt.prem_charge_rate)
        drawn = min(pt.wd_pp, max(account + paid, 0.0)) if y >= pt.wd_start_year else 0.0
        base = account + (paid - drawn) / 2.0
        charge = pt.fee_rate * base
        # The two accounts, the insurer's share, and the statutory minimum.
        held = sum(ppb.values())
        financial = a["r_fin"][path] * (base + held)
        spent = (a["expense_maint"] * (1.0 + a["expense_inflation"]) ** since
                 + a["expense_prop_rate"] * base)
        technical = charge - spent
        insurer = max(0.045 * pt.prem_gross_pp, 0.10 * technical)
        least = max(0.85 * financial + technical - insurer - pt.tmg_rate * base, 0.0)
        # The target, what the PPB is given or gives up, and each vintage's part of it.
        short = pt.ts_target * base + charge - least
        due = sum(left for v, left in ppb.items() if y - v == 8)
        given, release = max(-short, 0.0), max(min(max(short, 0.0), held), due)
        allotted, still = least - given + release, release
        for v in sorted(ppb):
            part = min(ppb[v], still)
            ppb[v], still = ppb[v] - part, still - part
        ppb = {v: left for v, left in ppb.items() if y - v < 8}
        ppb[y] = given
        # The rate served, its interest and the levy on it.  No rate is struck on a base at
        # or below the threshold, and what is allotted beyond its charge reaches nobody.
        # The contract guarantees the TMG, less the charge on the garantie nette, as far as
        # the year's movements leave an account to charge.
        struck = base > a["depletion_threshold"]
        reached, guaranteed = allotted if struck else charge, pt.tmg_rate
        if struck and pt.guarantee_form == "net":
            guaranteed = max(guaranteed - pt.fee_rate, -(account + paid - drawn) / base)
        rate = max((allotted - charge) / base if struck else 0.0, guaranteed)
        interest = rate * base
        levy = pt.soc_levy_rate * max(interest, 0.0)
        # The year's two rates of leaving, on a contract whose years are the calendar's.
        held_for = pt.duration_init + y
        dies = min(a["mort"][pt.sex, min(pt.issue_age + held_for, a["omega_age"])]
                   * a["mort_be_factor"], 1.0)
        gap = max(a["ref_rate"][path] - rate - a["lapse_dyn_tol"], 0.0)
        leaves = min(a["lapse"][min(held_for + 1, max(a["lapse"]))]
                     + a["lapse_dyn_a"] * gap, a["lapse_cap"])
        dies, leaves = (1.0 - (1.0 - by_year) ** (1.0 / 12.0) for by_year in (dies, leaves))
        statement = {
            "r_fin": a["r_fin"][path], "pm_avg_pp": base, "fin_acct_pp": financial,
            "tech_acct_pp": technical, "insurer_tech_share_pp": insurer, "pb_min_pp": least,
            "ppb_dotation_pp": given, "ppb_release_pp": release,
            "ppb_pp": held + given - release, "ts_net": rate, "av_pp": account,
            "int_credited_pp": interest, "soc_levy_pp": levy, "guar_floor_pp": floor}
        new_year = account
        for k in range(12):
            closes, opened = k == 11, (account, floor, withheld, credited)
            account += (paid - drawn) / 12.0 + (interest - levy if closes else 0.0)
            # A contract that leaves before the 31 December takes the account less the
            # charge on its average balance since 1 January, as far as the account goes.  On
            # the garantie brute its insurer bears that, and the 31 December's is in the
            # rate.
            leaver = account
            if pt.guarantee_form == "net" and not closes:
                run_up = (k + 1) * new_year / 12.0 + (k + 1) ** 2 * (paid - drawn) / 288.0
                leaver = account - min(pt.fee_rate * run_up, account)
            floor += (paid - drawn) / 12.0
            if closes:
                floor -= charge if pt.guarantee_form == "net" else 0.0
                withheld, credited = withheld + levy, credited + max(reached, 0.0)
            flows = {
                "pols_if": share, "premiums": share * paid / 12.0,
                "withdrawals": share * drawn / 12.0,
                "claims_death": share * dies * leaver,
                "claims_lapse": share * (1.0 - dies) * leaves * leaver,
                "expenses": share * spent / 12.0,
                "int_credited": share * interest if closes else 0.0,
                "soc_levy": share * levy if closes else 0.0}
            flows["liability_cf"] = (flows["claims_death"] + flows["claims_lapse"]
                                     + flows["withdrawals"] + flows["expenses"]
                                     - flows["premiums"])
            flows.update(zip(("av_pp", "guar_floor_pp", "soc_levy_cum_pp", "pb_cum_pp"),
                             opened), ppb_pp=held)
            if 12 * y >= d:
                months.append(flows)
            share *= (1.0 - dies) * (1.0 - leaves)
        if 12 * y >= d:
            statements.append(statement)
    return pd.DataFrame(months).rename_axis("t"), pd.DataFrame(statements).rename_axis("y")


# result_cf's columns that count the contracts in force, which the product written out has
# for one contract.
COUNT_FLOWS = ("pols_if", "premiums", "withdrawals", "claims_death", "claims_lapse",
               "expenses", "int_credited", "soc_levy", "liability_cf")
NO_AMOUNT = ("pols_if", "r_fin", "ts_net")      # the columns written out that are not euros


def _parts(written, reports, count):
    """The largest gap between the product written out, ``count`` contracts of it, and the
    three ``reports``, with where it is: ``(gap, (report, t or y, column))``.

    A gap is relative to the model's value, or to a cent where that is less, so that the
    dust of an emptied PPB, and a technical result that nets to nothing, are held to 1e-11
    of a euro.  What rounding leaves of an emptied account is a few units in the last place
    of what it held, more than that on one of 100,000, and the two sides need not round
    alike.  So an amount is held no closer than 1e-14 of the largest account its contract
    has had, which on that one is :data:`SPENT`.
    """
    months, years = written
    worst, largest = (0.0, None), reports["result_pb"]["av_pp"].abs().max()
    for name, frame, mine in (("result_cf", reports["result_cf"], months),
                              ("result_pb", reports["result_pb"], years),
                              ("result_pols", reports["result_pols"], months)):
        columns = [c for c in mine if c in frame]
        assert len(columns) >= 6 and list(mine.index) == list(frame.index), name
        for c in columns:
            by = count if c in COUNT_FLOWS else 1.0
            least = 0.01 if c in NO_AMOUNT else max(0.01, by * 1e-5 * largest)
            gap = (by * mine[c] - frame[c]).abs() / frame[c].abs().clip(lower=least)
            if not gap.max() <= worst[0]:
                worst = gap.max(), (name, int(gap.idxmax()), c)
    return worst


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_an_assumption_changed_at_the_valuation_date_reaches_back_over_no_month(tmp_path,
                                                                               grid):
    """A contract in force keeps its history whatever changes at the valuation date (K14).

    ``Euro_FR_S`` cannot say what a contract in force is worth once an assumption has
    changed since issue: it starts every point afresh.  So the product is written out here
    year by year and month by month (:func:`_written_out`), each year before the valuation
    date at the assumptions and terms of then and each from it on at today's, and the model,
    opened with S's state under the former and run under the latter, must agree with it in
    every cash flow, every line of the crediting statement and every balance, to 1e-9
    relative.  Every Reference that is an assumption, every assumption table and every term
    of the contract is changed in turn (:data:`CHANGED_REFS`, :data:`CHANGED_TABLES`,
    :data:`CHANGED_TERMS`), then all at once, on the rows of :data:`CHANGED_ROWS`, at the
    shipped inflation of 1.5 %: so a fact of the past that the opening state did not carry,
    or that a formula rebuilt, shows wherever some number reads it, whether or not
    FRLIB-SEC-PLAN.md §6.5 lists it.  The rate last declared is one the notes ask about: no
    row carries it, and none needs it.  On paths that earn nothing, what the PB leaves of
    the charge falls on the account under the `garantie nette` and on the insurer under the
    `garantie brute`, and on the insurer under both where the withdrawals leave no account
    to bear it (:data:`DRAWN_LATE`).  Last, four terms are changed at once that empty the
    account (:data:`DRAWN_OUT`), and the model must agree in the years past that close too,
    which T2 leaves out of every row in force.

    Held first with one set of assumptions throughout: the product written out is
    ``Euro_FR_S`` on every point and variant, so the comparison rests on the notes' rules
    and not on the loop's own.  And each change moves some number of some row, and none is
    left out: every number the Projection holds as a Reference but the frame and the bounds
    of a point, and every column of the table but the labels, who is insured and since when,
    the opening state, the advance ``Data`` refuses, and the path, whose two rates are
    changed in its own file.
    """
    cases = CHANGED_ROWS if grid == "core" else MORE_CHANGED_ROWS
    assert set(CHANGED_TERMS) == {c for c in COLUMNS if not c.endswith("_init")} - {
        "point_id", "policy_count", "duration_mth", "sex", "issue_age", "avance_on",
        "scenario_id"}
    assert set(CHANGED_REFS) == {case.split("=")[0] for case, *_ in DOMAINS} - {
        "issue_age_min", "proj_years", "proj_years_max"}
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = _set_refs(mx.read_model(s_folder, name=_name("changed_s")),
                  {"proj_years": SHORT_YEARS})
    sec = None
    try:
        before = _assumptions(s_folder, s.Projection, S_PATHS)
        points = {pt.Index: pt for pt in s.Data.model_point_table().itertuples()}
        if grid == "core":
            for point_id, pt in points.items():
                p = _point(s, point_id)
                theirs = {"result_cf": p.result_cf(), "result_pb": p.result_pb(),
                          "result_pols": pd.DataFrame({
                              c: [p.cells[c](t) for t in range(p.proj_len())]
                              for c in ("pols_if", "av_pp", "guar_floor_pp",
                                        "soc_levy_cum_pp", "pb_cum_pp")}
                              | {"ppb_pp": [p.ppb_pp(t // 12) for t in range(p.proj_len())]}
                              ).rename_axis("t")}
                gap, where = _parts(_written_out(pt, before, before, 0, SHORT_YEARS),
                                    theirs, pt.pols_if_init)
                assert gap < 1e-9, (point_id, gap, where)
                _release(s, _key(s, point_id))
        spec = dataclasses.replace(SPEC, derived=cases, future=())
        table, companions = build_sec_table(spec, s)
        folder = _sec_inputs(tmp_path / "sec", table, companions)
        sec = _set_refs(mx.read_model(folder, name=_name("changed")),
                        {"proj_years": SHORT_YEARS})
        shipped = {ref: getattr(sec.Projection, ref) for ref in CHANGED_REFS}
        assert {ref for ref in shipped if shipped[ref] != before[ref]} == set(S_DEPLETION)

        # Each change as (the References, the tables' names, the terms).
        changes = {"nothing": ({}, (), {})}
        changes.update({ref: ({ref: v}, (), {}) for ref, v in CHANGED_REFS.items()})
        changes.update({what: ({}, (what,), {}) for what in CHANGED_TABLES})
        changes.update({term: ({}, (), {term: v}) for term, v in CHANGED_TERMS.items()})
        # Every table but "no return", which would undo "asset returns".
        changes["everything"] = CHANGED_REFS, tuple(
            what for what in CHANGED_TABLES if what != "no return"), CHANGED_TERMS
        changes["no return, drawn"] = {}, ("no return",), DRAWN_LATE
        changes["a drawdown"] = {}, (), DRAWN_OUT
        file_refs = {MORT: "mort_table_file", LAPSE: "lapse_table_file",
                     PATHS: "fin_rate_file", TABLE: "model_point_file"}
        unmoved, found, kept = [], [], None
        for what, (refs, tables, terms) in changes.items():
            files, today = {}, {**before, **shipped, **refs}
            for name in tables:                 # the model's file, and the loop's own
                file, edit = CHANGED_TABLES[name]
                mine = files.get(file, pd.read_csv(folder.parent / file))
                files[file] = edit(mine)
                for column in ("mort_rate", "lapse_rate_base", "r_fin", "ref_rate"):
                    key = {"mort_rate": "mort", "lapse_rate_base": "lapse"}.get(
                        column, column)
                    if column in mine and not edit(mine)[column].equals(mine[column]):
                        rows = pd.DataFrame({column: list(before[key].values())})
                        today[key] = dict(zip(before[key], edit(rows)[column]))
            if terms:
                files[TABLE] = table.assign(**terms)
            for file, ref in file_refs.items():
                if file in files:
                    files[file].to_csv(folder.parent / f"changed_{file}", index=False)
                setattr(sec.Data, ref, f"changed_{file}" if file in files else file)
            _set_refs(sec, {**shipped, **refs})
            reports = {}
            for s_point, d in cases:
                p = _row(sec, "derived", s_point, d)
                reports[s_point, d] = {r: p.cells[r]() for r in REPORTS}
                gap, where = _parts(
                    _written_out(points[s_point], before, today, d, SHORT_YEARS, terms),
                    reports[s_point, d], points[s_point].pols_if_init)
                if not gap < 1e-9:
                    found.append(f"{what} changed, point {s_point} at {d}: {gap:.2e} apart "
                                 f"at (report, line, column) {where}")
            if what == "no return":
                lowest = {p: reports[p, d]["result_pb"]["ts_net"].min() for p, d in cases}
                assert lowest[1] < 0.0 == lowest[10], lowest
            if what == "nothing":
                kept = reports
            elif all(reports[case][r].equals(kept[case][r])
                     for case in cases for r in REPORTS):
                unmoved.append(what)
        assert not found, found[:20]
        assert not unmoved, unmoved
        # The last left most accounts gone for years, some with releases still to fall due.
        gone = [years[years["pm_avg_pp"] <= shipped["depletion_threshold"]]
                for years in (report["result_pb"] for report in reports.values())]
        assert sum(len(years) > 3 for years in gone) > len(cases) / 2, list(map(len, gone))
        assert sum(years["ppb_release_pp"].sum() for years in gone) > 1000.0
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def test_expense_inflation_runs_from_the_valuation_date(sec_model):
    """The fixed charge is in the euros of the valuation date, on every point (D7).

    At the shipped 1.5 %, which T2 has at 0: ``expense_maint`` times ``1.015 ** y``, ``y``
    the financial year from the valuation date, and never the contract's own, beside 0.35 %
    of the year's base, on a contract five years in force, one restated five years later and
    one issued two years on, whose first year is charged ``1.015 ** 2``, as every other
    point's is in that year.  It steps on 1 January and not at an anniversary.
    """
    assert sec_model.Projection.expense_inflation == INFLATION
    for case, first in ((("twin", 1, 0), 0), (("derived", 1, 60), 0),
                        (("derived", 10, 84), 0), (("future", 9, -24), 2)):
        p = _row(sec_model, *case)
        for y in range(first, YEARS):
            fixed = 24.0 * 1.015 ** y
            assert p.expenses_pp(y) == pytest.approx(
                fixed + 0.0035 * p.pm_avg_pp(y), rel=1e-12), (case, y)
            assert [p.expenses(t) for t in (12 * y, 12 * y + 11)] == pytest.approx(
                [p.pols_if(t) * p.expenses_pp(y) / 12.0 for t in (12 * y, 12 * y + 11)],
                rel=1e-12), (case, y)
        assert all(p.expenses_pp(y) == 0.0 for y in range(first)), case


# ---------------------------------------------------------------------------
# The caps, the bounds and the checks


def test_the_two_caps_give_their_bound_itself(spliced):
    """Past its cap the mortality rate is 1, the float, and the surrender rate lapse_cap.

    T2 compares the capped rates with S's, which are capped alike.  Here each is read
    against the numbers that go into it, on the one row of the splice where both bind in
    some months only: the anchor cell valued in S's thirtieth year.  Its table rate times
    1.25 passes 1 inside the frame, from when every contract in force dies in the month; and
    sixty times the gap between its market rate and its taux servi, which narrows as the
    account grows, takes the surrender rate past its cap in all but the frame's last years.
    The uncapped mortality rate, above 1, has no real monthly rate.
    """
    sec = spliced[1]
    key = _row_key(sec, "derived", 1, 360)
    try:
        p = projection(sec, key)
        past = [t for t in range(FRAME) if _table_rate(p, t) > 1.0]
        assert past == list(range(past[0], FRAME)) and past[0] > 0
        assert {(type(p.cells[name](t)), p.cells[name](t)) for t in past
                for name in ("mort_rate", "mort_rate_mth")} == {(float, 1.0)}
        assert all(0.0 < p.mort_rate(t) <= 1.0 for t in range(past[0]))
        assert p.pols_death(past[0]) == p.pols_if(past[0]) > 0.0 == p.pols_if(past[0] + 1)
        wanted = [p.lapse_rate_base(t) + p.lapse_dyn_add(t) for t in range(FRAME)]
        assert 0 < sum(rate > p.lapse_cap for rate in wanted) < FRAME, max(wanted)
        assert [p.lapse_rate(t) for t in range(FRAME)] == [
            min(rate, p.lapse_cap) for rate in wanted]
        assert _checks(p) == []
    finally:
        _release(sec, key)


def test_a_nan_that_reaches_the_mortality_cap_stays_nan(tmp_path):
    """``min(q, 1.0)`` keeps a NaN, and does not read it as certain death (H6).

    ``min`` keeps its first argument unless a later one compares smaller, in modelx and
    compiled alike, and no comparison with NaN holds, so with its bound first,
    ``min(1.0, q)``, the cap would turn a missing number into every contract dying.  The
    frame refuses a ``mort_be_factor`` that is not a number, and ``Data`` a table's rate, so
    the frame is made to answer here without asking (``proj_len``'s formula replaced), and
    the NaN then stands in the rate, the monthly rate and the count, whose check fails.  The
    surrender rate's cap keeps ``Euro_FR_S``'s order, bound first, and no NaN reaches it but
    one the account shows too, whose checks fail (the test after this one).
    """
    model = mx.read_model(model_path(SEC), name=_name("nan_cap"))
    try:
        model.Projection.cells["proj_len"].formula = "lambda: 24"
        _set_refs(model, {"mort_be_factor": math.nan})
        p = _point(model, 1)
        for value in (p.mort_rate(0), p.mort_rate_mth(0), p.pols_death(0), p.pols_if(1)):
            assert type(value) is float and math.isnan(value), value
        assert p.check_pols_roll_fwd() is False
        assert p.check_decrements_compound() is False
    finally:
        _close(model)


# The frame of the test below, in years; and the checks that hold a balance as each month or
# year opens, and so ask the frame's close too, where one over a month's or a year's
# movements ends on the last of them.  The last a check asks is its hardest to see, and the
# first it is likely to stop short of.
NAN_YEARS = 3
AT_THE_CLOSE = ("check_ppb_roll_fwd", "check_ppb_clock", "check_guar_floor")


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
def test_a_check_fails_where_a_number_it_reads_is_not_one(check):
    """Each check returns False where any number it reads is NaN, one at a time (H6).

    A check compares ``abs(resid)`` with its tolerance over the whole frame, which no NaN
    passes, so long as every ``max`` and ``min`` on the way keeps one: ``max(0.0, x)`` reads
    a NaN as 0, and ``any(resid > tol)`` as no fault.  No input the frame accepts gives a
    NaN any more, so each float the residual reads in the last month or year the check asks,
    the frame's close where it holds a balance (:data:`AT_THE_CLOSE`), and each float the
    check reads itself there or in the one before, the amounts its tolerance is a share of
    among them, is set to one in turn, on the anchor cell five years on: the residual is NaN
    there, where it reads it, and the check is the bool False.  With its own numbers it is
    True.  Every residual reads two numbers or more but the eight years' own, which is one,
    the vintage past them.
    """
    model = _set_refs(mx.read_model(model_path(SEC), name=_name("nan_check")),
                      {"proj_years": NAN_YEARS})
    key = _row_key(model, *_AT_60)
    try:
        p, resid = projection(model, key), f"{check}_resid"
        assert p.cells[check]() is True
        last = (p.proj_len() // (1 if p.cells[resid].parameters == ("t",) else 12)
                - (check not in AT_THE_CLOSE),)
        assert abs(p.cells[resid](*last)) < 1e-6
        at_the_end = _read_by(p.cells[resid], last)
        by_check = [(name, args) for name, args in _read_by(p.cells[check], ())
                    if name != resid and (not args or args[0] >= last[0] - 1)]
        assert len(at_the_end) >= 2 or (at_the_end, check) == (
            [("ppb_vintage_pp", (NAN_YEARS, 9))], "check_ppb_clock"), at_the_end
        for name, args in dict.fromkeys(at_the_end + by_check):
            _release(model, key)
            p = projection(model, key)
            p.cells[name][args] = math.nan
            if (name, args) in at_the_end:
                assert math.isnan(p.cells[resid](*last)), (name, args)
            assert p.cells[check]() is False, (name, args)
    finally:
        _close(model)


# The checks that hold a residual to a share of the largest amount its identity has reached,
# which they read themselves.  The other three hold a count to a share of policy_count, and
# a vintage and a probability to a bound that no amount moves.
SCALED = ("check_av_roll_fwd", "check_ppb_roll_fwd", "check_pb_allocation",
          "check_cliquet", "check_guar_floor")


def _tolerances(p, check):
    """What ``check`` holds the residual of each month, or year, it asks to on point ``p``,
    as its docstring states it, written out here; ``check_ppb_roll_fwd``, which compares
    three things, has a test of its own."""
    months, years = range(p.proj_len()), range(p.proj_len() // 12)
    if check == "check_ppb_clock":
        return [1e-8] * (len(years) + 1)
    if check == "check_pols_roll_fwd":
        return [1e-10 * max(p.policy_count(), 1.0)] * len(months)
    if check == "check_decrements_compound":
        return [1e-12] * len(months)
    if check == "check_av_roll_fwd":
        opened = max(p.av_pp_init() * p.policy_count(), 1.0)
        return [1e-9 * max(opened, p.av(t) + p.premiums(t) + p.int_credited(t),
                           p.av_pp(t + 1) * p.pols_if_at(t + 1, _code(p, "BEF_NB")))
                for t in months]
    if check == "check_pb_allocation":
        return [1e-9 * max(p.av_pp_init(), 1.0, p.pm_avg_pp(y), p.pb_min_pp(y),
                           p.ppb_release_pp(y)) for y in years]
    if check == "check_cliquet":
        least, amounts = 1e-8, [max(p.av_pp(12 * y) + p.prem_to_av_pp(y),
                                    p.pb_cum_pp(12 * (y + 1))) for y in years]
    else:
        least, amounts = 1e-6, [
            p.av_pp(t) + p.prem_to_av_mth_pp(t) + p.soc_levy_cum_pp(t)
            for t in range(p.proj_len() + 1)]
    return [max(1e-12 * most, least) for most in itertools.accumulate(amounts, max)]


@pytest.mark.parametrize("check", [c for c in CHECKS if c != "check_ppb_roll_fwd"])
def test_a_check_holds_its_residual_to_the_tolerance_it_states(extremes, check):
    """Within its tolerance a residual passes, and a thousandth past it, it fails.

    The checks close on the numbers the model computes whether their tolerances are right,
    a thousand times too wide, or taken from the wrong month.  So on each contract of
    :data:`EXTREMES`, between which every amount a tolerance is a share of is the largest,
    and the largest so far long after it is gone, and on the anchor cell five years on, the
    residuals are written by hand: each at a thousandth under the tolerance of its month or
    year (:func:`_tolerances`), of either sign where it has one, and the check holds; and
    one, the first, the last or one midway, a thousandth over, and it does not.  On the
    anchor cell none of them is as much as a cent.
    """
    anchor = _label(_committed(), *_AT_60)
    for label in (*EXTREMES, anchor):
        p = _point(extremes, label)
        stated, resid = _tolerances(p, check), p.cells[f"{check}_resid"]
        assert label != anchor or max(stated) < 0.01
        for sign in (1.0,) if check == "check_guar_floor" else (1.0, -1.0):
            for at, tolerance in enumerate(stated):
                resid[at] = 0.999 * sign * tolerance
            assert p.cells[check]() is True, (label, sign)
            for at in (0, len(stated) // 2, len(stated) - 1):
                resid[at] = 1.001 * sign * stated[at]
                assert p.cells[check]() is False, (label, sign, at)
                resid[at] = 0.999 * sign * stated[at]
        _release(extremes, _key(extremes, label))


def test_the_ppb_check_holds_its_three_comparisons_to_the_tolerance_it_states(extremes):
    """The PPB's sign, its tie to its vintages and its roll-forward each pass a thousandth
    within their tolerance and fail a thousandth past it, the last close's too.

    As the test before this one, on the check that compares three things: 1e-12 of the
    largest balance so far for the tie and the roll-forward, 1e-8 at the least, and a tenth
    of each for a balance below 0.  The vintages' sum is written by hand each year but the
    first, in which the balance is that sum, a thousandth under the tolerance above or below
    the balance, and then in one year a thousandth over.  The balance the frame closes on is
    written with it, so that the two still tie: on every contract above what it is, and
    below it where a PPB stands there, each of which breaks the roll-forward alone; and
    below 0 on those whose PPB is spent, by less than the roll-forward's tolerance.
    """
    spent = standing = 0
    for label in (*EXTREMES, _label(_committed(), *_AT_60)):
        p = _point(extremes, label)
        end = p.proj_len() // 12
        held = [p.ppb_pp(y) for y in range(end + 1)]
        most = list(itertools.accumulate(held, max))
        ties = [max(1e-12 * m, 1e-8) for m in most]
        ledger, balance = p.cells["ppb_ledger_pp"], p.cells["ppb_pp"]
        for sign in (1.0, -1.0):
            for y in range(1, end + 1):
                ledger[y] = held[y] + 0.999 * sign * ties[y]
            assert p.check_ppb_roll_fwd() is True, (label, sign)
            for y in (1, end // 2, end):
                ledger[y] = held[y] + 1.001 * sign * ties[y]
                assert p.check_ppb_roll_fwd() is False, (label, sign, y)
                ledger[y] = held[y] + 0.999 * sign * ties[y]
        below = max(1e-13 * most[-1], 1e-9)
        closes = [(held[end] + 0.999 * ties[end], True),
                  (held[end] + 1.001 * ties[end], False)]
        if abs(held[end]) < below / 10.0:
            closes += [(-0.999 * below, True), (-1.001 * below, False)]
            spent += 1
        elif held[end] > 0.0:
            closes += [(held[end] - 0.999 * ties[end], True),
                       (held[end] - 1.001 * ties[end], False)]
            standing += 1
        for close, holds in closes:
            balance[end] = ledger[end] = close
            assert p.check_ppb_roll_fwd() is holds, (label, close, holds)
        _release(extremes, _key(extremes, label))
    assert spent > 2 and standing, (spent, standing)


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:invalid value encountered:RuntimeWarning")
@pytest.mark.parametrize("check", SCALED)
def test_an_infinite_tolerance_passes_nothing(extremes, check):
    """A check whose tolerance is infinite is False, whatever its residuals are.

    Every residual is within an infinite tolerance, an infinite one among them, so a check
    that asked only that would call right a contract whose numbers have run past the largest
    float (:func:`test_an_account_past_the_largest_float_fails_a_check`).  On the anchor
    cell five years on, each amount the check reads itself, those its tolerance is a share
    of, is made infinite by hand in turn, in the last month or year it is read for, with
    every residual written as 0: and the check is False.  So it is where the infinity is
    numpy's single, beside which a bare comparison with the largest double casts that to an
    infinity too: the one way ``check_pb_allocation``'s bound is seen there
    (:data:`SINGLE_CHECKS`).
    """
    label = _label(_committed(), *_AT_60)
    p, resid, amounts = _point(extremes, label), f"{check}_resid", {}
    assert p.cells[check]() is True
    for name, args in _read_by(p.cells[check], ()):
        if name != resid:
            amounts[name] = max(args, amounts.get(name, args))
    assert len(amounts) >= 3, amounts
    for (name, args), past in itertools.product(amounts.items(),
                                                (math.inf, np.float32("inf"))):
        _release(extremes, _key(extremes, label))
        p = _point(extremes, label)
        if check != "check_ppb_roll_fwd":
            for at in range(p.proj_len() + 1 if p.cells[resid].parameters == ("t",)
                            else p.proj_len() // 12):
                p.cells[resid][at] = 0.0
        p.cells[name][args] = past
        assert p.cells[check]() is False, (name, args, type(past))
    _release(extremes, _key(extremes, label))


# What each check guards, broken, as (what is broken, the cell, the text of its formula, the
# text in its place, the checks that must say so, and the kinds of row they must say it on).
# On the small contract issued later nothing is given to the PPB and the target empties it
# before a vintage is due, so that two of them do not show there.
_EVERY, _IN_FORCE = {"twin", "derived", "future"}, {"twin", "derived"}
BROKEN = [
    ("a levy the account does not pay", "av_pp", "- soc_levy_mth_pp(t - 1)", "",
     {"check_av_roll_fwd"}, _EVERY),
    ("a surrender the account does not pay", "claims",
     "return claim_pp(t, LAPSE) * pols_lapse(t)", "return 0.0", {"check_av_roll_fwd"},
     _EVERY),
    ("a surrender that bears none of the year's charge", "cv_pp", " - fee_exit_pp(t)", "",
     {"check_av_roll_fwd"}, _EVERY),
    ("a dotation counted twice", "ppb_pp", "+ ppb_dotation_pp(y - 1)",
     "+ 2.0 * ppb_dotation_pp(y - 1)", {"check_ppb_roll_fwd"}, _IN_FORCE),
    ("a release no vintage gives up", "ppb_vintage_release_pp",
     "return min(max(0.0, ppb_release_pp(y) - drawn), ppb_vintage_pp(y, a))", "return 0.0",
     {"check_ppb_roll_fwd", "check_ppb_clock"}, _EVERY),
    ("a vintage kept a ninth year", "ppb_forced_pp", "range(9, 7, -1)", "range(9, 8, -1)",
     {"check_ppb_clock"}, _IN_FORCE),
    ("a death counted twice", "pols_death", "return pols_if(t)", "return 2.0 * pols_if(t)",
     {"check_pols_roll_fwd", "check_av_roll_fwd"}, _EVERY),
    ("a rate divided by twelve", "mort_rate_mth",
     "return 1.0 - (1.0 - mort_rate(t)) ** (1.0 / 12.0)", "return mort_rate(t) / 12.0",
     {"check_decrements_compound"}, _EVERY),
    ("participation the account is not credited", "ts_raw", "pb_credited_pp(y)",
     "0.9 * pb_credited_pp(y)", {"check_pb_allocation"}, _EVERY),
    ("a ratchet that slips", "pb_cum_pp", "return pb_cum_pp(t - 1) + step",
     "return 0.999 * pb_cum_pp(t - 1) + step", {"check_cliquet"}, _EVERY),
    ("a floor its charge raises", "guar_floor_pp", "prev = prev - fee_pp(",
     "prev = prev + 9.0 * fee_pp(", {"check_guar_floor"}, _EVERY),
    ("a floor short between two Decembers", "guar_floor_pp", "return prev",
     "return prev + (1e6 if t % 12 == 6 else -1e6 if t % 12 == 7 else 0.0)",
     {"check_guar_floor"}, _EVERY),
    ("participation taken back", "pb_credited_pp",
     "return pb_min_pp(y) - ppb_dotation_pp(y) + ppb_release_pp(y)",
     "return -1.0 if is_active_year(y) else 0.0",
     {"check_cliquet", "check_pb_allocation"}, _EVERY),
    ("a charge taken ten times over", "int_credited_pp", "return ts_net(y) * pm_avg_pp(y)",
     "return 10.0 * ts_guar(y) * pm_avg_pp(y)",
     {"check_cliquet", "check_pb_allocation", "check_guar_floor"}, _EVERY),
    ("a ratchet that slips at the first close alone", "pb_cum_pp",
     "return pb_cum_pp(t - 1) + step",
     "return pb_cum_pp(t - 1) + step - (1.0 if t == t_entry() + 12 else 0.0)",
     {"check_cliquet"}, _EVERY),
    ("a versement of the first month unpaid", "premiums",
     "return prem_to_av_mth_pp(t) * pols_if(t)",
     "return prem_to_av_mth_pp(t) * pols_if(t) * (0.0 if t == t_entry() else 1.0)",
     {"check_av_roll_fwd"}, _EVERY),
]
# The rows each is asked of: the anchor cell's twin, in force at S's own valuation date; the
# high path nine years on, whose every vintage is one of the years since; and the small
# contract issued two years later.
BROKEN_ROWS = (("twin", 1, 0), ("derived", 8, 108), ("future", 9, -24))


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
        _break(model, cell, text, broken)
        for case in BROKEN_ROWS:
            p = _row(model, *case)
            failed = {name for name in CHECKS if p.cells[name]() is False}
            assert failed == (checks if case[0] in kinds else set()), (case, failed)
    finally:
        _close(model)


def test_the_floor_check_sets_aside_the_opening_shortfall_and_no_more(tmp_path):
    """An account that loses a twentieth of a cent a year fails the floor's check, whether
    it opened at its floor or two cents under it.

    An extract states the three amounts the floor is held between to the cent, so a row may
    open a little under its floor, and the check sets that shortfall aside: the row's own,
    once, measured on the account before levies, and not a flat two cents, nor the shortfall
    after levies, nor another each year.  On a path that returns nothing each of the two
    contracts here holds its floor to the last month; and with the account made to lose a
    twentieth of a cent each 31 December, what is short at the close is those and no other.
    """
    flat = {**_NIL, "av_pp_init": 1e5, "soc_levy_cum_pp_init": 500.0, "prem_gross_pp": 0.0,
            "wd_pp": 0.0}
    table, held = _with_rows({
        31: (("derived", 1, 96), {**flat, "guar_floor_pp_init": 100500.0}, {}),
        32: (("derived", 1, 96), {**flat, "guar_floor_pp_init": 100500.0199}, {})})
    model = mx.read_model(_sec_inputs(tmp_path, table, {
        VINTAGES: held, PATHS: _extreme_paths}), name=_name("shortfall"))
    try:
        _set_refs(model, {"proj_years": NAN_YEARS})
        for label in (31, 32):
            assert _checks(_point(model, label)) == [], label
        _break(model, "av_pp", "- soc_levy_mth_pp(t - 1))",
               "- soc_levy_mth_pp(t - 1) - (0.0005 if is_anniv(t - 1) else 0.0))")
        for label in (31, 32):
            p = _point(model, label)
            assert p.check_guar_floor() is False, label
            assert p.check_guar_floor_resid(p.proj_len()) == pytest.approx(
                0.0005 * NAN_YEARS, abs=1e-9), label
    finally:
        _close(model)


@pytest.mark.parametrize("form, rate", [("net", 0.03 - 0.006), ("gross", 0.03)])
def test_a_rate_below_the_guaranteed_one_fails_the_ratchet_check(tmp_path, form, rate):
    """The ratchet's check says when a year is credited less than the contract guarantees.

    No committed point has a guaranteed rate, so none of :data:`BROKEN_ROWS` could show it.
    The anchor cell with one of 3 % is topped up each year to what its guarantee makes of
    it, 3 % less the charge on the `garantie nette` and 3 % on the `garantie brute`, each
    above its target; and with the floor on its rate taken out it is credited the target
    alone, with no top-up.  The year's allocation then closes on the lower rate, and the
    ratchet's check is what refuses it.
    """
    model = _read_edited(tmp_path, _then(_set("tmg_rate", [1], 0.03),
                                         _set("guarantee_form", [1], form)))
    try:
        p = _point(model, 1)
        assert _checks(p) == [] and p.ts_net(0) == rate > p.ts_raw(0)
        _break(model, "ts_net", "return max(ts_guar(y), ts_raw(y))",
               "return max(0.0, ts_raw(y))")
        assert _checks(_point(model, 1)) == ["check_cliquet"]
    finally:
        _close(model)


def test_a_charge_passed_on_to_a_garantie_brute_contract_fails_two_checks(tmp_path):
    """The ratchet's check and the floor's say so, on a path that returns nothing.

    Two contracts at their capital floor, alike but for the guarantee.  Under the
    `garantie nette` the account and its floor fall by the same charge, and under the
    `garantie brute` neither does, the insurer paying it: every check holds on both.  With
    the guarantee taken out of the rate the first is credited what it was, and the second,
    which then bears its charge, is under its floor by it at the first close.
    """
    flat = {"scenario_id": "nil", "av_pp_init": 1000.0, "guar_floor_pp_init": 1000.0,
            "soc_levy_cum_pp_init": 0.0, "pb_cum_pp_init": 0.0, "ppb_pp_init": 0.0,
            "prem_gross_pp": 0.0, "wd_pp": 0.0}
    table, held = _with_rows({label: (("derived", 1, 96), {**flat, "guarantee_form": form},
                                      _ALL_8)
                              for label, form in ((31, "net"), (32, "gross"))})
    model = mx.read_model(_sec_inputs(tmp_path, table, {
        VINTAGES: held, PATHS: _extreme_paths}), name=_name("passed_on"))
    try:
        _set_refs(model, {"proj_years": NAN_YEARS})
        closes = {31: 994.0, 32: 1000.0}
        for label, close in closes.items():
            p = _point(model, label)
            assert _checks(p) == [] and p.av_pp(12) == pytest.approx(close, abs=1e-9)
        _break(model, "ts_net", "return max(ts_guar(y), ts_raw(y))", "return ts_raw(y)")
        for label, failed in ((31, []), (32, ["check_cliquet", "check_guar_floor"])):
            p = _point(model, label)
            assert _checks(p) == failed, label
            assert p.av_pp(12) == pytest.approx(994.0, abs=1e-9)
    finally:
        _close(model)


# A contract of the garantie nette that nothing moves but what it draws and its charge: no
# PPB, nothing paid in, and a path that returns nothing.
_DRAWN_ONLY = {"scenario_id": "nil", "guarantee_form": "net", "soc_levy_cum_pp_init": 0.0,
               "pb_cum_pp_init": 0.0, "ppb_pp_init": 0.0, "prem_gross_pp": 0.0,
               "wd_start_year": 0}


def test_a_charge_past_what_the_account_holds_fails_the_ratchet_check(tmp_path):
    """The ratchet's check says so, where a year's withdrawals leave less than its charge.

    Two contracts of the `garantie nette` draw 1,000 a year on a path that returns nothing.
    The one that opens on 1,002 has 2.00 left at its first close, for a charge of 3.01 on
    the year's average balance: it bears the 2.00 and its insurer the rest, and every check
    holds.  With that limit taken out of the rate it closes 1.01 below 0, which is what the
    ratchet's residual of the year says, and no other's: the capital floor has fallen by the
    whole charge too.  The years after, on an account below 0, are no test of the limit.
    The contract that opens on 9,000 never comes near it, and is charged what it was.
    """
    table, held = _with_rows({
        label: (("derived", 1, 96), {**_DRAWN_ONLY, "wd_pp": 1000.0, "av_pp_init": opening,
                                     "guar_floor_pp_init": opening}, _ALL_8)
        for label, opening in ((31, 1002.0), (32, 9000.0))})
    model = mx.read_model(_sec_inputs(tmp_path, table, {
        VINTAGES: held, PATHS: _extreme_paths}), name=_name("past_the_account"))
    try:
        _set_refs(model, {"proj_years": NAN_YEARS})
        closes = {label: _point(model, label).av_pp(12) for label in (31, 32)}
        assert closes == pytest.approx({31: 0.0, 32: 7949.0}, abs=1e-9)
        assert [_checks(_point(model, label)) for label in (31, 32)] == [[], []]
        _break(model, "ts_net", "return max(ts_guar(y), ts_raw(y))",
               "return max(tmg_rate() - fee_rate(), ts_raw(y))")
        for label, close, past in ((31, -1.012, 1.012), (32, 7949.0, 0.0)):
            p = _point(model, label)
            assert p.av_pp(12) == pytest.approx(close, abs=1e-9), label
            assert p.check_cliquet_resid(0) == pytest.approx(past, abs=1e-9), label
            assert p.check_guar_floor_resid(12) == pytest.approx(0.0, abs=1e-9), label
            assert p.check_cliquet() is (past == 0.0), label
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# Where the account runs out


# Contracts whose withdrawals empty them, two and two a cent apart as they open, as
# _with_rows takes them: the anchor cell five years on, drawing 20,000 a year on a target of
# 0, which its PPB outlasts; and its twin, drawing 12,000 a year from the first, whose PPB
# is spent before its account.  The pairs are two that rounding leaves apart: each on 0, or
# on dust of one sign or the other.
RUN_OUT = {
    "a release": {
        31: (_AT_60, {"av_pp_init": 124354.89, "wd_pp": 20000.0, "ts_target": 0.0}, {}),
        32: (_AT_60, {"av_pp_init": 124354.90, "wd_pp": 20000.0, "ts_target": 0.0}, {})},
    "a rate": {
        33: (("twin", 1, 0), {"av_pp_init": 100000.02, "guar_floor_pp_init": 100000.02,
                              "wd_pp": 12000.0, "wd_start_year": 0}, {}),
        34: (("twin", 1, 0), {"av_pp_init": 100000.03, "guar_floor_pp_init": 100000.03,
                              "wd_pp": 12000.0, "wd_start_year": 0}, {})}}


def test_a_cent_on_the_opening_account_moves_an_emptied_contract_by_cents(tmp_path):
    """What rounding leaves of an emptied account decides nothing (UKLIB-SEC-PLAN.md §9,
    item 10).

    Drawn out, an account is at 0 or at some 1e-13 of a euro of either sign, as the cents it
    opened with fall.  ``Euro_FR_S`` credits any base above 0, and that dust then decides
    two things: whether a release its PPB still owes refills the account; and, where none is
    owed, whether the rate, one rounding over another, is 0 or the target, which sets the
    dynamic surrenders, and with them the count.  So with ``depletion_threshold`` at 0, that
    rule, each pair of :data:`RUN_OUT` parts by hundreds of euros and more on the
    withdrawals of twenty years; and at the shipped half a cent, by a few cents on every
    flow.  Every check holds on all four under both, each being a statement about the rate
    credited and not about the base it is struck on, so this test is what sees it.  Expense
    inflation is 0, so that no power enters the dust, which is then the same on every
    platform.
    """
    table, held = _with_rows({label: row for pair in RUN_OUT.values()
                              for label, row in pair.items()})
    model = mx.read_model(_sec_inputs(tmp_path, table, {VINTAGES: held}),
                          name=_name("run_out"))
    try:
        assert model.Projection.depletion_threshold == 0.005
        apart = {}
        for threshold in (0.005, 0.0):
            _set_refs(model, {"proj_years": 20, "expense_inflation": 0.0,
                              "depletion_threshold": threshold})
            for what, pair in RUN_OUT.items():
                points = [_point(model, label) for label in pair]
                for p in points:
                    assert _checks(p) == [], (what, threshold)
                    assert abs(p.pm_avg_pp(14)) < 1e-9 or threshold == 0.0, what
                one, other = (p.result_cf().sum() for p in points)
                apart[what, threshold] = (one - other).abs()
        for what in RUN_OUT:
            assert apart[what, 0.005].max() < 0.05, (what, apart[what, 0.005])
            assert apart[what, 0.0]["withdrawals"] > 500.0, (what, apart[what, 0.0])
    finally:
        _close(model)


def test_the_charge_on_an_exit_takes_no_more_than_the_account_holds(tmp_path):
    """A contract closed during the year is paid 0 at the least, whatever it has run up.

    The limit ``ts_guar`` sets on the year's charge, on an exit's.  It takes a charge above
    16 % a year to reach it, so no contract does.  This one is charged 30 % and draws all of
    its 12,000 in the year: it has run up 1,750.00 by the end of October, less than the
    2,000.00 it still holds, and 1,787.50 by the end of November, more than the 1,000.00.
    Without the limit the second claim would be below 0, and every check would still close.
    """
    table, held = _with_rows({31: (("derived", 1, 96), {
        **_DRAWN_ONLY, "fee_rate": 0.30, "wd_pp": 12000.0, "av_pp_init": 12000.0,
        "guar_floor_pp_init": 12000.0}, _ALL_8)})
    model = mx.read_model(_sec_inputs(tmp_path, table, {
        VINTAGES: held, PATHS: _extreme_paths}), name=_name("exit_charge"))
    try:
        _set_refs(model, {"proj_years": NAN_YEARS})
        p = _point(model, 31)
        for t, holds, bears in ((8, 3000.0, 1687.5), (9, 2000.0, 1750.0),
                                (10, 1000.0, 1000.0), (11, 0.0, 0.0)):
            assert p.av_pp(t + 1) == pytest.approx(holds, abs=1e-9), t
            assert p.fee_exit_pp(t) == pytest.approx(bears, abs=1e-9), t
            assert p.cv_pp(t) == p.db_pp(t) == pytest.approx(holds - bears, abs=1e-9), t
        assert p.fee_rate() * p.pm_ytd_pp(10) == pytest.approx(1787.5, abs=1e-9)
        assert min(p.claims(t, _code(p, "ALL")) for t in range(p.proj_len())) > -1e-9
        assert _checks(p) == []
    finally:
        _close(model)


def test_a_base_at_the_threshold_is_credited_nothing_and_a_float_over_it_in_full(extremes):
    """``depletion_threshold`` is itself credited nothing, and the next float all its own.

    The threshold is set to the base of a contract's own first year: the new-business
    point's, whose participation is above its charge, and that of one with a guaranteed rate
    of 2 %, whose is below.  The year's allocation is then what it was, and neither the
    statutory rate nor the rate served is struck on it: the account is credited the
    guaranteed rate, 0 or 2 %, and ``pb_unalloc_pp`` holds the participation less the
    charge, every check closing.  The next year, whose base is larger, is credited in full.
    With the threshold at the float below that base, the four reports are what the shipped
    half a cent gives, bit for bit.
    """
    shipped, above = extremes.Projection.depletion_threshold, {}
    try:
        for label in (_label(_committed(), "twin", 9, 0), 101):
            p = _point(extremes, label)
            base, frames = p.pm_avg_pp(0), {report: p.cells[report]() for report in REPORTS}
            assert p.ts_stat(0) != 0.0 != p.ts_raw(0)
            _set_refs(extremes, {"depletion_threshold": math.nextafter(base, 0.0)})
            p = _point(extremes, label)
            assert p.pm_avg_pp(0) == base and p.pb_unalloc_pp(0) == 0.0
            assert all(frame.equals(p.cells[report]()) for report, frame in frames.items())
            _set_refs(extremes, {"depletion_threshold": base})
            p = _point(extremes, label)
            assert p.pm_avg_pp(0) == base < p.pm_avg_pp(1)
            assert (p.ts_stat(0), p.ts_raw(0), p.ts_net(0)) == (0.0, 0.0, p.tmg_rate())
            assert p.int_credited_pp(0) == p.tmg_rate() * base
            assert p.pb_unalloc_pp(0) == p.pb_credited_pp(0) - p.fee_pp(0) != 0.0
            assert p.ts_raw(1) != 0.0 == p.pb_unalloc_pp(1)
            above[label] = p.pb_unalloc_pp(0) > 0.0
            assert _checks(p) == [], label
    finally:
        _set_refs(extremes, {"depletion_threshold": shipped})
    assert list(above.values()) == [True, False], above


# ---------------------------------------------------------------------------
# Outside the contract's years on the books

# The clocks, which run on either side of the books, the calendar's flag among them; and
# the weight of a movement by its month of the year, which stands on neither.
CLOCKS = {"t": {"duration_mth", "duration", "policy_year", "age", "proj_year", "is_anniv"},
          "y": {"inflation_factor"}, "k": {"prem_wt_mth"}, "a": {"ppb_vintage_pp_init"}}

# The cells that stand at the frame's end, holding what the last month closed on: the
# balances, the account at its timings, and the count at its two before a decrement.
STANDING = BALANCES | {"av", "av_at", "av_pp_at", "pols_if_at"}


def _off_the_books_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, is not 0 off the books.

    Every cell keyed by a month at each month before issue and at the two after the frame,
    480 and 481, and every cell keyed by a year at each year before and at 40 and 41, at
    each code it takes and at a vintage's first two ages and last two: 0, and False for the
    two flags.  Balances alone run
    to the frame's end (:data:`STANDING`), where month 480 and year 40 hold what the last
    month closed on, and are asked there only not to raise, as the checks' residuals are,
    which stand on those balances.  An emptied PPB's dust may stand at year 40 in the two
    cells struck on its balance.  Then whether a cell of a month or a year read an array of
    ``Data`` on the way (:data:`READ_ON_THE_BOOKS`), which only a fresh ItemSpace can say.
    A cell that raises
    is reported as a fault too, so the scan goes on.  Returns ``(faults, the calls made on
    each clock, the cells of STANDING found holding an amount at the frame's end)``.
    """
    faults, made, stood, end = [], {"t": 0, "y": 0}, set(), p.proj_len()
    months = [*range(p.t_entry()), end, end + 1]
    years = [*range(p.y_entry()), end // 12, end // 12 + 1]
    for name, cells in p.cells.items():
        params = cells.parameters
        if not params or name in CLOCKS[params[0]]:
            continue
        for at in months if params[0] == "t" else years:
            extra = [()]
            if params[1:] == ("a",):
                extra = [(a,) for a in (1, 2, 8, 9)]
            elif params[1:]:
                extra = [(_code(p, label),) for label in _EURO_CODED[name]]
            for more in extra:
                made[params[0]] += 1
                try:
                    got = cells(at, *more)
                except Exception as err:        # reported, so the scan goes on
                    faults.append(f"{where}: {name}{(at, *more)} raised {_raised(err)}")
                    continue
                flag, last = name.startswith("is_active"), at == (
                    end if params[0] == "t" else end // 12)
                if last and name in RESIDUALS:
                    continue
                if last and name in STANDING and (name != "pols_if_at" or more in (
                        (_code(p, "BEF_NB"),), (_code(p, "BEF_DECR"),))):
                    stood |= {name} if abs(got) > CENT else set()
                    continue
                dust = 1e-9 if last and params[0] == "y" else 0.0
                if isinstance(got, bool) is not flag or not abs(got) <= dust:
                    faults.append(f"{where}: {name}{(at, *more)} = {got!r}, not "
                                  f"{False if flag else 0.0}")
    keyed = [(name, args, cells) for name, cells in p.cells.items()
             for args in _cached_args(cells) if cells.parameters[:1] in (("t",), ("y",))
             and not (p.is_active if cells.parameters[0] == "t" else p.is_active_year)(
                 args[0])]
    read = sorted({f"{name}{args} -> {node.obj.name}" for name, args, cells in keyed
                   for node in cells.preds(*args)
                   if getattr(node.obj, "parent", None) is p.model.Data
                   and node.obj.name in READ_ON_THE_BOOKS})
    if read:
        faults.append(f"{where}: a table read off the books: {read[:5]}")
    return faults, made, stood


def test_every_cell_is_0_outside_the_years_on_the_books(spliced):
    """Before its issue and after the frame a contract has no flow, no balance, no rate.

    On every committed point, in every month and year before issue and in the two after the
    frame, on a model that evaluates nothing else: every rate, amount, balance and flow is 0
    and every flag False, and no table is read (:func:`_off_the_books_faults`).
    ``Euro_FR_S`` has no such month.  At one, its formulas answer without a word: a base of
    the year with twelve payments in it, a fixed charge, a PPB from month 0.

    The committed table's points issued later are the new-business point's, so the same scan
    runs on the splice's future rows, the core's or, with ``FRLIB_SEC_FULL=1``, all of them,
    a contract that draws, one with a guaranteed rate and one on the low path among them.
    Each row is made afresh first and released after.

    Several of these zeros change no number a report shows, since the count is 0 there.
    They are held because they are what the docstrings promise a caller, and because the
    compiled model needs them: an array read at a month or a year the contract does not have
    would wrap round there rather than fail (USLIB-SEC-PLAN.md F4, R1).  And each cell let
    stand at the frame's end stands there on some committed point, or it would be excused
    for nothing.
    """
    faults, months, years, stood, shipped = [], 0, 0, set(), 0
    model = mx.read_model(model_path(SEC), name=_name("books"))
    try:
        for key, point_id in zip(point_keys(model), model.Data.model_point_table().index):
            found, calls, held = _off_the_books_faults(projection(model, key),
                                                       f"point {point_id}")
            faults, stood, shipped = faults + found, stood | held, shipped + 1
            months, years = months + calls["t"], years + calls["y"]
            _release(model, key)
    finally:
        _close(model)
    sec = spliced[1]
    for s_point, k in _selected(FUTURES, CORE_FUTURES):
        key = _row_key(sec, "future", s_point, -k)
        if key in sec.Projection.itemspaces:
            _release(sec, key)
        try:
            found, *_ = _off_the_books_faults(projection(sec, key),
                                              _case_id("future", s_point, -k))
            faults += found
        finally:
            _release(sec, key)
    assert shipped == len(_committed())
    assert min(months, years) > 80 * shipped, (months, years)
    assert stood == STANDING, f"0 at the frame's end: {sorted(STANDING - stood)}"
    assert not faults, (f"{len(faults)} faults off the books, first:\n  "
                        + "\n  ".join(faults[:20]))


# ---------------------------------------------------------------------------
# The block, an extract, and the runner


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    The new-business point's twin, the same contract restated a year on and the same issued
    a year on, summed as ``run_sec.py --block`` sums them, are indexed 0..479 and equal S's
    frame added to itself moved twelve months earlier and twelve later.  A model whose
    frames sat on the policy clock would fail it.
    """
    s, sec = spliced
    cases = (("twin", 9, 0), ("derived", 9, 12), ("future", 9, -12))
    assert {case for case in cases if case[0] != "twin"} <= CORE_GRID
    keys = [_row_key(sec, *case) for case in cases]
    try:
        frames = [projection(sec, key).result_cf() for key in keys]
    finally:
        for key in keys:
            _release(sec, key)
    block = pd.concat(frames).groupby(level="t").sum()
    theirs = s.point(9).result_cf()
    expected = sum(theirs.set_axis(theirs.index + moved).reindex(
        range(FRAME), fill_value=0.0) for moved in (0, -12, 12))
    assert list(block.index) == list(range(FRAME))
    assert frame_mismatches(expected.rename_axis("t"), block, atol=0.0) == []


# The generator's columns, which an extract carries none of.
GENERATED = ("row_kind", "source_policy_id", "source_mth")


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them, and
    with every label changed, in the table and in its vintages, every point projects what
    the committed table projects, in the four reports, to 1e-12, over the frame's first
    twelve years or, with ``FRLIB_SEC_FULL=1``, all forty; and ``run_sec.py``, run beside
    that extract, prints the point without saying where it came from.  And a refusal of the
    frame's names the extract's label.
    """
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    extract = _committed().drop(columns=list(GENERATED)).rename(index=relabel)
    held = _vintages()
    held = held.assign(point_id=held["point_id"].map(relabel))
    folder = _sec_inputs(tmp_path / "extract", extract, {VINTAGES: held})
    model = _set_refs(mx.read_model(folder, name=_name("extract")),
                      {"proj_years": SHORT_YEARS})
    try:
        table = model.Data.model_point_table()
        assert not set(GENERATED) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        for key, base_key in zip(point_keys(model), point_keys(sec_model)):
            mine, base = projection(model, key), projection(sec_model, base_key)
            for report in REPORTS:
                got = mine.cells[report]()
                assert frame_mismatches(base.cells[report]().iloc[:len(got)], got,
                                        rtol=1e-12, atol=1e-12) == [], (key, report)
            _release(model, key)
        _set_refs(model, {"issue_age_min": 56})
        _refused(_point(model, relabel[13]).result_cf,
                 f"point_id {relabel[13]}: the issue age, 55, is below issue_age_min, 56")
    finally:
        _close(model)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    row = _row(sec_model, *_AT_60)
    assert _run_sec(runner, str(relabel[13])).splitlines()[:2] == [
        f"model point {relabel[13]}: FR-AVE-0001-M60 - M55, garantie nette, target taux "
        f"servi 2.30%, TMG 0.00%, frais de gestion 0.600%, scenario base-M60, versements "
        f"2,400.00 a year, rachats partiels 3,000.00 a year from year y = 0",
        f"at the valuation date: in force 120 months: policy year 11, attained age 65, "
        f"{row.pols_if(0):.6f} in force"]


def test_a_column_a_label_alone_reads_is_not_asked_for(rewritten, tmp_path):
    """A table without ``policy_id`` projects, and only that label raises, as
    ``Euro_FR_S``'s does.

    No formula but the label's own reads it
    (:func:`test_the_page_names_every_column_no_cell_or_check_reads`), so ``Data`` does not
    ask for it, as ``Euro_FR_S`` does not.  On the committed table without it, points in
    force, at issue and not yet issued project the committed points' four reports, bit for
    bit; and ``policy_id()`` raises ``KeyError``, naming the column, on each, as
    ``Euro_FR_S``'s does on its own table without it.
    """
    (column,), points = LABEL_COLUMNS, [_label(_committed(), *case) for case in FLOAT_KEYED]
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().drop(columns=column)),
                      name=_name("unlabelled_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t.drop(columns=column))
    try:
        for point_id in points:
            p, base = _point(sec, point_id), _point(rewritten, point_id)
            for report in REPORTS:
                assert p.cells[report]().equals(base.cells[report]()), (point_id, report)
        for proj in (*(_point(sec, point_id) for point_id in points), _point(s, 1)):
            with pytest.raises(Exception) as excinfo:
                proj.cells[column]()
            assert _raised(excinfo.value) == f"KeyError: '{column}'"
    finally:
        _close(sec)
        _close(s)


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
    label = _label(_committed(), *_AT_60)
    folder = _sec_inputs(tmp_path, _committed().drop(columns=dropped))
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    done = _run_sec(runner, str(label), check=False)
    said = done.stderr.decode(errors="replace").strip().splitlines()[-1:]
    if origin is None:
        assert done.returncode != 0 and said == [f"KeyError: '{dropped}'"], said
    else:
        assert done.returncode == 0, said
        head, *_ = done.stdout.decode("ascii").splitlines()
        want = f"model point {label}: FR-AVE-0001-M60{origin} - M55, "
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


def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its five lines, each asserted
    whole, so that a longer number cannot pass for the one asserted, and its first twelve
    rows of cash flows, of the crediting statement and of counts.  Then the lines of a point
    restated in force, its ledgers and its vintages by the year each falls due in, and of
    one issued later, whose equal vintages fall due from its first year.  And the block: a
    line for each point, in table order, its first twelve rows, which must be the points'
    frames summed row by row, as this test sums them, and those frames summed into financial
    years, each year's count the one in force in its first month.  The block is those three
    points, beside a copy of the runner, or with ``FRLIB_SEC_FULL=1`` the committed table,
    beside the runner itself.  Nothing else runs it on the committed table.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    out = _run_sec(runner)
    first = _row(sec_model, "twin", 1, 0)
    terms = ("M55, garantie nette, target taux servi 2.30%, TMG 0.00%, frais de gestion "
             "0.600%, scenario {}, versements 2,400.00 a year, rachats partiels 3,000.00 a "
             "year from year y = {}")
    frame = ("proj_len = 480 months from the valuation date (t = 0..479), 40 financial "
             "years; the euro fund has no term")
    eight = ", ".join(f"500.00 in y = {y}" for y in range(8))
    assert out.splitlines()[:5] == [
        "model point 1: FR-AVE-0001 (S's FR-AVE-0001) - " + terms.format("base", 5),
        "at the valuation date: in force 60 months: policy year 6, attained age 60, "
        "1.000000 in force",
        "carried in: epargne acquise 100,000.00, capital floor 100,000.00, levies withheld "
        "0.00, participation credited 0.00",
        f"  PPB 4,000.00, its vintages due: {eight}", frame]
    assert first.result_cf().head(12).round(2).to_string() in out
    assert (first.result_pols().head(12).round(6) + 0.0).to_string() in out
    statement = first.result_pb().head(12)
    rates = ("r_fin", "ts_stat", "ts_net")
    assert (statement.round({c: 6 if c in rates else 2 for c in statement})
            + 0.0).to_string() in out
    old = _row(sec_model, *_AT_60)
    for point_id, lines in (
            ("13", ["model point 13: FR-AVE-0001-M60 (S's FR-AVE-0001 at its month 60) - "
                    + terms.format("base-M60", 0),
                    f"at the valuation date: in force 120 months: policy year 11, attained "
                    f"age 65, {old.pols_if(0):.6f} in force",
                    "carried in: epargne acquise 124,354.88, capital floor 108,674.44, "
                    "levies withheld 2,566.47, participation credited 18,246.92",
                    "  PPB 1,756.88, its vintages due: 500.00 in y = 0, 500.00 in y = 1, "
                    "500.00 in y = 2, 137.06 in y = 3, 87.30 in y = 4, 32.52 in y = 5",
                    frame]),
            ("21", ["model point 21: FR-AVE-0009-F24 (S's FR-AVE-0009, issued 24 months "
                    "on) - F45, garantie nette, target taux servi 2.30%, TMG 0.00%, frais "
                    "de gestion 0.800%, scenario base-F24, versements 1,200.00 a year less "
                    "0.50%",
                    "at the valuation date: to be issued at t = 24, 24 months after the "
                    "valuation date",
                    "carried in: epargne acquise 5,000.00, capital floor 5,000.00, levies "
                    "withheld 0.00, participation credited 0.00",
                    "  PPB 200.00, its vintages due: " + ", ".join(
                        f"25.00 in y = {y}" for y in range(2, 10)), frame])):
        assert _run_sec(runner, point_id).splitlines()[:5] == lines, point_id
    table, block_runner = sec_model.Data.model_point_table(), runner
    if not SEC_FULL:
        table = table.loc[[1, 13, 21]]
        held = _vintages()
        block_runner = _sec_inputs(tmp_path, _committed().loc[table.index], {
            VINTAGES: held[held["point_id"].isin(table.index)]}).parent / "run_sec.py"
        shutil.copy(runner, block_runner)
    out = _run_sec(block_runner, "--block")
    points = [_point(sec_model, point_id) for point_id in table.index]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<16} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12, name="y")
    annual = block.drop(columns="pols_if").groupby(years).sum()
    annual.insert(0, "pols_if", block["pols_if"].groupby(years).first())
    assert annual.head(12).round(2).to_string() in out
    for wrong in (("--help",), ("1", "2"), ("--block", "1"), ("--build",)):
        done = _run_sec(runner, *wrong, check=False)
        assert done.returncode != 0 and done.stdout == b"", wrong
        assert b"usage: python run_sec.py" in done.stderr, wrong
    done = _run_sec(runner, "99", check=False)
    assert done.returncode != 0 and b"no model point 99 in the table" in done.stderr


# run_sec.py run as though it sat at /m/assurance_vie_euro, a copy too shallow to have a
# library above it: the source compiled under that name, so that its own __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/assurance_vie_euro/run_sec.py"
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

    ``Euro_FR_S`` defaults one, ``claims``' ``kind=None``, for its total.  A compiled model
    declares a defaulted parameter in its ``.pxd`` as ``long long kind=*``, which the typing
    guard would read as a parameter named ``kind=*``, and a ``kind`` traced both as a code
    and as ``None`` compiles to a Python object with a dict for a cache.  So here the total
    is the code ``ALL``, which the spec's ``twin_arg_map`` maps S's ``None`` onto; modelx
    keys ``Euro_FR_S``'s ``claims(t)`` by the arguments bound, ``(t, None)``, so the twin
    identity, which ``test_model_conventions_fr.py`` asserts, pairs the totals as before.
    """
    assert _defaulted(TWIN) == ["claims"]
    assert _defaulted(SEC) == []


# ---------------------------------------------------------------------------
# The docstrings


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


# The cells this model adds to Euro_FR_S's.  Running in force adds the count and the policy
# clock's start, the months and years on the books, the opening ledgers and vintages, what
# is allotted to an emptied account and reaches nobody, and the count's report; compiling,
# the label a position stands for, the three texts decoded, and the age the mortality table
# is read to, an int.
NEW_CELLS = ("policy_count", "duration_mth_init", "t_entry", "y_entry", "is_active",
             "is_active_year", "pols_new_biz", "guar_floor_pp_init", "soc_levy_cum_pp_init",
             "pb_cum_pp_init", "ppb_vintage_pp_init", "pb_unalloc_pp", "result_pols",
             "point_id", "sex_code", "is_gross", "scenario_code", "mort_age_cap")

# What only Euro_FR_S's docstrings may say: a reference into its Spaces, which the SEC pages
# would link to the wrong model; its months, a policy clock that is t and a 31 December that
# is the policy anniversary too; and its opening state, a floor at the account, equal
# vintages and ledgers from the valuation date.
STALE = re.compile(r"~\.Euro_FR_S\.|policy months from the valuation date|; equal to t\."
                   r"|policy months\*\* from the valuation date|anniversary month"
                   r"|anniversary equivalence|is also the policy anniversary"
                   r"|floor is seeded at|vintages are seeded equal"
                   r"|PB credited since the valuation date")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only Euro_FR_S is.

    Whitespace is collapsed first, as ``test_model_conventions_fr.py`` collapses it, so that
    a phrase split across a line break still matches.  The model docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, its vintages and the
    product.  The symbol map in the Projection docstring maps every cell of
    :data:`NEW_CELLS`, which are exactly those ``Euro_FR_S`` lacks, and names nothing the
    model
    lacks: every name in it is a cell or a Reference.  No row of a simple table in any
    docstring puts text between two of its columns (:func:`_table_overruns`), which would
    drop the table from the rendered page.  And no docstring says what :data:`STALE`
    matches, which some docstring of ``Euro_FR_S`` does.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    assert all(flat.values()), [where for where, doc in flat.items() if not doc]
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, VINTAGES,
                   "assurance vie"):
        assert phrase in flat["model"], phrase
    s_cells = set(s_model.model.Projection.cells)
    added = set(sec_model.Projection.cells) - s_cells
    assert set(NEW_CELLS) == added, added ^ set(NEW_CELLS)
    assert s_cells < set(sec_model.Projection.cells)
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
    assert not stale, f"docstrings that describe Euro_FR_S: {stale}"
    assert any(STALE.search(re.sub(r"\s+", " ", doc)) for _, doc in _docs(s_model.model))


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
    """One copy of each assumption table serves both models (D1), but for the paths.

    The two ``input_dir()`` s are one directory, and SEC's filename References are S's with
    two changed, ``model_point_file`` and ``fin_rate_file``, to the generated tables, and
    one added, the vintages' file: an edit to the mortality or the surrender table reaches
    both models, and the two can never drift apart.  The paths SEC reads are S's own, kept
    under their ids, and re-based under others, by the generator.  Every Reference of S's
    ``Projection`` is here at S's value but the row's key, S's ``point_id`` and this model's
    ``idx``, and those this model adds are the contract's youngest age at issue, the longest
    frame, the base up to which an account is credited nothing, and the timings' and the
    kinds' codes, each group counted from 0.
    """
    s = s_model.model
    assert sec_model.Data.input_dir() == s.Data.input_dir()
    files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    assert len(files) == 4
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "fin_rate_file": PATHS,
        "ppb_vintages_file": VINTAGES}

    def numbers(model):
        return {r: v for r, v in model.Projection.refs.items()
                if isinstance(v, (int, float)) and not r.startswith("_")}

    theirs = numbers(s)
    del theirs["point_id"]
    assert numbers(sec_model) == {
        **theirs, "issue_age_min": 18, "proj_years_max": 40, "depletion_threshold": 0.005,
        "idx": 0, **{code: i for group in ((*TIMINGS, *AV_TIMINGS), KINDS)
                     for i, code in enumerate(group)}}


# The numbers a page writes as words before a list.
COUNT_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}

# model-sec.md's two sentences on the columns no cell reads but a label: a count in words
# and the columns it numbers, up to a colon.
UNREAD = rf"The model reads every column of `{re.escape(TABLE)}` but (\w+), ([^:]*):"
LABEL_ALONE = r"(\w+) more is read by a label alone, ([^:]*):"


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
    one that a label alone reads, and no other.

    The columns the model needs are those :data:`MALFORMED` holds ``Data`` refusing the
    table without, each by its name, the case's edit taking that column out and no other.
    The rest of the committed table's are the columns the page names, in the file's order:
    the generator's (:data:`GENERATED`), and the one a label alone reads
    (:data:`LABEL_COLUMNS`).  No formula of either space, the checks' among them, names one
    of the generator's as a string constant, and only the label of its name the other, where
    each column the model needs is one in some formula; and ``run_sec.py`` names all four,
    its report saying where a row came from under the row's policy.  The model projects
    without them (:func:`test_an_in_force_extract_needs_none_of_the_generator_columns`,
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
    assert _named_in(runner, rest) == sorted(rest)


# ---------------------------------------------------------------------------
# What the default run reaches

# Parameters a formula could confuse, each pair equal somewhere a point holds them: the
# account and the floor, equal on every contract S opens; the levies withheld and the
# participation credited, both 0 there; the versement and the withdrawal, both 0 on two
# points; the target rate and the guaranteed one, where the target is a path's own; the
# count and the opening count, apart on new business alone; and the contract's year and the
# calendar's, which start together on it.  Each pair as (what, how a row's value of each is
# read).
CONFUSABLE = [
    ("av_pp_init and guar_floor_pp_init",
     lambda p: (p.av_pp_init(), p.guar_floor_pp_init())),
    ("soc_levy_cum_pp_init and pb_cum_pp_init",
     lambda p: (p.soc_levy_cum_pp_init(), p.pb_cum_pp_init())),
    ("prem_gross_pp and wd_prog_pp", lambda p: (p.prem_gross_pp(39), p.wd_prog_pp())),
    ("prem_charge_rate and tmg_rate", lambda p: (p.prem_charge_rate(), p.tmg_rate())),
    ("policy_count and pols_if_init", lambda p: (p.policy_count(), p.pols_if_init())),
    ("duration and proj_year", lambda p: (p.duration(24), p.proj_year(24))),
    ("the oldest vintage and the next",
     lambda p: (p.ppb_vintage_pp_init(8), p.ppb_vintage_pp_init(7))),
]


def test_parameters_a_formula_could_confuse_differ_on_some_core_row(sec_model, spliced):
    """Each pair of :data:`CONFUSABLE` is equal somewhere and apart on some core row.

    A formula that read one parameter of a pair for the other would pass every comparison
    with S on a row where the two are equal, so each pair that the shipped points hold equal
    somewhere must be apart on some row the default run compares with S: a core T2 or T3
    row, read through the projection as the formulas read it.  And no two of the numbers the
    Projection holds as References are one number there, those the splice sets and those it
    leaves as shipped alike, but two pairs: the frame and its bound, which the refusals'
    tests set apart; and the inflation and the threshold, both at 0 there, which the
    shipped 1.5 % and half a cent are, on every committed row.  The row's position and the
    codes, which no formula computes with, are aside.
    """
    sec = spliced[1]
    rows = [projection(sec, _row_key(sec, *case)) for case in sorted(CORE_GRID)]
    shipped = [projection(sec_model, key) for key in point_keys(sec_model)]
    for what, read in CONFUSABLE:
        assert any(len(set(read(p))) == 1 for p in shipped), f"{what} never ship equal"
        assert any(len(set(read(p))) == 2 for p in rows), f"{what} on no core row apart"
    numbers = {ref: value for ref, value in rows[0].refs.items()
               if isinstance(value, (int, float)) and not ref.startswith("_")
               and ref not in {"idx", *TIMINGS, *AV_TIMINGS, *KINDS}}
    same = [(a, b) for a, b in itertools.combinations(sorted(numbers), 2)
            if numbers[a] == numbers[b]]
    assert same == [("depletion_threshold", "expense_inflation"),
                    ("proj_years", "proj_years_max")], same


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """What the default run's T2 and T3 cases reach, which the full grid only multiplies.

    The default run thins the splice to a core (the module docstring), and this test is what
    keeps the thinning from costing a branch.  First, statically, each of these holds of
    some core case: each of S's eleven points and each variant; and the valuation dates
    FRLIB-SEC-PLAN.md §6.5 names that no other core row stands for, about the surrender
    table's step, a first forced release, the start of the withdrawals and an emptied PPB,
    the late ones and one whose floor is below 0.  And of some core future case: a contract
    issued one year, two and ten years on, with and without withdrawals, and each path.

    Then, on the splice's model, of some core row, each of :data:`AT_VALUATION` and
    :data:`IN_FRAME`, what no column of the table shows: every opening column in use, apart
    from what S would restart, a vintage of every age, and every branch and both sides of
    every ``min`` and ``max`` the full grid reaches.

    Each core row's branches were recorded by the T2 or T3 case that compared it
    (:func:`_settle`), and a row no case has recorded is evaluated here.  With
    ``FRLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach nothing
    the core does not.
    """
    assert set(CORE_SPLICES) <= set(SPLICES), set(CORE_SPLICES) - set(SPLICES)
    assert set(CORE_FUTURES) <= set(FUTURES), set(CORE_FUTURES) - set(FUTURES)
    valued = {(p, d // 12) for _, p, d in CORE_SPLICES}
    assert {p for p, _ in valued} == {*S_POINTS, *VARIANTS}
    named = {1: (1, 2, 3, 30), 2: (5,), 3: (5,), 4: (3,), 6: (4,), 7: (6,), 8: (8, 16),
             9: (1, 7), 10: (35, 45)}
    missing = [(p, y) for p, years in named.items() for y in years if (p, y) not in valued]
    assert not missing, f"no core case is valued at: {missing}"
    s_table = _s_table_with_variants()
    futures = [(s_table.loc[p], k) for p, k in CORE_FUTURES]
    assert {k for _, k in futures} == set(FUTURE_MTHS)
    assert {pt["wd_pp"] > 0.0 for pt, _ in futures} == {True, False}
    assert {pt["scenario_id"] for pt, _ in futures} == {"base", "low"}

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
# The C step's representation (FRLIB-SEC-PLAN.md §6.5, *C*)
#
# Data decodes each model point's text into the number the projection reads, and turns each
# table, the vintages' among them, into an array indexed by integers (USLIB-SEC-PLAN.md
# R5-R8); a timing and a kind are int codes, and the claims' total is a code of its own (R9,
# R12); a vintage is keyed by its age, so that no cache is asked for a year before the
# valuation date (R15); and every sum Euro_FR_S takes with Python's sum is written out as
# the loop sum runs.  These tests hold the representation in modelx, with no compiler, in
# seconds: the compiled section after the fingerprint holds the compiled model to modelx on
# it.


# Whether sum() compensates, Neumaier's way, as it does for floats from Python 3.12 on most
# builds, read from sum() itself.  The year's mean account, the PPB's ledger and the draw on
# the vintages older than one sum their terms as Euro_FR_S's sum() does, written out, so
# they are S's bits only where sum() compensates.  Python 3.11's sum() adds left to right,
# and there the mean account of one year of S's point 9 parts from this one by a bit, and
# with it every amount the year strikes on it, and the ledger's total on its points 6 and 8:
# each test that holds S's bits holds the rest first, and skips the bits there, with this
# reason.
SUM_COMPENSATES = sum([0.1] * 10) == 1.0
SUM_311 = ("Python 3.11's sum() adds floats left to right, without the compensation it has "
           "from 3.12, so the sum written out here is not its bits; the rest was held")


def _hold_the_sums_bits():
    """Skip the rest of the calling test, naming Python 3.11 (:data:`SUM_311`), where
    ``sum()`` adds floats left to right (:data:`SUM_COMPENSATES`); return where it
    compensates, so that the test goes on to hold the bits."""
    if not SUM_COMPENSATES:
        pytest.skip(SUM_311)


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
    """``claims(t, ALL)`` is ``Euro_FR_S``'s ``claims(t)``, its ``sum``, to the last bit.

    S totals its two kinds with Python's ``sum``, which compensates from Python 3.12, and
    the total here is written left to right (``Projection.claims``), which is ``sum``'s
    float of two terms on any Python (USLIB-SEC-PLAN.md R12; §6.2, *Record — M4*).  So in
    every month of every committed point's frame, and the month after it, the total is
    compared by ``float.hex`` with ``sum`` of the row's own two kinds, both of which are
    non-zero in every month on the books and 0 in any other.  And on every twin, whose kinds
    are S's to the last bit where ``sum()`` compensates (:func:`_hold_the_sums_bits`), with
    S's ``claims(t)`` itself.  T1 compares the totals to 1e-9; this compares their bits.
    """
    total, *kinds = (_code(sec_model.Projection, k) for k in ("ALL", "DEATH", "LAPSE"))
    found = []
    table = sec_model.Data.model_point_table()
    for key, label in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        for t in range(p.proj_len() + 1):
            values = [p.claims(t, kind) for kind in kinds]
            if [v > 0.0 for v in values] != [p.is_active(t)] * 2:
                found.append(f"point {label}, t = {t}: the kinds are {values}")
            if p.claims(t, total).hex() != sum(values, 0.0).hex():
                found.append(f"point {label}, t = {t}: {p.claims(t, total)!r}, the kinds' "
                             f"sum {sum(values)!r}")
    assert not found, found[:10]
    twins = table.index[table["row_kind"] == "twin"]
    assert list(twins) == list(S_POINTS)
    _hold_the_sums_bits()
    for label in twins:
        s, p = s_model.values(label), _point(sec_model, label)
        found += [f"point {label}, t = {t}: {p.claims(t, total)!r}, S {s['claims', (t,)]!r}"
                  for t in range(p.proj_len())
                  if p.claims(t, total).hex() != s["claims", (t,)].hex()]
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


# The cells whose value rests on a sum Euro_FR_S takes with sum, and those among them of
# three terms or more, which a sum that carries its error may add otherwise than one that
# does not.  The vintages due by a year's end are two at most, and are added left to right.
SUMMED = ("pm_avg_pp", "ppb_ledger_pp", "ppb_vintage_release_pp", "ppb_forced_pp")
COMPENSATED = SUMMED[:3]


def _sums(p):
    """The sums ``Euro_FR_S`` takes with ``sum``, as ``p`` holds them: ``(the cell, its
    arguments, the terms in S's order, the value that rests on their total)``, the last a
    function of the total.

    In every year of the frame the contract is on the books: the twelve months' movements,
    each weighed by the part of the year after it, which the mean account adds to the
    opening balance; the PPB's vintages, the oldest first, which are its ledger, and the two
    due among them; and for each vintage what the older ones gave of the year's release,
    which it gives the rest of, as far as it goes.
    """
    for y in range(p.y_entry(), p.proj_len() // 12):
        months = range(12 * y, 12 * y + 12)
        yield ("pm_avg_pp", (y,), [
            p.prem_wt_mth(t % 12) * (p.prem_to_av_mth_pp(t) - p.withdrawals_mth_pp(t))
            for t in months], lambda total: p.av_pp(12 * y) + total)
        held = [p.ppb_vintage_pp(y, a) for a in range(9, 0, -1)]
        yield "ppb_ledger_pp", (y,), held, lambda total: total
        yield "ppb_forced_pp", (y,), held[:2], lambda total: total
        given = [p.ppb_vintage_release_pp(y, a) for a in range(9, 0, -1)]
        for a in range(9, 0, -1):
            yield ("ppb_vintage_release_pp", (y, a), given[:9 - a], lambda total: min(
                max(0.0, p.ppb_release_pp(y) - total), p.ppb_vintage_pp(y, a)))


def _s_sums(s):
    """Every sum ``Euro_FR_S`` takes with ``sum`` on its point ``s``, over its frame, as
    ``{(cell, the arguments the SEC model takes): S's value}``: the claims' total by month,
    and the cells of :data:`SUMMED` by year, a vintage by its age, where S names it by the
    year ``y - a`` it was carried in."""
    values = {("claims", (t,)): s.claims(t) for t in range(s.proj_len())}
    for y in range(s.proj_len() // 12):
        for cell in SUMMED:
            for age in range(1, 10) if "v" in s.cells[cell].parameters else (None,):
                args = (y,) if age is None else (y, age)
                values[cell, args] = s.cells[cell](y, *(y - a for a in args[1:]))
    return values


# A contract whose first year draws on all eight of its vintages, the youngest for what the
# seven before it leave: S's point 1 on 4,000.01 euros of PPB and a target of 6 %.  No
# committed point draws on more than four in a year, and each of their draws is the same to
# the last bit whether the older ones' sum carries its error or not; this one's youngest is
# not.
DRAWN = {"ppb_pp_init": 4000.01, "ts_target": 0.06}


@pytest.fixture(scope="module")
def drawn(tmp_path_factory):
    """The contract of :data:`DRAWN` in each model: ``(S's point, its twin)``."""
    root, table = tmp_path_factory.mktemp("drawn"), _s_table().loc[[1]].assign(**DRAWN)
    s = mx.read_model(temp_inputs(root / "s", model_path(TWIN), model_points=table),
                      name=_name("drawn_s"))
    sec = mx.read_model(_sec_inputs(root / "sec", *build_sec_table(
        dataclasses.replace(SPEC, derived=(), future=()), s)), name=_name("drawn"))
    yield _point(s, 1), _row(sec, "twin", 1, 0)
    _close(sec)
    _close(s)


def test_each_sum_carries_every_term_s_error_in_s_order(sec_model, drawn):
    """The sums ``Euro_FR_S`` takes with ``sum`` are written out as that sum adds floats
    from Python 3.12, on any interpreter.

    A compiled cell cannot call ``sum``, so each is Neumaier's loop written out
    (``Projection.pm_avg_pp``), and little else sees it: T1 and T2 compare to 1e-9, the
    PPB's checks allow 1e-8 of a euro at the least, and C4 compares two engines that run the
    same loop.  So, on every committed point and on the contract of :data:`DRAWN`, in every
    year on the books, each sum is held by ``float.hex`` to :func:`_neumaier` of its own
    terms in S's order: the mean account's by month, the ledger's and each vintage's draw by
    age, the oldest first (:func:`_sums`).  Each must part somewhere from its terms less the
    last, and each of three terms or more (:data:`COMPENSATED`) from its terms added left to
    right, so that a plain loop, or one a term short, fails here for each.
    """
    found, plain, short = [], dict.fromkeys(SUMMED, 0), dict.fromkeys(SUMMED, 0)
    points = [(label, projection(sec_model, key)) for key, label in zip(
        point_keys(sec_model), sec_model.Data.model_point_table().index)]
    for label, p in (*points, ("drawn", drawn[1])):
        for cell, args, terms, value in _sums(p):
            got, want = p.cells[cell](*args), value(_neumaier(terms))
            if got.hex() != want.hex():
                found.append(f"point {label}: {cell}{args} is {got!r}, compensated "
                             f"{want!r}")
            plain[cell] += value(_plain(terms)).hex() != want.hex()
            short[cell] += value(_neumaier(terms[:-1])).hex() != want.hex()
    assert not found, f"{len(found)} sums apart, first: {found[:10]}"
    assert all(plain[cell] for cell in COMPENSATED) and all(short.values()), (plain, short)


# Terms whose order a compensated sum shows, 1, 2**-53, 2**-106 and 2**-106, which sum to
# 1.0 in that order and to 1 + 2**-52 in the reverse one; two whose sum passes the largest
# float, where the error the loop carries is not finite; and two whose sum passes single
# precision's, 3.4e38, as the last of the sum, since the error is an infinity there and, a
# term later, no number.  Each is set in place of a year's movements, weighed 1 on an
# account of 0, and of its vintages, the oldest first, on a model read for the purpose,
# whose Reference single is numpy's; and in year 1 the fifth vintage holds 1.0 of a release
# of 1 + 2**-52, of which it gives what the four older leave.
ORDER_TERMS = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)


def _order_by_month(t):
    return (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)[t % 12] if t % 12 < 4 else 0.0


def _order_by_age(y, a):
    if a > 5:
        return (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -106)[9 - a]
    return 1.0 if y == 1 and a == 5 else 0.0


def _largest_by_month(t):
    return 1.7976931348623157e308 if t % 12 < 2 else 0.0


def _largest_by_age(y, a):
    return 1.7976931348623157e308 if a > 7 else 0.0


def _largest_single_by_month(t):
    return single(3.4028234663852886e38) if t % 12 > 9 else 0.0      # noqa: F821


def _largest_single_by_age(y, a):
    return single(3.4028234663852886e38) if a < 3 else 0.0           # noqa: F821


def _order_release(y):
    return 1.0 + 2.0 ** -52


def _one(k):
    return 1.0


def _none(t):
    return 0.0


@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
def test_a_sum_keeps_s_order_and_an_infinite_total_is_infinite():
    """A sum is taken from its first term on, and one past the largest float is infinite.

    No committed row's sums show the order they are taken in, a compensated sum of a few
    terms rounding alike in any but by chance, so each of the three is run on
    :data:`ORDER_TERMS`, by setting the cells its terms are made of, where a loop from the
    last term parts by an ulp.  And on two terms of the largest float, whose sum passes it:
    ``sum`` adds its error back only where that is a finite number, and so gives the
    infinity, where a loop that lost the test of it would give a NaN.  So would one that met
    the largest double bare on two terms of the largest number in single precision, beside
    which numpy casts that double to an infinity, which the infinite error is not past.  The
    draw on a vintage is what an infinite one leaves of the release, nothing, either way:
    Python's ``max`` loses the NaN.
    """
    assert _neumaier(ORDER_TERMS) == 1.0 != _neumaier(ORDER_TERMS[::-1]) == 1.0 + 2.0 ** -52
    largest = (BIG, BIG)
    assert _neumaier(largest) == math.inf and math.isnan(_neumaier(largest, guard=False))
    for by_month, by_age, total, left in (
            (_order_by_month, _order_by_age, 1.0, 2.0 ** -52),
            (_largest_by_month, _largest_by_age, math.inf, 0.0),
            (_largest_single_by_month, _largest_single_by_age, math.inf, 0.0)):
        model = _set_refs(mx.read_model(model_path(SEC), name=_name("sum_order")),
                          {"single": np.float32})
        try:
            for name, formula in (("prem_wt_mth", _one), ("withdrawals_mth_pp", _none),
                                  ("av_pp", _none), ("prem_to_av_mth_pp", by_month),
                                  ("ppb_vintage_pp", by_age),
                                  ("ppb_release_pp", _order_release)):
                model.Projection.cells[name].formula = formula
            p = _row(model, "twin", 1, 0)
            assert (p.pm_avg_pp(0), p.ppb_ledger_pp(0)) == (total, total)
            assert p.ppb_vintage_release_pp(1, 5) == left
        finally:
            _close(model)


@pytest.mark.filterwarnings("error::RuntimeWarning")
def test_no_bound_is_met_bare_beside_a_number_in_single_precision(domain_model):
    """Each float Reference may be given as numpy's single, and no formula warns of it.

    A comparison of a number in single precision with the largest double, written bare,
    casts that double to an infinity, and numpy warns of the overflow: so each number is met
    as a double, by ``float()`` of it, and a warning is an error here.  On the twelve-year
    frames of the anchor cell in force, whose vintages are drawn on, and of the point in
    drawdown, every check is asked, and holds in double, which allows less than a single
    rounds; and the cash flows are those of the same number in double, to 1e-3.
    """
    shipped = {ref: value for ref, value in _references("Projection").items()
               if type(value) is float}
    given = [ref for ref in shipped if ref not in ("proj_years", "omega_age")]
    assert len(given) == 8
    points = [_label(_committed(), "derived", *case) for case in ((1, 36), (10, 84))]
    try:
        for ref in given:
            flows = []
            for kind in (np.float32, float):
                model = _set_refs(domain_model, {
                    **shipped, "proj_years": 12.0, ref: kind(np.float32(shipped[ref]))})
                proj = [_point(model, label) for label in points]
                failed = [_checks(p) for p in proj]
                assert kind is np.float32 or failed == [[], []], (ref, failed)
                flows.append([float(p.result_cf()["net_cf"].sum()) for p in proj])
            assert flows[0] == pytest.approx(flows[1], rel=1e-3), ref
    finally:
        _set_refs(domain_model, shipped)


def test_the_sums_are_s_sums_bit_for_bit(sec_model, s_model, drawn):
    """The sums ``Euro_FR_S`` takes with ``sum`` are S's floats to the last bit.

    On every twin of S's points and that of :data:`DRAWN`, in every year of the frame: the
    mean account, the ledger, the vintages due and the draw on each, S's vintage of the year
    ``y - a`` being the one of age ``a``.  First each agrees with S's to 1e-9, and at
    :data:`DUST` where the PPB is spent.  Then, where ``sum()`` adds left to right, on
    Python 3.11 (:data:`SUM_COMPENSATES`), S's sums are plain and these are not, and the
    bits skip, naming Python 3.11 (:data:`SUM_311`).  Elsewhere every bit must agree, and
    S's sums of three terms or more must part from a plain sum of the same terms on some
    twin, each of the three, so that the comparison can fail.
    """
    pairs = [(p, s_model.values(p), _row(sec_model, "twin", p, 0)) for p in S_POINTS]
    pairs.append(("drawn", _s_sums(drawn[0]), drawn[1]))
    rows, plain = [], dict.fromkeys(SUMMED, 0)
    for label, s, p in pairs:
        for cell, args, terms, value in _sums(p):
            want = float(s[cell, args])
            rows.append((cell, label, args, p.cells[cell](*args), want))
            plain[cell] += value(_plain(terms)).hex() != want.hex()
    assert {row[0] for row in rows} == set(SUMMED)
    apart = [f"{cell}{args}, point {label}: {mine!r}, S {want!r}"
             for cell, label, args, mine, want in rows if mine.hex() != want.hex()]
    assert all(abs(mine - want) <= max(1e-9 * abs(want), DUST)
               for *_, mine, want in rows), f"a sum parts from S's by more: {apart[:10]}"
    _hold_the_sums_bits()
    assert not apart, f"{len(apart)} sums apart, first: {apart[:10]}"
    assert all(plain[cell] for cell in COMPENSATED), plain


# One S point per value a decoded column can hold, as (the S point it changes, the columns
# it changes): each sex; each form of the guarantee; S's three paths and one ahead of them
# in the file; and the numbers Euro_FR_S reads with int, each written as a float, on a point
# in force and on new business, whose PPB is split in equal vintages.
DECODED = [
    (1, {"sex": "M"}), (1, {"sex": "F"}),
    (1, {"guarantee_form": "net"}), (1, {"guarantee_form": "gross"}),
    (1, {"scenario_id": "base"}), (1, {"scenario_id": "low"}), (1, {"scenario_id": "high"}),
    (1, {"scenario_id": "short"}),
    (1, {"issue_age": 56.0, "duration_init": 7.0, "wd_start_year": 3.0, "avance_on": 0.0}),
    (9, {"issue_age": 46.0, "wd_start_year": 2.0, "ppb_vintages_init": 5.0}),
]


def _short_path_first(paths):
    """The paths behind one more, ``short``, which stops at its sixth year: the file names
    the four in another order than their names sort in, and the array, as wide as the
    longest, pads it."""
    short = paths[(paths["scenario_id"] == "base") & (paths["y"] < 6)]
    return pd.concat([short.assign(scenario_id="short", r_fin=short["r_fin"] + 0.001,
                                   ref_rate=short["ref_rate"] + 0.002), paths],
                     ignore_index=True)


def _women_from_20(rates):
    """The mortality rates with the women's lines first, and from age 20 on."""
    women = rates["sex"] == "F"
    return pd.concat([rates[women & (rates["age"] >= 20)], rates[~women]],
                     ignore_index=True)


SHORTER = {MORT: _women_from_20, S_PATHS: _short_path_first}

# The cells each decoded point is compared on, Euro_FR_S's own, which read the text or the
# number themselves, and the codes and the flag here, each against S's reading of its
# column.
DECODING_CELLS = ("policy_id", "sex", "issue_age", "duration_init", "av_pp_init",
                  "ppb_pp_init", "prem_charge_rate", "wd_prog_pp", "wd_start_year",
                  "fee_rate", "tmg_rate", "ts_target", "soc_levy_rate", "guarantee_form",
                  "avance_on", "scenario_id")
DECODES = {"is_gross": lambda s: s.guarantee_form() == "gross",
           "sex_code": lambda s: ("M", "F").index(s.sex())}


def test_every_decode_is_euro_fr_s_own_on_every_value(tmp_path):
    """``Data`` decodes every value a column can hold as ``Euro_FR_S``'s cells read it.

    A point of each case of :data:`DECODED` goes into a copy of S's table, and its twin,
    generated from it, into a copy of SEC's, both on the tables of :data:`SHORTER`: a path
    ahead of the shipped ones, which its name sorts after, and the women's rates ahead of
    the men's, so that a code or an array that took the keys in the wrong order would give a
    point the other's rows.  S's reader sorts its paths, and the generator writes them as S
    holds them, so they are put back in the order of S's file; and SEC's files are first
    asserted to hold the paths in no sorted order, and the women, whose code is 1,
    first.  On each pair every cell of :data:`DECODING_CELLS` agrees exactly, in value and
    in type, the labels among them, and the versement of the year; the flag and the code of
    :data:`DECODES` are S's comparison of the column, as a bool and an int; and the rows the
    codes give hold S's own tables at every key S holds, each less its row's first: the two
    rates of the path at each year, and the mortality rate at each age.  T1 and the splice
    see these through the cells that use them, at the values their points carry; this sees
    every value, on its own.  S runs on a frame of one year, the generator projecting each
    of its points whole.
    """
    s_table, rows = _s_table(), []
    for i, (base, changes) in enumerate(DECODED, start=1):
        row = s_table.loc[[base]].assign(**changes, policy_id=f"FR-AVE-9{i:03d}")
        rows.append(row.set_axis([i]).rename_axis("point_id"))
    table = pd.concat(rows)
    s = _set_refs(mx.read_model(temp_inputs(
        tmp_path / "s", model_path(TWIN), model_points=table, edits=SHORTER),
        name=_name("decoded_s")), {"proj_years": 1})
    sec, found, seen = None, [], {"sex_code": set(), "scenario_code": set()}
    try:
        spec = dataclasses.replace(SPEC, derived=(), future=())
        twins, companions = build_sec_table(spec, s)
        paths = companions[PATHS]
        ahead = paths["scenario_id"] == "short"
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", twins, {
            **companions, PATHS: pd.concat([paths[ahead], paths[~ahead]]),
            MORT: SHORTER[MORT]}), name=_name("decoded"))
        data = sec.Data
        held = data.fin_rate_table_rows()["scenario_id"].unique().tolist()
        assert held == ["short", "base", "high", "low"] != sorted(held)
        assert data.mort_table_rows()["sex"].unique().tolist() == ["F", "M"]
        for (base, changes), label in zip(DECODED, table.index, strict=True):
            case = f"S point {base} with {changes}"
            sp, p = _point(s, label), _row(sec, "twin", label, 0)
            pairs = [(cell, sp.cells[cell](), p.cells[cell]()) for cell in DECODING_CELLS]
            pairs += [(cell, read(sp), p.cells[cell]()) for cell, read in DECODES.items()]
            pairs.append(("prem_gross_pp", sp.prem_gross_pp(0), p.prem_gross_pp(0)))
            if p.duration_mth_init() == 0:
                pairs.append(("ppb_vintages_init", sp.ppb_vintages_init(),
                              p.ppb_vintages_init()))
            found += [f"{case}: {cell} is {got!r}, S {want!r}" for cell, want, got in pairs
                      if got != want or type(got) is not type(want)]
            sex, path = p.sex_code(), p.scenario_code()
            seen["sex_code"].add(sex)
            seen["scenario_code"].add(path)
            years = s.Data.fin_rate_table().loc[sp.scenario_id()]
            rates = s.Data.mort_table().loc[sp.sex(), "mort_rate"]
            for held, keys, first in (
                    (data.r_fin_array()[path], years["r_fin"], data.fin_rate_first()[path]),
                    (data.ref_rate_array()[path], years["ref_rate"],
                     data.fin_rate_first()[path]),
                    (data.mort_table_array()[sex], rates, data.mort_age_first()[sex])):
                found += [f"{case}: {keys.name} at {k} is {held[k - first]!r}, S's {v!r}"
                          for k, v in keys.items() if held[k - first] != v]
            assert (data.fin_rate_first()[path], data.fin_rate_last()[path]) == (
                years.index.min(), years.index.max()), case
            assert (data.mort_age_first()[sex], data.mort_age_last()[sex]) == (
                rates.index.min(), rates.index.max()), case
    finally:
        if sec is not None:
            _close(sec)
        _close(s)
    assert not found, found[:20]
    assert seen == {"sex_code": {0, 1}, "scenario_code": {0, 1, 2, 3}}, seen


# The model's label accessors, which the registry names under "reporting": three that refuse
# what is not one of their column's codes, and the policy's name, any as the table holds it.
LABELS = tuple(meta(SEC)["reporting"])

# Tables Data accepts whose names are not text: whole numbers, and floats with the first
# policy's name blank.  A sex, a guarantee and a path are texts on every table it accepts.
LABELLED = {
    "whole numbers": lambda t: [900001 + i for i in range(len(t))],
    "floats and a blank": lambda t: [math.nan, *(900001.0 + i for i in range(1, len(t)))],
}


@pytest.mark.parametrize("case", LABELLED)
def test_each_label_is_s_value_of_its_column_on_any_table_data_accepts(rewritten, tmp_path,
                                                                        case):
    """A label is ``Euro_FR_S``'s value of its column, text or not, and raises on no table
    ``Data`` accepts that holds the column.

    ``policy_id`` is not read by ``Data``, which takes a table without it too
    (:func:`test_a_column_a_label_alone_reads_is_not_asked_for`), so it may be a number,
    which pandas reads as an int or a float, or a blank, NaN; S hands back its text.  On
    each table of :data:`LABELLED` the four labels of every twin are S's own on the same
    table, in value and in type, and every vector of ``Data`` is the committed table's.  The
    compiled labels are held to these
    (:func:`test_the_compiled_model_returns_each_label_as_modelx_does`).
    """
    named = LABELLED[case]
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), model_points=(
        _s_table().assign(policy_id=named))), name=_name("labels_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t.assign(policy_id=named))
    try:
        found = []
        for point in S_POINTS:
            sp, p = _point(s, point), _point(sec, point)     # a twin keeps S's label
            for label in LABELS:
                want, got = sp.cells[label](), p.cells[label]()
                if got != want or type(got) is not str:
                    found.append(f"point {point}: {label}() is {got!r}, S {want!r}")
        assert not found, found
        assert len(LABELS) == 4 and p.policy_id().startswith("9000"), LABELS
        for name in _vectors():
            np.testing.assert_array_equal(sec.Data.cells[name](),
                                          rewritten.Data.cells[name](), err_msg=name)
    finally:
        _close(sec)
        _close(s)


def test_every_padded_array_holds_nan_and_no_reader_reads_it(tmp_path):
    """The padding is NaN, and no reader reads it: a key outside a table is refused, by
    name, or read at the table's last.

    ``Data`` pads what no file holds with NaN, as its docstring says, so that a read past a
    check, were one lost, would make every number after it NaN rather than another key's
    value: the ages past a sex's last, up to the longest run's; the years past a path's last
    likewise; policy year 0 of the surrender rates; a vintage of age 0; and the vintages of
    a contract not yet in force, which come of its own equal split.  Inside, nothing is NaN.
    The two sexes and, in part, the paths ship with runs of one length, so both are read
    beside shorter ones (:data:`SHORTER`), the two-year future point's path among them,
    which opens at its third year.

    Every rate a woman, a path that has stopped and a contract not yet in force are read at
    is a number, in every month of the frame: her age is read less the table's first, and
    past ``omega_age`` at that age; a year past a path's last, and a policy year past the
    table's, at the last; and before issue, where the year of the path and the policy year
    may lie before the first, both are 0.0.  An age below the table's first is refused, and
    a vintage no contract brings, on either side, where the array holds NaN and where it
    ends.
    """
    def cut(paths):
        kept = paths[(paths["scenario_id"] != "base-F24") | (paths["y"] <= 11)]
        return _short_path_first(kept)

    table = _then(_set("scenario_id", [10], "short"), _set("issue_age", [9], 19))(
        _committed())
    model = mx.read_model(_sec_inputs(tmp_path, table, {
        VINTAGES: _vintages(), PATHS: cut, MORT: SHORTER[MORT]}), name=_name("padded"))
    try:
        data = model.Data
        mort = data.mort_table_array()
        assert mort.shape == (2, 103) and not np.isnan(mort[0]).any()
        assert not np.isnan(mort[1, :101]).any() and np.isnan(mort[1, 101:]).all()
        assert list(data.mort_age_first()) == [18, 20]
        assert list(data.mort_age_last()) == [120, 120]
        lapse = data.lapse_table_array()
        assert lapse.shape == (data.lapse_last_year() + 1,) == (10,) and np.isnan(lapse[0])
        assert not np.isnan(lapse[1:]).any()
        runs = data.fin_rate_last() - data.fin_rate_first() + 1
        paths = data.r_fin_array(), data.ref_rate_array()
        assert (data.scenario_count(), max(runs)) == (len(runs), 40) == (14, 40)
        assert sorted(set(runs.tolist()))[:2] == [6, 10]
        for path in paths:
            assert path.shape == (len(runs), 40)
            for row, run in zip(path, runs):
                assert not np.isnan(row[:run]).any() and np.isnan(row[run:]).all()
        held = data.ppb_vintages_array()
        in_force = data.duration_mth() > 0
        assert held.shape == (len(table), 9) and np.isnan(held[:, 0]).all()
        assert not np.isnan(held[in_force, 1:]).any() and np.isnan(held[~in_force]).all()

        _refused(_point(model, 9).result_cf, "point_id 9: the attained age, 19, is below "
                                             "20, the first mort_table.csv rates for sex F")
        for label in (10, 18, 21):
            p = _point(model, label)
            on, code = range(p.t_entry(), p.proj_len()), p.scenario_code()
            last = [path[code, runs[code] - 1] for path in paths]
            assert [p.mort_rate(t) for t in on] == [min(
                mort[1, min(p.age(t), 120) - 20] * p.mort_be_factor, 1.0) for t in on]
            assert [p.lapse_rate_base(t) for t in on] == [
                lapse[min(p.policy_year(t), 9)] for t in on]
            assert [p.r_fin(39), p.ref_rate(39)] == last and not np.isnan(last).any()
            assert not np.isnan([p.r_fin(y) for y in range(40)]).any(), label
        assert runs[code] == 10 and p.y_entry() == data.fin_rate_first()[code] == 2
        for t in (0, 23):
            assert (p.mort_rate(t), p.lapse_rate_base(t)) == (0.0, 0.0), t
            assert (p.r_fin(t // 12), p.ref_rate(t // 12)) == (0.0, 0.0), t
        assert [p.ppb_vintage_pp_init(a) for a in range(1, 9)] == [25.0] * 8
        for label, a in itertools.product((1, 21), (0, 9)):
            _refused(lambda: _point(model, label).ppb_vintage_pp_init(a),
                     f"point_id {label}: a contract brings PPB vintages 1 to 8 financial "
                     f"years old, not {a}")
    finally:
        _close(model)


# The two tables whose keys are ages and calendar years, moved whole by MOVED_KEYS, every
# key that far past any a frame reads and no gap in either, so that every frame refuses them
# by name before a rate is read: each array, asked directly, is held from its row's first
# key (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
MOVED_KEYS = 2 ** 40

# And moved until the last key is 2**53 - 1, the last whole number the two rules accept.
TO_THE_LAST = {MORT: lambda t: t.assign(age=t["age"] + (int(WHOLE) - 1 - t["age"].max())),
               PATHS: lambda t: t.assign(y=t["y"] + (int(WHOLE) - 1 - t["y"].max()))}
MOVED = {MORT: lambda t: t.assign(age=t["age"] + MOVED_KEYS),
         PATHS: lambda t: t.assign(y=t["y"] + MOVED_KEYS)}


def test_each_array_of_ages_and_years_is_held_from_its_first(rewritten, tmp_path):
    """The mortality rates of each sex are held from its first age, and the rates of each
    path from its first year, and nothing below either is padded: no array is sized by a key
    a file gives.

    On both tables moved whole by ``2**40`` (:data:`MOVED_KEYS`), each array is the shipped
    table's, every rate in its place, where one padded from 0 would ask for terabytes and
    raise a ``MemoryError`` that names nothing; and each first and last key is the shipped
    one moved.  A path that opens so late is refused with the model points it is given to,
    and where the ages alone are moved the anchor cell is refused by name.  The compiled
    model's arrays are held alike
    (:func:`test_the_compiled_arrays_are_held_from_their_first_key`).
    """
    shipped = rewritten.Data
    model = _read_edited(tmp_path / "both", lambda t: t, MOVED)
    try:
        for name in ("mort_age_first", "mort_age_last", "fin_rate_first", "fin_rate_last"):
            assert list(model.Data.cells[name]()) == [
                key + MOVED_KEYS for key in shipped.cells[name]()], name
        for name in ("mort_table_array", "r_fin_array", "ref_rate_array"):
            np.testing.assert_array_equal(model.Data.cells[name](), shipped.cells[name]())
        _refused(model.Data.model_point_table,
                 f"{TABLE}: the path of scenario_id must be open by the first financial "
                 f"year the contract is on the books, 0 or -duration_mth / 12; it is not "
                 f"at point_id {list(_committed().index)}")
    finally:
        _close(model)
    model = _read_edited(tmp_path / "ages", lambda t: t, {MORT: MOVED[MORT]})
    try:
        _refused(_point(model, 1).result_cf,
                 f"point_id 1: omega_age, 120, is not an age mort_table.csv rates for sex "
                 f"M, {18 + MOVED_KEYS} to {120 + MOVED_KEYS}")
    finally:
        _close(model)


def test_the_last_age_and_year_the_tables_accept_is_the_last_a_double_holds(tmp_path):
    """Ages and path years are accepted up to ``2**53 - 1``, the last whole number a double
    tells from the next; :data:`UNREADABLE` refuses ``2**53``."""
    model = _read_edited(tmp_path, lambda t: t, TO_THE_LAST)
    try:
        assert model.Data.mort_sex_count() == 2
        assert list(model.Data.mort_age_last()) == [WHOLE - 1] * 2
        assert model.Data.scenario_count() == len(model.Data.fin_rate_last())
        assert max(model.Data.fin_rate_last()) == WHOLE - 1
    finally:
        _close(model)


# Data's readers, each a DataFrame or a path, which only the label accessors, the reports
# and Data's own cells read, and proj_len() for the sex a refusal names.  Every other Data
# cell is a vector or an int in the Data docstring's table of its vectors.
READERS = ("input_dir", "model_point_table", "ppb_vintages", "mort_table_rows",
           "mort_table", "lapse_table_rows", "lapse_table", "fin_rate_table_rows",
           "fin_rate_table")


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


def test_amounts_and_rates_written_as_whole_numbers_fill_the_same_vectors(tmp_path):
    """A table whose every amount and rate is a whole number, written without a point, fills
    the same ``float64`` vectors as one that writes them with it, and projects the same.

    pandas reads such a column as ``int64``: an extract whose accounts are all whole euros
    holds one.  A vector that kept it would change the type of every cell struck on it in
    modelx, and compiled raise as its memoryview is taken.
    """
    names = [name for name, (dtype, shape, _) in _vectors().items()
             if (dtype, shape) == ("float64", "[point]")]
    rates = {name: 0.0 for name in names if name.endswith("_rate") or name == "ts_target"}
    assert len(names) == 13 and len(rates) == 5, (names, rates)
    models = []
    try:
        for kind in ("int64", "float64"):
            def edit(table):
                table = table.loc[[1, 3, 9]].assign(**rates)
                return table.assign(**{name: table[name].astype(kind) for name in names})
            held = _vintages()
            held = held[held["point_id"].isin([1, 3, 9])]
            models.append(_read_edited(tmp_path / kind, edit, {
                VINTAGES: held.assign(ppb_vintage_pp_init=held["ppb_vintage_pp_init"]
                                      .astype(kind))}))
        whole, floats = models
        read = pd.read_csv(whole.Data.input_dir() / TABLE)
        assert {str(read[name].dtype) for name in names} == {"int64"}
        for name in (*names, "ppb_vintages_array"):
            a, b = whole.Data.cells[name](), floats.Data.cells[name]()
            assert a.dtype == b.dtype == np.dtype("float64"), name
            np.testing.assert_array_equal(a, b, err_msg=name)
        for label in (1, 3, 9):
            pd.testing.assert_frame_equal(
                _point(whole, label).result_cf(), _point(floats, label).result_cf(),
                check_exact=True)
    finally:
        for model in models:
            _close(model)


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
    and ``[point, age]`` those by the vintages' ages, from 0; ``[sex]`` and ``[sex, age]``
    the two sexes, by the longer run of ages; ``[policy year]``, from 0; ``[scenario]`` and
    ``[scenario, year]`` the paths, by the longest run of years; and ``scalar`` an int; and
    the vector must have that shape.  The From column must name only columns of the model
    point table or of the paths, or a value of the first, and only files ``Data`` reads; and
    where it names one column alone, the vector must be that column, element by element.
    And the *Codes* table must list exactly the timings and the kinds, each with the value
    the model's Reference of that name holds and the cells it is a code of.  A table the
    docutils build renders without a fault can still say what the model does not do.
    """
    data, table = sec_model.Data, sec_model.Data.model_point_table()
    ages, years = ([int(last) - int(first) + 1 for first, last in zip(low, high)]
                   for low, high in ((data.mort_age_first(), data.mort_age_last()),
                                     (data.fin_rate_first(), data.fin_rate_last())))
    shapes = {"[point]": (len(table),), "[point, age]": (len(table), 9), "scalar": (),
              "[sex]": (2,), "[sex, age]": (2, max(ages)),
              "[policy year]": (data.lapse_last_year() + 1,),
              "[scenario]": (data.scenario_count(),),
              "[scenario, year]": (data.scenario_count(), max(years))}
    files = set(ASKED_FIRST)
    assert files == {data.refs[ref] for ref, *_ in ASKED_FIRST.values()}
    known = {*table.columns, "r_fin", "ref_rate",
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
        alone = re.fullmatch(r"``(\w+)``", came)
        if alone:
            want = pd.to_numeric(table[alone.group(1)]).to_numpy(dtype=dtype)
            if not np.array_equal(value, want):
                found.append(f"{name}: From {came!r}, and the vector is not that column")
            columns += 1
    assert not found, found
    assert columns == 17, columns
    codes_listed = _docstring_table(_source("Projection"),
                                    ("Reference", "Value", "Meaning"))
    refs = _references("Projection")
    assert [c[0] for c in codes_listed] == [*TIMINGS, *AV_TIMINGS, *KINDS], codes_listed
    for code, value, meaning in codes_listed:
        cells = ", ".join(f":func:`{cell}`" for cell, labels in _EURO_CODED.items()
                          if code in labels)
        assert int(value) == refs[code] and meaning.startswith(f"{cells}: "), (
            code, value, meaning, cells)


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
    assert {"point_id", "sex_code", "is_gross", "avance_on", "scenario_code",
            "mort_age_cap", "ppb_vintages_init", "wd_start_year"} <= set(names)
    found = []
    for key in point_keys(sec_model):
        proj = projection(sec_model, key)
        found += [f"{key}: {name} {type(value).__name__}" for name in names
                  if type(value := proj.cells[name]()) not in (int, float, bool)]
    assert not found, found


# Rows on which every line of a computed cell that reads a float Reference runs, at one or
# the other of the values the test below sets: a point of each form of the guarantee, new
# business, a row whose surrenders the market rate moves, and one issued a year later, each
# over the months and the years below, those after its issue and those past a frame of a
# year.
INT_ROWS = (("twin", 1, 0), ("twin", 10, 0), ("twin", 9, 0), ("derived", 1, 96),
            ("future", 9, -12))
INT_MONTHS, INT_ROW_YEARS = (*range(14), 23), range(3)

# The two whole numbers that are floats as shipped: the frame, in years, and the age the
# mortality table is read to.  Each is set to an int its domain and these rows accept, the
# frame to one that keeps the row issued a year later in it.
INT_VALUES = {"proj_years": (2, 40), "omega_age": (119, 120)}


def _types_returned(model, computed):
    """The types each cell of ``computed`` returns on :data:`INT_ROWS`, over
    :data:`INT_MONTHS` and :data:`INT_ROW_YEARS`, at every code and age, ``{cell: {type,
    ...}}``.  The rows are released."""
    types_of = {name: set() for name in computed}
    for row in INT_ROWS:
        proj = _row(model, *row)
        for name in computed:
            cells, (first, *more) = proj.cells[name], (*proj.cells[name].parameters, None)
            at = {None: [()], "t": [(t,) for t in INT_MONTHS],
                  "y": [(y,) for y in INT_ROW_YEARS], "k": [(k,) for k in range(12)],
                  "a": [(a,) for a in range(1, 9)]}[first]
            if more[:1] == ["a"]:
                at = [(*x, a) for x in at for a in range(1, 10)]
            elif len(more) > 1:
                at = [(*x, _code(proj, label)) for x in at for label in _EURO_CODED[name]]
            types_of[name] |= {type(cells(*args)) for args in at}
        _release(model, _row_key(model, *row))
    return types_of


def test_a_float_reference_set_to_an_int_changes_no_cell_s_type():
    """Each float Reference set to an int leaves every computed cell the type it returns
    under the shipped References.

    Compiled, such a Reference is a C ``double`` whatever it is set to, so a cell that hands
    it back returns a float, where modelx hands back the int it was given: with
    ``lapse_cap`` 0, a ``lapse_rate`` that returned the cap itself would be 0 in modelx and
    0.0 compiled.  No other test sees it, every one of them setting floats there.  So each
    float Reference of ``Projection`` is set to 0 and to 1 in turn, which every domain holds
    but the frame's and the last age's, set to two whole numbers of their own
    (:data:`INT_VALUES`), and then all of them together, a product of two ints being an int
    where a float's and an int's is not; and on :data:`INT_ROWS` every computed cell must
    return the types it returns as shipped, one each, which C3 and C4 hold the compiled
    cells to.
    """
    model = mx.read_model(model_path(SEC), name=_name("int_references"))
    try:
        computed = sorted(set(model.Projection.cells)
                          - reporting_cells(SEC, model.Projection))
        shipped = {ref: value for ref, value in _references("Projection").items()
                   if type(value) is float}
        assert len(shipped) == 10, shipped
        ints = {ref: INT_VALUES.get(ref, (0, 1)) for ref in shipped}
        base = _types_returned(model, computed)
        assert all(len(kinds) == 1 for kinds in base.values()), base
        found = []
        for refs in (*({ref: value} for ref in shipped for value in ints[ref]),
                     *({ref: values[i] for ref, values in ints.items()} for i in (0, 1))):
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

    The spec check, C3, holds the compiled caches to the spec, and C4 on the longest frame
    holds the spec to the largest argument a projection reads; neither sees a size above the
    comment's.  So this reads the spec as mx2cy does, and the bounds of the contract from
    the model's own References, and holds each size to the comment's derivation from them:
    ``t`` to ``12 * proj_years_max + 2``, and ``y`` to ``proj_years_max + 1``; ``k`` to the
    twelve months of a year, and ``a`` to the ages 0 to 9.  The 2-D caches of ``t`` share
    one inner width, that of the two ladders' eight codes, since gcc refuses two widths of
    one outer size and MSVC, which builds the Windows leg, accepts them (UKLIB-SEC-PLAN.md
    §6.3, *Record — M8*); and the codes are dense from 0, ints, as the caches index them:
    the timings one family, and the kinds.  A change to a bound or a size is derived again
    in the comment and here.  And each cell takes the parameters the comment sizes it by,
    read from the model's source, so that a cell renamed off its cache is held here as well
    as by C3 on a build.  And ``model-sec.md`` states each size twice, in its table of what
    the cells compile to, with how many cells each kind holds, and in its table of the
    sizes.
    """
    comment, sizes = _comment("spec_sec.py")[1], _sizes()
    for formula in ("482, which is 12 * proj_years_max + 2",
                    "41, which is proj_years_max + 1"):
        assert formula in comment, formula
    proj = _references("Projection")
    timings = (*TIMINGS, *AV_TIMINGS)
    for names in (timings, KINDS):
        values = [proj[name] for name in names]
        assert values == list(range(len(names))), (names, values)
        assert all(type(v) is int for v in values), (names, values)
    t, y = 12 * proj["proj_years_max"] + 2, proj["proj_years_max"] + 1
    wide = max(len(timings), len(KINDS))
    assert sizes == {"t": t, ("t", "timing"): (t, wide), ("t", "kind"): (t, wide), "y": y,
                     "k": 12, "a": 10, ("y", "a"): (y, 10)}
    assert (t, y, wide) == (482, 41, 8)
    taking = {}
    for node in ast.parse(_source("Projection")).body:
        if isinstance(node, ast.FunctionDef) and node.args.args:
            params = tuple(a.arg for a in node.args.args)
            taking.setdefault(params[0] if len(params) == 1 else params, set()).add(
                node.name)
    cells = {("t", "timing"): {"pols_if_at", "av_pp_at", "av_at"},
             ("t", "kind"): {"claim_pp", "claims"}, "k": {"prem_wt_mth"},
             "a": {"ppb_vintage_pp_init"},
             ("y", "a"): {"ppb_vintage_pp", "ppb_vintage_release_pp"}}
    assert {key: names for key, names in taking.items()
            if key not in ("t", "y")} == cells, taking
    assert set(taking) == set(sizes), (set(taking), set(sizes))
    for names in cells.values():
        assert all(name in comment for name in names), names
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    every = [node.name for node in ast.parse(_source("Projection")).body
             if isinstance(node, ast.FunctionDef)]
    reporting = {"model_point", *meta(SEC)["reporting"], *REPORTS}
    alone = len(every) - sum(len(names) for names in taking.values()) - len(reporting)
    for row in (f"| a C array of {t} by `t`, of `double`, `long long` or `bint` | the "
                f"{len(taking['t'])} cells of `t` alone: ",
                f"| a C array of {t} by {wide} | `pols_if_at(t, timing)`, ",
                f"| a C array of {y} by financial year | the {len(taking['y'])} cells of "
                f"`y` alone: ",
                f"| a C array of {y} by 10 | `ppb_vintage_pp(y, a)` and ",
                "| a C array of 12, and one of 10 | `prem_wt_mth(k)`, ",
                f"| one `bint`, `long long` or `double` | the {alone} other cells without "
                f"a parameter: ",
                f"| a Python object, or `str` | the {len(reporting)} reporting cells |",
                f"| `t` | {t} | `12 × {y - 1} = {t - 2}` months, ",
                f"| `t` with `timing` | {t} by {wide} | ",
                f"| `t` with `kind` | {t} by {wide} | ",
                f"| `y` | {y} | the {y - 1} financial years, ", "| `k` | 12 | ",
                "| `a` | 10 | ", f"| `y` with `a` | {y} by 10 | "):
        assert page.count(f"\n{row}") == 1, row
    compiled = len(every) - len(reporting)
    assert f"`Projection`, {compiled} of its {len(every)}, returns" in page


def test_the_sample_raises_the_recursion_limit_its_comment_derives():
    """``sample_sec.py`` sets the recursion limit its comment derives, before the import.

    The export does not raise the recursion limit as modelx does (F7), so the sample sets
    it, and its comment records the measured need: a cold ``net_cf`` in the month after the
    longest frame needs the limit the comment states in the export, and the reports and
    checks the sample runs in ascending ``t`` less, from a script's top level.  The limit is
    four times the first, rounded up to the thousand.  No build can tell a lower limit above
    the reports' need: a limit of 1,000 builds the same model.  So this holds the limit,
    read from the sample's code, to the value derived from its comment's need, and holds the
    call before the import of the export.  A change to the need is measured again and
    written in the comment.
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
                           *args], capture_output=True, encoding="utf-8", errors="replace",
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=600)
    assert done.returncode == 0, done.stderr[-4000:]
    found = json.loads(result.read_text())
    assert found["lines"] > 24, found           # its two tables of twelve rows, and more
    return found["passes"]


def test_the_block_run_collects_each_point_it_releases_in_both_passes(tmp_path):
    """``run_sec.py --block`` holds one point's cells at a time (USLIB-SEC-PLAN.md F5, K2).

    A deleted ItemSpace refers to itself, in modelx as compiled, so it is freed only when
    Python's cyclic collector runs, and a block that deleted its points without collecting
    would hold them all, half a megabyte each compiled, with every number it prints
    unchanged.  The runner reads every point twice, for its frame and for its flows.  So it
    is run on three points of the table, one of each kind, beside a copy of the model, in a
    child that counts, after each collection, the ItemSpaces still alive
    (:func:`_released`): one collection for each point in each of the two passes, and none
    alive after any.  A release that no longer deletes, no longer collects, or is left out
    of either pass fails here, in every run; the compiled run is held alike
    (:func:`test_the_compiled_block_run_collects_each_point_in_both_passes`), and
    ``test_compiled_conventions_fr.py`` holds a compiled run to at least one collection a
    point.
    """
    folder = _sec_inputs(tmp_path / "block", *_cut_to([1, 18, 20]))
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    assert _released(tmp_path, runner) == [[0] * 3] * 2


def _cut_to(points):
    """The committed table and its vintages with ``points`` alone, as ``(table, edits)``,
    in the order given."""
    held = _vintages()
    return _committed().loc[points], {VINTAGES: held[held["point_id"].isin(points)]}


# A power an input the model accepts pushes past the largest float, as (case, the
# References set, the call that meets it): expense inflation of ten billion a year, past it
# in year 31.  Python's float power raises OverflowError past the largest float, where C's
# pow gives an infinity, so the cell calls Python's own power where its is infinite from a
# finite base, and raises the platform's message in both engines (USLIB-SEC-PLAN.md §7.7,
# *Record — M22*).
PAST_INFLATION = {"expense_inflation": 1e10}

# The error the platform's power raises past the largest float, as Python words it.
OVERFLOWED = f"OverflowError: {(errno.ERANGE, os.strerror(errno.ERANGE))}"


def _raises(call):
    """The line that names what ``call()`` raises, its type and its whole message
    (:func:`_raised`)."""
    with pytest.raises(Exception) as excinfo:
        call()
    return _raised(excinfo.value)


def test_a_power_past_the_floats_raises_what_s_raises(domain_model):
    """Expense inflation past the largest float raises what ``Euro_FR_S`` raises.

    Python's ``OverflowError``, with the platform's words: on S's point and its twin, the
    same line in both models, by the call that meets it and by every report of the cash
    flows; the years before it still answer.  The compiled refusal test holds the compiled
    model, whose C power gives an infinity, to the same.
    """
    s = _set_refs(mx.read_model(model_path(TWIN), name=_name("past_s")), PAST_INFLATION)
    try:
        sp, p = _point(s, 1), _row(_set_refs(domain_model, PAST_INFLATION), "twin", 1, 0)
        for call in (lambda x: x.inflation_factor(31), lambda x: x.result_cf()):
            assert _raises(lambda: call(sp)) == _raises(lambda: call(p)) == OVERFLOWED
        assert p.inflation_factor(30) == sp.inflation_factor(30) == (1.0 + 1e10) ** 30
    finally:
        _set_refs(domain_model, {"expense_inflation": INFLATION})
        _close(s)


@pytest.mark.parametrize("number", [np.float64, np.float32], ids=lambda n: n.__name__)
def test_a_power_past_the_floats_raises_the_same_of_a_numpy_inflation(domain_model, number):
    """Expense inflation set as a numpy number, in double precision or in single, raises
    past the largest float what a Python float raises, and answers in the years before it.

    A base in single precision passes its own largest float at 1e10 in the fourth year, and
    ``float.__pow__`` refuses it, a ``TypeError`` that names nothing.  So the cell reads the
    Reference through ``float()``, as a compiled model's C double holds it.
    """
    refs = {"expense_inflation": number(1e10)}
    try:
        p = _point(_set_refs(domain_model, refs), 1)
        for call in (lambda: p.inflation_factor(31), p.result_cf):
            assert _raises(call) == OVERFLOWED
        assert p.inflation_factor(30) == (1.0 + float(number(1e10))) ** 30
        assert type(p.inflation_factor(30)) is float
    finally:
        _set_refs(domain_model, {"expense_inflation": INFLATION})


@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan], ids=repr)
def test_a_power_from_a_base_that_is_not_finite_is_s_s(domain_model, value):
    """A power from a base that is not a finite number is the value ``Euro_FR_S``'s gives.

    The frame refuses the Reference off the finite numbers, and a cell asked without it does
    not: Python's power from an infinite base or a NaN raises nothing, and gives the
    infinity or the NaN that C's gives.  So the cell calls Python's own power only from a
    finite base, the second half of its test, and returns S's value; without that half it
    would raise the float the power returns, which is no exception, a ``TypeError`` in both
    engines (USLIB-SEC-PLAN.md §7.7, *Record — M22*).
    """
    refs = {"expense_inflation": value}
    s = _set_refs(mx.read_model(model_path(TWIN), name=_name("base_s")), refs)
    try:
        want = _point(s, 1).inflation_factor(31)
        got = _point(_set_refs(domain_model, refs), 1).inflation_factor(31)
        assert repr(got) == repr(want) and not math.isfinite(got), (got, want)
    finally:
        _set_refs(domain_model, {"expense_inflation": INFLATION})
        _close(s)


def _not_finite(p, month, net):
    """The message ``net_cf(month)`` refuses a cash flow that is not finite with."""
    return (f"point_id {p.point_id()}: net_cf({month}) is {net}, not a finite number: "
            f"premiums of {p.premiums(month)}, claims of "
            f"{p.claims(month, _code(p, 'ALL'))}, withdrawals of {p.withdrawals(month)} "
            f"and expenses of {p.expenses(month)}")


# Cash flows that are not finite numbers, each on inputs every other rule accepts, as (case,
# the columns written into S point 1's row, the References set, the month it is first met,
# the net flow there, and the checks that fail): the claims on a hundred billion contracts
# of 1e300; versements whose twelfth passes the largest float in total, and the claims with
# them, their difference no number; a maintenance charge that doubles each year, past it in
# the twelfth; and an account that a versement of 1e307 a year takes there in the
# seventeenth.
NOT_FINITE = [
    ("the claims", {"av_pp_init": 1e300, "policy_count": 1e11}, {}, 0, -math.inf,
     ["check_av_roll_fwd"]),
    ("the versements and the claims", {"prem_gross_pp": 1e302, "policy_count": 1e11}, {}, 0,
     math.nan, ["check_av_roll_fwd"]),
    ("the expenses of a later year", {"policy_count": 1e7},
     {"expense_maint": 1e300, "expense_inflation": 1.0}, 132, -math.inf, []),
    ("an account run past it", {"prem_gross_pp": 1e307}, {}, 199, -math.inf,
     ["check_av_roll_fwd", "check_pb_allocation", "check_cliquet", "check_guar_floor"]),
]


def _run_past(columns):
    """An edit that writes the columns of a case of :data:`NOT_FINITE` into S point 1's
    twin, its guarantee's floor following its account."""
    floor = {"guar_floor_pp_init": columns["av_pp_init"]} if "av_pp_init" in columns else {}
    return _then(*(_set(column, [1], value) for column, value in {
        **columns, **floor}.items()))


@pytest.mark.parametrize("case, columns, refs, month, net, failing", NOT_FINITE,
                         ids=[c[0] for c in NOT_FINITE])
def test_a_cash_flow_that_is_not_a_finite_number_is_refused_in_its_month(
        tmp_path, case, columns, refs, month, net, failing):
    """``net_cf`` refuses a month whose net flow is not a finite number, naming the point,
    the month and the four amounts (FRLIB-SEC-PLAN.md §6.1, *Carried into M2 and after*).

    Every input is finite, and the arithmetic takes an amount past the largest float.
    ``Euro_FR_S`` reports the infinity, or the NaN of one less another, which is asserted.
    So the one cell every cash flow reaches refuses it, in the first month it is met
    (:data:`NOT_FINITE`), and both reports of the cash flows with it.  ``liability_cf``, the
    same amounts with the other sign, stands as S's, and ``result_pols``, ``result_pb`` and
    the checks answer over the whole frame.
    """
    s_columns = {"pols_if_init" if c == "policy_count" else c: v
                 for c, v in columns.items()}
    points = _s_table()
    for column, value in s_columns.items():
        points = _set(column, [1], value)(points)
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                            model_points=points), name=_name("finite_s")),
                  refs)
    sec = None
    try:
        sec = _set_refs(_read_edited(tmp_path / "sec", _run_past(columns)), refs)
        sp, p = _point(s, 1), _row(sec, "twin", 1, 0)
        theirs = sp.net_cf(month)
        assert repr(theirs) == repr(net) and not math.isfinite(theirs), theirs
        message = _not_finite(p, month, net)
        for call in (lambda: p.net_cf(month), p.result_cf, p.result_cf_annual):
            _refused(call, message)
        assert repr(p.liability_cf(month)) == repr(sp.liability_cf(month)) == repr(-net)
        assert len(p.result_pols()) == 12 * len(p.result_pb()) == FRAME
        assert _checks(p) == failing
    finally:
        if sec is not None:
            _close(sec)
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
    ``python tools/gen_sec_fingerprint.py Euro_FR_SEC --check`` runs the same comparison
    from the command line.  The block was refrozen once, in a commit of its own, when the
    repository's owner had a contract closed during the year bear that year's charge in both
    models, a change of numbers, not of representation: it moved ``claims_death``,
    ``claims_lapse``, ``liability_cf`` and ``net_cf`` on the 18 points on the `garantie
    nette`, and every other entry is what the E step left.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Euro_FR_SEC's fingerprint, frozen from the model as its E step left it and committed
# alone, before its C step changed anything, and refrozen alone once since, when both
# models' contracts closed during the year came to bear its charge, which moved the claims
# and the net cash flow of the 18 points on the `garantie nette` and nothing else.  Each
# point is keyed by its point_id; each column holds (its sum over the frame, its largest
# absolute value, (its values at the months)).  The block is written by
# tools/gen_sec_fingerprint.py, and is never edited by hand: a refreeze goes through the
# tool's --force, in a commit of its own that says why, and under a pandas that reads the
# tables to the last digit, which 3.0.0 does not.
# BEGIN generated fingerprint: Euro_FR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (150.30436257685832, 1.0, (
                1.0, 0.528073219813699, 0.20967850148627606, 0.05954126604425784,
                0.006978383355793586)),
            "premiums": (30060.872515371666, 200.0, (
                200.0, 105.6146439627398, 41.93570029725521, 11.90825320885157,
                1.3956766711587172)),
            "withdrawals": (24502.74611833154, 184.52474875352377, (
                0.0, 132.01830495342475, 52.41962537156902, 14.885316511064461,
                1.7445958389483964)),
            "claims_death": (32565.58203602091, 88.97581426529612, (
                50.21321137530079, 76.9949388637599, 81.64136297060716, 63.53289215613924,
                21.345807017008504)),
            "claims_lapse": (96875.09119712732, 691.0018581377502, (
                339.9440313318146, 386.08454453570374, 174.36904646649407,
                53.47450585865047, 6.746182330959894)),
            "expenses": (5886.791146892922, 31.516666666666666, (
                31.516666666666666, 21.319735214867066, 9.215251598777469,
                2.8568382185974808, 0.3668912464434317)),
            "int_credited": (30667.351019515758, 2708.7616300545515, (
                0.0, 1093.8323615112308, 447.1577257700752, 138.48524949239393,
                17.76389675090339)),
            "soc_levy": (5274.7843753567095, 465.90700036938284, (
                0.0, 188.1391661799317, 76.91112883245293, 23.819462912691755,
                3.055390241155383)),
            "liability_cf": (129769.33798300102, 599.7920392357829, (
                221.673909373782, 510.8028796050156, 275.70958611019245, 122.84129953560011,
                28.807799762201505)),
            "net_cf": (-129769.33798300102, 599.7920392357829, (
                -221.673909373782, -510.8028796050156, -275.70958611019245,
                -122.84129953560011, -28.807799762201505)),
        },
        "result_pols": {
            "pols_if": (150.30436257685832, 1.0, (
                1.0, 0.528073219813699, 0.20967850148627606, 0.05954126604425784,
                0.006978383355793586)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23592227208797184, 0.0006417881749873434, (
                0.0005013802940021517, 0.0005833155598542212, 0.0005707172050156389,
                0.0004083836371810079, 0.0001257032804000513)),
            "pols_lapse": (0.7572647754163178, 0.006297983009703589, (
                0.003394350484766239, 0.0029249860519456536, 0.001218933775963876,
                0.0003437292472904141, 3.972757968357986e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (30.78339850116032, 0.08, (
                0.04, 0.06454890778308012, 0.0677509023951191, 0.06756650899373473,
                0.06739262028281699)),
            "lapse_rate_mth": (2.6453620073610176, 0.006924382628299419, (
                0.003396053198917559, 0.005545103381804362, 0.005829212815551377,
                0.00581282753856216, 0.00579737843391126)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (67869618.71011294, 168303.33376506338, (
                100000.0, 130330.25532581081, 141334.68512067848, 153695.77052469543,
                167753.33376506338)),
            "guar_floor_pp": (41595599.84049848, 109198.33756398736, (
                100000.0, 102682.18355587636, 88553.77815285682, 73732.8168273309,
                58125.46064753394)),
            "soc_levy_cum_pp": (3920918.3793954453, 15933.54276279095, (
                0.0, 4420.536130482441, 7952.857295599882, 11766.995809477805,
                15933.54276279095)),
            "pb_cum_pp": (30194937.24900993, 125561.41588032046, (
                0.0, 32068.607900416904, 60733.764263421566, 91729.9495068424,
                125561.41588032046)),
            "ppb_pp": (234474.0080423786, 4000.0, (
                4000.0, 0.0, -4.547473508864641e-13, -4.547473508864641e-13,
                -4.547473508864641e-13)),
        },
    },
    2: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (150.30436257685832, 1.0, (
                1.0, 0.528073219813699, 0.20967850148627606, 0.05954126604425784,
                0.006978383355793586)),
            "premiums": (30060.872515371666, 200.0, (
                200.0, 105.6146439627398, 41.93570029725521, 11.90825320885157,
                1.3956766711587172)),
            "withdrawals": (24502.74611833154, 184.52474875352377, (
                0.0, 132.01830495342475, 52.41962537156902, 14.885316511064461,
                1.7445958389483964)),
            "claims_death": (32654.302478633683, 89.02033234107739, (
                50.2383054590156, 76.9949388637599, 81.64136297060716, 63.53289215613924,
                21.345807017008504)),
            "claims_lapse": (97139.47589234645, 691.3472168470233, (
                340.1139185735771, 386.08454453570374, 174.36904646649407,
                53.47450585865047, 6.746182330959894)),
            "expenses": (5886.791146892922, 31.516666666666666, (
                31.516666666666666, 21.319735214867066, 9.215251598777469,
                2.8568382185974808, 0.3668912464434317)),
            "int_credited": (30667.351019515758, 2708.7616300545515, (
                0.0, 1093.8323615112308, 447.1577257700752, 138.48524949239393,
                17.76389675090339)),
            "soc_levy": (5274.7843753567095, 465.90700036938284, (
                0.0, 188.1391661799317, 76.91112883245293, 23.819462912691755,
                3.055390241155383)),
            "liability_cf": (130122.44312083293, 600.1671494032812, (
                221.86889069925934, 510.8028796050156, 275.70958611019245,
                122.84129953560011, 28.807799762201505)),
            "net_cf": (-130122.44312083293, 600.1671494032812, (
                -221.86889069925934, -510.8028796050156, -275.70958611019245,
                -122.84129953560011, -28.807799762201505)),
        },
        "result_pols": {
            "pols_if": (150.30436257685832, 1.0, (
                1.0, 0.528073219813699, 0.20967850148627606, 0.05954126604425784,
                0.006978383355793586)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23592227208797184, 0.0006417881749873434, (
                0.0005013802940021517, 0.0005833155598542212, 0.0005707172050156389,
                0.0004083836371810079, 0.0001257032804000513)),
            "pols_lapse": (0.7572647754163178, 0.006297983009703589, (
                0.003394350484766239, 0.0029249860519456536, 0.001218933775963876,
                0.0003437292472904141, 3.972757968357986e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (30.78339850116032, 0.08, (
                0.04, 0.06454890778308012, 0.0677509023951191, 0.06756650899373473,
                0.06739262028281699)),
            "lapse_rate_mth": (2.6453620073610176, 0.006924382628299419, (
                0.003396053198917559, 0.005545103381804362, 0.005829212815551377,
                0.00581282753856216, 0.00579737843391126)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (67869618.71011294, 168303.33376506338, (
                100000.0, 130330.25532581081, 141334.68512067848, 153695.77052469543,
                167753.33376506338)),
            "guar_floor_pp": (48994500.0, 112000.0, (
                100000.0, 109050.0, 103050.0, 97050.0, 91050.0)),
            "soc_levy_cum_pp": (3920918.3793954453, 15933.54276279095, (
                0.0, 4420.536130482441, 7952.857295599882, 11766.995809477805,
                15933.54276279095)),
            "pb_cum_pp": (30194937.24900993, 125561.41588032046, (
                0.0, 32068.607900416904, 60733.764263421566, 91729.9495068424,
                125561.41588032046)),
            "ppb_pp": (234474.0080423786, 4000.0, (
                4000.0, 0.0, -4.547473508864641e-13, -4.547473508864641e-13,
                -4.547473508864641e-13)),
        },
    },
    3: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (148.9889971895385, 1.0, (
                1.0, 0.5194167024052059, 0.2062392805487241, 0.05856406988737009,
                0.006863785761014231)),
            "premiums": (29797.799437907695, 200.0, (
                200.0, 103.88334048104117, 41.247856109744816, 11.712813977474019,
                1.372757152202846)),
            "withdrawals": (24173.904771501588, 184.52474875352377, (
                0.0, 129.85417560130148, 51.55982013718102, 14.641017471842522,
                1.7159464402535576)),
            "claims_death": (32137.49483072303, 87.49629533873302, (
                50.21321137530079, 75.71597078220053, 80.28346988744173, 62.474848358887755,
                20.989883567356177)),
            "claims_lapse": (97351.17996739771, 692.4403966772121, (
                339.9440313318146, 379.67684056488883, 171.47127729222063,
                52.584710396376146, 6.633788884642513)),
            "expenses": (5840.030308862396, 31.516666666666666, (
                31.516666666666666, 20.9658691026355, 9.06211349892902, 2.8093079248248936,
                0.3607801525975344)),
            "int_credited": (30622.742200547196, 2840.0612725129176, (
                0.0, 1075.6478091600422, 439.71398423631643, 136.17700015082332,
                17.467444769902706)),
            "soc_levy": (5267.111658494118, 488.49053887222175, (
                0.0, 185.01142317552726, 75.63080528864643, 23.422444025941612,
                3.004400500423265)),
            "liability_cf": (129704.81044057704, 601.4151630372804, (
                221.673909373782, 502.3295155699851, 271.1288247060276, 120.79707017445733,
                28.327641892646934)),
            "net_cf": (-129704.81044057704, 601.4151630372804, (
                -221.673909373782, -502.3295155699851, -271.1288247060276,
                -120.79707017445733, -28.327641892646934)),
        },
        "result_pols": {
            "pols_if": (148.9889971895385, 1.0, (
                1.0, 0.5194167024052059, 0.2062392805487241, 0.05856406988737009,
                0.006863785761014231)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23280235392554943, 0.0006312650282243623, (
                0.0005013802940021517, 0.0005737534743155823, 0.0005613560995756546,
                0.0004016812113291208, 0.0001236390066484866)),
            "pols_lapse": (0.7604965750522285, 0.006297983009703589, (
                0.003394350484766239, 0.002877080015494946, 0.0011989572392046464,
                0.00033809270009060367, 3.9075732144057885e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (30.971343096974977, 0.08, (
                0.04, 0.0645498264291989, 0.06775182404183827, 0.0675674311313067,
                0.06739354000727737)),
            "lapse_rate_mth": (2.661843614699641, 0.006924382628299419, (
                0.003396053198917559, 0.005545184764336408, 0.00582929472093674,
                0.005812909472713512, 0.005797460139684296)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (67902440.04314479, 168260.3352802338, (
                100000.0, 130301.34880482957, 141301.66465743366, 153658.08989455347,
                167710.3352802338)),
            "guar_floor_pp": (41587277.13919062, 109194.06348792012, (
                100000.0, 102659.1663929241, 88532.60454189687, 73713.7472241804,
                58108.79199010901)),
            "soc_levy_cum_pp": (3927736.3374648564, 15924.610710386716, (
                0.0, 4414.531394239955, 7945.997972317126, 11759.168432201914,
                15924.610710386716)),
            "pb_cum_pp": (30242899.241419017, 125526.15400051145, (
                0.0, 32056.71380614541, 60715.058087853904, 91703.51110257494,
                125526.15400051145)),
            "ppb_pp": (177584.67903583235, 4000.0, (
                4000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    4: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (152.52761269571198, 1.0, (
                1.0, 0.5365494257164818, 0.21815272487191967, 0.06329335310782667,
                0.007563338212140023)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (32764.72796016412, 89.73724537841021, (
                50.11296038551506, 72.48121402239157, 82.58446785728763, 68.64000165616973,
                24.48819775195965)),
            "claims_lapse": (90725.80233202374, 658.9492152495259, (
                339.26533095238557, 349.93634698967134, 170.69941933564672,
                56.084294163211624, 7.535210830813915)),
            "expenses": (5678.249317356211, 31.166666666666668, (
                31.166666666666668, 20.108148115599036, 9.315656200658944,
                3.0766140096171797, 0.4184917536288853)),
            "int_credited": (30380.353549061314, 2682.3216028266884, (
                0.0, 1064.594231423591, 467.0268163519462, 153.99897685957882,
                20.91382272541946)),
            "soc_levy": (5225.420810438546, 461.3593156861903, (
                0.0, 183.11020780485765, 80.32861241253474, 26.487824019847558,
                3.597177508772147)),
            "liability_cf": (129168.77960954409, 745.3770861163684, (
                420.5449580045673, 442.5257091276619, 262.5995433935933, 127.80090982899853,
                32.44190033640245)),
            "net_cf": (-129168.77960954409, 745.3770861163684, (
                -420.5449580045673, -442.5257091276619, -262.5995433935933,
                -127.80090982899853, -32.44190033640245)),
        },
        "result_pols": {
            "pols_if": (152.52761269571198, 1.0, (
                1.0, 0.5365494257164818, 0.21815272487191967, 0.06329335310782667,
                0.007563338212140023)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.24379327152057684, 0.0006596961717316147, (
                0.0005013802940021517, 0.0005926784712954901, 0.0005937829225357978,
                0.0004341185780689137, 0.00013624021145982766)),
            "pols_lapse": (0.7488215526621296, 0.006297983009703589, (
                0.003394350484766239, 0.002861427502035144, 0.0012273300623967108,
                0.0003547091119853382, 4.1922183387396024e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (29.87829823902493, 0.08, (
                0.04, 0.062218795744802845, 0.06563496552546438, 0.06565237201065297,
                0.06567017263540695)),
            "lapse_rate_mth": (2.565161752985603, 0.006924382628299419, (
                0.003396053198917559, 0.005338914971670494, 0.005641368042147654,
                0.0056429117318859134, 0.005644490403056035)),
            "prem_to_av_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (66636174.27413385, 177453.25437233326, (
                100000.0, 120651.45001192772, 137309.31505964012, 156098.880116786,
                177453.25437233326)),
            "guar_floor_pp": (40931513.36749693, 100000.0, (
                100000.0, 94091.10784883445, 86409.59144761166, 77675.61387035642,
                67746.63238916709)),
            "soc_levy_cum_pp": (3871282.5786848133, 16089.323372030605, (
                0.0, 4289.914736777256, 7750.244191132975, 11653.390555660877,
                16089.323372030605)),
            "pb_cum_pp": (29575943.485321764, 125795.94535519692, (
                0.0, 30850.256899870525, 58649.96780316148, 90076.65680209057,
                125795.94535519692)),
            "ppb_pp": (259639.32978282572, 4000.0, (
                4000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (148.7696367797489, 1.0, (
                1.0, 0.5184797041319504, 0.20557864730097528, 0.058294326433586535,
                0.006822555054824552)),
            "premiums": (29753.92735594978, 200.0, (
                200.0, 103.69594082639009, 41.115729460195055, 11.658865286717306,
                1.3645110109649103)),
            "withdrawals": (24119.06466905419, 184.52474875352377, (
                0.0, 129.61992603298762, 51.394661825243816, 14.573581608396633,
                1.705638763706138)),
            "claims_death": (31086.90052938729, 84.45752720194503, (
                50.21321137530079, 73.26886118768854, 77.44938942880573, 60.08589719181007,
                20.126804098671695)),
            "claims_lapse": (94926.4567829262, 685.7401057395981, (
                339.9440313318146, 368.17154912385075, 165.7487963923687,
                50.675512512737306, 6.373808988933829)),
            "expenses": (5696.812049675104, 31.516666666666666, (
                31.516666666666666, 20.326385981204393, 8.760573123427903,
                2.708188529374311, 0.3468362083971158)),
            "int_credited": (26344.341324230554, 2229.7756295497857, (
                0.0, 1038.8453930032606, 423.3095147508172, 130.69736386033492,
                16.71446075156477)),
            "soc_levy": (4531.226707767655, 383.52140828256313, (
                0.0, 178.6814075965608, 72.80923653714056, 22.479946583977604,
                2.87488724926914)),
            "liability_cf": (126075.30667509302, 593.8551280438019, (
                221.673909373782, 487.6907814993411, 262.2376913096511, 116.38431455560102,
                27.188577048743863)),
            "net_cf": (-126075.30667509302, 593.8551280438019, (
                -221.673909373782, -487.6907814993411, -262.2376913096511,
                -116.38431455560102, -27.188577048743863)),
        },
        "result_pols": {
            "pols_if": (148.7696367797489, 1.0, (
                1.0, 0.5184797041319504, 0.20557864730097528, 0.058294326433586535,
                0.006822555054824552)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23216433602894368, 0.0006297661227909576, (
                0.0005013802940021517, 0.0005727184555874233, 0.0005595579430740436,
                0.00039983108586017266, 0.0001228963081240568)),
            "pols_lapse": (0.7611749243488026, 0.006297983009703589, (
                0.003394350484766239, 0.0028778752335906622, 0.001197505316185453,
                0.00033721132813924697, 3.8919124446567815e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (31.03918730849931, 0.08, (
                0.04, 0.06468027032920999, 0.0678829162147658, 0.06769881043072018,
                0.0675247859396092)),
            "lapse_rate_mth": (2.6678475394438648, 0.006924382628299419, (
                0.003396053198917559, 0.005556741486759997, 0.005840945445304224,
                0.005824583600114064, 0.005809120422101355)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (65837062.9363627, 162342.11309081773, (
                100000.0, 126322.71526535526, 136756.79664511766, 148471.80618476123,
                161792.11309081773)),
            "guar_floor_pp": (41788912.28141813, 109213.64799689535, (
                100000.0, 102782.55049154852, 88909.73130962529, 74380.46525899819,
                59105.97121036354)),
            "soc_levy_cum_pp": (3498696.648616407, 14695.221559928334, (
                0.0, 3588.0519633346657, 7001.894955265994, 10681.824473162978,
                14695.221559928334)),
            "pb_cum_pp": (27546847.303560965, 117381.36344038253, (
                0.0, 27128.216737141378, 54848.96029075835, 84773.16539892608,
                117381.36344038253)),
            "ppb_pp": (441.17900280000686, 24.860000000000127, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    6: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (151.00391437301442, 1.0, (
                1.0, 0.5333618071581843, 0.21178231285899027, 0.06013978589459942,
                0.007048661496738212)),
            "premiums": (30200.782874602886, 200.0, (
                200.0, 106.67236143163686, 42.356462571798055, 12.027957178919884,
                1.4097322993476424)),
            "withdrawals": (24677.634067370567, 184.52474875352377, (
                0.0, 133.34045178954608, 52.94557821474757, 15.034946473649853,
                1.7621653741845529)),
            "claims_death": (32793.22530157615, 89.90717645464025, (
                50.21321137530079, 77.79833744486147, 82.49659236706184, 64.20099817398716,
                21.57112560352301)),
            "claims_lapse": (96402.41248926615, 685.7401057395981, (
                339.9440313318146, 390.1024145424397, 176.191011311896, 54.03541499899836,
                6.817212979088079)),
            "expenses": (5899.58053902695, 31.516666666666666, (
                31.516666666666666, 21.541661658193348, 9.311528425695913,
                2.8867920873688746, 0.3707515106215738)),
            "int_credited": (30427.6079423865, 2599.191001382604, (
                0.0, 1105.274368870703, 451.8542492204656, 139.94536629331472,
                17.951893714393734)),
            "soc_levy": (5233.548566090478, 447.06085223780786, (
                0.0, 190.1071914457609, 77.71893086592007, 24.070603002450127,
                3.087725718875722)),
            "liability_cf": (129572.06952263694, 593.8551280438019, (
                221.673909373782, 516.1105040034037, 278.5882477476033, 124.13019455508439,
                29.111523168069574)),
            "net_cf": (-129572.06952263694, 593.8551280438019, (
                -221.673909373782, -516.1105040034037, -278.5882477476033,
                -124.13019455508439, -29.111523168069574)),
        },
        "result_pols": {
            "pols_if": (151.00391437301442, 1.0, (
                1.0, 0.5333618071581843, 0.21178231285899027, 0.06013978589459942,
                0.007048661496738212)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.23773202924889422, 0.0006482204799516558, (
                0.0005013802940021517, 0.0005891573923349039, 0.000576443501884439,
                0.0004124887852513536, 0.00012696921728066454)),
            "pols_lapse": (0.7553864050840415, 0.006297983009703589, (
                0.003394350484766239, 0.002954198365206244, 0.0012311316218891648,
                0.00034717532947206765, 4.0126612393793406e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (30.670154598893745, 0.08, (
                0.04, 0.06454719040926936, 0.06774917947040314, 0.06756478520853772,
                0.06739090106366605)),
            "lapse_rate_mth": (2.635391379925161, 0.006924382628299419, (
                0.003396053198917559, 0.005544951240467388, 0.0058290597019705626,
                0.005812674376281635, 0.0057972257034428765)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (67811515.4797191, 168383.76888252056, (
                100000.0, 130384.32931050146, 141396.4548516378, 153766.2577970573,
                167833.76888252056)),
            "guar_floor_pp": (41610855.695933476, 109213.43168605342, (
                100000.0, 102723.5936139101, 88591.73957027856, 73766.84238245524,
                58154.9948734356)),
            "soc_levy_cum_pp": (3908848.6262218365, 15950.251506997009, (
                0.0, 4431.768890587254, 7965.688688987554, 11781.638093108508,
                15950.251506997009)),
            "pb_cum_pp": (30109508.410007432, 125629.0255160819, (
                0.0, 32092.50458717859, 60770.403970346764, 91781.0535077105,
                125629.0255160819)),
            "ppb_pp": (337451.2495678348, 4297.200442381305, (
                4000.0, 0.0, -9.094947017729282e-13, -9.094947017729282e-13,
                -9.094947017729282e-13)),
        },
    },
    7: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (131.34528906305988, 1.0, (
                1.0, 0.47433173551450414, 0.13480163339374043, 0.027249347864180082,
                0.002266434884692695)),
            "premiums": (26269.057812611976, 200.0, (
                200.0, 94.86634710290083, 26.960326678748086, 5.4498695728360165,
                0.453286976938539)),
            "withdrawals": (19762.97773988193, 184.52474875352377, (
                0.0, 118.58293387862604, 33.70040834843511, 6.81233696604502,
                0.5666087211731737)),
            "claims_death": (20968.161678418084, 73.85789422353652, (
                50.21321137530079, 66.59708205462103, 47.30691477570279, 24.437947999788495,
                5.415992143546957)),
            "claims_lapse": (101182.88332031823, 688.8021324624364, (
                339.9440313318146, 472.4702328968788, 149.53858043699267,
                30.559709249031382, 2.5529869458174974)),
            "expenses": (4887.794341735208, 31.516666666666666, (
                31.516666666666666, 18.5739016332563, 5.408228590560599, 1.1192692658896184,
                0.0954690710307)),
            "int_credited": (19650.389682206776, 2583.0757035221004, (
                0.0, 566.8664759128594, 126.60219656425902, 25.867806568988666,
                2.174205671639641)),
            "soc_levy": (3379.8670253395658, 444.2890210058012, (
                0.0, 97.50103385701182, 21.77557780905255, 4.44926272986605,
                0.37396337552201825)),
            "liability_cf": (120532.75926774148, 688.6789785477267, (
                221.673909373782, 581.3578033604813, 208.9938054729431, 57.47939390791851,
                8.177769904629788)),
            "net_cf": (-120532.75926774148, 688.6789785477267, (
                -221.673909373782, -581.3578033604813, -208.9938054729431,
                -57.47939390791851, -8.177769904629788)),
        },
        "result_pols": {
            "pols_if": (131.34528906305988, 1.0, (
                1.0, 0.47433173551450414, 0.13480163339374043, 0.027249347864180082,
                0.002266434884692695)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.16864354435825146, 0.0005887896380813239, (
                0.0005013802940021517, 0.000523952117768593, 0.00036691225326719454,
                0.00018689874318951594, 4.0825831040430844e-05)),
            "pols_lapse": (0.8291500910424712, 0.006297983009703589, (
                0.003394350484766239, 0.0037171565400704056, 0.0011598206680494625,
                0.00023371730109788364, 1.9244454374357987e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (43.2050381682552, 0.09896675239875868, (
                0.04, 0.09018558487109274, 0.09875473789438177, 0.0988510831634806,
                0.09896675239875868)),
            "lapse_rate_mth": (3.764836219063372, 0.008646826064432789, (
                0.003396053198917559, 0.007845283826749427, 0.008627389250412065,
                0.008636221357977703, 0.008646826064432789)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (60734731.4364848, 132466.61026538245, (
                100000.0, 126165.7527930853, 128204.86573994713, 130018.99474402939,
                131916.61026538245)),
            "guar_floor_pp": (42063027.10414635, 109205.48749063862, (
                100000.0, 102748.10176901038, 89100.70685880035, 75344.84864626349,
                61477.8839433499)),
            "soc_levy_cum_pp": (2438792.0375306588, 8489.199233871715, (
                0.0, 3555.4462323800344, 5225.4068928392535, 6848.631758421567,
                8489.199233871715)),
            "pb_cum_pp": (21110496.369869117, 78927.92555590431, (
                0.0, 26973.097256454923, 44329.56577398604, 61522.77785618751,
                78927.92555590431)),
            "ppb_pp": (191169.57050872812, 4000.0, (
                4000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    8: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (162.27118299779943, 1.0, (
                1.0, 0.5429543399221561, 0.26003233812525917, 0.08907150091947214,
                0.012568690472060032)),
            "premiums": (32454.23659955989, 200.0, (
                200.0, 108.59086798443123, 52.00646762505183, 17.814300183894428,
                2.5137380944120062)),
            "withdrawals": (27494.451223566815, 184.52474875352377, (
                0.0, 135.73858498053903, 65.0080845313148, 22.267875229868032,
                3.142172618015008)),
            "claims_death": (48345.440566563615, 142.52180651103072, (
                50.21321137530079, 81.82712392136719, 118.5253070294399, 126.98658991698049,
                58.844530559029)),
            "claims_lapse": (95949.67249229076, 691.0018581377502, (
                339.9440313318146, 315.61626206876184, 185.2302098468378, 78.42780705457437,
                13.682688585002936)),
            "expenses": (6890.805319813983, 31.516666666666666, (
                31.516666666666666, 22.386619699254503, 13.102658583179862,
                5.549212159663246, 0.975297360346855)),
            "int_credited": (51839.40567009595, 2708.7616300545515, (
                0.0, 2105.6754146734365, 1287.7313425169314, 550.4190485782221,
                97.41942527160275)),
            "soc_levy": (8916.377775256502, 465.90700036938284, (
                0.0, 362.17617132383106, 221.48979091291218, 94.67207635545421,
                16.75614114671567)),
            "liability_cf": (146226.1330026753, 599.7920392357829, (
                221.673909373782, 446.9777226854914, 329.8597923657205, 215.41718417719173,
                74.1309510279818)),
            "net_cf": (-146226.1330026753, 599.7920392357829, (
                -221.673909373782, -446.9777226854914, -329.8597923657205,
                -215.41718417719173, -74.1309510279818)),
        },
        "result_pols": {
            "pols_if": (162.27118299779943, 1.0, (
                1.0, 0.5429543399221561, 0.26003233812525917, 0.08907150091947214,
                0.012568690472060032)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.2888933116702782, 0.0007743486573863228, (
                0.0005013802940021517, 0.0005997534108597787, 0.000707773702008467,
                0.0006109266048798362, 0.00022640281310414557)),
            "pols_lapse": (0.6988170444620749, 0.006297983009703589, (
                0.003394350484766239, 0.0023133152019427713, 0.0011061019341172265,
                0.0003773125486978294, 5.264379130979956e-05)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (24.120000000000005, 0.08, (
                0.04, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.058399405550541, 0.006924382628299419, (
                0.003396053198917559, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (82036351.21000743, 254092.97932977526, (
                100000.0, 133273.47783725086, 163411.73261871774, 202792.35280214238,
                253542.97932977526)),
            "guar_floor_pp": (40805481.3564959, 109198.33756398736, (
                100000.0, 102660.67616973823, 87879.4726640783, 71046.11442025502,
                51556.83227097495)),
            "soc_levy_cum_pp": (6863766.193383189, 33754.58024724799, (
                0.0, 5031.930178752596, 12538.910640603202, 21965.8027560006,
                33754.58024724799)),
            "pb_cum_pp": (48094636.04689474, 235740.72730604833, (
                0.0, 35644.73184626525, 88071.17059524266, 153712.041137888,
                235740.72730604833)),
            "ppb_pp": (5013555.94727046, 16675.933418794128, (
                4000.0, 7698.421119430523, 10365.225941708097, 13137.39980059758,
                16675.933418794128)),
        },
    },
    9: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (159.8202923657585, 1.0, (
                1.0, 0.5149756269719983, 0.22320232317614197, 0.09670176156130093,
                0.03755493668658533)),
            "premiums": (15902.11909039297, 99.5, (
                99.5, 51.24007488371383, 22.208631156026126, 9.621825275349442,
                3.73671620031524)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1623.5559755023837, 7.476841372532153, (
                0.39178956328782255, 1.523124485695449, 2.9346593815477293,
                4.937671988427609, 6.991360763271293)),
            "claims_lapse": (19619.561822608746, 91.48011488780858, (
                17.30540993658623, 64.55878897696097, 47.34940919755066, 29.46722076154368,
                15.38709044032959)),
            "expenses": (1301.1022239595552, 4.461089820950814, (
                3.6324583333333336, 3.8195361148094764, 2.6781858602076936,
                1.6648546931014714, 0.8699395206175595)),
            "int_credited": (3587.570197864802, 165.96794743137576, (
                0.0, 111.13892935482411, 95.618974430516, 66.42904762594638,
                36.845839013530835)),
            "soc_levy": (617.0620740327458, 28.54648695819663, (
                0.0, 19.115895849029748, 16.44646360204875, 11.425796191662776,
                6.337484310327303)),
            "liability_cf": (6642.1009316777145, 78.17034216679261, (
                -78.17034216679261, 18.661374693752066, 30.75362328327996,
                26.447922167723313, 19.511674523903203)),
            "net_cf": (-6642.1009316777145, 78.17034216679261, (
                78.17034216679261, -18.661374693752066, -30.75362328327996,
                -26.447922167723313, -19.511674523903203)),
        },
        "result_pols": {
            "pols_if": (159.8202923657585, 1.0, (
                1.0, 0.5149756269719983, 0.22320232317614197, 0.09670176156130093,
                0.03755493668658533)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04534625720724697, 0.00011284331361248488, (
                7.68797684141953e-05, 8.293732010268021e-05, 8.895128146615409e-05,
                9.948258800658745e-05, 0.00010195175557869146)),
            "pols_lapse": (0.9174251406302454, 0.006365530077403335, (
                0.003395792111134104, 0.0035153613490619194, 0.0014351889187787614,
                0.0005936958529424981, 0.00022438276849923)),
            "mort_rate": (4.146106913712, 0.032094805802400005, (
                0.0009221672280000002, 0.0019309005928000002, 0.0047718089328,
                0.012275469269600001, 0.032094805802400005)),
            "mort_rate_mth": (0.3482506377573795, 0.0027147364520816453, (
                7.68797684141953e-05, 0.0001610509619461853, 0.00039852309868637636,
                0.0010287567299746003, 0.0027147364520816453)),
            "lapse_rate": (34.00630326716044, 0.10697900631126535, (
                0.04, 0.07892089949883555, 0.07451743911883854, 0.07130681074136996,
                0.06957037808044055)),
            "lapse_rate_mth": (2.932935772034075, 0.009384454332459713, (
                0.003396053198917559, 0.0068273669828922134, 0.006432554474844587,
                0.006145774812482685, 0.005991051685535154)),
            "prem_to_av_mth_pp": (47760.0, 99.5, (
                99.5, 99.5, 99.5, 99.5, 99.5)),
            "withdrawals_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (16344555.157756692, 67663.32155664415, (
                5000.0, 18086.572153775705, 32537.54872319595, 48965.23706756496,
                67663.32155664415)),
            "guar_floor_pp": (12086203.79666537, 42285.53646728202, (
                5000.0, 16056.33254512428, 26080.68486019847, 34880.118586169905,
                42285.53646728202)),
            "soc_levy_cum_pp": (520577.35161129327, 3116.528149447818, (
                0.0, 258.84590633988086, 780.4497347701745, 1712.6748497840229,
                3116.528149447818)),
            "pb_cum_pp": (4778928.712702613, 28494.313238809944, (
                0.0, 2289.085514991306, 7237.313597767659, 15797.793331179066,
                28494.313238809944)),
            "ppb_pp": (4868.824448642999, 200.0, (
                200.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (105.44271468940372, 1.0, (
                1.0, 0.38327772458916914, 0.06027732336533537, 0.0009002465312502118,
                1.7032669509533615e-09)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (52721.35734470186, 500.0, (
                500.0, 191.63886229458458, 30.138661682667685, 0.4501232656251059,
                8.516334754766807e-07)),
            "claims_death": (119899.28742482695, 596.7969201749057, (
                557.0143821847115, 501.3699072355886, 191.36386145783004,
                7.4569858378934395, 2.9105898953837307e-05)),
            "claims_lapse": (117690.94415996042, 1061.8211910976772, (
                1061.8211910976772, 483.6975370035854, 69.73023376184683,
                0.8437051127202653, 1.140201132893526e-06)),
            "expenses": (7663.366594695519, 74.04166666666667, (
                74.04166666666667, 27.814232046208286, 3.870587828492031,
                0.04915425987772064, 7.432985663877129e-08)),
            "int_credited": (48685.49411972881, 7020.726969692492, (
                0.0, 1539.8401427584126, 200.87205231242365, 2.502486424702461,
                3.660242394554733e-06)),
            "soc_levy": (8373.904988593356, 1207.5650387871085, (
                0.0, 264.85250455444697, 34.549992997736865, 0.43042766504882324,
                6.29561691863414e-07)),
            "liability_cf": (297974.9555241847, 2192.8772399490554, (
                2192.8772399490554, 1204.5205385799668, 295.1033447308366, 8.79996847611653,
                3.1172063418846284e-05)),
            "net_cf": (-297974.9555241847, 2192.8772399490554, (
                -2192.8772399490554, -1204.5205385799668, -295.1033447308366,
                -8.79996847611653, -3.1172063418846284e-05)),
        },
        "result_pols": {
            "pols_if": (105.44271468940372, 1.0, (
                1.0, 0.38327772458916914, 0.06027732336533537, 0.0009002465312502118,
                1.7032669509533615e-09)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.5114252057306761, 0.002401422486415512, (
                0.0022325225738866195, 0.0020778253667607283, 0.0009077161709792438,
                4.238252206680345e-05, 2.1378508768359274e-10)),
            "pols_lapse": (0.4885747927882169, 0.004255796357104919, (
                0.004255796357104919, 0.002004585831182481, 0.000330758693462816,
                4.795282079795808e-06, 8.374865849674686e-12)),
            "mort_rate": (137.3672114353056, 0.8, (
                0.026463752262399998, 0.06314933170480001, 0.1664673859896, 0.4393602403928,
                0.8)),
            "mort_rate_mth": (17.026741763546145, 0.1255147277788322, (
                0.0022325225738866195, 0.005421200433674889, 0.015058999310199273,
                0.04707879519174041, 0.1255147277788322)),
            "lapse_rate": (29.626483802925613, 0.06542411126015939, (
                0.05, 0.06130996522314738, 0.0648432041570335, 0.06505323778753426,
                0.06542411126015939)),
            "lapse_rate_mth": (2.5423306363975087, 0.005622670578404931, (
                0.004265318777560645, 0.0052586210942645595, 0.005571178741001659,
                0.005589792820846262, 0.005622670578404931)),
            "prem_to_av_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals_mth_pp": (240000.0, 500.0, (
                500.0, 500.0, 500.0, 500.0, 500.0)),
            "av_pp": (98375893.57101691, 250389.17827186047, (
                250000.0, 238468.96101488706, 208559.76991419907, 174143.1776363495,
                134866.26568158445)),
            "guar_floor_pp": (62520000.0, 250000.0, (
                250000.0, 190500.0, 130500.0, 70500.0, 10500.0)),
            "soc_levy_cum_pp": (7448325.717650866, 25834.538281681806, (
                0.0, 9964.566780870273, 16215.314523239445, 21529.74221431416,
                25834.538281681806)),
            "pb_cum_pp": (53322439.91987033, 188441.27207313955, (
                0.0, 68467.91607581315, 115636.72411450175, 155842.0535196914,
                188441.27207313955)),
            "ppb_pp": (531492.7590398265, 10000.0, (
                10000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (37576.09064421458, 250.0, (
                250.0, 132.0183049534248, 52.419625371569, 14.885316511064435,
                1.7445958389483929)),
            "premiums": (7515218.128842915, 50000.0, (
                50000.0, 26403.66099068496, 10483.9250743138, 2977.063302212887,
                348.91916778967857)),
            "withdrawals": (6125686.529582885, 46131.18718838095, (
                0.0, 33004.5762383562, 13104.906342892249, 3721.3291277661087,
                436.1489597370982)),
            "claims_death": (8141395.509005223, 22243.953566324028, (
                12553.302843825197, 19248.73471593998, 20410.34074265178,
                15883.223039034781, 5336.451754252114)),
            "claims_lapse": (24218772.799281828, 172750.46453443755, (
                84986.00783295365, 96521.13613392597, 43592.2616166235, 13368.626464662593,
                1686.5455827399703)),
            "expenses": (1471697.7867232307, 7879.166666666666, (
                7879.166666666666, 5329.933803716768, 2303.8128996943665, 714.209554649369,
                91.72281161085773)),
            "int_credited": (7666837.754878939, 677190.4075136378, (
                0.0, 273458.0903778078, 111789.43144251876, 34621.31237309842,
                4440.974187725838)),
            "soc_levy": (1318696.0938391774, 116476.7500923457, (
                0.0, 47034.79154498294, 19227.782208113225, 5954.865728172928,
                763.8475602888441)),
            "liability_cf": (32442334.495750256, 149948.00980894573, (
                55418.47734344551, 127700.71990125396, 68927.3965275481, 30710.324883899968,
                7201.949940550362)),
            "net_cf": (-32442334.495750256, 149948.00980894573, (
                -55418.47734344551, -127700.71990125396, -68927.3965275481,
                -30710.324883899968, -7201.949940550362)),
        },
        "result_pols": {
            "pols_if": (37576.09064421458, 250.0, (
                250.0, 132.0183049534248, 52.419625371569, 14.885316511064435,
                1.7445958389483929)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (58.98056802199294, 0.16044704374683594, (
                0.12534507350053792, 0.14582888996355534, 0.14267930125390965,
                0.1020959092952518, 0.03142582010001276)),
            "pols_lapse": (189.31619385407947, 1.5744957524258971, (
                0.8485876211915597, 0.7312465129864137, 0.3047334439909689,
                0.08593231182260337, 0.009931894920894946)),
            "mort_rate": (26.498802652809598, 0.19597861887520002, (
                0.006, 0.013175098488000001, 0.0321778600472, 0.07927102847360001,
                0.19597861887520002)),
            "mort_rate_mth": (2.324969365215649, 0.018013238022484113, (
                0.0005013802940021517, 0.0011046111371828538, 0.0027218680073073376,
                0.006858833617636728, 0.018013238022484113)),
            "lapse_rate": (30.78339850116032, 0.08, (
                0.04, 0.06454890778308012, 0.0677509023951191, 0.06756650899373473,
                0.06739262028281699)),
            "lapse_rate_mth": (2.6453620073610176, 0.006924382628299419, (
                0.003396053198917559, 0.005545103381804362, 0.005829212815551377,
                0.00581282753856216, 0.00579737843391126)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (105000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (67869618.71011294, 168303.33376506338, (
                100000.0, 130330.25532581081, 141334.68512067848, 153695.77052469543,
                167753.33376506338)),
            "guar_floor_pp": (41595599.84049848, 109198.33756398736, (
                100000.0, 102682.18355587636, 88553.77815285682, 73732.8168273309,
                58125.46064753394)),
            "soc_levy_cum_pp": (3920918.3793954453, 15933.54276279095, (
                0.0, 4420.536130482441, 7952.857295599882, 11766.995809477805,
                15933.54276279095)),
            "pb_cum_pp": (30194937.24900993, 125561.41588032046, (
                0.0, 32068.607900416904, 60733.764263421566, 91729.9495068424,
                125561.41588032046)),
            "ppb_pp": (234474.0080423786, 4000.0, (
                4000.0, 0.0, -4.547473508864641e-13, -4.547473508864641e-13,
                -4.547473508864641e-13)),
        },
    },
    12: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (117.05527657229506, 0.8313031473337538, (
                0.8313031473337538, 0.4087975654726412, 0.15118832767217427,
                0.03586935673926204, 0.0025475543983755075)),
            "premiums": (23411.055314459012, 166.26062946675074, (
                166.26062946675074, 81.75951309452823, 30.237665534434853,
                7.173871347852407, 0.5095108796751016)),
            "withdrawals": (24548.65343884162, 184.52474875352377, (
                0.0, 102.19939136816029, 37.79708191804357, 8.96733918481551,
                0.6368885995938769)),
            "claims_death": (31236.489152416136, 89.02248055004708, (
                61.98711326971397, 79.84503971374313, 79.42630639124924, 52.168295211664095,
                10.880660082880901)),
            "claims_lapse": (80923.06315787796, 428.67884269955476, (
                406.2196695865035, 322.203533652513, 128.60183725837163, 32.94440807305037,
                2.5106366815425916)),
            "expenses": (4785.066951883015, 29.714740019470227, (
                29.714740019470227, 16.892956140894004, 6.801849958918818,
                1.763602242474066, 0.13738813265628222)),
            "int_credited": (22769.581957811246, 2428.781440788617, (
                0.0, 822.784782001287, 331.07327476398603, 85.76955818867938,
                6.6747725676798355)),
            "soc_levy": (3916.368096743534, 417.75040781564206, (
                0.0, 141.51898250422136, 56.94460325940559, 14.752364008452851,
                1.1480608816409317)),
            "liability_cf": (118082.2173865597, 564.2647557722363, (
                331.660893408937, 439.38140778078224, 222.3894099921484, 88.66977336415162,
                13.65606261699855)),
            "net_cf": (-118082.2173865597, 564.2647557722363, (
                -331.660893408937, -439.38140778078224, -222.3894099921484,
                -88.66977336415162, -13.65606261699855)),
        },
        "result_pols": {
            "pols_if": (117.05527657229506, 0.8313031473337538, (
                0.8313031473337538, 0.4087975654726412, 0.15118832767217427,
                0.03586935673926204, 0.0025475543983755075)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.22121174002086963, 0.0006419421186997262, (
                0.0005407154846569064, 0.0005905402155314785, 0.0005415567671726266,
                0.00032667684348030543, 6.234794592533657e-05)),
            "pols_lapse": (0.6076205872155687, 0.0035434666002578984, (
                0.0035434666002578984, 0.002383042764964754, 0.0008768530025182829,
                0.0002062972385040659, 1.438635513531623e-05)),
            "mort_rate": (34.7430694888128, 0.2572065351688, (
                0.0077774558896, 0.0171978749888, 0.042147215853600005, 0.1039773613232,
                0.2572065351688)),
            "mort_rate_mth": (3.1028370287206184, 0.02447364655494455, (
                0.0006504432064177168, 0.0014445786017553974, 0.0035820011737076607,
                0.0091074073576215, 0.02447364655494455)),
            "lapse_rate": (31.27086344189249, 0.06786772964375455, (
                0.05, 0.06784785086060069, 0.06765386241453457, 0.06746953635735357,
                0.06729601602250504)),
            "lapse_rate_mth": (2.6878112887589247, 0.005839595672602171, (
                0.004265318777560645, 0.005837828889553753, 0.005820589430829748,
                0.005804211700101702, 0.005788796790356265)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (114000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (70229006.37631741, 172945.71460194734, (
                114496.35518378415, 133590.2664265771, 144899.77738846716,
                157764.00306791434, 172395.71460194734)),
            "guar_floor_pp": (39877160.50611101, 109198.33756398736, (
                105292.51569509006, 98511.64891996101, 84183.08678625146, 69134.96383923914,
                53268.38679454306)),
            "soc_levy_cum_pp": (4511054.464645643, 17271.81511054943, (
                1515.6679850372866, 5471.64954754982, 9067.345061372396, 12986.000637296205,
                17271.81511054943)),
            "pb_cum_pp": (34862900.33485203, 136399.1429179536, (
                10719.507473731373, 40550.26705416588, 69784.03566358809,
                101615.03986597137, 136399.1429179536)),
            "ppb_pp": (104150.61792165041, 2756.875779732507, (
                2756.875779732507, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (98.2516173462436, 0.738098995014095, (
                0.738098995014095, 0.3415428044049782, 0.11918199538957935,
                0.024263992215522355, 0.001108998980134336)),
            "premiums": (19650.32346924872, 147.619799002819, (
                147.619799002819, 68.30856088099564, 23.83639907791587, 4.852798443104471,
                0.2217997960268672)),
            "withdrawals": (24562.904336560896, 184.52474875352377, (
                184.52474875352377, 85.38570110124455, 29.79549884739484, 6.065998053880588,
                0.277249745033584)),
            "claims_death": (29939.45190816384, 89.0500665144994, (
                71.07952065348528, 81.15090109074181, 76.55306747558895, 43.494749389159864,
                5.963896825063271)),
            "claims_lapse": (71464.547209475, 428.51384683411544, (
                390.841170593915, 273.18970444130224, 102.92034221621208,
                22.615308395465455, 1.1055345663119678)),
            "expenses": (4093.7192020557736, 28.18259382630561, (
                28.18259382630561, 14.328009766894363, 5.447226113037966, 1.212817769840296,
                0.0608414492537519)),
            "int_credited": (18112.49729141614, 2044.4680580713261, (
                0.0, 699.2117438666143, 265.680461241153, 59.109928840527864,
                2.962542965372574)),
            "soc_levy": (3115.3495341235757, 351.6485059882681, (
                0.0, 120.26441994505763, 45.697039333478315, 10.166907760570792,
                0.5095573900440826)),
            "liability_cf": (110410.2991870068, 564.0609036429108, (
                527.0082348244107, 385.7457555191873, 190.87973557431795, 68.53607516524174,
                7.185722789635707)),
            "net_cf": (-110410.2991870068, 564.0609036429108, (
                -527.0082348244107, -385.7457555191873, -190.87973557431795,
                -68.53607516524174, -7.185722789635707)),
        },
        "result_pols": {
            "pols_if": (98.2516173462436, 0.738098995014095, (
                0.738098995014095, 0.3415428044049782, 0.11918199538957935,
                0.024263992215522355, 0.001108998980134336)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.20964075923234204, 0.0006420405842283192, (
                0.0005721020981476918, 0.0005906773241309484, 0.0005132625515696699,
                0.0002676075371212953, 3.355147859045223e-05)),
            "pols_lapse": (0.5273890077572421, 0.0033057911254775036, (
                0.003145787305310349, 0.0019884802439725812, 0.0006900462541381688,
                0.00013914385221075446, 6.21947703332835e-06)),
            "mort_rate": (41.6272386538272, 0.30833337783040005, (
                0.0092616760488, 0.020556994058400002, 0.0504718774888, 0.12460776766,
                0.30833337783040005)),
            "mort_rate_mth": (3.7757860478370096, 0.030253840798291853, (
                0.0007751021231735544, 0.0017294386428664543, 0.0043065443726791885,
                0.011028998638983212, 0.030253840798291853)),
            "lapse_rate": (31.67347131142315, 0.06784377959673929, (
                0.05, 0.06778383052941847, 0.06758978034719332, 0.06740562777858472,
                0.06723247410647412)),
            "lapse_rate_mth": (2.723264692077865, 0.005837467048730116, (
                0.004265318777560645, 0.005832139136357606, 0.005814895277259979,
                0.005798533990663879, 0.005783152617305665)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (120000.0, 250.0, (
                250.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (71603010.21980795, 176141.72982596388, (
                124354.88470097588, 135741.08537303394, 147354.1406910963,
                160564.74983984328, 175591.72982596388)),
            "guar_floor_pp": (38528876.93932367, 108674.4420500175, (
                108674.4420500175, 95699.14265752613, 81233.53399522734, 66029.02318903412,
                49983.98731906935)),
            "soc_levy_cum_pp": (4900548.01667508, 18184.99701698767, (
                2566.4736335360503, 6167.713386668884, 9826.464008295363, 13817.07363822831,
                18184.99701698767)),
            "pb_cum_pp": (37974681.297159374, 143792.7395238823, (
                18246.916284494422, 46209.656102176705, 75947.07070416435,
                108352.80028903752, 143792.7395238823)),
            "ppb_pp": (43994.49542893973, 1756.875779732507, (
                1756.875779732507, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (73.9529400393888, 0.6137747102193136, (
                0.6137747102193136, 0.25699291078277203, 0.08026615701864348,
                0.012155723300861496, 0.00022692773730337661)),
            "premiums": (14790.588007877765, 122.75494204386273, (
                122.75494204386273, 51.398582156554404, 16.053231403728695,
                2.4311446601722992, 0.04538554746067532)),
            "withdrawals": (18488.235009847205, 153.4436775548284, (
                153.4436775548284, 64.248227695693, 20.06653925466087, 3.038930825215374,
                0.056731934325844155)),
            "claims_death": (27500.60353933096, 89.08643959666148, (
                80.39969737167976, 82.07793031138816, 69.85976465591486, 29.96505170324349,
                1.7546734962981254)),
            "claims_lapse": (58440.79642616399, 428.26105992629437, (
                428.26105992629437, 210.19290689512988, 70.90282122779021,
                11.575421679599884, 0.22938101741464378)),
            "expenses": (3145.825758113382, 24.398749734326472, (
                24.398749734326472, 11.030815209079828, 3.757584375852863,
                0.6229773578269173, 0.012777310742682069)),
            "int_credited": (12421.056147871983, 1207.1066449475566, (
                0.0, 539.862999444893, 183.8274312829482, 30.459242908645315,
                0.6242397303345623)),
            "soc_levy": (2136.421657433981, 207.6223429309797, (
                0.0, 92.85643590452159, 31.61831818066709, 5.238989780286994,
                0.1073692336175447)),
            "liability_cf": (92784.87272557776, 563.7482425432663, (
                563.7482425432663, 316.15129795473644, 148.53347811049014,
                42.771236905713366, 2.00817821132062)),
            "net_cf": (-92784.87272557776, 563.7482425432663, (
                -563.7482425432663, -316.15129795473644, -148.53347811049014,
                -42.771236905713366, -2.00817821132062)),
        },
        "result_pols": {
            "pols_if": (73.9529400393888, 0.6137747102193136, (
                0.6137747102193136, 0.25699291078277203, 0.08026615701864348,
                0.012155723300861496, 0.00022692773730337661)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.18989653294012315, 0.00064218230633876, (
                0.0006202701729362334, 0.0005830958264235605, 0.0004565921612791643,
                0.00017950861804910545, 9.600423362532602e-06)),
            "pols_lapse": (0.4236621049878412, 0.0033039622086426684, (
                0.0033039622086426684, 0.0014932467995892062, 0.00046340941090539366,
                6.93437131235023e-05, 1.2550225914707095e-06)),
            "mort_rate": (54.60568289766721, 0.4047207356872, (
                0.0120598159712, 0.026889804672, 0.06616602362240001, 0.1635014339776,
                0.4047207356872)),
            "mort_rate_mth": (5.110488710885208, 0.04230608155977833, (
                0.0010105828125674954, 0.002268917942707116, 0.005688476666113607,
                0.014767415612066737, 0.04230608155977833)),
            "lapse_rate": (32.273935867034375, 0.0678093131516003, (
                0.06277925804849747, 0.06768855812898936, 0.06749461163337164,
                0.06731090548584741, 0.06713847575919842)),
            "lapse_rate_mth": (2.7761386628701, 0.0058344038401018095, (
                0.005388466580120932, 0.005823672544841618, 0.005806439513028283,
                0.005790119412523609, 0.005774803768164749)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (120000.0, 250.0, (
                250.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (73528279.33177115, 181092.74135875772, (
                129735.3026267802, 139072.9623080494, 151156.24429988672, 164903.4430550866,
                180542.74135875772)),
            "guar_floor_pp": (36364202.56921406, 104608.79537163704, (
                104608.79537163704, 91431.58676988051, 76753.67657081934, 61306.90218322156,
                44985.41215390399)),
            "soc_levy_cum_pp": (5479961.407082897, 19587.38105520088, (
                4058.058033582364, 7233.755455295289, 10990.18601398614, 15092.261117723307,
                19587.38105520088)),
            "pb_cum_pp": (42644038.16963999, 155144.7102600546, (
                29184.565288725542, 54875.1309934642, 85392.75374305357, 118688.80198958835,
                155144.7102600546)),
            "ppb_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (108.07927641125502, 0.7835958375857559, (
                0.7835958375857559, 0.3777315814386083, 0.1358871654847726,
                0.029978973262908666, 0.0017299062010204236)),
            "premiums": (21615.855282251003, 156.7191675171512, (
                156.7191675171512, 75.54631628772167, 27.177433096954516, 5.995794652581734,
                0.3459812402040847)),
            "withdrawals": (24732.26533652757, 184.52474875352377, (
                0.0, 94.43289535965208, 33.97179137119315, 7.494743315727167,
                0.4324765502551059)),
            "claims_death": (30881.58180851728, 89.96850892337288, (
                65.615355612517, 81.39680573881472, 78.96053290351584, 48.414127577644564,
                8.286895996800382)),
            "claims_lapse": (75819.94119269909, 415.5834230955605, (
                393.94548511143483, 300.0343405261914, 116.51171055140996,
                27.75050606533531, 1.7157241708170774)),
            "expenses": (4456.36718296761, 28.766729630047962, (
                28.766729630047962, 15.73320319246943, 6.164367319299242,
                1.4868030304417332, 0.0941367108334921)),
            "int_credited": (21846.218895072445, 2600.283450275211, (
                0.0, 767.0821417124417, 300.3679226019747, 72.38989689332924,
                4.57891355980155)),
            "soc_levy": (3757.5496499524606, 447.24875344733636, (
                0.0, 131.93812837453996, 51.66328268753965, 12.451062265652626,
                0.7875731322858666)),
            "liability_cf": (114274.30023846054, 550.3333196947378, (
                331.60840283684865, 416.05092852940595, 208.43096904846368,
                79.15038533656704, 10.183252188501974)),
            "net_cf": (-114274.30023846054, 550.3333196947378, (
                -331.60840283684865, -416.05092852940595, -208.43096904846368,
                -79.15038533656704, -10.183252188501974)),
        },
        "result_pols": {
            "pols_if": (108.07927641125502, 0.7835958375857559, (
                0.7835958375857559, 0.3777315814386083, 0.1358871654847726,
                0.029978973262908666, 0.0017299062010204236)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.21745857867846335, 0.0006484254936054407, (
                0.0005562942210780885, 0.0005969815207815962, 0.0005336454885451641,
                0.0003003748693672686, 4.702855923693817e-05)),
            "pols_lapse": (0.5644641180880567, 0.003339913267885873, (
                0.003339913267885873, 0.0022005157974966656, 0.0007874307126880021,
                0.00017217194755564835, 9.736822548837544e-06)),
            "mort_rate": (38.0290690902528, 0.2816107560096, (
                0.0084859141992, 0.0188012731128, 0.046120801360000005, 0.1138248106488,
                0.2816107560096)),
            "mort_rate_mth": (3.421259057431776, 0.027185612265680836, (
                0.0007099249311890432, 0.0015804384650813796, 0.003927122084277812,
                0.010019518238101432, 0.027185612265680836)),
            "lapse_rate": (31.359088760323566, 0.06785395873733138, (
                0.05, 0.0678140939393185, 0.06762005975514751, 0.0674358124429444,
                0.06726247334600743)),
            "lapse_rate_mth": (2.6955825072986714, 0.005838371740688908, (
                0.004265318777560645, 0.0058348287268686905, 0.005817585776195178,
                0.005801215585474417, 0.005785817285277273)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (117000.0, 250.0, (
                0.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (70912257.45304257, 174618.21826476086, (
                117809.76782846649, 134715.8094274259, 146184.16789533204,
                159229.6591760156, 174068.21826476086)),
            "guar_floor_pp": (39239617.452560365, 109213.43168605342, (
                107013.43168605342, 97148.6703794431, 82748.39055824603, 67618.42843057707,
                51658.462269120726)),
            "soc_levy_cum_pp": (4701282.949182755, 17743.88108881507, (
                1705.410708328783, 5830.0956781609275, 9458.788499996514, 13415.09828294044,
                17743.88108881507)),
            "pb_cum_pp": (36373922.94966496, 140153.6370844553, (
                12501.746850741838, 43397.234726143695, 72894.56583708255, 105026.329028379,
                140153.6370844553)),
            "ppb_pp": (137387.6709564595, 4260.170810179738, (
                4260.170810179738, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (70.54249558369527, 0.694699813168813, (
                0.694699813168813, 0.229147900190051, 0.055121070491219545,
                0.007297877541083192, 0.00018178785687064704)),
            "premiums": (14108.499116739053, 138.9399626337626, (
                138.9399626337626, 45.8295800380102, 11.02421409824391, 1.4595755082166384,
                0.036357571374129406)),
            "withdrawals": (17635.623895923818, 173.67495329220324, (
                173.67495329220324, 57.28697504751275, 13.780267622804887,
                1.8244693852707978, 0.04544696421766176)),
            "claims_death": (16933.52183341175, 73.86473665196955, (
                73.30646549409471, 55.62714648350757, 33.86590865986575, 11.698887229047536,
                0.8216535771878238)),
            "claims_lapse": (71262.4783377482, 553.341185279187, (
                553.341185279187, 252.75064030012848, 61.534151634753776, 8.212672335822447,
                0.203367252450864)),
            "expenses": (2768.5216589645106, 26.6088247799634, (
                26.6088247799634, 9.063560216666945, 2.2294812217533906,
                0.30231926353394484, 0.007725753458674111)),
            "int_credited": (6415.150350673807, 1075.6665440233778, (
                0.0, 214.90291940355115, 52.28751921461659, 7.001555136778878,
                0.1763573323121159)),
            "soc_levy": (1103.405860315895, 185.01464557202095, (
                0.0, 36.96330213741079, 8.993453304914052, 1.2042674835259668,
                0.03033346115768393)),
            "liability_cf": (94491.64660930922, 687.9914662116857, (
                687.9914662116857, 328.8987420098055, 100.38559504093388, 20.57877270545809,
                1.0418359759408944)),
            "net_cf": (-94491.64660930922, 687.9914662116857, (
                -687.9914662116857, -328.8987420098055, -100.38559504093388,
                -20.57877270545809, -1.0418359759408944)),
        },
        "result_pols": {
            "pols_if": (70.54249558369527, 0.694699813168813, (
                0.694699813168813, 0.229147900190051, 0.055121070491219545,
                0.007297877541083192, 0.00018178785687064704)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.13252722804234437, 0.0005888354731767926, (
                0.0005880806408063155, 0.00043374831524947683, 0.00026038334955346873,
                8.865124701842286e-05, 6.133663387751322e-06)),
            "pols_lapse": (0.561998449074335, 0.004439025079578066, (
                0.004439025079578066, 0.0019708033098715673, 0.0004731149745754897,
                6.223358082439085e-05, 1.5181413496606756e-06)),
            "mort_rate": (45.567234325939204, 0.33759464872480005, (
                0.0101111352728, 0.022479508494400002, 0.05523630585040001,
                0.13641510558800002, 0.33759464872480005)),
            "mort_rate_mth": (4.17137413631013, 0.033740776162600294, (
                0.0008465248293703098, 0.0018928749287675517, 0.004723844207542127,
                0.012147538310880557, 0.033740776162600294)),
            "lapse_rate": (46.56821428961099, 0.09892267180033679, (
                0.07410048820493087, 0.09864012852359379, 0.09871704949883317,
                0.09881039119299845, 0.09892267180033679)),
            "lapse_rate_mth": (4.06537430921446, 0.008642784550478178, (
                0.006395260116711765, 0.008616883973801448, 0.008623934537199118,
                0.00863249096170371, 0.008642784550478178)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (120000.0, 250.0, (
                250.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (62234234.43179822, 133754.78317049087, (
                124766.13470688445, 127520.99435152605, 129326.29318511787,
                131220.90674160406, 133204.78317049087)),
            "guar_floor_pp": (38577305.3202362, 107351.80136611905, (
                107351.80136611905, 94572.64294343097, 80858.08105449459, 67032.79172359688,
                53091.41284924287)),
            "soc_levy_cum_pp": (3014203.287764849, 9504.61679387008, (
                2776.5400598842075, 4584.7959280947825, 6206.1865070534695,
                7846.130385937076, 9504.61679387008)),
            "pb_cum_pp": (26671132.399326876, 89617.98711511807, (
                20190.873400649598, 37533.14733618985, 54674.39863767674, 72034.24540394424,
                89617.98711511807)),
            "ppb_pp": (272.0668965325385, 22.672241377711543, (
                22.672241377711543, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (78.89861138772777, 0.5760540651579781, (
                0.5760540651579781, 0.2827515502437453, 0.10176890780465099,
                0.016426411302303514, 0.0002507381320568212)),
            "premiums": (15779.722277545552, 115.21081303159562, (
                115.21081303159562, 56.55031004874906, 20.353781560930198,
                3.285282260460703, 0.050147626411364235)),
            "withdrawals": (19724.652846931942, 144.01351628949453, (
                144.01351628949453, 70.68788756093633, 25.44222695116275, 4.106602825575878,
                0.06268453301420529)),
            "claims_death": (44173.00050646752, 142.54986499488507, (
                85.07959996789832, 115.20244863715799, 129.26925411407967,
                68.07259652173202, 3.816562800486134)),
            "claims_lapse": (53739.9955354346, 328.1614217063022, (
                328.1614217063022, 197.25776168544039, 87.73595804590431, 17.52037740421766,
                0.32560146885060876)),
            "expenses": (3870.579183702477, 23.58615793928499, (
                23.58615793928499, 13.862618052513424, 6.167484974669478,
                1.2398572669639607, 0.02371728361989827)),
            "int_credited": (30327.342264819585, 2105.6754146734365, (
                0.0, 1370.5694823125136, 615.6461788407595, 124.58711458405354,
                2.397558183010088)),
            "soc_levy": (5216.302869548968, 362.17617132383106, (
                0.0, 235.73795095775233, 105.8911427606106, 21.428983708457206,
                0.4123800074777351)),
            "liability_cf": (105728.50579499098, 465.62988287138444, (
                465.62988287138444, 340.46040588729903, 228.26114252488603,
                87.65415175802882, 4.178418459559482)),
            "net_cf": (-105728.50579499098, 465.62988287138444, (
                -465.62988287138444, -340.46040588729903, -228.26114252488603,
                -87.65415175802882, -4.178418459559482)),
        },
        "result_pols": {
            "pols_if": (78.89861138772777, 0.5760540651579781, (
                0.5760540651579781, 0.2827515502437453, 0.10176890780465099,
                0.016426411302303514, 0.0002507381320568212)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.24031356994831765, 0.0007743486573863228, (
                0.0006363157359929599, 0.0007025926511884543, 0.000635570096171573,
                0.0002677841174217752, 1.1939061368761076e-05)),
            "pols_lapse": (0.33550271469313214, 0.002454340131551279, (
                0.002454340131551279, 0.001203028715010939, 0.0004313659243653593,
                6.892169595127798e-05, 1.0185541602698145e-06)),
            "mort_rate": (59.77863077294401, 0.4431388055776, (
                0.013175098488000001, 0.029413936116000003, 0.07242139586639999,
                0.1790036702056, 0.4431388055776)),
            "mort_rate_mth": (5.669749623911441, 0.04761565889808694, (
                0.0011046111371828538, 0.002484841022384443, 0.006245228625147203,
                0.016302046289576544, 0.04761565889808694)),
            "lapse_rate": (24.000000000000004, 0.05, (
                0.05, 0.05, 0.05, 0.05, 0.05)),
            "lapse_rate_mth": (2.0473530132291096, 0.004265318777560645, (
                0.004265318777560645, 0.004265318777560645, 0.004265318777560645,
                0.004265318777560645, 0.004265318777560645)),
            "prem_to_av_mth_pp": (96000.0, 200.0, (
                200.0, 200.0, 200.0, 200.0, 200.0)),
            "withdrawals_mth_pp": (120000.0, 250.0, (
                250.0, 250.0, 250.0, 250.0, 250.0)),
            "av_pp": (100071519.38218302, 312352.9191504857, (
                133823.47783725086, 160004.09645184045, 198432.0795384023,
                247976.98139181425, 311802.9191504857)),
            "guar_floor_pp": (33819544.11034613, 103210.67616973823, (
                103210.67616973823, 89440.9801461158, 72836.79574635583, 53640.21586840798,
                31103.233993549653)),
            "soc_levy_cum_pp": (11053600.644608065, 46978.625717250645, (
                5031.930178752596, 11706.406509319513, 20935.40782681787, 32473.72077221263,
                46978.625717250645)),
            "pb_cum_pp": (77305575.91644499, 327678.3108741868, (
                35644.73184626525, 82269.52281504418, 146530.6916188644, 226810.486295619,
                327678.3108741868)),
            "ppb_pp": (6479296.625705013, 20801.82401199203, (
                7698.421119430524, 10150.736234314067, 12877.074228024536,
                16338.999897780433, 20801.82401199203)),
        },
    },
    18: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (148.60765489966315, 0.9591147194611199, (
                0.9591147194611199, 0.4736052951113854, 0.20594852916600942,
                0.08882749345665757, 0.03381439549768178)),
            "premiums": (14786.461662516482, 95.43191458638144, (
                95.43191458638144, 47.123726863582846, 20.491878652017938,
                8.838335598937428, 3.3645323520193373)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1710.3408331209562, 7.673980071005487, (
                0.5092965417220349, 1.6445516135512344, 3.115151553995809,
                5.1745664809095695, 7.151636484533874)),
            "claims_lapse": (19580.465468881543, 91.44748746629912, (
                20.83088110781849, 64.15952675589534, 45.459476766942444, 27.93810137561011,
                14.229495436546728)),
            "expenses": (1265.0173873780163, 4.43994133709382, (
                3.847773429345197, 3.7027310420500594, 2.564627718859157,
                1.5752916543243025, 0.8032757783485862)),
            "int_credited": (3508.437813046326, 166.61872039891904, (
                0.0, 109.40456375364734, 93.37096656273368, 63.551338357828975,
                34.27560764079897)),
            "soc_levy": (603.451303843968, 28.658419908614075, (
                0.0, 18.81758496562734, 16.059806248790192, 10.930830197546582,
                5.895404514217422)),
            "liability_cf": (7769.362026864031, 70.24396350749572, (
                -70.24396350749572, 22.383082547913787, 30.64737738777947,
                25.849623911906555, 18.819875347409848)),
            "net_cf": (-7769.362026864031, 70.24396350749572, (
                70.24396350749572, -22.383082547913787, -30.64737738777947,
                -25.849623911906555, -18.819875347409848)),
        },
        "result_pols": {
            "pols_if": (148.60765489966315, 0.9591147194611199, (
                0.9591147194611199, 0.4736052951113854, 0.20594852916600942,
                0.08882749345665757, 0.03381439549768178)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.045792262811471474, 0.00011313738111401835, (
                7.962914814449968e-05, 8.325550186430166e-05, 9.011537835940723e-05,
                0.00010060835740069519, 0.00010125730113351996)),
            "pols_lapse": (0.8798107884673432, 0.006362401746506251, (
                0.0032569341863315704, 0.0032480790237428107, 0.0013150557453999274,
                0.0005431965167834042, 0.00020147001424253327)),
            "mort_rate": (4.5592178189088, 0.035348075994400006, (
                0.0009958282848, 0.0021074524536, 0.005238133444000001, 0.0135071671352,
                0.035348075994400006)),
            "mort_rate_mth": (0.38326211382958286, 0.0029945027744311403, (
                8.302359095191392e-05, 0.00017579090167207934, 0.00043756262171101845,
                0.0011326263241885348, 0.0029945027744311403)),
            "lapse_rate": (34.32874618666162, 0.10687036500963018, (
                0.04, 0.07927737518920874, 0.0740210492352176, 0.07104151381102428,
                0.06940139679577444)),
            "lapse_rate_mth": (2.961181013442678, 0.009374412037574276, (
                0.003396053198917559, 0.006859404108035316, 0.00638815640907664,
                0.0061221186360339575, 0.005976008909878372)),
            "prem_to_av_mth_pp": (47760.0, 99.5, (
                99.5, 99.5, 99.5, 99.5, 99.5)),
            "withdrawals_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (17111485.046800844, 69689.56022997962, (
                6300.589268, 19462.297243440345, 34093.58819535858, 50740.87986828033,
                69689.56022997962)),
            "guar_floor_pp": (12528006.115884729, 42939.6837839726, (
                6149.224, 17109.529754810916, 27017.884354518043, 35685.12049230475,
                42939.6837839726)),
            "soc_levy_cum_pp": (560837.3768716723, 3289.408646807357, (
                22.141731999999998, 296.59556264702786, 855.6560019343892,
                1833.499199691084, 3289.408646807357)),
            "pb_cum_pp": (5144316.307787782, 30039.285092814353, (
                173.507, 2649.3630512764544, 7931.359842774913, 16889.25857566667,
                30039.285092814353)),
            "ppb_pp": (2473.144448643, 136.28535, (
                136.28535, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (41.6117427684498, 0.5401059567070569, (
                0.5401059567070569, 0.12026368436569472, 0.005048612874104483,
                2.6128434238454665e-07, 1.3596367227060691e-14)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals": (20805.871384224898, 270.05297835352843, (
                270.05297835352843, 60.13184218284736, 2.5243064370522417,
                0.00013064217119227332, 6.798183613530345e-12)),
            "claims_death": (73343.59544409596, 594.7168390692863, (
                594.7168390692863, 291.9662362026484, 30.791764432466866,
                0.0048776248800372944, 1.793959205440406e-10)),
            "claims_lapse": (50531.65566332655, 607.804054041316, (
                568.3592592566888, 145.8468019672999, 5.092160280629455,
                0.00019036677680748195, 7.063436183118321e-12)),
            "expenses": (2921.541430805535, 39.724805358310796, (
                39.724805358310796, 8.01118676656137, 0.2894909745057843,
                1.2219407205476953e-05, 4.719147824331882e-13)),
            "int_credited": (12759.729067144921, 2493.964756695175, (
                0.0, 419.424712977362, 14.929943919393967, 0.0006145492717582674,
                2.2588163765510998e-11)),
            "soc_levy": (2194.6733995489267, 428.96193815157005, (
                0.0, 72.14105063210626, 2.5679503541357622, 0.000105702474742422,
                3.885164167667891e-12)),
            "liability_cf": (147602.66392245292, 1473.764298175707, (
                1472.8538820378144, 505.95606711935704, 38.69772212465434,
                0.0052108532352425265, 1.9372945512312246e-10)),
            "net_cf": (-147602.66392245292, 1473.764298175707, (
                -1472.8538820378144, -505.95606711935704, -38.69772212465434,
                -0.0052108532352425265, -1.9372945512312246e-10)),
        },
        "result_pols": {
            "pols_if": (41.6117427684498, 0.5401059567070569, (
                0.5401059567070569, 0.12026368436569472, 0.005048612874104483,
                2.6128434238454665e-07, 1.3596367227060691e-14)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.32311668114920683, 0.0023998481397108492, (
                0.0023998481397108492, 0.0013244913936335428, 0.00016470925328588833,
                3.279503310726757e-08, 1.7065443312855584e-15)),
            "pols_lapse": (0.2169892755578381, 0.0024705177633845463, (
                0.0022934879616813638, 0.0006616273049483251, 2.723864425742955e-05,
                1.2799435999017315e-09, 6.719253671511818e-17)),
            "mort_rate": (201.54196149977287, 0.8, (
                0.052035576714400004, 0.12444024107759999, 0.32835439909200004, 0.8, 0.8)),
            "mort_rate_mth": (27.313449610263138, 0.1255147277788322, (
                0.004443291376274305, 0.011013228146296128, 0.03262465500785783,
                0.1255147277788322, 0.1255147277788322)),
            "lapse_rate": (30.906191543430072, 0.06574655433573656, (
                0.05, 0.06474792304891719, 0.0649114667950221, 0.06518831318798564,
                0.06574655433573656)),
            "lapse_rate_mth": (2.6549383205576484, 0.005651264724808813, (
                0.004265318777560645, 0.005562735784694128, 0.005577228047932703,
                0.00560176580668148, 0.005651264724808813)),
            "prem_to_av_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "withdrawals_mth_pp": (240000.0, 500.0, (
                500.0, 500.0, 500.0, 500.0, 500.0)),
            "av_pp": (87737429.72489741, 248314.36342923847, (
                248314.36342923847, 218048.8065704119, 184997.58013561784,
                147283.11490290778, 104246.74445608878)),
            "guar_floor_pp": (42360000.0, 208000.0, (
                208000.0, 148500.0, 88500.0, 28500.0, -31500.0)),
            "soc_levy_cum_pp": (9426229.363142937, 28198.599089912153, (
                8374.48129206404, 14447.33663056866, 20045.391042664567, 24674.75333731899,
                28198.599089912153)),
            "pb_cum_pp": (67945174.73356701, 206332.61617601445, (
                56901.265121377306, 102260.18617006486, 144593.70102704104,
                179628.08849108603, 206332.61617601445)),
            "ppb_pp": (7945.808832932515, 662.1507360777096, (
                662.1507360777096, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    20: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (159.21184874860478, 1.0, (
                0.0, 0.5597037439044421, 0.24192789574115403, 0.1051748529563121,
                0.041577427796138676)),
            "premiums": (15841.578950486175, 99.5, (
                0.0, 55.69052251849199, 24.071825626244827, 10.464897869153054,
                4.136954065715798)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1533.9810561607653, 7.261692953165016, (
                0.0, 1.4042381646889825, 2.7615262512084175, 4.704276425149333,
                6.811110264505697)),
            "claims_lapse": (19419.5214692168, 91.51113730388174, (
                0.0, 64.78677162585682, 49.269987751208866, 31.03180441158664,
                16.579548347491382)),
            "expenses": (1293.9804064580667, 4.482451291076036, (
                0.0, 3.928876078527594, 2.7945134242626826, 1.7569748130667047,
                0.9388686058717786)),
            "int_credited": (3539.8146200980786, 164.9710400428105, (
                0.0, 111.76499887784588, 97.6780930276741, 69.29150865490523,
                39.45795177652102)),
            "soc_levy": (608.8481146568695, 28.37501888736341, (
                0.0, 19.223579806989488, 16.800632000759943, 11.9181394886437,
                6.786767705561616)),
            "liability_cf": (6405.9039813494555, 78.1403421667926, (
                0.0, 14.429363350581397, 30.754201800435137, 27.02815778064962,
                20.19257315215306)),
            "net_cf": (-6405.9039813494555, 78.1403421667926, (
                -0.0, -14.429363350581397, -30.754201800435137, -27.02815778064962,
                -20.19257315215306)),
        },
        "result_pols": {
            "pols_if": (159.21184874860478, 1.0, (
                0.0, 0.5597037439044421, 0.24192789574115403, 0.1051748529563121,
                0.041577427796138676)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04399053182613111, 0.00011254451605193496, (
                0.0, 8.265559618579007e-05, 8.784681160110274e-05, 9.829682827175538e-05,
                0.00010234741241911346)),
            "pols_lapse": (0.9147835210160908, 0.006368709721242973, (
                0.0, 0.0038134480092797303, 0.001567325796622466, 0.0006484159674166263,
                0.0002491332259420526)),
            "mort_rate": (3.7609692440832, 0.029142654993599998, (
                0.0, 0.0017706901936, 0.0043486469448, 0.0111577761072,
                0.029142654993599998)),
            "mort_rate_mth": (0.3156738003323998, 0.002461610009184323, (
                0.0, 0.00014767740449472821, 0.00036311154334633944, 0.0009346039049142885,
                0.002461610009184323)),
            "lapse_rate": (33.20191639778258, 0.10708979987089534, (
                0.0, 0.07877590553952366, 0.07505697559265433, 0.0715884044859112,
                0.06974744790565945)),
            "lapse_rate_mth": (2.863765244173577, 0.009394696725489982, (
                0.0, 0.006814339360955546, 0.006480836418781166, 0.006170890932383655,
                0.006006817193290992)),
            "prem_to_av_mth_pp": (46566.0, 99.5, (
                0.0, 99.5, 99.5, 99.5, 99.5)),
            "withdrawals_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (15535372.7647532, 65663.6335438409, (
                0.0, 16724.1871099044, 31001.89869298005, 47212.8612638962,
                65663.6335438409)),
            "guar_floor_pp": (11585683.058872981, 41615.3918918486, (
                0.0, 14992.231804364896, 25131.197059284696, 34061.09613264748,
                41615.3918918486)),
            "soc_levy_cum_pp": (482391.815866607, 2949.1630066915914, (
                0.0, 223.86737065646867, 709.4789555465799, 1596.6837408093572,
                2949.1630066915914)),
            "pb_cum_pp": (4432081.521746829, 26997.404658683914, (
                0.0, 1955.8226761959702, 6580.180589241934, 14748.448872058088,
                26997.404658683914)),
            "ppb_pp": (4855.680308642999, 200.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 480, "months": (0, 119, 239, 359, 479),
        "result_cf": {
            "pols_if": (158.55299707628586, 1.0, (
                0.0, 0.6097841838454252, 0.26227962908632124, 0.11429900440131396,
                0.0459007634787656)),
            "premiums": (15776.023209090445, 99.5, (
                0.0, 60.67352629261981, 26.096823094088965, 11.37275093793074,
                4.567125966137177)),
            "withdrawals": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1446.9648745162808, 7.032391796672659, (
                0.0, 1.2916042201981337, 2.595710952857133, 4.475430212167859,
                6.614700605398892)),
            "claims_lapse": (19205.456495200684, 91.54254374074473, (
                0.0, 89.60980289636265, 51.22066328000294, 32.63273671219136,
                17.80664036340965)),
            "expenses": (1286.062967517801, 4.50411115162608, (
                0.0, 4.039763525877299, 2.91369138014361, 1.8517573151892102,
                1.0100810964375346)),
            "int_credited": (3489.4526846543, 163.95917904341667, (
                0.0, 115.1796531662278, 99.51697870327634, 72.13091118350403,
                42.10739262488933)),
            "soc_levy": (600.1858617605394, 28.200978795467663, (
                0.0, 19.81090034459118, 17.116920336963528, 12.40651672356269,
                7.242471531480964)),
            "liability_cf": (6162.461128144322, 78.10989216679262, (
                0.0, 34.26764434981828, 30.633242518914717, 27.58717330161769,
                20.8642960991089)),
            "net_cf": (-6162.461128144322, 78.10989216679262, (
                -0.0, -34.26764434981828, -30.633242518914717, -27.58717330161769,
                -20.8642960991089)),
        },
        "result_pols": {
            "pols_if": (158.55299707628586, 1.0, (
                0.0, 0.6097841838454252, 0.26227962908632124, 0.11429900440131396,
                0.0459007634787656)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death": (0.04263412801624495, 0.0001122418961212324, (
                0.0, 8.2652217005098e-05, 8.68118251336588e-05, 9.706844757509947e-05,
                0.00010247449062497472)),
            "pols_lapse": (0.9118434422536279, 0.006371932442544145, (
                0.0, 0.005734302163892021, 0.001713040991331969, 0.0007077775638568184,
                0.0002758592580128546)),
            "mort_rate": (3.4112573841600002, 0.026463752262399998, (
                0.0, 0.0016253087056, 0.0039646524, 0.010143535487200001,
                0.026463752262399998)),
            "mort_rate_mth": (0.2861344802221879, 0.0022325225738866195, (
                0.0, 0.00013554339255550385, 0.0003309895832782628, 0.0008492501582453293,
                0.0022325225738866195)),
            "lapse_rate": (32.39537886265524, 0.10720229045686244, (
                0.0, 0.10720229045686244, 0.07564532648976288, 0.0718877371885707,
                0.069933135305729)),
            "lapse_rate_mth": (2.7944036150745877, 0.009405097193337486, (
                0.0, 0.009405097193337486, 0.0065335160940945824, 0.006197596896636903,
                0.006023352926662562)),
            "prem_to_av_mth_pp": (45372.0, 99.5, (
                0.0, 99.5, 99.5, 99.5, 99.5)),
            "withdrawals_mth_pp": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_pp": (14750362.638695138, 63690.65735676114, (
                0.0, 15371.07855469301, 29486.761870682923, 45483.8936902963,
                63690.65735676114)),
            "guar_floor_pp": (11093180.228294754, 40929.34616639066, (
                0.0, 13917.285793563311, 24169.53957420923, 33228.161239293404,
                40929.34616639066)),
            "soc_levy_cum_pp": (446251.22446324135, 2787.3466972982096, (
                0.0, 190.8158350328473, 642.7693741032175, 1485.5552110277354,
                2787.3466972982096)),
            "pb_cum_pp": (4103433.6348636225, 25548.657887668698, (
                0.0, 1644.6085961625458, 5959.991670576916, 13741.287662030634,
                25548.657887668698)),
            "ppb_pp": (4842.339006543001, 200.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
}
# END generated fingerprint: Euro_FR_SEC


# ---------------------------------------------------------------------------
# Compiled (FRLIB-SEC-PLAN.md §6.5, *C*, after USLIB-SEC-PLAN.md's Phase 2)
#
# These compile the model, once a session, into a temporary directory (conftest.sec_build),
# and run the compiled package in a child process only.  They skip without modelx-cython or
# a C compiler, and the cython_fr CI job, which sets FRLIB_REQUIRE_CYTHON=1, fails a skip.
# test_compiled_conventions_fr.py checks the compiled model's types, its caches and its
# release, and compares it with modelx on the committed points; these hold what is Euro's
# own: the comparison on the splice grid, on contracts valued inside their policy year, at
# the longest frame and the oldest ages, where a cap, a floor, the levy or an emptied
# account decides, at the threshold of one and a float either side of it, on contracts of
# any size and past the largest float, and on keys written as floats; the labels; the
# refusals; the deepest calls on a 1 MiB stack; a Reference set late; and the runner.
#
# Every C4 comparison here passes the model's also, _euro_c4_also, the spec's c4_also, which
# the conventions' C4 passes on the committed points: every cell of a code at every code it
# takes, in every month of the frame and the one it closes into; every cell of a year, in
# every year of the frame and the one it closes into; and every vintage at every age
# (UKLIB-SEC-PLAN.md, M15).  test_the_c4_comparisons_ask_every_code_and_every_year, which
# needs no compiler, holds it to what each cell takes in modelx, row by row.


def _as_modelx(have, want):
    """Whether a compiled value is modelx's: identical where ``exact_here()``, as on
    x86-64, and to 1e-12 relative elsewhere, as C4 compares (fr_sec_support)."""
    return have == want if exact_here() else have == pytest.approx(want, rel=1e-12, abs=0)


def _mismatch_lines(found):
    return f"{len(found)} mismatches, first:\n  " + "\n  ".join(found[:50])


# The cells C4 asks at every code, each with the names of the codes it takes, read from the
# model's own References (_code): the harness's, which its _euro_c4_also, the spec's
# c4_also, asks in every month of every row.  What each takes is derived in modelx, row by
# row, and this must name exactly that
# (test_the_c4_comparisons_ask_every_code_and_every_year).
CODED = _EURO_CODED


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
    """A stand-in for a point, which records what :func:`_euro_c4_also` asks of each cell,
    the arguments of each call, over the point's frame; its cells' parameters and its
    References are the point's own."""

    def __init__(self, proj):
        self.refs, self.months, self.asked = proj.refs, proj.proj_len(), {}
        self.cells = {name: self._cell(name, tuple(cells.parameters))
                      for name, cells in proj.cells.items()}

    def _cell(self, name, parameters):
        def asked(*args):
            self.asked.setdefault(name, set()).add(args)
        asked.parameters = parameters
        return asked

    def __getattr__(self, name):
        return self.cells[name]

    def proj_len(self):
        return self.months


def _read_past(proj, y, size):
    """The cells of a year that, asked at ``y``, read a cell at a month ``size`` or later,
    by modelx's dependency graph."""
    found = set()
    for name, cells in proj.cells.items():
        if tuple(cells.parameters) != ("y",):
            continue
        cells(y)
        for node in cells.preds(y):
            keys = dict(zip(getattr(node.obj, "parameters", None) or (), node.args))
            if keys.get("t", 0) >= size:
                found.add(name)
    return found


def test_the_c4_comparisons_ask_every_code_and_every_year(spliced):
    """C4's ``also`` asks every code its cells take in every month of every row, and every
    cell of a year in every year.

    Nothing in a comparison shows what it leaves out: dropped from :func:`_euro_c4_also`, a
    code or a year is simply not compared.  So what it should ask is read from the model.
    The cells of a code are those of a month and one more parameter, a timing or a kind
    (:func:`_coded_cells`); and what each takes is derived in modelx, not read from
    :data:`CODED`: on a fresh read of the committed model, and on every row of the splice
    grid this run selects, the twins, the rows restated in force and the future rows among
    them, each is asked every code in the caches' one inner width, 0 to 7, and the 8 past
    it, in the row's first month on the books, and the codes it takes are those it does not
    refuse, ``invalid timing`` or ``invalid kind`` (:func:`_codes_taken`): the count's four
    timings, the account's four, and the claims' two kinds and their total, ``ALL``.
    :data:`CODED` must name exactly the codes each takes, by the model's own References, row
    by row, and each be inside the width.  Then :func:`_euro_c4_also` is run on a stand-in
    of each of those rows (:class:`_Asked`), one at a time: it must ask each cell of a code
    at every code the cell takes on the row, in every month of the frame and the one it
    closes into; each cell of a year in every year of the frame and the one it closes into,
    but in that last one the ratchet's residual, the one cell of a year that there reads a
    month past the ``t`` caches (:func:`_read_past`); each vintage at the nine ages of the
    ledger in each of those years; the vintages a contract brings at the eight ages it may
    bring; and no other.  So what is left out on one kind of row fails here, where a union
    over the rows would pass it.  And it must be the spec's ``c4_also``, which the
    conventions' C4 on the committed points passes (``fr_sec_support.spec_c4_also``).  Needs
    no compiler.
    """
    width, found, rows = _inner_width(), [], 0
    fresh = mx.read_model(model_path(SEC), name=_name("codes"))
    try:
        past = _read_past(projection(fresh, point_keys(fresh)[0]), YEARS, _sizes()["t"])
        assert past == {"check_cliquet_resid"}, past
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
                _euro_c4_also(stand_in)
                months, last = range(p.proj_len() + 1), p.proj_len() // 12
                want = {cell: {(t, code) for t in months for code in codes_}
                        for cell, codes_ in taken.items()}
                for cell, cells in p.cells.items():
                    if tuple(cells.parameters) == ("y",):
                        want[cell] = {(y,) for y in range(last + (cell not in past))}
                    elif tuple(cells.parameters) == ("y", "a"):
                        want[cell] = {(y, a) for y in range(last + 1) for a in range(1, 10)}
                    elif tuple(cells.parameters) == ("a",):
                        want[cell] = {(a,) for a in range(1, 9)}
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
    assert SPEC.c4_also is _euro_c4_also, SPEC.c4_also


# How many rows of a grid C4 compares at once.  compiled_mismatches sweeps every row of its
# case in one modelx read and keeps every value of every row, in the parent and in the
# child, until it compares them.  A row runs 480 months, in some thirty thousand values.
C4_CHUNK = 12


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_on_the_splice_grid(spliced,
                                                                             sec_build,
                                                                             tmp_path):
    """C4 on the branches: compiled, every cell of the splice grid is modelx's.

    The sample traces the committed points alone, and they leave branches untaken, which
    are typed all the same, because every branch of a cell returns the one type the others
    return (sample_sec.py).  What the compiled model computes on them is held here: the
    splice grid's rows, S's points and its variants as twins, restated in force at T2's
    valuation dates and issued later, under the splice's References (:data:`SPLICED_REFS`,
    :data:`S_DEPLETION`), on its paths, which step every year, and on its surrender rates,
    which do.  The grid is the one this run's ``spliced`` selects, the core by default,
    which reaches every branch the full one does
    (:func:`test_the_core_grid_reaches_every_branch`), and the full grid under
    ``FRLIB_SEC_FULL=1``; and the test carries no ``sec_full`` mark, since a skipped compile
    test fails the cython_fr job.  The grid's SEC table, with its vintages, goes beside the
    build :data:`C4_CHUNK` rows at a time, modelx sweeps every point fully, and the compiled
    model must agree at every argument modelx caches, identically on x86-64 and to 1e-12
    relative elsewhere, with every raise and every ``Data`` array
    (``fr_sec_support.compiled_mismatches``).
    """
    build, inputs = sec_build(SEC), spliced[1].Data.input_dir()
    table = pd.read_csv(inputs / TABLE, index_col="point_id")
    held, paths = (pd.read_csv(inputs / file) for file in (VINTAGES, PATHS))
    assert len(table) > len(_committed()), len(table)
    found = []
    for start in range(0, len(table), C4_CHUNK):
        rows = table.iloc[start:start + C4_CHUNK]
        case = compiled_case(build, tmp_path / f"chunk{start}", model_points=rows, edits={
            VINTAGES: held[held["point_id"].isin(rows.index)], PATHS: paths,
            LAPSE: _stepping_lapse})
        found += [f"rows {start} on: {line}" for line in compiled_mismatches(
            build, case, refs={**SPLICED_REFS, **S_DEPLETION}, also=_euro_c4_also)]
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_inside_a_policy_year(sec_build,
                                                                                tmp_path):
    """C4 on contracts valued 1, 6 and 11 months into their policy year: compiled, every
    cell is modelx's.

    No row the generator writes is valued there, S holding a contract in force whole years,
    so on every other comparison a contract's anniversary falls on the close of a financial
    year, and a policy year is one less or more than a financial year throughout.  These are
    the rows of :func:`test_a_point_valued_inside_its_policy_year`, whose two years step
    apart, on surrender rates that step every policy year.
    """
    build = sec_build(SEC)
    rows, vintages = _mid_year_rows([(p, m) for p in MID_YEAR for m in MTHS_IN])
    assert set(rows["duration_mth"] % 12) == set(MTHS_IN)
    folder = compiled_case(build, tmp_path / "mid_year", model_points=rows, edits={
        VINTAGES: vintages, LAPSE: _stepping_lapse})
    found = compiled_mismatches(build, folder, also=_euro_c4_also)
    assert not found, _mismatch_lines(found)


# The contracts the frame and the tables carry furthest, as _with_rows takes them: one in
# force 29 years, which turns 120, omega_age, a year on; one on the garantie brute in force
# fifty and a half, past it from the valuation date; one issued at the horizon's edge, 120
# months on, which turns 120 as the frame closes; and the youngest the contract admits.
OLDEST = {
    31: (("twin", 1, 0), {"issue_age": 90, "duration_mth": 348}, {}),
    32: (("twin", 10, 0), {"issue_age": 80, "duration_mth": 606}, {}),
    33: (("future", 9, -24), {"issue_age": 90, "duration_mth": -120}, {}),
    34: (("twin", 9, 0), {"issue_age": 18}, {}),
}


def _rows_of(added):
    """The rows ``added`` makes (:func:`_with_rows`) and their vintages, without the
    committed ones."""
    table, held = _with_rows(added)
    return table.loc[list(added)], held[held["point_id"].isin(added)]


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_at_the_longest_frame(sec_build,
                                                                                tmp_path):
    """C4 where the caches end: the longest frame and the oldest ages, every cell compiled.

    The contracts of :data:`OLDEST`, over the shipped frame, ``proj_years_max`` years, read
    every cache as far as ``spec_sec.py`` sizes it for, which is asserted on modelx's own
    caches first: the month to the size's last, 481, the one after the frame closes; the
    financial year to its last, 40; the month of the year to 11; the vintage's age to 9; and
    a code to the inner width's last, 7; and nothing below 0.  And the first three are read
    at the mortality table's last age, past which the rates are read at ``omega_age``, from
    the valuation date, from a year on and from the frame's close.  modelx sweeps every row
    fully, and the compiled model must agree everywhere.  A cache one too small for the
    contract raises ``IndexError`` compiled where modelx reads on, and fails here, though
    the spec check passes it, which holds the caches to the spec and not the spec to the
    contract.
    """
    build = sec_build(SEC)
    rows, held = _rows_of(OLDEST)
    folder = compiled_case(build, tmp_path / "oldest", model_points=rows,
                           edits={VINTAGES: held})
    model, reach = mx.read_model(folder, name=_name("oldest")), {}
    try:
        turned = []
        for key in point_keys(model):
            p = projection(model, key)
            full_sweep(p)
            _euro_c4_also(p)
            assert p.proj_len() == 12 * p.proj_years_max == FRAME
            turned.append(next((t for t in range(p.t_entry(), FRAME + 1)
                                if p.duration_mth(t) // 12 + p.issue_age() == p.omega_age),
                               None))
            for cells in p.cells.values():
                for args in _cached_args(cells):
                    for axis, arg in zip(cells.parameters, args):
                        axis = "code" if axis in ("timing", "kind") else axis
                        reach.setdefault(axis, set()).add(arg)
        assert turned == [12, None, FRAME, None] and _point(model, 32).age(0) > 120, turned
    finally:
        _close(model)
    ends = {axis: _sizes()[axis] - 1 for axis in ("t", "y", "k", "a")}
    assert {axis: max(args) for axis, args in reach.items()} == {
        **ends, "code": _inner_width() - 1}
    assert min(map(min, reach.values())) >= 0
    found = compiled_mismatches(build, folder, also=_euro_c4_also)
    assert not found, _mismatch_lines(found)


# Contracts on which a bound decides, as _with_rows takes them, beside the References that
# make the two rates' caps meet: one of 110, its mortality rate past 1; one on the low path
# with a guaranteed rate of 2 %; one charged 35 % a year on a path that earns nothing, whose
# withdrawals leave less than its charge; and one whose account runs out while its PPB still
# owes a release.  And what must hold in modelx of one or another of them, in some month or
# year: each bound's own value, and an amount of a euro or more, no rounding of one.
BOUND_REFS = {"mort_be_factor": 1.25, "lapse_dyn_a": 60.0}


def _bound_rows():
    """Those contracts, labelled from 31, and their vintages."""
    return _rows_of({
        31: (("twin", 1, 0), {"issue_age": 100, "duration_mth": 120}, {}),
        32: (("twin", 7, 0), {"tmg_rate": 0.02}, {}),
        33: (("derived", 1, 96), {
            **_DRAWN_ONLY, "fee_rate": 0.35, "wd_pp": 12000.0, "av_pp_init": 13000.0,
            "guar_floor_pp_init": 13000.0}, _ALL_8),
        34: RUN_OUT["a release"][31]})


def _some_month(p, holds):
    return any(holds(t) for t in range(p.t_entry(), p.proj_len()))


def _some_year(p, holds):
    return any(holds(y) for y in range(p.y_entry(), p.proj_len() // 12))


BOUND = {
    "the mortality rate at 1": lambda p: _some_month(p, lambda t: p.mort_rate(t) == 1.0),
    "the surrender rate at lapse_cap": lambda p: _some_month(
        p, lambda t: p.lapse_rate(t) == p.lapse_cap),
    "the taux servi at the guaranteed one": lambda p: _some_year(
        p, lambda y: p.pm_avg_pp(y) > 1.0
        and p.ts_raw(y) < p.ts_net(y) == p.ts_guar(y) == p.tmg_rate() - p.fee_rate()),
    "the charge at what the account holds": lambda p: _some_year(
        p, lambda y: p.pm_avg_pp(y) > 1.0 and not p.is_gross()
        and p.ts_net(y) == p.ts_guar(y) > p.tmg_rate() - p.fee_rate()),
    "an exit's charge at the same": lambda p: _some_month(
        p, lambda t: 1.0 < p.fee_exit_pp(t) == p.av_pp(t + 1)),
    "a withdrawal at the balance": lambda p: _some_year(
        p, lambda y: 1.0 < p.withdrawals_pp(y) < p.wd_prog_pp()),
    "the levy": lambda p: _some_year(p, lambda y: p.soc_levy_pp(y) > 1.0),
    "no levy on a year that takes": lambda p: _some_year(
        p, lambda y: p.int_credited_pp(y) < -1.0 and p.soc_levy_pp(y) == 0.0),
    "an emptied account": lambda p: _some_year(
        p, lambda y: p.pm_avg_pp(y) <= p.depletion_threshold),
    "its PPB's release credited to nobody": lambda p: _some_year(
        p, lambda y: p.pb_unalloc_pp(y) > 1.0),
}


@pytest.mark.cython
def test_the_compiled_model_computes_what_modelx_computes_where_a_bound_decides(sec_build,
                                                                                tmp_path):
    """C4 where a ``min`` or a ``max`` returns its bound: compiled, every cell is modelx's.

    The contracts of :func:`_bound_rows`: each bound of :data:`BOUND` must decide in some
    month or year of one or another of them in modelx, which is asserted first, the two
    caps, the guaranteed rate the insurer tops up, the charge an account cannot bear whole,
    on the year and on an exit, the withdrawal that takes all there is, the levy, which a
    year that takes from the account does not pay, and the account emptied, whose PPB may
    still owe a release.  Then modelx sweeps them fully, and the compiled model must agree
    at every argument modelx caches, identically on x86-64 and to 1e-12 relative elsewhere.
    """
    build = sec_build(SEC)
    rows, held = _bound_rows()
    folder = compiled_case(build, tmp_path / "bound", model_points=rows, edits={
        VINTAGES: held, PATHS: _extreme_paths})
    model = _set_refs(mx.read_model(folder, name=_name("bound_rows")), BOUND_REFS)
    try:
        points = [projection(model, key) for key in point_keys(model)]
        unmet = [what for what, holds in BOUND.items() if not any(map(holds, points))]
        assert not unmet, unmet
    finally:
        _close(model)
    found = compiled_mismatches(build, folder, refs=BOUND_REFS, also=_euro_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_model_stands_on_modelx_s_side_of_the_threshold(sec_build, tmp_path):
    """C4 with ``depletion_threshold`` at a contract's own base, and one float either side.

    A base at or below the threshold is credited nothing, and the next float above it in
    full, so the two engines must read the comparison alike: held in registers wider than a
    double, a base computed there would stand above the double it is equal to.  On the two
    contracts of
    :func:`test_a_base_at_the_threshold_is_credited_nothing_and_a_float_over_it_in_full`,
    each alone, the threshold is set to the base of the first year and to the floats next to
    it: modelx credits the year at the float below, and nothing at the base and at the float
    above, which is asserted first; and the compiled model must agree everywhere.
    """
    build, found = sec_build(SEC), []
    for tag, added in (("new business", {31: (("twin", 9, 0), {}, {})}),
                       ("a guaranteed rate", {101: EXTREMES[101]})):
        rows, held = _rows_of(added)
        folder = compiled_case(build, tmp_path / tag.replace(" ", "_"), model_points=rows,
                               edits={VINTAGES: held})
        model = mx.read_model(folder, name=_name("threshold"))
        try:
            base = projection(model, point_keys(model)[0]).pm_avg_pp(0)
            for threshold, credited in ((math.nextafter(base, 0.0), True), (base, False),
                                        (math.nextafter(base, math.inf), False)):
                _set_refs(model, {"depletion_threshold": threshold})
                p = projection(model, point_keys(model)[0])
                assert (p.ts_raw(0) != 0.0, p.pm_avg_pp(0)) == (credited, base), threshold
                found += [f"{tag}, threshold {threshold!r}: {line}"
                          for line in compiled_mismatches(
                              build, folder, refs={"depletion_threshold": threshold},
                              also=_euro_c4_also)]
        finally:
            _close(model)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
@pytest.mark.filterwarnings("ignore:overflow encountered:RuntimeWarning")
def test_the_compiled_model_computes_what_modelx_computes_past_the_largest_float(sec_build,
                                                                                 tmp_path):
    """C4 on contracts of a cent to a thousand billion, and where an amount is not finite.

    The contracts of :data:`EXTREMES` and :data:`OVERFLOWING`, and S point 1's twin with the
    columns of each case of :data:`NOT_FINITE` that sets no Reference: an account, a fund or
    a flow past the largest float, and the NaN one infinity less another gives.  What a NaN
    or an infinity does from there on is a matter of which operand each comparison, ``min``
    and ``max`` returns, and of a sum's last test, in C as in Python: the checks that fail
    fail in both, ``net_cf`` refuses the same months in the same words, and every other
    value is the same infinity, or a NaN in both.  numpy warns of the yearly sums that
    overflow, as they are meant to.
    """
    build, past = sec_build(SEC), {}
    for label, (_, columns, refs, *_) in enumerate(NOT_FINITE, start=121):
        if not refs:
            floor = {"guar_floor_pp_init": columns["av_pp_init"]} if (
                "av_pp_init" in columns) else {}
            past[label] = (("twin", 1, 0), {**columns, **floor}, {})
    assert len(past) > 1
    rows, held = _rows_of({**EXTREMES, **OVERFLOWING, **past})
    folder = compiled_case(build, tmp_path / "any_size", model_points=rows, edits={
        VINTAGES: held, PATHS: _extreme_paths})
    found = compiled_mismatches(build, folder, also=_euro_c4_also)
    assert not found, _mismatch_lines(found)


# The model point table's columns that hold whole numbers, which a spreadsheet may save as
# floats: the months, the age, the year the withdrawals start, the number of vintages a PPB
# is split in and the flag of an avance.  And the keys of the assumption tables and of the
# vintages.
FLOAT_COLUMNS = ("duration_mth", "issue_age", "ppb_vintages_init", "wd_start_year",
                 "avance_on")


def _as_floats(*columns):
    return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})


FLOAT_KEYS = {MORT: _as_floats("age"), LAPSE: _as_floats("policy_duration"),
              PATHS: _as_floats("y"), VINTAGES: _as_floats("point_id", "age")}


@pytest.mark.cython
def test_the_compiled_model_reads_keys_written_as_floats_as_modelx_does(sec_build,
                                                                         tmp_path):
    """C4 on keys written as floats: the compiled model reads 55.0 as 55, as modelx does.

    The committed table with its labels written ``1.0`` to ``21.0`` and its whole numbers as
    floats (:data:`FLOAT_COLUMNS`), and the keys of the three assumption tables and of the
    vintages as floats (:data:`FLOAT_KEYS`).  ``Data`` reads each by value, so first, in
    seconds, modelx's ``Data`` on the floats is held to its ``Data`` on the same rows as
    written: every array of the same dtype and values, and every check of the same type, so
    that a key read as a float fails here, naming its cell, and not in the compiled sweep.
    Then modelx sweeps every point, and the compiled model must agree everywhere, every
    ``Data`` array included, in dtype and shape.
    """
    build, rows = sec_build(SEC), _committed()
    as_written = mx.read_model(_sec_inputs(tmp_path / "ints", rows, {
        file: lambda table: table for file in FLOAT_KEYS}), name=_name("ints"))
    floats = _as_floats(*FLOAT_COLUMNS)(rows)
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
    found = compiled_mismatches(build, folder, also=_euro_c4_also)
    assert not found, _mismatch_lines(found)


@pytest.mark.cython
def test_the_compiled_arrays_are_held_from_their_first_key(sec_build, tmp_path):
    """Compiled, the arrays of ages and years asked directly on the two tables moved whole
    by ``2**40`` are modelx's, the shipped tables' arrays, and each first and last key the
    shipped one moved, where an array padded from 0 would raise ``MemoryError``
    (:func:`test_each_array_of_ages_and_years_is_held_from_its_first`): all read in a child,
    each space's class from an extension module.  Modelx's are read from the shipped model
    read afresh, no point swept, and closed.  And the first point's ``proj_len`` and
    ``result_cf`` on the moved tables, asked in the same child, are modelx's, read from the
    moved tables afresh and closed: the refusal of a path that opens so late, in modelx's
    words.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "moved", edits=MOVED)
    keys = ("mort_age_first", "mort_age_last", "fin_rate_first", "fin_rate_last")
    arrays = ("mort_table_array", "r_fin_array", "ref_rate_array")
    got = run_compiled(folder.parent, build.package.name,
                       {"refs": {}, "calls": {0: [("proj_len", ()), ("result_cf", ())]},
                        "data": [*keys, *arrays]})
    assert got["exit"] == 0, got["stderr"]
    assert all(got["compiled"].values()), got["compiled"]
    assert all(did == "ok" for did, _ in got["data"].values()), got["data"]
    model = mx.read_model(model_path(SEC), name=_name("shipped_keys"))
    try:
        for name in keys:
            np.testing.assert_array_equal(
                got["data"][name][1], np.add(model.Data.cells[name](), MOVED_KEYS))
        for name in arrays:
            np.testing.assert_array_equal(got["data"][name][1], model.Data.cells[name]())
    finally:
        _close(model)
    moved = mx.read_model(folder, name=_name("moved_keys"))
    try:
        p = moved.Projection[0]             # Data refuses the table point_keys would ask
        want = [_did(p.proj_len), _did(p.result_cf)]
    finally:
        _close(moved)
    assert {did for did, _ in want} == {"raised"}, want
    assert all("the path of scenario_id must be open" in text for _, text in want), want
    assert got["values"][0] == want, got["values"]


@pytest.mark.cython
def test_the_compiled_model_returns_each_label_as_modelx_does(sec_build, tmp_path):
    """The labels, compiled, are modelx's: the text of each one's column, whatever it holds.

    The four labels are reporting cells, which no projection cell calls, so C4's sweep
    compares them only as cells without parameters, on tables where each column is text.
    Three refuse what is not one of their column's codes, as ``Data`` does, and compile to
    ``str``; the policy's name, which ``Data`` does not read, may be a number or a blank,
    and is declared a Python object (spec_sec.py).  So each is called on every point of the
    committed table, of each of :data:`LABELLED`'s, and of the committed table without the
    column ``Data`` does not ask for, whose label raises ``KeyError`` there, in modelx and
    compiled (``fr_sec_support.label_mismatches``), and must be the same value of the same
    kind, or the same raise, in both; that modelx's is ``Euro_FR_S``'s own is
    :func:`test_each_label_is_s_value_of_its_column_on_any_table_data_accepts`'s and
    :func:`test_a_column_a_label_alone_reads_is_not_asked_for`'s.
    """
    build, committed = sec_build(SEC), _committed()
    cases = {"committed": committed,
             "unlabelled": committed.drop(columns=list(LABEL_COLUMNS)),
             **{case: committed.assign(policy_id=named)
                for case, named in LABELLED.items()}}
    for case, table in cases.items():
        folder = compiled_case(build, tmp_path / case.replace(" ", "_"), model_points=table)
        want, found = label_mismatches(build, folder, LABELS)
        assert not found, (case, found)
        said = {(label, *outcome) for point in want.values()
                for label, outcome in point.items()}
        assert {(label, text) for label, did, text in said if did == "raised"} == {
            (label, f"KeyError: '{label}'") for label in LABEL_COLUMNS
            if label not in table}, case
        assert {type(value) for _, did, value in said if did == "ok"} == {str}, case


# The compiled refusals' child: one process, which imports the compiled package once and
# runs each case on a fresh instance of the model, whose Data reads the case's own copies
# of the five files by absolute path.  Each case's model is collected once it is done, with
# what its points hold.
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
for refs, calls, data in cases:
    model = getattr(module, "_c_" + module.mx_model._name)()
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
CASE_FILES = {ref: file for file, (ref, *_) in ASKED_FIRST.items()}

# The int References the compiled model holds as C long long s, and so the values of them
# the refusal test cannot set compiled: one that is not whole is truncated as it is set,
# 5.5 to 5, and a NaN, an infinity or a number past the C type cannot be set at all, which
# raises as it is set.  The Projection and Data docstrings and model-sec.md say to set each
# whole; the refusal test holds what the compiled model does with each such value (UNHELD),
# and compares every other case.
INT_REFERENCES = ("issue_age_min", "proj_years_max", "Data.future_horizon_mth")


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
             (-1, "proj_len", ()), (-1, "net_cf", (24,)), (20, "point_id", ()),
             (20, "proj_len", ()), (20, "net_cf", (24,))]

# Calls past the caches spec_sec.py sizes, which raise IndexError in the compiled model
# alone, as (call, arguments, what modelx does), on the extract's first point, the anchor
# cell: a month either side of the t cache; a timing and a kind past the inner width; a
# year either side of the y cache; the ratchet's residual in the year the frame closes into,
# which reads the ledger twelve months on; the two residuals and the exit charge of the last
# month the t cache holds, which read the month after it; a month of the year past its
# twelve; and a vintage past the ledger's ages, or of an age below 0.  modelx answers a
# month or a year off the frame with zero, computes the clock and the two weights that stand
# on neither, answers an age the ledger does not hold with zero, and refuses a code it does
# not take and an age no contract brings.  None is a number a projection reads.
COMPILED_ONLY = [
    ("net_cf", (482,), ("ok", 0.0)), ("net_cf", (-1,), ("ok", 0.0)),
    ("duration_mth", (482,), ("ok", 542)), ("duration_mth", (-1,), ("ok", 59)),
    ("pols_if_at", (0, 8), ("raised", "ValueError: invalid timing")),
    ("pols_if_at", (0, -1), ("raised", "ValueError: invalid timing")),
    ("pols_if_at", (482, 0), ("ok", 0.0)),
    ("claims", (0, 8), ("raised", "ValueError: invalid kind")),
    ("ts_net", (41,), ("ok", 0.0)), ("ts_net", (-1,), ("ok", 0.0)),
    ("inflation_factor", (41,), None), ("inflation_factor", (-1,), None),
    ("check_cliquet_resid", (YEARS,), None),
    ("check_av_roll_fwd_resid", (481,), ("ok", 0.0)),
    ("check_pols_roll_fwd_resid", (481,), ("ok", 0.0)),
    ("fee_exit_pp", (481,), ("ok", 0.0)),
    ("prem_wt_mth", (12,), None), ("prem_wt_mth", (-1,), None),
    ("ppb_vintage_pp", (0, 10), ("ok", 0.0)), ("ppb_vintage_pp", (0, -1), ("ok", 0.0)),
    ("ppb_vintage_pp", (41, 1), ("ok", 0.0)),
    ("ppb_vintage_release_pp", (0, 10), ("ok", 0.0)),
    ("ppb_vintage_pp_init", (10,), (
        "raised", f"ValueError: point_id {EXTRACT_LABELS[0]}: a contract brings PPB "
                  f"vintages 1 to 8 financial years old, not 10")),
]

# Calls with a number that is not whole, which the compiled model cuts to a whole one,
# toward 0, as it is passed, each beside the call it makes of it, as (position, cell,
# arguments): a month, a year and a vintage's age, on which modelx raises IndexError where
# it reads an array by one, answers for no month, or computes the clock and the weight
# between two; a timing and a kind, which it refuses; and a position, on which it raises
# IndexError.
CUT = [((0, "net_cf", (1.5,)), (0, "net_cf", (1,))),
       ((0, "net_cf", (-0.5,)), (0, "net_cf", (0,))),
       ((0, "av_pp", (0.5,)), (0, "av_pp", (0,))),
       ((0, "ts_net", (0.5,)), (0, "ts_net", (0,))),
       ((0, "duration_mth", (1.5,)), (0, "duration_mth", (1,))),
       ((0, "inflation_factor", (1.5,)), (0, "inflation_factor", (1,))),
       ((0, "ppb_vintage_pp", (0, 1.5)), (0, "ppb_vintage_pp", (0, 1))),
       ((0, "pols_if_at", (0, 0.5)), (0, "pols_if_at", (0, 0))),
       ((0, "claims", (0, 1.5)), (0, "claims", (0, 1))),
       ((1.5, "point_id", ()), (1, "point_id", ()))]


def _extract(edit=None, vintages=None):
    """The committed table as an extract labels its rows (:data:`EXTRACT_LABELS`) and its
    vintages under those labels, each changed first, by the committed labels, by the edit
    given for it: ``(table, vintages)``."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    table = _committed() if edit is None else edit(_committed())
    held = _vintages() if vintages is None else vintages(_vintages())
    if "point_id" in held:
        held = held.assign(point_id=[relabel.get(p, p) for p in held["point_id"]])
    return table.rename(index=relabel), held


def _refusal_cases():
    """Every refusal the compiled model must make as modelx does, as (case, the table and
    its vintages, the other files' edits, the References, [(position, cell, arguments)], the
    Data cells to read).

    Each table is an extract, labelled otherwise than by position (:func:`_extract`), so
    that a refusal naming a point by ``idx + 1`` names another.  A position, not a label,
    since a table ``Data`` refuses has no keys to give: each is the row's place in the table
    written, ``Projection``'s ``idx``, which the test indexes ``Projection`` by in modelx
    too.  A case that sets an int Reference to a value the compiled model cannot hold as set
    is left out (:func:`_held_compiled`), and held by itself instead (:data:`UNHELD`).
    """
    committed, whole, cases = _committed(), _extract(), []

    def at(point):
        return list(committed.index).index(point)

    in_force, future = (at(_label(committed, *row)) for row in (_AT_60, ("future", 9, -24)))
    for case, edit, _ in MALFORMED:
        cases.append((case, _extract(edit), {}, {}, [(0, "result_cf", ())],
                      ("model_point_table",)))
    for case, edit, _ in MALFORMED_VINTAGES:
        cases.append((case, _extract(vintages=edit), {}, {}, [(0, "result_cf", ())],
                      ("ppb_vintages",)))
    for case, file, edit, cell, _ in UNREADABLE:
        cases.append((case, whole, {file: edit}, {}, [(0, "result_cf", ())], (cell,)))
    for case, refs, point, message, report in DOMAINS:
        if not _held_compiled(refs) or message is None and report in (None, FRAME_ALONE):
            continue
        calls = [(at(point), "result_cf", ())]
        if message is not None:
            calls += [(idx, "result_pols", ()) for idx in (in_force, future)]
        cases.append((case, whole, {}, refs, calls, ()))
    for case, edit, refs, point, *_ in NOT_PROJECTED:
        cases.append((case, _extract(edit), {}, refs, [
            (at(point), cell, ()) for cell in ("result_cf", "proj_len", "check_cliquet")],
            ()))
    for case, edit in (
            ("a mortality table of men alone", lambda t: t[t["sex"] == "M"]),
            ("one whose women stop at 110", lambda t: t[(t["sex"] == "M")
                                                        | (t["age"] <= 110)]),
            ("one whose ages are past 2**40", MOVED[MORT])):
        cases.append((case, whole, {MORT: edit}, {}, [
            (at(10), "result_cf", ()), (at(10), "proj_len", ())], ()))
    for case, columns, refs, month, *_ in NOT_FINITE:
        cases.append((case, _extract(_run_past(columns)), {}, refs, [
            (0, "net_cf", (month,)), (0, "result_cf", ()), (0, "result_cf_annual", ())],
            ()))
    cases.append(("a power past the largest float", whole, {}, PAST_INFLATION, [
        (0, "inflation_factor", (31,)), (0, "result_cf", ())], ()))
    cases.append(("a vintage no contract brings", whole, {}, {}, [
        (idx, "ppb_vintage_pp_init", (a,)) for idx in (0, at(9)) for a in (0, 9)], ()))
    numbers = _references("Projection")
    cases.append(("a code no cell takes", whole, {}, {}, [
        (in_force, cell, (0, code)) for cell, names in CODED.items()
        for code in range(_inner_width()) if code not in {numbers[n] for n in names}], ()))
    for horizon, kind in HORIZONS:
        refs = {"Data.future_horizon_mth": horizon}
        if kind is not None and _held_compiled(refs):
            cases.append((f"future_horizon_mth at {horizon!r}", whole, {}, refs,
                          [(future, "result_cf", ())], ("model_point_table",)))
    return cases


def _asked_alone():
    """Values the model returns where a report would refuse the point, asked without it, as
    (case, the table and its vintages, the References, [(position, cell, arguments)]): the
    power from a base that is not a finite number, from which Python's raises nothing and
    C's gives the same; the outflow of each month ``net_cf`` refuses (:data:`NOT_FINITE`),
    an infinity or a NaN; and the frame under the largest horizon ``Data`` takes, and under
    the largest bound."""
    whole = _extract()
    return [
        *[(f"expense_inflation at {value!r}", whole, {"expense_inflation": value},
           [(0, "inflation_factor", (31,))]) for value in (math.inf, -math.inf, math.nan)],
        *[(case, _extract(_run_past(columns)), refs, [(0, "liability_cf", (month,))])
          for case, columns, refs, month, *_ in NOT_FINITE],
        *[(f"the largest {ref}", whole, {ref: int(WHOLE) - 1},
           [(0, "proj_len", ()), (0, "net_cf", (0,))])
          for ref in ("Data.future_horizon_mth", "proj_years_max")]]


class _Refusing:
    """One modelx model that runs refusal cases, each on files of its own.

    Reading the model costs more than most cases compute, so the cases share one read: each
    writes its inputs into a directory of its own (:meth:`files`), and the model's five file
    References are pointed at them by absolute path, which clears ``Data``, with the case's
    own References set beside them and set back after.  So a refusal names a file by that
    path, as the compiled model given the same path does.
    """

    def __init__(self, root):
        self.root, self.written = pathlib.Path(root), {}
        self.model = mx.read_model(_sec_inputs(self.root / "base", _committed()),
                                   name=_name("refusing"))

    def files(self, table, held, edits):
        """The five files of a case, ``{"Data.<Reference>": absolute path}``, written once
        for the cases that share them."""
        key = (table.to_csv(), held.to_csv(), repr(edits))
        if key not in self.written:
            folder = _sec_inputs(self.root / f"case{len(self.written):03d}", table,
                                 {VINTAGES: held, **edits}).parent
            self.written[key] = {f"Data.{ref}": str((folder / file).resolve())
                                 for ref, file in CASE_FILES.items()}
        return self.written[key]

    def _value(self, ref):
        space, _, name = ref.rpartition(".")
        return getattr(self.model.Data if space else self.model.Projection, name)

    def run(self, files, refs, calls, data=()):
        """What modelx makes of ``calls`` and ``data`` on ``files``, with ``refs`` set:
        ``([outcome of each call], [outcome of each Data cell])``."""
        for ref, path in files.items():
            if self._value(ref) != path:
                _set_reference(self.model, ref, path)
        kept = {ref: self._value(ref) for ref in refs}
        try:
            for ref, value in refs.items():
                _set_reference(self.model, ref, value)
            return ([_did(lambda: self.model.Projection[idx].cells[cell](*args))
                     for idx, cell, args in calls],
                    [_did(self.model.Data.cells[name]) for name in data])
        finally:
            for ref, value in kept.items():
                _set_reference(self.model, ref, value)
            for key in list(self.model.Projection.itemspaces):
                _release(self.model, key)

    def close(self):
        _close(self.model)


@pytest.fixture
def refusing(tmp_path):
    """A model that runs refusal cases in modelx (:class:`_Refusing`)."""
    model = _Refusing(tmp_path / "refusing")
    yield model
    model.close()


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


def test_every_refusal_naming_a_point_names_its_label_on_an_extract(refusing):
    """Every refusal of a projection naming its point names its label, in modelx, on an
    extract whose labels are no row's position plus one.

    The compiled refusal test runs :func:`_refusal_cases` on such an extract, but holds the
    compiled model to modelx alone, both running this source, and the tests of each refusal
    of the frame and the readers read the committed table, whose labels are its positions
    plus one.  So a refusal that named its point by ``idx + 1``, the position ``Projection``
    is keyed by, and not by :func:`point_id`, would pass both.  Here modelx runs every case
    of :func:`_refusal_cases` that reads no ``Data`` cell, ``Data``'s refusals being held to
    their labels by T5's tables, relabelled as the extract is (:func:`malformed_extract`),
    and by the vintages' own test.  Every refusal that names the point it projects,
    ``point_id 108: ...``, names that row's label, and no other; and every message of
    ``Projection``'s source that names one is met, read from that source (:func:`_naming`),
    so that none is held by none.
    """
    assert not set(range(1, len(_committed()) + 1)) & set(EXTRACT_LABELS)
    named = []
    for case, (table, held), edits, refs, calls, cells in _refusal_cases():
        if cells:
            continue
        said, _ = refusing.run(refusing.files(table, held, edits), refs, calls)
        named += [(case, table.index[idx], text) for (idx, *_), (did, text) in zip(
            calls, said) if did == "raised" and NAMED.search(text)]
    apart = [(case, label, text) for case, label, text in named
             if NAMED.findall(text) != [str(label)]
             or not text.startswith(f"ValueError: point_id {label}: ")]
    assert not apart, apart[:10]
    naming = _naming()
    unmet = [words for words, pattern in naming.items()
             if not any(re.fullmatch(pattern, text) for *_, text in named)]
    assert len(naming) >= 20 and not unmet, (len(naming), unmet)


# The int References set as the compiled model cannot hold them, as (Reference, value, what
# the compiled model does as it is set): each at NaN and at either infinity, which modelx
# refuses by name on every point and a C long long cannot hold, so that each raises as it is
# set, before anything computes; each at the float on either side of 5, which modelx refuses
# by name and the compiled model truncates toward 0 as it is set; and each bound past the C
# type, which raises too, held by its type alone, its words naming the C type the platform
# reads it through.  The refusal test holds it to every value of an int Reference its cases
# leave out, and to no other.
_NOT_AN_INT = ("raised", "ValueError: cannot convert float NaN to integer")
_NO_INT = ("raised", "OverflowError: cannot convert float infinity to integer")
_PAST_C = ("raised", "OverflowError")
UNHELD = [
    *[(ref, value, _NOT_AN_INT if math.isnan(value) else _NO_INT)
      for ref in INT_REFERENCES for value in (math.nan, math.inf, -math.inf)],
    *[(ref, value, ("ok", cut)) for ref in INT_REFERENCES
      for value, cut in ((BELOW_5, 4), (ABOVE_5, 5))],
    *[(ref, 1e300, _PAST_C) for ref in INT_REFERENCES[:2]],
]

# Two References set as modelx takes them and the compiled model does not, as those above
# are: numpy's single, in which modelx computes, held as a double; and a path, which modelx
# reads, no text, so that it raises as it is set, its words naming the platform's class.
SET_OTHERWISE = [
    ("mort_be_factor", np.float32(0.8), ("ok", float(np.float32(0.8)))),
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


def _child(*args, timeout):
    """A child of this interpreter, its output text in UTF-8, whatever the console's code
    page: the finished process, which must exit 0."""
    done = subprocess.run([sys.executable, "-P", *map(str, args)], capture_output=True,
                          encoding="utf-8", errors="replace", timeout=timeout,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr[-4000:]
    return done


@pytest.mark.cython
def test_the_compiled_model_refuses_what_modelx_refuses(sec_build, refusing, tmp_path):
    """Compiled, the model refuses what modelx refuses, with modelx's error and message.

    An error raised in a cell typed ``long long`` or ``double`` propagates out of the
    compiled model as out of modelx.  So, each on its own inputs and References
    (:func:`_refusal_cases`), on an extract labelled otherwise than by position: every case
    of :data:`MALFORMED` and of :data:`MALFORMED_VINTAGES`, by a projection and by the
    ``Data`` reader that checks the file; every case of :data:`UNREADABLE`, by a projection
    and by the ``Data`` cell that checks the table; every value of :data:`DOMAINS` that is
    refused, by the reports of a twin, a point in force and one issued later, or that a
    later rule refuses; every case of :data:`NOT_PROJECTED`, by a report, by a check and by
    ``proj_len``; a sex the mortality table lacks, one it does not rate at ``omega_age``,
    and both where its ages are past ``2**40``; a cash flow that is not a finite number
    (:data:`NOT_FINITE`), by ``net_cf`` and by the two reports of the cash flows; a vintage
    of an age no contract brings; a code no cell takes, every one inside the caches' width;
    and ``Data``'s ``future_horizon_mth`` below a future point, and off its own domain
    (:data:`HORIZONS`), by a projection and by the ``Data`` cell that reads it, a ``Data``
    Reference set as a ``Projection`` one is.

    And the power of :data:`PAST_INFLATION` past the largest float: compiled, the cell calls
    Python's own power where C's gives an infinity, so that it raises the platform's
    ``OverflowError`` as modelx does, where it would carry an infinity on.  And, beside
    them, the values of :func:`_asked_alone`, which neither refuses: that power from a base
    that is not a finite number, and the outflow of each month ``net_cf`` refuses.

    And the refusals that are the compiled model's alone (:data:`COMPILED_ONLY`), each a
    call past a cache, raising ``IndexError`` compiled, beside what modelx does.  And
    ``Projection``'s ``idx`` at the table's edges (:data:`IDX_EDGES`): one past the last row
    raises ``IndexError`` in both engines, compared by its type, the words being each
    engine's own, and ``-1`` is the last row in both, its every outcome the last row's and
    modelx's, which a build without bounds checks, or without Python's negative indices,
    would part from.

    And the int References of :data:`UNHELD`, set as the compiled model cannot hold them:
    NaN, the infinities and a number past the C type, on which it raises as each is set, and
    one that is not whole, which it truncates, as the Projection and ``Data`` docstrings
    say: every value of an int Reference the cases above leave out, and no other.

    And what ``model-sec.md`` says of the two other ways the engines part: each call of
    :data:`CUT`, whose argument is not whole, is compiled the call of the whole number it is
    cut to, which modelx's is not; and the References of :data:`SET_OTHERWISE`, which modelx
    takes, are held as a double, or raise as they are set.

    The compiled model runs every case in one child, each on a fresh instance of the model
    (:data:`REFUSALS_CHILD`), and modelx on one read of it (:class:`_Refusing`), both given
    the case's own copies of the five files by absolute path, so that each names the same
    file in the same words.
    """
    build = sec_build(SEC)
    whole, refusals = _extract(), _refusal_cases()
    assert len(whole[0]) == IDX_EDGES[0][0]
    cases = [("refused", *case) for case in refusals]
    cases += [("asked alone", case, inputs, {}, refs, calls, ())
              for case, inputs, refs, calls in _asked_alone()]
    cases.append(("compiled only", "past the caches", whole, {}, {},
                  [(0, cell, args) for cell, args, _ in COMPILED_ONLY], ()))
    cases.append(("the edges", IDX_CASE, whole, {}, {}, IDX_EDGES, ()))
    cases.append(("cut", "a number that is not whole", whole, {}, {},
                  [call for pair in CUT for call in pair], ()))
    jobs, wants = [], []
    for _, case, (table, held), edits, refs, calls, data in cases:
        files = refusing.files(table, held, edits)
        wants.append(refusing.run(files, refs, calls, data))
        jobs.append(({**files, **refs}, calls, data))
    compiled_case(build, tmp_path / "base")
    job, result = tmp_path / "cases.pickle", tmp_path / "results.pickle"
    job.write_bytes(pickle.dumps(jobs))
    child = tmp_path / "refusals_child.py"
    child.write_text(REFUSALS_CHILD, encoding="utf-8")
    _child(child, tmp_path / "base", build.package.name, job, result, timeout=900)
    got = pickle.loads(result.read_bytes())
    found, held, edges = [], dict.fromkeys(("refused", "asked alone"), 0), {}
    only = iter(COMPILED_ONLY)
    for (kind, case, *_, calls, data), (want, want_data), (have, read) in zip(
            cases, wants, got, strict=True):
        outcomes = [(f"{case}: idx {idx}: {cell}{args}", mine, theirs)
                    for (idx, cell, args), mine, theirs in zip(calls, want, have,
                                                               strict=True)]
        outcomes += [(f"{case}: Data.{name}", mine, theirs)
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
            if calls[i][0] == len(whole[0]):
                if not (error == (mine[0], str(mine[1]).split(":")[0])
                        == ("raised", "IndexError")):
                    found.append(f"{where}: compiled {theirs}, modelx {mine}, not "
                                 f"IndexError")
            elif theirs != mine:
                found.append(f"{where}: compiled {theirs}, modelx {mine}")
    last = len(whole[0]) - 1
    for (idx, cell, args), outcomes in edges.items():
        if idx == -1 and outcomes != edges[last, cell, args]:
            found.append(f"{IDX_CASE}: {cell}{args} at idx -1 is {outcomes}, at the last "
                         f"row {edges[last, cell, args]}")
    assert edges[-1, "point_id", ()][0] == ("ok", EXTRACT_LABELS[-1]), edges
    assert not found, "\n".join(found[:40])
    assert held["refused"] == sum(len(calls) + len(data) for *_, calls, data in refusals)
    assert held["asked alone"] == sum(len(calls) for *_, calls in _asked_alone())
    unheld = {(ref, repr(value))
              for refs in (*(refs for _, refs, *_ in DOMAINS),
                           *(refs for _, _, refs, *_ in NOT_PROJECTED),
                           *({"Data.future_horizon_mth": h} for h, _ in HORIZONS))
              for ref, value in refs.items() if not _held_compiled({ref: value})}
    assert unheld == {(ref, repr(value)) for ref, value, _ in UNHELD}, unheld


@pytest.mark.cython
def test_the_compiled_model_holds_a_reference_as_its_c_type(sec_build, tmp_path):
    """A Reference set as the compiled model cannot hold it raises as it is set, is
    truncated or is held as a double, as the pages say, and modelx takes the last two.

    Each of :data:`UNHELD` and of :data:`SET_OTHERWISE` is set in a child, and what the
    compiled model then holds, or raises, must be what is written beside it: an error by its
    type, and by its words too where they are Python's own.  modelx computes the mortality
    rate in numpy's single, which is asserted, where the compiled model, holding the same
    number as a double, computes in double; and reads a table named by a path.
    """
    build = sec_build(SEC)
    compiled_case(build, tmp_path / "base")
    model = mx.read_model(model_path(SEC), name=_name("set_otherwise"))
    try:
        for ref, value, _ in SET_OTHERWISE:
            _set_reference(model, ref, value)
        p, data = projection(model, point_keys(model)[0]), model.Data
        rate = data.mort_table_array()[p.sex_code(),
                                       p.age(0) - data.mort_age_first()[p.sex_code()]]
        assert _did(lambda: p.net_cf(0))[0] == "ok"
        assert float(p.mort_rate(0)) != float(rate) * float(SET_OTHERWISE[0][1])
    finally:
        _close(model)
    sets = [*UNHELD, *SET_OTHERWISE]
    done = _child("-c", UNHELD_CHILD, tmp_path / "base", build.package.name,
                  pickle.dumps([(ref, value) for ref, value, _ in sets]).hex(), timeout=300)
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
# others bracket what the calls need, and the test reports the smallest that ran.  Windows
# reserves a stack in whole steps of 64 KiB, so that of two sizes in one step the need is
# the step's.
STACK_KIB = (64, 128, 192, 256, 384, 512, 768, 1024, 2048)

# How long the stack test waits for each child, in seconds: one runs in a few seconds, more
# under load.  A bracketing size may kill its child on a stack overflow by design, and
# where the overflow hangs instead, as Windows Error Reporting could, the wait ends sooner
# than for the runs asserted, and the size is recorded as timed out.
BRACKET_TIMEOUT, ASSERTED_TIMEOUT = 120, 300

# The calls the stack test makes on each row of COLD_ROWS: every chain's head, and the two
# the export runs deepest, which stand on the count's chain at the frame's close: the net
# cash flow there, and the claims' total.
STACK_HEADS = (("net_cf", None, FRAME), ("claims", "ALL", FRAME),
               *((cell, timing, at) for cell, timing, at, _ in CHAIN_HEADS))


def _head_rows():
    """Each row of :data:`COLD_ROWS` (:func:`_cold_rows`), copied once for each of
    :data:`STACK_HEADS` under a label of its own, so that each head runs cold on an
    ItemSpace of its own.  Returns ``(rows, vintages, heads)``, each head ``(label, cell,
    its timing or kind or None, the month or year, the row's t_entry())``."""
    rows, held = _cold_rows()
    copies, vintages, heads, top = [], [], [], 100
    for label, entry in COLD_ROWS.items():
        for cell, code, at in STACK_HEADS:
            top += 1
            copies.append(rows.loc[[label]].set_axis([top]).rename_axis("point_id"))
            vintages.append(held[held["point_id"] == label].assign(point_id=top))
            heads.append((top, cell, code, at, entry))
    return pd.concat(copies), pd.concat(vintages), heads


@pytest.mark.cython
def test_the_longest_frame_runs_cold_on_a_one_megabyte_stack(sec_build, tmp_path):
    """The deepest calls the contract allows run compiled on a 1 MiB stack (F7).

    On the rows of :func:`_head_rows`: the anchor cell on the `garantie nette`, the drawdown
    on the `garantie brute`, both in force at the valuation date, and new business issued at
    the horizon's edge, 120 months on.  Each of :data:`STACK_HEADS` is called cold on a row
    of its own, so that it runs its chain one cell a month from the end of the frame back to
    ``t_entry()``, 480 months, and at most :data:`CHAIN_OVERHEAD` cells more in modelx on a
    model just read (:func:`test_every_chain_runs_one_cell_a_month_from_a_cold_start`): the
    count's, and over it the net cash flow of the frame's close and the claims' total, which
    the export runs deepest; the account's, the floor's, the two ledgers' and the exit
    charge's base; and the PPB's, one cell a year.  Compiled each runs on the C stack, which
    the interpreter's recursion limit does not count.  1 MiB is the stack MSVC gives an
    executable's main thread unless the executable asks for more: a host that embeds Python,
    where python.exe itself asks for 2,000,000 bytes.  A thread whose stack is reserved at
    1 MiB stands in for it on every platform (``fr_sec_support.run_compiled``), and in one
    each call runs cold and returns modelx's number, identically on x86-64
    (``fr_sec_support.exact_here``) and to 1e-12 elsewhere.  A stack too small kills the
    child, and the test fails naming the stack.  The thread's stack is read back too, from
    Windows or from glibc, and must be at most 1 MiB and a page: a stand-in larger than
    asked for would stand for nothing.  And the calls run again on the child's main thread,
    which is what ``run_sec.py --cython`` runs on.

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
    rows, held, heads = _head_rows()
    folder = compiled_case(build, tmp_path / "longest", model_points=rows,
                           edits={VINTAGES: held})
    model, calls, want = mx.read_model(folder, name=_name("longest")), {}, {}
    try:
        for label, cell, code, at, entry in heads:
            key = _key(model, label)
            proj = projection(model, key)
            assert (proj.proj_len(), proj.t_entry()) == (FRAME, entry), label
            args = (at,) if code is None else (at, _code(proj, code))
            calls[key] = [(cell, args)]
            want[key] = proj.cells[cell](*args)
            _release(model, key)
    finally:
        _close(model)
    assert len(want) == len(COLD_ROWS) * len(STACK_HEADS)
    job = {"refs": {}, "calls": calls}

    def child(timeout, **where):
        """The job's child, or a stand-in for one that timed out."""
        try:
            return run_compiled(folder.parent, build.package.name, job, timeout=timeout,
                                **where)
        except subprocess.TimeoutExpired:
            return {"exit": f"none, timed out after {timeout} s", "stderr": ""}

    runs = {f"a {kib} KiB thread": child(ASSERTED_TIMEOUT if kib == 1024
                                         else BRACKET_TIMEOUT, stack_kib=kib)
            for kib in STACK_KIB}
    runs["the main thread"] = child(ASSERTED_TIMEOUT, main_thread=True)
    exits = {where: got["exit"] for where, got in runs.items()}
    ran = [kib for kib in STACK_KIB if exits[f"a {kib} KiB thread"] == 0]
    late = [kib for kib in STACK_KIB
            if str(exits[f"a {kib} KiB thread"]).startswith("none")]
    record = (f"the compiled cold chains over the longest frame ran on a thread of "
              f"{ran or 'no size'} KiB and not of "
              f"{[kib for kib in STACK_KIB if kib not in ran]} KiB"
              f"{f', timed out at {late} KiB' if late else ''}; on the main thread "
              f"{'they ran' if exits['the main thread'] == 0 else 'they failed'}")
    warnings.warn(record, UserWarning)
    for where in ("a 1024 KiB thread", "the main thread"):
        got = runs[where]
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
# expenses(12), before expense_inflation is set to 0 and after.
STALE_CHILD = """\
import json, sys
sys.path.insert(0, sys.argv[1])
model = __import__(sys.argv[2]).mx_model
p = model.Projection
early = p[12]
values = [p.expenses(12), early.expenses(12)]
p.expense_inflation = 0.0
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
    imported.  This holds the compiled model to what they say, on ``expense_inflation``,
    which moves ``expenses(12)`` on every point: the base ``Projection``, the anchor cell's
    twin at ``idx`` 0, the anchor cell in force 120 months, made before, and in force 156,
    made after, so that a modelx-cython that began to clear caches would be seen here, and
    the advice changed with it.  A compiled value meets modelx's as C4 holds it
    (:func:`_as_modelx`), and one the compiled model kept, its own value of before,
    identically.
    """
    build = sec_build(SEC)
    folder = compiled_case(build, tmp_path / "stale")
    child = tmp_path / "stale_child.py"
    child.write_text(STALE_CHILD, encoding="utf-8")
    done = _child(child, folder.parent, build.package.name, timeout=300)
    base, early, base_after, early_after, late = json.loads(done.stdout.splitlines()[-1])
    model = mx.read_model(folder, name=_name("stale"))
    try:
        p = model.Projection
        before = (p.expenses(12), projection(model, 12).expenses(12))
        p.expense_inflation = 0.0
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
    modelx's: point 13's description, the anchor cell in force 120 months, with the state it
    brings, its first twelve rows, its crediting statement and its counts; point 20's,
    issued twelve months on; and the block's lines for each point, its first twelve rows and
    its first twelve financial years.

    The same output is what a runner that ignored ``--build`` and ran modelx would print,
    so the runner is also given a directory that holds no build, and must refuse it,
    saying so, rather than print anything.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    for args in (("13",), ("20",), ("--block",)):
        expected = _run_sec(runner, *args)
        assert _run_sec(runner, *args, "--cython", "--build", str(build.out)) == expected
    empty = tmp_path / "no_build"
    empty.mkdir()
    done = _run_sec(runner, "13", "--build", str(empty), check=False)
    stderr = done.stderr.decode(errors="replace")
    assert done.returncode != 0 and done.stdout == b"", stderr
    assert f"holds no build of {SEC} for this interpreter" in stderr, stderr


@pytest.mark.cython
def test_the_page_gives_a_compiled_itemspace_its_size(sec_build):
    """``model-sec.md`` states the bytes a compiled ``Projection`` ItemSpace takes, the
    type's basic size, which MSVC and gcc make alike on a 64-bit machine."""
    build = sec_build(SEC)
    done = _child("-c", "import sys; sys.path.insert(0, sys.argv[1]); print(type("
                  "__import__(sys.argv[2]).mx_model.Projection[0]).__basicsize__)",
                  build.out, build.package.name, timeout=300)
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    size = f"{int(done.stdout.split()[-1]):,} bytes, the type's basic size, "
    assert page.count(f"\n{size}") == 1, size


@pytest.mark.cython
def test_the_compiled_block_run_collects_each_point_in_both_passes(sec_build, tmp_path):
    """Compiled, ``run_sec.py --block`` holds one point's caches at a time.

    What :func:`test_the_block_run_collects_each_point_it_releases_in_both_passes` holds in
    modelx, on the session's build and the committed points: a collection after each point
    in each of the two passes, and no ItemSpace alive after any.
    """
    build = sec_build(SEC)
    runner = model_path(SEC).parent / "run_sec.py"
    assert _released(tmp_path, runner, "--build", str(build.out)) == [
        [0] * len(_committed())] * 2
