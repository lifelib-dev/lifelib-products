"""In-force tests for ADE_FR_SEC: the splice, future business, counts, regeneration.

``ADE_FR_SEC`` is ``ADE_FR_S`` taught to run in force at a valuation date
(FRLIB-SEC-PLAN.md §6.2, after USLIB-SEC-PLAN.md's Phase 1 and uklib's).  It runs on three
clocks: ``t`` counts months from the valuation date, the same month for every model point;
``duration_mth(t)`` counts the months the contract has been in force,
``duration_mth_init() + t``; and ``z`` counts a claim's monthly payments, the cohort index
the exits from ITT read.  The loan has a time point of its own, ``crd(k)``, the instalments
paid since adhesion, which a month reads off the policy clock.  A model point may be a
contract already in force at the valuation date, in any month of its policy year, one issued
at it, or one to be issued after it, as in ``basiclife/BasicTerm_SE``.  A contract in force
opens with its count, the lives in health, in ITT and in IPT together, and with the share of
it in each: in health, in IPT payment, and in ITT payment at each claim duration, read from
a sparse companion, ``inforce_cohorts_sec.csv``.  Each is measured at one instant, before
month 0's own event.  The loan brings no balance: it is a closed form of its terms.

The worked example is not restated here.  On a point issued at the valuation date the clocks
coincide and the model is ``ADE_FR_S``: ``test_model_conventions_fr.py`` asserts it cell by
cell on the twins of S's ten points of new business (T1), and this module on the same ten,
bit for bit, so every golden of ``test_assurance_emprunteur_fr.py`` on them holds on this
model with no number copied.  S opens its other two points in claim at the valuation date
and starts every clock there.  Their twins, whose clocks run from an adhesion whole years
before it, are splice cases, compared with S cell by cell under a level lapse table.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds the
rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, its claims by duration among it, continues S's projection from ``d``
  on, in every cell of S's, the vector of claims included, and in its two reports.  The
  months straddle the product's events: the first claim and the first IPT, the
  anniversaries, at which the lapse rate steps and the premium on the capital owed is struck
  again, the month the vector fills, the ends of the PTIA and of the ITT/IPT cover, where
  month 0's own event returns the claims to health, and the loan's last two months.
  What ships neutral is on: a market premium of half, on which the lapse bound binds in some
  years and not in others, a selection load, and an admission below 1.  Five variants of S's
  points, in a copy of S's table, add a point that stands for two and a half policies,
  covers that end a year apart, past the last age a table rates, claims paid for a year at
  most, an age below the first rated, and an IPT paid as a capital beside a quotité and an
  indemnity, on a loan and a cap that end inside a year.  The comparison itself is held: it
  sees an error that an absolute floor would pass, its floors on four residuals pass
  rounding alone, and it leaves out no cell that agrees.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no age or policy year read there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; and each chain, called cold, runs one cell a month back to
  ``t_entry()``, at the contract's longest loan.
* T4, the count algebra: the count rolls forward through the states and the exits,
  ``result_pols`` holds the cells it names, multiplying ``policy_count`` by 2.5 with every
  assumption that ships neutral on multiplies every flow and every counted cell by 2.5, the
  claims at each duration among them, and moves no per-policy value, a point restated a
  month on continues its own flows, and the checks, whose tolerances scale with the count,
  close on ten million policies.
* T5, validation: each malformed row of the table and of the claims is refused as it is
  read, naming its point or its line, on an extract's labels too; each assumption table,
  malformed or holding a value that is not a number in its range, is refused before a value
  of it is read, naming its lines, whichever cell of ``Data`` is asked first; the future
  horizon is a Reference that bounds future business; a point the contract does not admit,
  one whose loan outlives its death cover or has ended and any point under a Reference off
  its domain, an infinity in single precision among them, are refused by the frame.  Each
  rule is asked just past what it accepts.  The edges of the interface, of each table's
  rules and of each bound are accepted, and so is every state ``ADE_FR_S`` reaches, on each
  set of inputs on which those states differ, as an extract carries it, each share to six
  decimals and the claims that round to none left out, and, in the full grid, exactly.
* T6, regeneration: the committed ``model_point_table_sec.csv`` and
  ``inforce_cohorts_sec.csv`` are what the generator makes of ``ADE_FR_S`` and its table as
  they stand.
* Then the product's own facts: the three clocks on the shipped points; the committed rows
  continuing their S points; the present values from the valuation date; each opening share
  read rather than recomputed, and the product written out month by month in this module,
  with every assumption changed at the valuation date in turn, which the model must agree
  with (FRLIB-SEC-PLAN.md H3, K14); expense inflation on the valuation clock; the premium on
  the capital owed, struck on the contract's own anniversaries and on its own scale; every
  claim's return to health as its cover ends; a loan at a rate of 0, or near it, against
  exact arithmetic; the caps, the premium gap's floor and the lapse bound, and a NaN that
  reaches one; an extract of admitted claims; the checks, which hold each residual to the
  tolerance they state, and fail where a number they read is not one, where their tolerance
  is infinite and where what they guard is broken; the values off the books; the block; an
  in-force extract, and a table without the column a label alone reads; the runner, what
  stops it, and a block it needs no claims for; what the source's computed cells may hold;
  the docstrings; the shared input tables; the columns and the rewritten cells the page
  names, and, in the full grid, the values and the shares it states; and what the default
  grid reaches.
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen at the end of this module before its C step changes anything
  (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``fr_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on, and 0 for the twin of an S claim in payment, which S
opens at the valuation date.

**The core grid and the full one** (FRLIB-SEC-PLAN.md V6).  T2 and T3 over every S point at
every month they name, 328 cases, run by default on a core of 42, chosen so that between
them they reach every branch, every opening share and both sides of every ``min`` and
``max`` the full grid reaches, which ``test_the_core_grid_reaches_every_branch`` asserts.
The other cases, the rules test's scan of their rows, the three tests of the page's numbers,
and the longer form of the tests that name the variable carry the ``sec_full`` marker or run
on more, and are skipped, with the reason shown, or left out, unless ``FRLIB_SEC_FULL=1`` is
set.  They are never dropped: one leg of the CI matrix sets it, and
``FRLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/frlib/tests/test_assurance_emprunteur_fr_sec.py`` runs them alone.  Each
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
``"EC"`` it will, and the string at stage ``"E"``; every comparison with S passes
``fr_sec_support.codes``, ``{}`` at stage ``"E"``.
"""
import ast
import dataclasses
import decimal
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

SEC, TWIN = "ADE_FR_SEC", "ADE_FR_S"
TABLE, COHORTS = "model_point_table_sec.csv", "inforce_cohorts_sec.csv"
SPEC = SEC_SPECS[SEC]

# S's twelve points: the worked example's anchor cell, a borrower of 52 with 200,000 over
# 240 months at 3 %, his premium struck on the capital borrowed (1); the same with the
# premium on the capital owed (2), with a quotité of 60 % (3), on an indemnity of 55 % of
# the instalment (4), and with an IPT paid as the capital owed, once (5); a borrower of 34
# over 300 months, on the shortest franchise (6); one of 45 on the premium struck on the
# capital owed, on the longest (7); one of 58 whose PTIA and ITT/IPT covers end at 65 (8);
# the anchor cell with its borrower in ITT, eighteen months paid (9), and in IPT (10); a
# borrower of 62 over 84 months (11); and one of 40 on the capital owed and an indemnity
# (12).  Points 9 and 10 restart every clock at the valuation date, so their twins adhered
# whole years before it, two and one; the other ten are new business.
S_POINTS = tuple(range(1, 13))
NEW_BUSINESS = (*range(1, 9), 11, 12)
IN_CLAIM = (9, 10)

# T2's months (FRLIB-SEC-PLAN.md §6.2).  On every point issued at S's valuation date: 1 and
# 2, the first cohort of claims, and the first month an IPT is reached in; 11, 12 and 13,
# about the first anniversary, where the lapse rate steps from 4 % to 12 %, the age by a
# year, the premium on the capital owed is struck again and a claim enters its second year;
# 24 and 25; 35, 36 and 37, where the cohorts fill; 59, 60 and 61; and 66, mid-year.  Then
# each point's own (_splice_mths): the month its PTIA and its ITT/IPT covers end and those
# beside it, and its last two.  The claims S opens at its valuation date have months of
# their own: 5 to 7; 16 to 18, about the last payment the cap leaves the one in ITT; and the
# months about the cover's end and the last two.
SPLICE_MTHS = (1, 2, 11, 12, 13, 24, 25, 35, 36, 37, 59, 60, 61, 66)
CLAIM_MTHS = (1, 5, 6, 7, 12, 16, 17, 18, 36, 60)

# T3's: issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; more than one and more than two years after
# the valuation date, where the months before issue read policy years below 0 and policy
# month -12 is an anniversary to Python's remainder; and at the horizon's edge.
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((12, 13), (8, 25), (2, 120))

# Five more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed so as to reach what S's own points cannot:
#
# 13, S point 1 standing for two and a half policies: a count apart from the shares it is
#   split into, which S's points, each one policy, hold together with it;
# 14, S point 8 from 64, over 276 months, its ITT/IPT cover ending at 66 and its PTIA cover
#   at 67: the two gates a year apart, and ages past the last each table rates;
# 15, S point 7 with a franchise of 30 days, claims paid for a year at most and an IPT paid
#   as the capital owed: a vector of twelve cohorts;
# 16, S point 6 from 28, on the premium struck on the capital owed: ages below the first
#   each table rates;
# 17, S point 5, whose IPT is the capital owed, on a quotité of 60 % and an indemnity of
#   55 % of the instalment, over 250 months, its PTIA cover ending at 66, two years before
#   its ITT/IPT cover, and claims paid for 25 months at most: an IPT's capital, which the
#   quotité scales and the indemnity does not; the covers' ends the other way round; a loan
#   that ends inside a policy year; and a cap a month into a claim year, where the step to
#   it and the step from it are of two years' rates.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    13: (1, {"policy_id": "ADE-FR-9013", "pols_if_init": 2.5}),
    14: (8, {"policy_id": "ADE-FR-9014", "entry_age": 64, "loan_term_months": 276,
             "itt_ipt_end_age": 66, "ptia_end_age": 67, "deces_end_age": 90}),
    15: (7, {"policy_id": "ADE-FR-9015", "franchise_days": 30, "itt_max_days": 365,
             "ipt_benefit_basis": "crd"}),
    16: (6, {"policy_id": "ADE-FR-9016", "entry_age": 28,
             "premium_basis": "capital_restant_du"}),
    17: (5, {"policy_id": "ADE-FR-9017", "quotite": 0.6, "indemnity_basis": "indemnitaire",
             "income_loss_ratio": 0.55, "itt_max_days": 761, "loan_term_months": 250,
             "ptia_end_age": 66, "itt_ipt_end_age": 68}),
}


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


# The months of each S point and variant from its adhesion to the end of its loan.
TERM = {p: int(n) for p, n in _s_table_with_variants()["loan_term_months"].items()}


def _splice_mths(point_id, row):
    """The S months ``point_id`` is restated at: :data:`SPLICE_MTHS`, or
    :data:`CLAIM_MTHS`, and its own."""
    n = TERM[point_id]
    months = {*(CLAIM_MTHS if point_id in IN_CLAIM else SPLICE_MTHS), n - 2, n - 1}
    for end in ("ptia_end_age", "itt_ipt_end_age"):
        gate = 12 * int(row[end] - row["entry_age"])
        months |= {gate - 1, gate, gate + 1}
    return sorted(m for m in months if 0 < m < n)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each of
# its months, and the twins of S's two claims, in force already.  T3's cases, as (S point,
# k).
SPLICES = (tuple(("twin", p, 0) for p in IN_CLAIM)
           + tuple(("derived", p, d) for p, row in _s_table_with_variants().iterrows()
                   for d in _splice_mths(p, row)))
FUTURES = (tuple((p, k) for p in NEW_BUSINESS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with FRLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("twin", 9, 0): "a claim in ITT, eighteen months paid, on S's restarted clocks",
    ("twin", 10, 0): "a claim in IPT, on S's restarted clocks",
    ("derived", 1, 1): "the first cohort of claims, before an IPT can be reached",
    ("derived", 1, 2): "the first month an IPT is reached in",
    ("derived", 1, 12): "the first anniversary at t = 0: the lapse rate and the age step",
    ("derived", 1, 35): "the cohorts one short of full",
    ("derived", 1, 36): "the cohorts full for the first time, the last at the cap",
    ("derived", 1, 66): "mid-year, every state in use",
    ("derived", 1, 215): "the last month of the ITT/IPT and PTIA covers",
    ("derived", 1, 216): "the transfer at the covers' end, month 0's own event",
    ("derived", 1, 217): "a month past it, every life healthy",
    ("derived", 1, 239): "the last month of the loan",
    ("derived", 2, 60): "the premium on the capital owed, struck again at t = 0",
    ("derived", 2, 66): "the same mid-year, struck before the valuation date",
    ("derived", 3, 25): "a quotité of 60 %",
    ("derived", 4, 37): "an indemnity of 55 % of the instalment",
    ("derived", 5, 66): "an IPT paid as the capital owed, with claims in ITT payment",
    ("derived", 5, 216): "the same on the transfer: the ITT claims alone return",
    ("derived", 6, 24): "a borrower of 34 over 300 months, on the shortest franchise",
    ("derived", 7, 13): "the longest franchise, the premium on the capital owed",
    ("derived", 8, 84): "the transfer at 65",
    ("derived", 8, 85): "a month past it",
    ("derived", 9, 6): "the claim in ITT half a year on, new ones behind it",
    ("derived", 9, 17): "its last payment, the cap reached at the month's end",
    ("derived", 9, 18): "a month past it: a part in IPT, the rest back in health",
    ("derived", 10, 36): "the claim in IPT beside new ones",
    ("derived", 11, 59): "a borrower of 62 over 84 months, his covers to the end",
    ("derived", 12, 61): "an indemnity and the premium on the capital owed, together",
    ("derived", 13, 13): "two and a half policies, a count apart from its shares",
    ("derived", 14, 24): "the transfer while the PTIA cover runs on",
    ("derived", 14, 36): "the PTIA cover's end, a year later",
    ("derived", 14, 274): "the last two months, at an age past the last rated",
    ("derived", 15, 11): "claims paid for a year at most, the vector one short of full",
    ("derived", 15, 13): "the same, full, and an IPT paid as a capital",
    ("derived", 16, 12): "an age below the first rated, on the capital owed",
    ("derived", 17, 25): "claims paid for 25 months at most, the vector full; an IPT paid "
                         "as a capital beside a quotité and an indemnity; the PTIA cover "
                         "ending first; and a loan of 20 years and 10 months",
}
CORE_FUTURES = {
    (1, 1): "issued a month off the valuation anniversaries",
    (1, 12): "issued on them, a year on",
    (5, 1): "an IPT paid as the capital owed",
    (12, 13): "more than a year on, the premium on the capital owed",
    (8, 25): "more than two years on, its covers ending inside the frame",
    (13, 1): "two and a half policies issued later",
}

SEC_FULL = os.environ.get("FRLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "FRLIB_SEC_FULL=1 (FRLIB-SEC-PLAN.md V6)"))

# The committed points T4 projects by default, as (row_kind, S point, source_mth), where the
# full grid takes them all (_t4_points): the shortest loan, issued now; the anchor cell with
# every state in use; an IPT paid as the capital owed; S's two claims, the one a month
# before its cap's; the borrower of 58 on the very anniversary his ITT/IPT cover ends; and
# the contract issued later, on the capital owed and an indemnity.
T4_POINTS = (("twin", 11, 0), ("derived", 1, 60), ("derived", 5, 42), ("derived", 9, 16),
             ("derived", 10, 12), ("derived", 8, 84), ("future", 12, -13))


# What the splice sets in both models, S and SEC alike, before either evaluates anything.
# Expense inflation is the one input ADE reads on the valuation clock (D7): S inflates by
# the policy year and SEC by the years since the valuation date, so at the shipped 1.8 % the
# expenses of a point opened at d differ by 1.018^(d // 12), by design, and at 0 both
# factors are 1.  The clock itself is then asserted on its own, at the shipped rate.  The
# next three ship neutral, and each hides a formula from any comparison:
#   market_prem_ratio, at 1 of which the premium is the market's and no lapse is driven by a
#     gap: at a half the uplift meets lapse_rate_max in policy years 2 to 5 and stays below
#     it in the first and from the sixth on;
#   selection_load, 0, and claim_admission, 1.
# The last two part a pair of References that ship equal, ipt_share_at_cap from
# lapse_rate_max and ipt_mort_factor from lapse_beta, which a formula that read the one for
# the other would pass.  The identity does not depend on the values, only on both models
# having the same ones.
SPLICED_REFS = {"inflation_rate": 0.0, "market_prem_ratio": 0.5, "selection_load": 0.15,
                "claim_admission": 0.9, "ipt_share_at_cap": 0.4, "ipt_mort_factor": 2.6}

# The same at the shipped inflation, for T4: every assumption that ships neutral, on.
SWITCHED_ON = {ref: value for ref, value in SPLICED_REFS.items() if ref != "inflation_rate"}

# The lapse table S's two claims are compared on.  Their recovered lives lapse in S at a
# policy year counted from the valuation date, where S restarts it, and here at the one the
# contract is in, two years or one more; on a table that rates every year alike the two are
# one rate.  0.07 is the shipped table's last.
FLAT_LAPSE = {"lapse_table.csv": lambda t: t.assign(lapse_rate=0.07)}

# The S cells T2 and T3 do not compare, each with why.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {
    # a generated row's own name
    "policy_id",
    # the frame, which counts from the valuation date here and from adhesion on S:
    # frame_mismatches asserts what it must get right, that both end at the same instant
    "proj_len",
    # the exits since the valuation date here and since S's own: _exits_apart holds their
    # increments
    "pols_exit_cum",
    # the discount factor and the present values it makes, each from its model's own
    # valuation date (D7): test_the_present_values_run_on_the_valuation_clock
    "disc_factor", "pv_premiums", "pv_claims", "pv_expenses", "pv_outgo"}

# What else differs on a row of one of S's claims, whose clocks S restarts at the valuation
# date and whose twin adhered 12n months before it: the issue age, the loan's term, the
# capital borrowed, the interest over the whole of it, the premium's rate on that capital,
# and the policy clock.  _clocks_apart holds each to S's.  The loan's balance is compared
# with the others, at S's time point and 12n more.
RESTARTED = frozenset({"age_at_entry", "loan_term_months", "capital_initial",
                       "loan_interest_total", "premium_rate_annual", "duration",
                       "duration_mth", "policy_year"})

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1.8 %, the only places an in-force row departs from
# S.
INFLATED = ("expenses", "liability_cf", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", *INFLATED, "result_cf"})

# The residuals whose exact value is 0 and whose computed value is rounding about it, each
# with the floor a comparison with S holds it at, on a projection: a tenth of what its check
# tolerates, at which a residual that parts from S's by more is seen while the check still
# passes.  The largest parting the full grid measures is more than ten times below each.
# Every other cell is compared at no floor, the fifth residual among them, which is a plain
# 0 on a point in force and past its cover's end alike.
FLOORS = {
    "check_crd_resid": lambda p: 1e-10 * max(p.capital_initial(), 1.0),
    "check_states_resid": lambda p: 1e-11 * max(p.policy_count(), 1.0),
    "check_pols_roll_fwd_resid": lambda p: 1e-11 * max(p.policy_count(), 1.0),
    "check_benefit_split_resid": lambda p: (
        1e-11 * max(p.benefit_itt_pp(), 1.0) * max(p.policy_count(), 1.0))}

# Those of a count, whose checks scale their tolerances with it.
COUNT_RESIDUALS = ("check_states_resid", "check_pols_roll_fwd_resid",
                   "check_benefit_split_resid")

# The reads keyed by a policy year or an attained age, none of which may be evaluated at a
# month before issue (R1, D4).  The annual rates are columns of result_states, as in
# ADE_FR_S, so the report evaluates them in every month of the frame, and before issue each
# is 0.0 without a read (OUTSIDE_COVER).
KEYED_READS = ("age", "duration", "policy_year")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a share,
# a rate, a factor, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_states_init", "pols_new_biz", "pols_if",
    "pols_if_at", "pols_healthy", "pols_death_healthy", "pols_ptia", "pols_lapse",
    "pols_itt_inception", "pols_healthy_stay", "pols_healthy_close", "itt_cohorts_raw",
    "itt_cohorts", "pols_itt_dur", "pols_itt", "pols_itt_transfer", "pols_itt_recovery",
    "pols_itt_to_ipt", "pols_itt_death", "pols_itt_stay", "pols_itt_cap",
    "pols_cap_to_ipt", "pols_cap_return", "pols_itt_close", "pols_ipt_raw", "pols_ipt",
    "pols_ipt_transfer", "pols_ipt_entry", "pols_ipt_death", "pols_ipt_stay",
    "pols_ipt_capital", "pols_ipt_close", "pols_exit", "pols_exit_cum", "pols_maturity",
    "premiums", "claims", "expenses", "liability_cf", "net_cf", "pv_premiums", "pv_claims",
    "pv_expenses", "pv_outgo", "check_states_resid", "check_pols_roll_fwd_resid",
    "check_benefit_split_resid", "check_cover_end_resid", "result_cf", "result_states",
    "result_pols"})

# result_pols' columns in its order: the count, the new business within it, the three states
# and what the cover's end returns to health; the movements of the month in the notes'
# processing order, out of health, out of ITT and out of IPT; the capital an IPT pays and
# the maturity; then the premium and the benefit per policy.  Then a month's six exits, and
# the columns of the three reports that no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "pols_healthy", "pols_itt", "pols_ipt",
               "pols_itt_transfer", "pols_ipt_transfer", "pols_death_healthy", "pols_ptia",
               "pols_lapse", "pols_itt_inception", "pols_itt_recovery", "pols_itt_to_ipt",
               "pols_itt_death", "pols_cap_to_ipt", "pols_cap_return", "pols_ipt_death",
               "pols_ipt_capital", "pols_maturity", "prem_pp", "benefit_deces_pp"]
EXITS = ("pols_death_healthy", "pols_ptia", "pols_lapse", "pols_itt_death",
         "pols_ipt_death", "pols_ipt_capital")
PER_POLICY = {"result_cf": ("crd",), "result_pols": ("prem_pp", "benefit_deces_pp"),
              "result_states": ("mort_rate", "lapse_rate", "itt_inception_rate")}

# The three reports, S's two timings with BEF_NB, the one running in force adds, and the
# kinds of claim.
REPORTS = ("result_cf", "result_states", "result_pols")
TIMINGS = ("BEF_NB", "BEF_DECR", "AFT_DECR")
KINDS = ("DEATH", "PTIA", "ITT", "IPT", "LAPSE", "MATURITY")

# The opening state, the two columns of the table and the companion's; and the cells running
# in force adds to ADE_FR_S's, each of which the symbol map must name.
OPENING = ("pols_healthy_init", "pols_itt_dur_init", "pols_ipt_init")
NEW_CELLS = ("policy_count", "duration_mth_init", *OPENING, "pols_states_init", "t_entry",
             "is_active", "loan_annuity", "pols_new_biz", "result_pols")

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
# frames run to 300 months.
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


def _t4_points(table):
    """The ``point_id`` of each committed point T4 projects: those of :data:`T4_POINTS`, and
    with ``FRLIB_SEC_FULL=1`` every one."""
    some = {_label(table, *case) for case in T4_POINTS}
    return [point_id for point_id in table.index if SEC_FULL or point_id in some]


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


def _cohorts():
    """The committed claims in ITT payment as the file holds them, unvalidated."""
    return pd.read_csv(model_path(SEC).parent / COHORTS)


def _sec_inputs(tmp_path, table, cohorts=None, edits=None):
    """A copy of the product directory whose SEC table is ``table``, and whose claims in ITT
    payment are ``cohorts``, the committed ones where ``None``, other inputs changed by
    ``edits``, as :func:`fr_sec_support.temp_inputs` takes them; its SEC folder."""
    edits = dict(edits or {})
    if cohorts is not None:
        edits[COHORTS] = cohorts
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, cohorts_edit=None, edits=None):
    """ADE_FR_SEC read from a copy whose SEC table is ``edit(_committed())`` and whose
    claims in ITT payment are ``cohorts_edit(_cohorts())``."""
    cohorts = None if cohorts_edit is None else cohorts_edit(_cohorts())
    return mx.read_model(_sec_inputs(tmp_path, edit(_committed()), cohorts, edits),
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

    :func:`fr_sec_support.sweep` reaches S's count at neither of its timings, nor its month
    clock, its policy's name, the interest of its loan, what an inception is worth, the
    months an annuity in payment runs, the scale of the premium on the capital owed where
    the premium is struck on the other, nor the claims in payment at one claim duration but
    the last; and a cell S never evaluates is compared nowhere.  Every monthly cell is
    evaluated here over the frame, and the claims at the first two durations, the last and
    the two beside the vector, so the splice and the future comparison see them too.
    """
    sweep(proj)
    n = proj.itt_max_months()
    for cells in proj.cells.values():
        if not cells.parameters:
            cells()
        elif cells.parameters == ("t",):
            for t in range(proj.proj_len()):
                cells(t)
    for t in range(proj.proj_len()):
        proj.claims(t)
        for timing in TIMINGS[1:]:
            proj.pols_if_at(t, timing)
        for z in (0, 1, 2, n, n + 1):
            proj.pols_itt_dur(t, z)
    for z in range(1, n + 1):
        proj.itt_surv(z)
        proj.itt_surv_step(z)


def _run_ahead(s_proj, sec_proj, month):
    """The months by which the row's policy clock runs ahead of S's, S month ``month``
    being its ``t = 0``: 0 on S's new business, and ``12n`` on one of its two claims, whose
    clocks S restarts at the valuation date (the spec's ``_ade_twin_years``)."""
    ahead = (sec_proj.duration_mth_init() - s_proj.duration_mth(max(month, 0))
             - min(month, 0))
    assert ahead >= 0 and ahead % 12 == 0, ahead
    assert (ahead > 0) == (s_proj.status() != "healthy"), (s_proj.status(), ahead)
    return ahead


def _exits_apart(s_proj, sec_proj, month):
    """Where the row's cumulative exits depart from S's increments since S month ``month``.

    ``pols_exit_cum`` restarts at ``t_entry()``, on the count on the books, where S's counts
    from its frame's start: at every month of the row's frame it is S's at ``month + t``
    less S's at ``month``, to 1e-9 relative, 0.0 in both at ``t = 0``, and 0.0 before issue
    on a row issued later.
    """
    found, base = [], s_proj.pols_exit_cum(max(month, 0))
    for t in range(sec_proj.proj_len()):
        got = sec_proj.pols_exit_cum(t)
        want = s_proj.pols_exit_cum(month + t) - base if month + t >= 0 else 0.0
        if not abs(got - want) <= 1e-9 * abs(want):
            found.append(f"pols_exit_cum({t}): SEC {got!r}, S's increment since its month "
                         f"{month} {want!r}")
    return found


def _clocks_apart(s_proj, sec_proj, month):
    """Where a row of one of S's claims departs from S on the cells of :data:`RESTARTED`.

    Its contract adhered ``12n`` months before S's valuation date, so its policy clock runs
    ``12n`` months ahead of S's at every month, its issue age is ``n`` years below, and its
    attained age is S's, which the cell comparison holds.  Its loan has run ``12n``
    instalments more, over a term ``12n`` longer: the balance it owes at S's valuation date
    is the capital S states, and its instalment S's, which that comparison holds too.  Its
    premium is S's: the rate on the capital borrowed is S's rate times S's capital over it.
    """
    ahead, found = _run_ahead(s_proj, sec_proj, month), []

    def held(what, got, want, rtol=0.0):
        if not abs(got - want) <= rtol * abs(want):
            found.append(f"{what}: SEC {got!r}, not {want!r}")

    n = ahead // 12
    held("age_at_entry()", sec_proj.age_at_entry(), s_proj.age_at_entry() - n)
    held("loan_term_months()", sec_proj.loan_term_months(),
         s_proj.loan_term_months() + ahead)
    held("crd(12n)", sec_proj.crd(ahead), s_proj.capital_initial(), 1e-12)
    held("capital_initial() x premium_rate_annual()",
         sec_proj.capital_initial() * sec_proj.premium_rate_annual(),
         s_proj.capital_initial() * s_proj.premium_rate_annual(), 1e-12)
    held("loan_interest_total()", sec_proj.loan_interest_total(),
         sec_proj.loan_term_months() * s_proj.echeance() - sec_proj.capital_initial(),
         1e-12)
    for t in range(sec_proj.proj_len()):
        held(f"duration_mth({t})", sec_proj.duration_mth(t),
             s_proj.duration_mth(month + t) + ahead)
        held(f"duration({t})", sec_proj.duration(t), s_proj.duration(month + t) + n)
        held(f"policy_year({t})", sec_proj.policy_year(t),
             s_proj.policy_year(month + t) + n)
    return found


def _compare(s_proj, sec_proj, month, exempt=frozenset(), inflated=()):
    """Where SEC's row departs from S's point from S month ``month`` on.

    First the two reports S has, ``result_cf`` and ``result_states``, SEC row ``t`` against
    S row ``t + month``, frames ending together, every column but ``inflated``.  Then every
    cell of S's but :data:`SPLICE_EXEMPT` and ``exempt``, at every argument S cached inside
    its frame from ``month`` on, moved onto SEC's clock, S's timing and kind strings mapped
    onto SEC's codes (``fr_sec_support.codes``).  Both to 1e-9 relative with no absolute
    floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11): a floor of 1e-9 passes an error of
    1 % in any value below 1e-7, and a cohort of claims is near it.  The residuals of
    :data:`FLOORS` alone, whose exact value is 0, are held each at its own.  Then the
    cumulative exits, by their increments (:func:`_exits_apart`).

    The loan has a time point of its own, ``crd(k)``, the instalments paid since the loan
    was drawn: on S's new business the row's is S's, and on one of its two claims S's and
    ``12n``.  On those rows the cells of :data:`RESTARTED` are held to S by
    :func:`_clocks_apart`.  Every cell not left out must have been compared somewhere, so
    that one S never evaluated does not pass for one that agrees.  Returns the mismatch
    lines, empty when the row is S's.
    """
    skip, ahead = SPLICE_EXEMPT | exempt, _run_ahead(s_proj, sec_proj, month)
    skip = skip | RESTARTED if ahead else skip
    unread = [name for name, cells in s_proj.cells.items() if name not in skip
              and not any("t" not in cells.parameters
                          or args[cells.parameters.index("t")] >= month
                          for args in _cached_args(cells))]
    assert not unread, f"S cells the row is compared with nowhere: {unread}"

    def moved(name, args):
        return (args[0] + ahead,) if name == "crd" else args

    found = []
    for report in ("result_cf", "result_states"):
        theirs, mine = s_proj.cells[report](), sec_proj.cells[report]()
        found += [f"{report}: {line}" for line in frame_mismatches(
            theirs, mine, t_offset=month, atol=0.0,
            columns=[c for c in theirs.columns if c not in inflated])]
    found += twin_mismatches(s_proj, sec_proj, t_offset=month, exempt=skip | set(FLOORS),
                             arg_map=moved, atol=0.0, codes=codes(sec_proj))
    for name, floor in FLOORS.items():
        found += twin_mismatches(
            s_proj, sec_proj, t_offset=month, exempt=skip | (set(s_proj.cells) - {name}),
            atol=floor(sec_proj), codes=codes(sec_proj))
    found += _exits_apart(s_proj, sec_proj, month)
    return found + (_clocks_apart(s_proj, sec_proj, month) if ahead else [])


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), on the committed model at the shipped
    assumptions.  The shipped 1.8 % expense inflation steps by the policy year in S and by
    the year since the valuation date here (D7), so on a row valued after S's date
    :data:`INFLATED`'s three columns, and :data:`INFLATION_CELLS`, differ by design and are
    left out; the inflation test holds them.  Every other column and cell must agree, to
    1e-9 relative, with no absolute floor but on the residuals.
    """
    if month == 0:
        return _compare(s_proj, sec_proj, month)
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
    """ADE_FR_SEC read in place, as committed, and swept once, cold; what it met.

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
    """ADE_FR_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="module")
def s_model():
    """ADE_FR_S read in place, as committed, its points swept one at a time (_Swept)."""
    swept = _Swept(mx.read_model(model_path(TWIN), name=_name("s")))
    yield swept
    _close(swept.model)


class _Splices:
    """The splice's two pairs of models, S and SEC on the same inputs, each made when first
    asked for and closed at the module's end.

    S is read from a copy of the product directory whose table has the variants appended,
    and SEC on the same assumption tables, on a model point table and claims of its own,
    built by the generator from the registered spec with its rows replaced by the cases this
    run selects, the core or the full grid (:func:`_selected`), out of this S model, so each
    row opens with the state of the very run it is compared with.  :data:`SPLICED_REFS` are
    set in both before either evaluates anything.  No input table moves with ``d``: ADE's
    one valuation-clock input is the ``inflation_rate`` Reference.

    One pair holds S's new business and the variants; the other S's two claims, on
    :data:`FLAT_LAPSE`.  An S point is swept when a case compares a row with it, and held
    until another is asked for (:class:`_Swept`); each SEC row is projected by the case that
    compares it and released once compared (:func:`_settle`).
    """

    def __init__(self, root):
        self.root, self.pairs = root, {}

    def pair(self, s_point):
        """The pair ``s_point`` belongs to: S's points (:class:`_Swept`) and SEC."""
        claims = s_point in IN_CLAIM
        if claims not in self.pairs:
            root, edits = self.root / ("claims" if claims else "main"), (
                FLAT_LAPSE if claims else {})
            s = _set_refs(mx.read_model(
                temp_inputs(root / "s", model_path(TWIN), edits=edits,
                            model_points=_s_table_with_variants()),
                name=_name("s_spliced")), SPLICED_REFS)
            spec = dataclasses.replace(
                SPEC, future=tuple(case for case in _selected(FUTURES, CORE_FUTURES)
                                   if not claims),
                derived=tuple((p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                              if kind == "derived" and (p in IN_CLAIM) == claims))
            table, companions = build_sec_table(spec, s)
            sec = _set_refs(mx.read_model(
                _sec_inputs(root / "sec", table, companions[COHORTS], edits),
                name=_name("sec_spliced")), SPLICED_REFS)
            for key in point_keys(s):
                _release(s, key)
            self.pairs[claims] = _Swept(s), sec
        return self.pairs[claims]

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


def _anniversary(x):
    """Whether row ``x`` is valued on a policy anniversary."""
    return x.duration_mth_init() > 0 and x.duration_mth_init() % 12 == 0


def _mid_year(x):
    return x.duration_mth_init() > 0 and x.duration_mth_init() % 12 != 0


def _claims_held(x):
    """The claim durations at which row ``x`` opens with lives in ITT payment."""
    return [z for z in range(1, x.itt_max_months() + 1) if x.pols_itt_dur_init(z) > 0.0]


def _pivots(table):
    """The first and the last age a table of ``Data`` rates, by ``age`` or (sex, age)."""
    ages = [int(a[-1] if isinstance(a, tuple) else a) for a in table.index]
    return min(ages), max(ages)


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening column in use, apart
# from its issue value and from the one it could be mistaken for, the vector of claims
# filling, full and short, and each cover open and shut.  Later in the frame, every branch
# and both sides of each min and max the full grid reaches: the two premium bases, the two
# indemnities, the two IPT bases, the cap on a claim, the transfer, each gate, each table
# below, between and past the ages it rates, the lapse table's last year and the lapse
# bound.  The other sides, which no row of the grid reaches, are other tests': the gap that
# is 0, on every committed row, where the premium is the market's, and the one its floor
# lifts to 0, where the market's is dearer; the caps on the PTIA, inception and IPT
# mortality rates; and a loan near a rate of 0.
AT_VALUATION = {
    "pols_healthy_init below 1": lambda x: 0.0 < x.pols_healthy_init() < 1.0,
    "nobody in health": lambda x: x.pols_if_init() > 0.0 == x.pols_healthy_init(),
    "a count apart from its shares": lambda x: (
        x.pols_if_init() > 1.0 and 0.0 < x.pols_healthy_init() < 1.0),
    "pols_ipt_init below 1": lambda x: 0.0 < x.pols_ipt_init() < 1.0,
    "every life in IPT": lambda x: x.pols_ipt_init() == 1.0,
    "one claim alone, past its first year": lambda x: (
        len(_claims_held(x)) == 1 and min(_claims_held(x)) > 12),
    "the first cohort, no IPT yet": lambda x: (
        _claims_held(x) == [1] and x.pols_ipt_init() == 0.0),
    "the cohorts filling": lambda x: (
        1 < len(_claims_held(x)) == x.duration_mth_init() < x.itt_max_months()),
    "the cohorts full": lambda x: (
        len(_claims_held(x)) == x.itt_max_months() == 36 <= x.duration_mth_init()),
    "a shorter vector, full": lambda x: len(_claims_held(x)) == x.itt_max_months() < 36,
    "a claim whose last payment is month 0's": lambda x: (
        _claims_held(x)[-1:] == [x.itt_max_months()] and len(_claims_held(x)) < 36),
    "claims in payment beside an IPT paid once": lambda x: (
        x.ipt_benefit_basis() == "crd" and x.pols_itt(0) > 0.0),
    "the transfer as month 0's own event": lambda x: (
        x.pols_itt_transfer(0) > 0.0 and x.pols_ipt_transfer(0) > 0.0),
    "the transfer of ITT claims alone": lambda x: (
        x.pols_itt_transfer(0) > 0.0 == x.pols_ipt_transfer(0)),
    "past the transfer": lambda x: (
        x.pols_if_init() > 0.0 and x.age(0) >= x.itt_ipt_end_age()
        and x.pols_itt_transfer(0) == 0.0 and x.pols_healthy_init() == 1.0),
    "the PTIA cover closed": lambda x: x.age(0) >= x.ptia_end_age(),
    "the PTIA cover open past the ITT/IPT one": lambda x: (
        x.itt_ipt_end_age() <= x.age(0) < x.ptia_end_age()),
    "the premium struck on the capital owed at t = 0": lambda x: (
        _anniversary(x) and x.premium_basis() == "capital_restant_du"),
    "one struck on it before the valuation date": lambda x: (
        _mid_year(x) and x.premium_basis() == "capital_restant_du"
        and x.prem_pp(0) > x.crd(x.duration_mth_init()) * x.quotite() * x.crd_rate(0) / 12.0
        > 0.0),
    "a month of the loan left": lambda x: x.proj_len() == 1,
}
IN_FRAME = {
    "new business": lambda x, t: x.pols_new_biz(t) > 0.0,
    "the premium on the capital borrowed": lambda x, t: (
        x.premium_basis() == "capital_initial" and x.prem_pp(t) > 0.0),
    "the premium on the capital owed struck again inside the frame": lambda x, t: (
        t > x.t_entry() and x.premium_basis() == "capital_restant_du"
        and x.duration_mth(t) % 12 == 0 and x.prem_pp(t) != x.prem_pp(t - 1)),
    "the same held between anniversaries": lambda x, t: (
        t > x.t_entry() and x.premium_basis() == "capital_restant_du"
        and x.duration_mth(t) % 12 != 0 and x.prem_pp(t) == x.prem_pp(t - 1) > 0.0),
    "the whole instalment insured": lambda x, t: (
        x.indemnity_basis() == "forfaitaire" and x.claims(t, "ITT") > 0.0),
    "an indemnity below it": lambda x, t: (
        x.indemnity_ratio() < 1.0 and x.claims(t, "ITT") > 0.0),
    "an IPT paid month by month": lambda x, t: (
        x.ipt_benefit_basis() == "echeance" and x.claims(t, "IPT") > 0.0),
    "an IPT paid as the capital owed": lambda x, t: (
        x.pols_ipt_capital(t) > 0.0 == x.pols_ipt_close(t)),
    "claims stopped at the cap": lambda x, t: (
        x.pols_cap_to_ipt(t) > 0.0 and x.pols_cap_return(t) > 0.0),
    "claims stopped at a shorter cap": lambda x, t: (
        x.itt_max_months() == 12 and x.pols_itt_cap(t) > 0.0),
    "claims stopped at a cap a month into a claim year": lambda x, t: (
        x.itt_max_months() % 12 == 1 and x.pols_itt_cap(t) > 0.0),
    "an IPT's capital beside a quotité and an indemnity below 1": lambda x, t: (
        x.pols_ipt_capital(t) > 0.0 and x.quotite() < 1.0 and x.indemnity_ratio() < 1.0),
    "claims in payment past the PTIA cover's end": lambda x, t: (
        x.pols_itt(t) > 0.0 and x.age(t) >= x.ptia_end_age()),
    "a maturity inside a policy year": lambda x, t: (
        x.pols_maturity(t) > 0.0 and x.loan_term_months() % 12 != 0),
    "a transfer inside the frame": lambda x, t: (
        t > x.t_entry() and x.pols_itt_transfer(t) > 0.0),
    "no claim past the covers' end": lambda x, t: (
        x.is_active(t) and x.age(t) >= x.itt_ipt_end_age() and x.pols_itt(t) == 0.0),
    "a PTIA": lambda x, t: x.pols_ptia(t) > 0.0,
    "no PTIA past its cover": lambda x, t: (
        x.age(t) >= x.ptia_end_age() and x.ptia_rate(t) > 0.0 == x.pols_ptia(t)),
    "a recovery": lambda x, t: x.pols_itt_recovery(t) > 0.0,
    "a death in each state": lambda x, t: (
        x.pols_death_healthy(t) > 0.0 and x.pols_itt_death(t) > 0.0
        and x.pols_ipt_death(t) > 0.0),
    "a maturity from every state": lambda x, t: (
        x.pols_maturity(t) > x.pols_healthy_close(t) > 0.0 and x.pols_ipt_close(t) > 0.0),
    "inside the lapse table": lambda x, t: (
        x.policy_year(t) < x.data.lapse_table().index.max()),
    "past the lapse table's last year": lambda x, t: (
        x.policy_year(t) > x.data.lapse_table().index.max()),
    "a lapse uplift below the bound": lambda x, t: (
        x.lapse_rate_base(t) < x.lapse_rate(t) < x.lapse_rate_max),
    "a lapse rate at the bound": lambda x, t: x.lapse_rate(t) == x.lapse_rate_max,
    "a mortality below the first age rated": lambda x, t: (
        x.age(t) < _pivots(x.data.mort_table())[0]),
    "between two": lambda x, t: x.age(t) % 5 != 0 and 30 < x.age(t) < 85,
    "past the last": lambda x, t: x.age(t) > _pivots(x.data.mort_table())[1],
    "an inception below the first age rated": lambda x, t: (
        x.pols_itt_inception(t) > 0.0
        and x.age(t) < _pivots(x.data.itt_inception_table())[0]),
    "an inception rate past the last": lambda x, t: (
        x.itt_inception_rate(t) > 0.0
        and x.age(t) > _pivots(x.data.itt_inception_table())[1]),
    "a premium below the first age its scale rates": lambda x, t: (
        x.premium_basis() == "capital_restant_du" and x.prem_pp(t) > 0.0
        and x.age(t) < _pivots(x.data.crd_rate_table())[0]),
    "a claim in each year the termination table rates": lambda x, t: (
        all(x.pols_itt_dur(t, z) > 0.0 for z in (12, 24, 36)[:x.itt_max_months() // 12])
        and x.itt_max_months() == 36),
}


def _branches(x):
    """The names in :data:`AT_VALUATION` and :data:`IN_FRAME` that hold of row ``x``."""
    reached = {what for what, holds in AT_VALUATION.items() if holds(x)}
    frame = range(x.t_entry(), x.proj_len())
    return reached | {what for what, holds in IN_FRAME.items()
                      if any(holds(x, t) for t in frame)}


def _partings(s_proj, sec_proj, month):
    """How far each residual of :data:`FLOORS` parts from S's over the row's frame, at the
    most, as a share of the floor it is compared at."""
    out = {}
    for name, floor in FLOORS.items():
        gaps = [abs(s_proj.cells[name](month + t) - sec_proj.cells[name](t))
                for t in range(max(-month, 0), sec_proj.proj_len())]
        assert len(gaps) == sec_proj.proj_len() + min(month, 0) > 0, (name, month)
        out[name] = max(gaps) / floor(sec_proj)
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
    else, because on a point issued at ``t = 0`` the clocks coincide and every life is in
    health.  For the same reason it is the test that catches a policy month passed as ``t``
    (R1a), or ``t`` as the loan's time point.  The frame comparisons read SEC row ``t``
    against S row ``t + d`` in every column of ``result_cf`` and ``result_states``, and fail
    frames that end apart.  The cell comparison then evaluates every cell of S's but
    :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month ``d``
    on, moved onto SEC's clock: the counts of the three states, the claims by duration, the
    transfer, the rates, the premium, the loan and the claims of each kind among them.  Each
    compares to 1e-9 relative with no absolute floor, but the residuals, each at its own
    (:func:`_compare`).  An S cell this model lacked would fail it.

    The twins of S's two claims are among the cases, and so are the months S's projection of
    them passes: S opens each at its valuation date with every other clock restarted there,
    so they continue S under a level lapse table, on the clocks :func:`_clocks_apart` holds.

    The row is then recorded for the rules test and released (:func:`_settle`).
    """
    s, sec = spliced.pair(s_point)
    key = _row_key(sec, kind, s_point, month)
    s_proj, sec_proj = s.point(s_point), projection(sec, key)
    try:
        assert sec_proj.proj_len() == TERM[s_point] - month
        assert _compare(s_proj, sec_proj, month) == []
    finally:
        _settle(spliced, splice_records, (kind, s_point, month))


# ---------------------------------------------------------------------------
# T3 -- future new business


@pytest.mark.parametrize(
    "s_point, k",
    [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
     for case in FUTURES])
def test_future_new_business_is_the_s_projection_k_months_on(spliced, splice_records,
                                                             s_point, k):
    """Issued k months after the valuation date, the point is S's projection k months on.

    SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of the loan, in
    ``result_cf`` and ``result_states``; and every cell of S's but :data:`SPLICE_EXEMPT`
    agrees at every argument S cached inside its own frame, moved ``k`` later, as the splice
    compares them (:func:`_compare`).  An S cell this model lacked would fail it.  Before
    issue every column of the three reports is an exact zero, and the policies arrive in
    month ``k`` as new business.

    The last assertions are R1 and D4's base rule made testable.  After the reports, no read
    keyed by a policy year or an attained age (:data:`KEYED_READS`) has been evaluated at a
    month before issue, and the loan at no time point before it was drawn.  A count
    recursion based at ``t == 0`` rather than at ``t_entry()``, or a rate that reads its
    table before asking whether the month is in cover, still gives the right numbers.

    The pre-issue rows are asserted present before they are asserted zero, in each report: a
    frame that opened at issue would have none, its zeros would hold of nothing, and the
    comparisons with S, which start at issue, would not see it.  The row is then recorded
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
        assert sec_proj.pols_if_init() == sec_proj.pols_states_init() == 0.0
        read = {name: [args[0] for args in _cached_args(sec_proj.cells[name])]
                for name in KEYED_READS}
        assert all(len(months) >= TERM[s_point] for months in read.values()), read
        early = {name: [t for t in months if t < k] for name, months in read.items()}
        early["crd"] = [args for args in _cached_args(sec_proj.cells["crd"]) if args[0] < 0]
        assert not any(early.values()), f"read before issue: {early}"
    finally:
        _settle(spliced, splice_records, ("future", s_point, -k))


# ---------------------------------------------------------------------------
# The comparison itself


def test_the_comparison_sees_an_error_an_absolute_floor_would_pass(tmp_path):
    """T2 and T3 compare with no absolute floor, in both reports and cell by cell.

    The anchor cell restated at 66 stands for a millionth of a policy in S, so that every
    count and every flow of it is small: the PTIA claims of a month are near 3e-6 of a euro.
    With the splice's References in both models the row is S's; and with the monthly PTIA
    rate one part in a million too high, :func:`_compare` names it in each report and cell
    by cell.  At the harness's default floor of 1e-9 not one of the three would show it
    (USLIB-SEC-PLAN.md §5.2, T2, precised at M11).
    """
    points = _set("pols_if_init", [1], 1e-6)(_s_table())
    s = _set_refs(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                            model_points=points), name=_name("small_s")),
                  SPLICED_REFS)
    sec = None
    try:
        table, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=((1, 66),), future=()), s)
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path / "sec", table,
                                                  companions[COHORTS]),
                                      name=_name("small")), SPLICED_REFS)
        sp = _point(s, 1)
        _sweep_s(sp)
        assert _compare(sp, _row(sec, "derived", 1, 66), 66) == []
        _release(sec, _row_key(sec, "derived", 1, 66))
        _break(sec, "ptia_rate_mth", "(1.0 - ptia_rate(t))",
               "(1.0 - (1.0 + 1e-6) * ptia_rate(t))")
        p = _row(sec, "derived", 1, 66)
        assert 0.0 < p.ptia_rate_mth(0) - sp.ptia_rate_mth(66) < 1e-9
        found = _compare(sp, p, 66)
        named = ("result_cf: ", "result_states: ", "ptia_rate_mth(")
        unseen = [where for where in named
                  if not any(line.startswith(where) for line in found)]
        assert not unseen, (unseen, found[:5])
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_the_residuals_floors_pass_rounding_alone(spliced, splice_records, sec_model,
                                                  grid):
    """Each residual's floor is a tenth of its check's tolerance and ten times its rounding.

    A residual's exact value is 0, so it is compared with S's at a floor.  At or above the
    tolerance of the check that holds it, the comparison would hold nothing the check does
    not; within reach of the rounding, it would fail on a machine that rounds otherwise.
    So each floor of :data:`FLOORS` is a tenth of what the check tolerates, the tolerance
    read off the check itself (:func:`_tolerance`), and on every row of the grid no residual
    parts from S's by more than a tenth of its floor (:func:`_partings`).
    """
    for point_id in (1, 13, 17):
        p = _point(sec_model, point_id)
        for name, floor in FLOORS.items():
            assert floor(p) == pytest.approx(_tolerance(p, name) / 10.0, rel=1e-12), name
    cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
    worst = {name: 0.0 for name in FLOORS}
    for case in cases:
        partings = _record_of(spliced, splice_records, case)["partings"]
        assert set(partings) == set(FLOORS), case
        for name, share in partings.items():
            worst[name] = max(worst[name], share)
    assert cases and all(share <= 0.1 for share in worst.values()), worst
    assert any(share > 0.0 for share in worst.values()), "no residual parts at all"


def test_every_cell_a_comparison_leaves_out_departs_from_s(spliced, sec_model, s_model):
    """Each cell a comparison with S leaves out is one it must.

    A cell exempted without need is compared nowhere, and an error in it passes.  So each S
    cell of :data:`SPLICE_EXEMPT` departs from S on the anchor cell restated mid-year, on
    the splice's inputs, each argument S cached moved onto SEC's clock; each of
    :data:`RESTARTED` on the twin of S's claim in ITT; and each of :data:`INFLATION_CELLS`,
    which :func:`_continues_s` leaves out, on the committed row at 60, at the shipped
    inflation.  The conventions hold the spec's own exemptions so on the twins (T1).
    """
    (s, sec), (s_claims, sec_claims) = spliced.pair(1), spliced.pair(9)
    for s_points, s_point, model, case, left_out in (
            (s, 1, sec, ("derived", 1, 66), SPLICE_EXEMPT),
            (s_claims, 9, sec_claims, ("twin", 9, 0), RESTARTED),
            (s_model, 1, sec_model, ("derived", 1, 60), INFLATION_CELLS)):
        s_proj, key = s_points.point(s_point), _row_key(model, *case)
        s_proj.pv_claims()
        names = sorted(left_out & set(s_proj.cells))
        assert len(names) >= 5, names
        needless = [name for name in names if not twin_mismatches(
            s_proj, projection(model, key), t_offset=case[2],
            exempt=set(s_proj.cells) - {name}, atol=0.0, limit=1,
            codes=codes(projection(model, key)))]
        assert not needless, f"left out, and S's: {needless}"
        if model is not sec_model:
            _release(model, key)


def test_every_twin_issued_now_is_s_bit_for_bit(sec_model, s_model):
    """On S's ten points of new business the model is ``ADE_FR_S``, to the last bit.

    T1 holds them to 1e-9.  Here every cell of S's agrees exactly, at every argument S
    cached, at the shipped assumptions: a formula rewritten for the valuation clock computes
    there what S's did, term by term in S's order, so every number the notes and
    ``test_assurance_emprunteur_fr.py`` hold of S is this model's.  The count S opens with
    is here the month's new business.
    """
    table = sec_model.Data.model_point_table()
    now = table.index[table["duration_mth"] == 0].tolist()
    assert now == list(NEW_BUSINESS)
    for point_id in now:
        s_proj, p = s_model.point(point_id), _point(sec_model, point_id)
        assert len(s_proj.cells["pols_healthy"]) >= s_proj.proj_len(), point_id
        assert twin_mismatches(s_proj, p, exempt=TWIN_EXEMPT_DEFAULT | SPEC.exempt,
                               rtol=0.0, atol=0.0, codes=codes(p)) == [], point_id
        assert (p.pols_if_init(), p.pols_new_biz(0)) == (0.0, s_proj.pols_if_init())


def test_the_twins_of_the_two_claims_restart_no_clock(spliced):
    """The twins of points 9 and 10 adhered years before the valuation date, and are S's
    points there.

    S opens each at the valuation date with its claim in payment, and with the loan, the
    age, the lapse year and the anniversaries starting again there.  The twin adhered 24
    months before it, and 12, the least whole years that hold the claim, and its age, its
    loan and its premium are S's at the valuation date.  The splice compares every cell, at
    every argument S cached (its two ``twin`` cases); this holds what makes them S's.  Their
    policy year is the contract's own, the third and the second, where S starts at the
    first, which is why the splice compares them under a level lapse table.
    """
    s, sec = spliced.pair(9)
    for s_point, months, held in ((9, 24, {19: 1.0}), (10, 12, {})):
        p, s_proj = _row(sec, "twin", s_point, 0), s.point(s_point)
        assert p.duration_mth_init() == months == _run_ahead(s_proj, p, 0)
        assert (p.pols_healthy_init(), p.pols_ipt_init()) == (0.0, float(not held))
        assert {z: p.pols_itt_dur_init(z) for z in range(1, 37)
                if p.pols_itt_dur_init(z)} == held
        assert p.age(0) == s_proj.age_at_entry() and p.age_at_entry() < p.age(0)
        assert p.crd(months) == pytest.approx(s_proj.capital_initial(), rel=1e-14)
        assert p.echeance() == pytest.approx(s_proj.echeance(), rel=1e-14)
        assert p.prem_pp(0) == pytest.approx(s_proj.prem_pp(0), rel=1e-14)
        assert p.capital_initial() > s_proj.capital_initial()
        assert p.premium_rate_annual() < s_proj.premium_rate_annual()
        assert p.policy_year(0) == months // 12 + 1
        _release(sec, _row_key(sec, "twin", s_point, 0))


# ---------------------------------------------------------------------------
# D11's R1 and R2, and D3's closed-form clock


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(spliced,
                                                                        splice_records,
                                                                        grid):
    """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or rest.

    Each is a rule of how the model computes, not of what, so no number shows a breach, and
    on a point issued at ``t = 0`` the clocks coincide and hide it from T1 too.  The
    splice's rows are points in force at every month T2 names, the variants and S's two
    claims among them, and points issued later, and on each the reports, the checks and the
    full sweep are run first (:func:`_rule_breaches`):

    * R1: no cell holds a negative argument.  modelx evaluates one without complaint, and a
      compiled cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy month
      turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on a
      point in force past it.  The loan's time point is held to it too.
    * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from ``t_entry()``
      on read a month before it.  On a point issued later a recursion based at ``t == 0``
      reads the pre-issue zeros, so no number shows it and no argument goes negative.
    * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month beyond
      ``t + 1``, as modelx's dependency graph records each cached call's precedents; this
      model admits none (:data:`LOOK_AHEAD`).
    * And no call of the full sweep raised.

    Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a row
    no case has scanned is scanned here.  The core case covers the core's rows, the full
    case every other row of the full grid, with ``FRLIB_SEC_FULL=1``.  The twins of S's new
    business are no case's, and are left out: on them the clocks coincide, and T1 compares
    them with S cell by cell.  The closed-form clock and the recursion depth are asserted on
    the committed model, in the tests after this one.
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
        elif record["calls"] < 90:              # every monthly cell, at one month at least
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


# The contract's longest loan, loan_term_max (product-spec.md, held by proj_len()), and an
# age at adhesion from which the ITT/IPT cover, which ends at 70, runs all of it: only then
# do the claims' chains run as long as the count's.
LONGEST = 420
COVERED = 35

# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5): the cells above the chain and those below it, the month's exits, the rates
# they read and Data's first reads of its tables.  On the longest loan a cold net_cf in the
# last month runs 12 cells beyond the count's chain, or 14 where the premium is struck on
# the capital owed and an IPT is paid as that capital; the healthy count and the cohorts 7,
# or 9; and each of the rest between.  16, as for uklib's Term (UKLIB-SEC-PLAN.md §6.1).
# Any chain of two cells a month runs a frame's length beyond: ADE_FR_S's IPT runs four.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cells that head it, called cold in the last month of the
# frame, each on a read of its own: (cell, the timing it takes, or None).  The healthy
# count, the claims in ITT payment and those in IPT, which each read the two others a month
# back; the exits since t_entry(); and what reads several of them at once.
CHAIN_HEADS = (("net_cf", None), ("pols_if_at", "BEF_NB"), ("pols_healthy", None),
               ("itt_cohorts_raw", None), ("pols_ipt_raw", None), ("pols_exit_cum", None),
               ("pols_maturity", None), ("check_states_resid", None),
               ("check_pols_roll_fwd_resid", None), ("check_benefit_split_resid", None))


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


def _longest_loan(tmp_path):
    """A copy whose table holds the contract's longest loan, issued now and 120 months on,
    the shipped ``future_horizon_mth``, and each row's frame and ``t_entry()``.

    S point 1's twin, its IPT a state, and the twin of S point 2 with an IPT paid as the
    capital owed, its premium struck on that capital: each at :data:`COVERED` over
    :data:`LONGEST` months, frames of 420 and 540 months.  The shipped tables serve both.
    """
    rows = _committed().loc[[1, 1, 2, 2]].assign(
        entry_age=COVERED, loan_term_months=LONGEST, duration_mth=[0, -120, 0, -120],
        ipt_benefit_basis=["echeance", "echeance", "crd", "crd"],
    ).set_axis([1, 2, 3, 4]).rename_axis("point_id")
    frames = {1: (LONGEST, 0), 2: (LONGEST + 120, 120), 3: (LONGEST, 0),
              4: (LONGEST + 120, 120)}
    return _sec_inputs(tmp_path, rows, _cohorts().iloc[:0]), frames


# modelx warns as its stack trace starts and stops, which is all the test does with it.
@pytest.mark.filterwarnings("ignore:call stack trace:UserWarning")
def test_every_chain_runs_one_cell_a_month_from_a_cold_start(tmp_path):
    """Called cold, each chain runs one cell a month back to ``t_entry()``, no more (D5).

    No number shows how deep a chain runs, and a compiled model runs it on the C stack, so a
    chain of two cells a month, which gives the same numbers, needs twice the stack on every
    platform (F7); ``ADE_FR_S``'s IPT runs four cells a month, its healthy count three.  On
    a model just read, nothing is cached, so modelx's stack trace counts how deep a call
    runs, against one cell a month back to ``t_entry()`` and :data:`CHAIN_OVERHEAD` more,
    with modelx's recursion limit where the module leaves it: each of :data:`CHAIN_HEADS` in
    the last month of the frame, ``net_cf``, the deepest call a projection makes, among
    them, each on a read of its own.  On the contract's longest loan, 35 years of cover from
    age 35, with an IPT that is a state, issued now, and with one that is not, 120 months
    on, whose chains stop at ``t_entry()`` (:func:`_longest_loan`), each row's frame
    asserted first (UKLIB-SEC-PLAN.md §6.1, *Record — M1*, *Carried into M2 and after*);
    and with ``FRLIB_SEC_FULL=1`` with each of the two at each of the two dates.
    """
    folder, frames = _longest_loan(tmp_path)
    rows = list(frames) if SEC_FULL else [1, 4]
    found, measured, stateless = [], 0, 0
    for label, (cell, timing) in itertools.product(rows, CHAIN_HEADS):
        fresh = mx.read_model(folder, name=_name("cold"))
        try:
            p = _point(fresh, label)
            assert (p.proj_len(), p.t_entry()) == frames[label], label
            last = p.proj_len() - 1
            assert p.cover_itt(last) == 1, label
            args = (last,) if timing is None else (last, _code(p, timing))
            depth, chain = _cold_depth(p, cell, args), last - p.t_entry()
            if cell == "pols_ipt_raw" and p.ipt_benefit_basis() == "crd":
                assert depth < CHAIN_OVERHEAD, (label, depth)      # no state, so no chain
                stateless += 1
                continue
            measured += 1
            if not chain <= depth <= chain + CHAIN_OVERHEAD:
                found.append(f"point {label}: {cell}{args} cold runs {depth} cells deep, "
                             f"where one cell a month back to t_entry() {p.t_entry()} is "
                             f"{chain} and {CHAIN_OVERHEAD} more are allowed")
        finally:
            _close(fresh)
    assert not found, found
    assert stateless == len(rows) / 2 > 0
    assert measured == len(rows) * len(CHAIN_HEADS) - stateless


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_counts_roll_forward_through_the_states_and_the_exits(sec_model):
    """The count leaves month t by its exits alone, and each state by its own movements.

    On every committed point and at every ``t`` of its frame:

    * the count weighting month ``t``, ``pols_if_at(t, BEF_DECR)``, less the count carried
      into ``t + 1``, ``pols_if_at(t + 1, BEF_NB)``, is the month's six exits
      (:data:`EXITS`), which are ``pols_exit(t)``, and at the loan's end its maturity; and
      ``pols_if_at(t, AFT_DECR)`` is exactly the count carried on, 0.0 in the last month;
    * what each state closes month ``t`` with is what it opens ``t + 1`` with, before the
      month's own event: the claims in ITT payment and in IPT either in payment or, at the
      end of their cover, transferred, and the healthy lives with those transferred and the
      month's new business beside them.  So no life is lost or counted twice as the cover
      ends;
    * in the last month the three closes leave together, as ``pols_maturity``.

    To 1e-12, on counts of 1 at most.  A transfer falls inside the frame of some point, and
    at the valuation date of another.
    """
    transfers, matured = set(), 0
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in TIMINGS)
        end = p.proj_len()
        for t in range(end):
            where = (point_id, t)
            exits = sum(p.cells[name](t) for name in EXITS)
            assert p.pols_exit(t) == pytest.approx(exits, abs=1e-15), where
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(exits + p.pols_maturity(t), abs=1e-12), where
            closes = [p.cells[f"pols_{state}_close"](t) for state in ("healthy", "itt",
                                                                      "ipt")]
            if t == end - 1:
                assert p.pols_if_at(t, aft) == 0.0 < p.pols_maturity(t), where
                assert p.pols_maturity(t) == pytest.approx(sum(closes), abs=1e-15), where
                matured += 1
                continue
            assert p.pols_maturity(t) == 0.0, where
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), where
            back = p.pols_itt_transfer(t + 1) + p.pols_ipt_transfer(t + 1)
            opens = (p.pols_healthy(t + 1) - back - p.pols_new_biz(t + 1),
                     p.pols_itt(t + 1) + p.pols_itt_transfer(t + 1),
                     p.pols_ipt(t + 1) + p.pols_ipt_transfer(t + 1))
            assert opens == pytest.approx(closes, abs=1e-12), where
            if back > 0.0:
                transfers.add("inside")
        if p.pols_itt_transfer(0) > 0.0:
            transfers.add("at the valuation date")
        assert p.pols_if(end) == p.pols_itt(end) == p.pols_if_at(end, bef_nb) == 0.0
    assert transfers == {"inside", "at the valuation date"}, transfers
    assert matured == len(_committed())


def test_result_pols_holds_the_cells_it_names(sec_model):
    """``result_pols()`` sets each count and movement out by month, S's and the new
    business, in :data:`RESULT_POLS`'s columns.

    ``ADE_FR_S`` has no such report, so nothing else compares it.  On every committed point
    each column holds the cell of its name, month by month over the frame, and
    ``pols_new_biz`` the count in the issue month and 0 in every other: on a point in force
    in none.  Every column is nonzero on some point.
    """
    seen = set()
    for key, point_id in zip(point_keys(sec_model), _committed().index):
        p = projection(sec_model, key)
        pols, end = p.result_pols(), p.proj_len()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(end)), point_id
        for name in RESULT_POLS:
            assert list(pols[name]) == [p.cells[name](t) for t in range(end)], (point_id,
                                                                                name)
            if (pols[name] != 0.0).any():
                seen.add(name)
        issue = [p.policy_count() if p.duration_mth(t) == 0 else 0.0 for t in range(end)]
        assert list(pols["pols_new_biz"]) == issue, point_id
        assert (sum(issue) > 0.0) == (p.duration_mth_init() <= 0), point_id
    assert seen == set(RESULT_POLS), set(RESULT_POLS) - seen


def _everything(p):
    """Evaluate on a point of the model every cell at every month of its frame, a cell keyed
    by a timing, a kind or a claim duration at each of them; nothing raises."""
    sweep(p)
    assert full_sweep(p) == {}
    p.pv_claims()
    for t in range(p.proj_len()):
        for timing in TIMINGS:
            p.pols_if_at(t, _code(p, timing))
        for kind in KINDS:
            p.claims(t, _code(p, kind))
        for z in range(p.itt_max_months() + 2):
            p.pols_itt_dur(t, z)


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5


def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table, and a copy with every count multiplied by :data:`COUNT_FACTOR` and
    the same shares and claims, are each read with :data:`SWITCHED_ON` set before either
    computes anything: every assumption that ships neutral, at the splice's values.  On
    every point the counts and the cash flows of the three reports are 2.5 times the
    committed table's, element by element, to 1e-12 relative: a scaled count is a computed
    float, which may come back from the CSV within two ulps (``fr_sec_support``'s module
    docstring).  Their rates and per-policy amounts (:data:`PER_POLICY`) are the committed
    table's exactly.  So is every other cell of :data:`COUNTED`, at every argument
    evaluated: the count at each timing, the claims of each kind and at each duration, which
    no report shows, among them, and the residuals, a rounding about 0 on that many
    policies, to their floors.  And every cell outside :data:`COUNTED` (the shares the count
    is split into, the premium, the benefits, the loan, the rates, the clocks, the flags)
    agrees bit for bit at every argument.  So a flow that dropped the count, or read it as
    whole policies, which a table of counts of 1 hides from every comparison with S and a
    count doubled hides here, fails.  Each counted cell but the residuals is nonzero on some
    point.  The points are :func:`_t4_points`'s, as in the two tests after this one.
    """
    table = _committed()
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted, nonzero = sorted(COUNTED - set(REPORTS)), set()
    try:
        for model in (base, scaled):
            _set_refs(model, SWITCHED_ON)
        for point_id in _t4_points(table):
            key, scaled_key = _key(base, point_id), _key(scaled, point_id)
            one, many = projection(base, key), projection(scaled, scaled_key)
            _everything(one)
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                held = [c for c in b.columns if c in PER_POLICY[report]]
                assert len(held) == len(PER_POLICY[report]), report
                assert d[held].equals(b[held]), (key, report)
                want = COUNT_FACTOR * b.drop(columns=held)
                bad = ((d[want.columns] - want).abs() > 1e-12 * want.abs()).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
            for name in counted:
                floor = FLOORS[name](many) if name in FLOORS else 0.0
                for args in _cached_args(one.cells[name]):
                    was, got = one.cells[name](*args), many.cells[name](*args)
                    was, got = ((was, got) if isinstance(was, list) else ([was], [got]))
                    assert len(got) == len(was), (key, name, args)
                    for a, b in zip(was, got):
                        assert abs(b - COUNT_FACTOR * a) <= floor + 1e-12 * abs(b), (
                            key, name, args, b, a)
                        if a != 0.0 and not name.endswith("_resid"):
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
    """What restates ``p``, a point on the books at ``t = 0``, a month on: its columns, and
    its claims in ITT payment by claim duration, as shares of the count this model carries
    into its month 1, before that month's own event (D6)."""
    count = p.pols_if_at(1, _code(p, "BEF_NB"))
    return (dict(duration_mth=p.duration_mth(1), policy_count=count,
                 pols_healthy_init=p.pols_healthy_close(0) / count,
                 pols_ipt_init=p.pols_ipt_raw(1) / count),
            {z: held / count for z, held in enumerate(p.itt_cohorts_raw(1), start=1)
             if held != 0.0})


def _with_claims(cohorts, claims):
    """``cohorts``, a table of claims in payment, with ``claims``, ``{point_id: {z:
    share}}``, after them."""
    added = [{"point_id": point_id, "z": z, "pols_itt_dur_init": share}
             for point_id, held in claims.items() for z, share in held.items()]
    return pd.concat([cohorts, pd.DataFrame(added, columns=list(cohorts.columns))],
                     ignore_index=True)


def test_a_point_restated_a_month_on_continues_its_own_flows(tmp_path):
    """The state a point carries into a month is the state its month opens with (T4, D6).

    Each point of :func:`_t4_points` on the books at ``t = 0`` is restated a month on,
    opened with what this model carries into its month 1 (:func:`_month_on`): the count, and
    its shares in health, in IPT and in ITT payment at each claim duration.  The restatement
    must continue the point's own frames, its row ``t`` the point's row ``t + 1``, in the
    three reports, to 1e-9 relative with no absolute floor.  Scaling every count alike
    cannot see a flow weighted by the count a point opened with rather than the one in force
    in its month, and the splice sees only S's states: this sees both, on this model's own.
    It runs with :data:`SPLICED_REFS`, every neutral assumption on and inflation at 0, set
    on each model as it is read (K7): the restatement moves the valuation date a month on,
    and expense inflation, on the valuation clock, would step a month apart by design (D7).
    Among the points are one valued on the anniversary its ITT/IPT cover ends on, whose
    transfer is month 0's and in the state it carries on; the claim in ITT whose month 1 is
    its cap's; and one issued at ``t = 0``.
    """
    table = _committed()
    model = _set_refs(mx.read_model(_sec_inputs(tmp_path / "base", table),
                                    name=_name("month_on")), SPLICED_REFS)
    rows, pairs, claims, frames, top = [], [], {}, {}, table.index.max()
    try:
        for label in _t4_points(table):
            if table.at[label, "duration_mth"] < 0:
                continue
            p, top = _point(model, label), top + 1
            changes, claims[top] = _month_on(p)
            rows.append(table.loc[[label]].assign(**changes).set_axis(
                pd.Index([top], name="point_id")))
            pairs.append((label, top))
            frames[label] = {report: p.cells[report]() for report in REPORTS}
            _release(model, _key(model, label))
    finally:
        _close(model)
    assert len(pairs) == (len(table) if SEC_FULL else len(T4_POINTS)) - 1
    assert max(map(len, claims.values())) == 36
    restated = _set_refs(mx.read_model(
        _sec_inputs(tmp_path / "on", pd.concat([table, *rows]),
                    _with_claims(_cohorts(), claims)), name=_name("month_on")),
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
    """The three checks of a count scale their tolerances with it, and close at 1e7.

    A residual is rounding on that many policies, so each check holds it to a share of
    ``max(policy_count(), 1)``: at the counts the other tests use, one policy or less, a
    tolerance that did not scale would be the same.  ``ADE_FR_S`` scales by
    ``pols_if_init()``, which here is 0 on a point issued at the valuation date, the count
    entering as new business.  So the points of :func:`_t4_points` are projected from a copy
    where each counts ten million policies: every check closes on each, and on some point
    the largest residual of each count exceeds the tolerance at one policy, so the scaling
    is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at M10).
    """
    table = _committed()
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    past = set()
    try:
        for point_id in _t4_points(table):
            key = _key(model, point_id)
            p = projection(model, key)
            assert p.policy_count() == 1e7
            assert _checks(p) == [], point_id
            for resid in COUNT_RESIDUALS:
                worst = max(abs(p.cells[resid](t)) for t in range(p.proj_len()))
                if worst > _tolerance(p, resid) / 1e7:
                    past.add(resid)
            _release(model, key)
    finally:
        _close(model)
    assert past == set(COUNT_RESIDUALS), past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a share that is
# not a number.  The repeated point_id holds another policy under the same label, as a bad
# extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 12 the twins of S's points, 9 and 10 in claim;
# 13 and 14, the anchor cell at 18 and 60; 15, the premium on the capital owed at 30; 16,
# the IPT paid as that capital at 42; 17 and 18, S's two claims 16 and 12 months on; 19 and
# 20, the borrower of 58 at 84, the end of his ITT/IPT cover, and at 90, past it; 21, the
# indemnity at 45; and 22, issued 13 months on.  A {file} in a message is the table's
# filename: every case is read by one model, from a file of its own (the malformed fixture).
# Each value refused is the next one past what its rule accepts: the next float, or the next
# whole number, on each side of the rule that has one, so that a rule drawn wider by
# anything lets it by.  A number in a file that is not whole is a billionth off one instead:
# pandas before 3.1 reads 1.9999999999999998, the float next to 2, as 2.


def _drop(column):
    """The table without ``column``, or, for its label, under another name."""
    if column == "point_id":
        return lambda table: table.rename_axis("point")
    return lambda table: table.drop(columns=column)


def _relabel(old, new):
    return lambda table: table.rename(index={old: new})


# The columns a formula or a check reads, in the order Data asks for them; and the one a
# label alone returns, which Data does not ask for.
COLUMNS = ("point_id", "policy_count", "duration_mth", "pols_healthy_init", "pols_ipt_init",
           "entry_age", "sex", "capital_initial", "loan_rate_annual", "loan_term_months",
           "quotite", "premium_basis", "premium_rate_annual", "indemnity_basis",
           "income_loss_ratio", "franchise_days", "itt_max_days", "ipt_benefit_basis",
           "deces_end_age", "ptia_end_age", "itt_ipt_end_age")
LABEL_COLUMNS = ("policy_id",)
WHOLE_COLUMNS = ("entry_age", "loan_term_months", "franchise_days", "itt_max_days",
                 "deces_end_age", "ptia_end_age", "itt_ipt_end_age")

_BLANK = float("nan")
_AT = "; it is not at point_id "
_ID = "{file}: point_id must be a whole number below 2**53; it is not on line "
_COUNT = "{file}: policy_count must be a number, 0 or more" + _AT
_MONTHS = "{file}: duration_mth must be a whole number of months below 2**53" + _AT
_SHARE = " must be a number from 0 to 1, a share of the count" + _AT
_NOT_YET = (" on a contract not yet in force, duration_mth 0 or less, which is issued "
            "healthy" + _AT)
_WHOLE = " must be a whole number below 2**53, 0 or more" + _AT
_RATE = " must be a number from 0 to 1"
_NO_STATE = ("{file}: pols_ipt_init must be 0 where ipt_benefit_basis is crd, on which IPT "
             "is a capital paid once and no state" + _AT)
_TOO_SOON = ("{file}: pols_ipt_init must be 0 on a contract fewer than 2 months in force, "
             "the least an IPT takes to be reached" + _AT)
_ENDED = (" must be 0 on a contract whose ITT/IPT cover ended before the valuation date, "
          "duration_mth above 12 times itt_ipt_end_age less entry_age")
CODES_OF = {"sex": "M or F", "premium_basis": "capital_initial or capital_restant_du",
            "indemnity_basis": "forfaitaire or indemnitaire",
            "ipt_benefit_basis": "echeance or crd"}

MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in COLUMNS],
    ("no column, of two missing, but the first", _then(_drop("quotite"), _drop("sex")),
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
        _set("duration_mth", [13], 18.000000001),
        _set("duration_mth", [17], 39.999999999)), _MONTHS + "[13, 17]"),
    ("a blank duration", _set("duration_mth", [13, 17], _BLANK), _MONTHS + "[13, 17]"),
    ("a text duration", _set("duration_mth", [16], "six"), _MONTHS + "[16]"),
    ("an infinite duration", _set("duration_mth", [16], math.inf), _MONTHS + "[16]"),
    ("a duration of 2**53, and of -2**53", _then(
        _set("duration_mth", [18], WHOLE), _set("duration_mth", [22], -WHOLE)),
     _MONTHS + "[18, 22]"),
    ("issued past the horizon, a month and a year", _then(
        _set("duration_mth", [8], -121), _set("duration_mth", [22], -132)),
     "{file}: duration_mth must be -120 or more, a contract issued at most 120 months "
     "after the valuation date" + _AT + "[8, 22]"),
    *[(f"{column} {what}", _set(column, [14, 17], value),
       f"{{file}}: {column}" + _SHARE + "[14, 17]")
      for column in ("pols_healthy_init", "pols_ipt_init")
      for what, value in (("above 1", ABOVE_1), ("below 0", BELOW_0), ("blank", _BLANK),
                          ("in text", "most"))],
    ("less than every life in health at issue", _set("pols_healthy_init", [3, 22], BELOW_1),
     "{file}: pols_healthy_init must be 1" + _NOT_YET + "[3, 22]"),
    ("a life in IPT at issue", _set("pols_ipt_init", [3, 22], ABOVE_0),
     "{file}: pols_ipt_init must be 0" + _NOT_YET + "[3, 22]"),
    *[(f"an unknown {column}", _set(column, [2, 13], "autre"),
       f"{{file}}: {column} must be {codes}" + _AT + "[2, 13]")
      for column, codes in CODES_OF.items()],
    *[(f"a blank {column}", _set(column, [21], _BLANK),
       f"{{file}}: {column} must be {codes}" + _AT + "[21]")
      for column, codes in CODES_OF.items()],
    *[(f"{column} {what}", _set(column, [7, 20], value),
       f"{{file}}: {column}" + _WHOLE + "[7, 20]")
      for column in WHOLE_COLUMNS
      for what, value in (("a billionth past 5", 5.000000001),
                          ("a billionth short of 5", 4.999999999),
                          ("blank", _BLANK), ("in text", "soixante"), ("below 0", -1),
                          ("of 2**53", WHOLE))],
    ("an ITT cap that rounds to no month", _then(
        _set("itt_max_days", [4], 15), _set("itt_max_days", [18], 0)),
     "{file}: itt_max_days must be 16 or more, the fewest days that round to a month" + _AT
     + "[4, 18]"),
    ("a franchise the table lacks", _set("franchise_days", [6, 14], 45),
     "{file}: franchise_days must be a franchise_days of franchise_table.csv" + _AT
     + "[6, 14]"),
    *[(f"a capital {what}", _set("capital_initial", [5, 13], value),
       "{file}: capital_initial must be a number above 0" + _AT + "[5, 13]")
      for what, value in (("of 0", 0.0), ("below 0", -1000.0), ("that is blank", _BLANK),
                          ("without end", math.inf), ("in text", "200k"))],
    *[(f"a loan rate {what}", _set("loan_rate_annual", [5, 13], value),
       "{file}: loan_rate_annual" + _RATE + _AT + "[5, 13]")
      for what, value in (("above 1", ABOVE_1), ("in per cent", 3.0), ("below 0", BELOW_0),
                          ("that is blank", _BLANK), ("in text", "3%"))],
    *[(f"a quotité {what}", _set("quotite", [3, 21], value),
       "{file}: quotite must be a number above 0 and at most 1" + _AT + "[3, 21]")
      for what, value in (("of 0", 0.0), ("above 1", ABOVE_1), ("in per cent", 60),
                          ("that is blank", _BLANK), ("in text", "60%"))],
    *[(f"a premium rate {what}", _set("premium_rate_annual", [1, 2, 19], value),
       "{file}: premium_rate_annual" + _RATE + " where premium_basis is capital_initial"
       + _AT + "[1, 19]")
      for what, value in (("above 1", ABOVE_1), ("below 0", BELOW_0),
                          ("that is blank", _BLANK), ("in text", "0,84%"))],
    *[(f"an income-loss ratio {what}", _set("income_loss_ratio", [1, 4, 22], value),
       "{file}: income_loss_ratio" + _RATE + " where indemnity_basis is indemnitaire" + _AT
       + "[4, 22]")
      for what, value in (("above 1", ABOVE_1), ("below 0", BELOW_0),
                          ("that is blank", _BLANK), ("in text", "half"))],
    ("an IPT share where an IPT is paid once", _then(
        _set("pols_ipt_init", [16], ABOVE_0), _set("ipt_benefit_basis", [14], "crd")),
     _NO_STATE + "[14, 16]"),
    ("an IPT a month after issue", _set("duration_mth", [13, 17], 1), _TOO_SOON
     + "[13, 17]"),
    ("an IPT past the end of its cover", _then(
        _set("pols_ipt_init", [20], ABOVE_0), _set("duration_mth", [19], 85)),
     "{file}: pols_ipt_init" + _ENDED + _AT + "[19, 20]"),
    # Two faults, of which the first rule's is named.
    ("a count and a duration", _then(_set("duration_mth", [2], _BLANK),
                                     _set("policy_count", [3], _BLANK)), _COUNT + "[3]"),
    ("a share and a code", _then(_set("sex", [2], "X"),
                                 _set("pols_ipt_init", [13], 2.0)),
     "{file}: pols_ipt_init" + _SHARE + "[13]"),
    ("a whole number and a capital", _then(_set("capital_initial", [2], 0.0),
                                           _set("ptia_end_age", [3], 65.5)),
     "{file}: ptia_end_age" + _WHOLE + "[3]"),
    ("an IPT too soon and one paid once", _then(
        _set("duration_mth", [13], 1), _set("pols_ipt_init", [16], 0.5)),
     _NO_STATE + "[16]"),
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


# The malformed claims in ITT payment, each the committed file with one fault, as (case, the
# edit, the message).  The file is read by its lines, so a refusal names the lines, the
# header line 1, but for the last rule, which holds each point's shares to 1 and names the
# points.  The rows are, by point: 9 on line 2, its one claim at duration 19; 13 on lines 3
# to 20, durations 1 to 18; 14 on 21 to 56, 1 to 36; 15 on 57 to 86; 16 on 87 to 122; 17 on
# 123 to 138, durations 1 to 15 and 35; 19 on 139 to 174; and 21 on 175 to 210.


def _line(line, **columns):
    """An edit that writes each of ``columns`` on ``line`` of the file."""
    def edit(held):
        out = held.astype(object)
        for column, value in columns.items():
            out.at[line - 2, column] = value
        return out
    return edit


def _more(*rows):
    """An edit that adds ``rows``, each (point_id, z, share), at the end of the file, from
    line 211 on."""
    return lambda held: pd.concat([held, pd.DataFrame(rows, columns=held.columns)],
                                  ignore_index=True)


def _moved(line, by):
    """An edit that moves the share on ``line`` by ``by``."""
    def edit(held):
        out = held.copy()
        out.loc[line - 2, "pols_itt_dur_init"] += by
        return out
    return edit


# What stands for the next float where a rule adds shares up: a hundred times the hair the
# rule itself allows a sum.
HAIR = 1e-10

_WHOLE_KEY = " must be a whole number below 2**53; it is not on line "
_Z_RANGE = (f"{COHORTS}: z must be from 1 to the point's duration_mth, and to its "
            f"itt_max_days in whole months; it is not on line ")
_TWICE = f"{COHORTS}: each point_id and z must have one row; "
_CLAIM = (f"{COHORTS}: pols_itt_dur_init must be a number from 0 to 1, a share of the "
          f"count; it is not on line ")
_TO_1 = (f"{TABLE}: pols_healthy_init and pols_ipt_init must come to 1 with the point's "
         f"pols_itt_dur_init in {COHORTS}, the shares of one count, to half a millionth a "
         f"share; they do not at point_id ")

MALFORMED_COHORTS = [
    *[(f"no {column} column", lambda held, column=column: held.drop(columns=column),
       f"{COHORTS} has no {column} column")
      for column in ("point_id", "z", "pols_itt_dur_init")],
    *[(f"{column} {what}",
       _then(_line(2, **{column: value}), _line(138, **{column: value})),
       f"{COHORTS}: {column}" + _WHOLE_KEY + "[2, 138]")
      for column in ("point_id", "z")
      for what, value in (("blank", _BLANK), ("in text", "ten"),
                          ("a billionth past 5", 5.000000001),
                          ("a billionth short of 5", 4.999999999),
                          ("of 2**53", WHOLE), ("of -2**53", -WHOLE))],
    ("two points of none", _then(_line(3, point_id=99), _line(210, point_id=40)),
     f"{COHORTS}: point_id [40, 99] on line [3, 210] is no point of {TABLE}"),
    ("a contract issued at the valuation date, and one later",
     _then(_line(3, point_id=12), _line(4, point_id=22), _line(5, point_id=22)),
     f"{COHORTS}: point_id [12, 22] on line [3, 4, 5] is a contract not yet in force, "
     f"which is issued healthy"),
    ("a claim duration of 0, one below it, one before issue and one past the cap",
     _then(_line(2, z=0), _line(3, z=-1), _line(20, z=19), _line(56, z=37)),
     _Z_RANGE + "[2, 3, 20, 56]"),
    ("a claim twice", _line(4, z=1), _TWICE + "point_id 13 z 1 is on line [3, 4]"),
    ("two claims twice, one three times", _then(
        _line(5, z=1), _line(4, z=1), _more((17, 35, 0.1))),
     _TWICE + "point_id 13 z 1 is on line [3, 4, 5]; point_id 17 z 35 is on line "
              "[138, 211]"),
    *[(f"a share {what}", _then(_line(57, pols_itt_dur_init=value),
                                _line(210, pols_itt_dur_init=value)), _CLAIM + "[57, 210]")
      for what, value in (("below 0", BELOW_0), ("above 1", ABOVE_1),
                          ("that is blank", _BLANK), ("without end", math.inf),
                          ("in text", "a tenth"))],
    ("claims past the end of their cover", _more((20, 1, 0.0), (20, 2, ABOVE_0),
                                                 (20, 36, 0.5)),
     f"{COHORTS}: pols_itt_dur_init" + _ENDED + "; it is not on line [212, 213]"),
    ("claims a point's shares count on, lost",
     lambda held: held[~held["point_id"].isin([14, 17])].reset_index(drop=True),
     _TO_1 + "[14, 17]"),
    # Point 14 can hold 36 claims beside its two shares, 38 amounts: 19 millionths.  Points
    # 9 and 18, 24 months in force, can hold 24, whatever they do: 13 millionths.
    ("38 shares more than 19 millionths past 1, and 26 short of 13", _then(
        _moved(40, 1.9e-5 + HAIR), _moved(2, -1.3e-5 - HAIR)), _TO_1 + "[9, 14]"),
    ("38 shares short of 1, and 26 past it", _then(
        _moved(21, -1.9e-5 - HAIR), _more((18, 1, 1.3e-5 + HAIR))), _TO_1 + "[14, 18]"),
    ("two faults, the first rule's named", _then(_line(9, z=99), _line(2, point_id=99)),
     f"{COHORTS}: point_id [99] on line [2] is no point of {TABLE}"),
]


@pytest.fixture(scope="module")
def malformed_cohorts(tmp_path_factory):
    """One model, and beside it every file of :data:`MALFORMED_COHORTS`, under names of
    their own, which each case points ``Data.inforce_cohorts_file`` at; ``(model, files)``.
    """
    root = tmp_path_factory.mktemp("malformed_cohorts")
    temp_inputs(root, model_path(SEC))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED_COHORTS):
        files[case] = f"cohorts_{number:02d}_sec.csv"
        edit(_cohorts()).to_csv(root / files[case], index=False, lineterminator="\n")
    assert len(files) == len(MALFORMED_COHORTS), "two cases under one name"
    model = mx.read_model(root / SEC, name=_name("malformed_cohorts"))
    yield model, files
    _close(model)


@pytest.mark.parametrize("case, edit, message", MALFORMED_COHORTS,
                         ids=[c[0] for c in MALFORMED_COHORTS])
def test_malformed_claims_are_refused_naming_their_lines(malformed_cohorts, case, edit,
                                                         message):
    """``Data.inforce_cohorts()`` refuses the file, naming the fault, and every projection
    in force with it, whether or not the point holds a claim (D6, D8, T5)."""
    model, files = malformed_cohorts
    model.Data.inforce_cohorts_file = files[case]
    message = message.replace(COHORTS, files[case])
    _refused(model.Data.inforce_cohorts, message)
    for point_id in (9, 20):
        _refused(_point(model, point_id).result_cf, message)


def test_a_claim_of_an_extract_is_refused_naming_its_label(tmp_path):
    """The refusals of the claims name the extract's labels and its lines (T5).

    The committed table is relabelled :data:`EXTRACT_LABELS`, and its claims with it, in the
    reverse order of the committed file, which reads as the file in order does: shares that
    do not come to 1 name the point by its label, and a claim of no point, or past its
    contract, its line in the file as it stands.
    """
    table, held = _committed(), _cohorts()
    relabel = dict(zip(table.index, EXTRACT_LABELS))
    held = held.assign(point_id=held["point_id"].map(relabel))[::-1].reset_index(drop=True)
    folder = _sec_inputs(tmp_path, table.rename(index=relabel), held)
    path = folder.parent / COHORTS
    model = mx.read_model(folder, name=_name("extract_claims"))
    try:
        read = model.Data.inforce_cohorts()
        assert read.index.is_unique and read.index.is_monotonic_increasing
        assert len(read) == len(held) == 209
        for p, z, share in zip(held["point_id"], held["z"], held["pols_itt_dur_init"]):
            assert read[p, z] == pytest.approx(share, rel=1e-15), (p, z)
        line = len(held) + 2                    # one line past the file's last
        for edit, message in (
                (lambda h: h.assign(pols_itt_dur_init=h["pols_itt_dur_init"].where(
                    h["point_id"] != relabel[17], 0.0)), _TO_1 + f"[{relabel[17]}]"),
                (_more((17, 1, 0.5)),
                 f"{COHORTS}: point_id [17] on line [{line}] is no point of {TABLE}"),
                (_more((relabel[13], 19, 0.0)), _Z_RANGE + f"[{line}]")):
            edit(held).to_csv(path, index=False, lineterminator="\n")
            model.Data.inforce_cohorts.clear()
            _refused(model.Data.inforce_cohorts, message)
    finally:
        _close(model)


@pytest.mark.parametrize("held", ["none in force", "no claim"])
def test_a_table_without_a_claim_reads(tmp_path, held):
    """A file of claims with a header alone is one of no claims, and projects.

    A portfolio may hold no contract in force, or none with a claim in ITT payment, and a
    CSV with a header and no line reads as columns of no type.  The committed table's
    contracts issued now or later project beside an empty file as they do beside the
    committed one, and so do the claims in IPT alone and the contract past its covers' end,
    whose shares come to 1 without a claim; every check closes.  One contract of each kind
    is projected, the shortest frame of its kind.
    """
    table, empty = _committed(), _cohorts().iloc[:0]
    keep = table.index[table["duration_mth"] <= 0] if held == "none in force" else (
        table.index[(table["duration_mth"] <= 0) | (table["pols_ipt_init"] == 1.0)
                    | (table["pols_healthy_init"] == 1.0)])
    (tmp_path / "with").mkdir()
    lines = pd.read_csv(io.StringIO(empty.to_csv(index=False)))
    assert list(lines.columns) == ["point_id", "z", "pols_itt_dur_init"] and lines.empty
    model = mx.read_model(_sec_inputs(tmp_path / "empty", table.loc[keep], empty),
                          name=_name("no_claims"))
    beside = mx.read_model(_sec_inputs(tmp_path / "with", table), name=_name("claims"))
    try:
        assert model.Data.inforce_cohorts().empty
        assert not beside.Data.inforce_cohorts().empty
        in_force = {_label(table, *case) for case in (
            ("derived", 10, 12), ("derived", 8, 90))}
        assert set(keep[table.loc[keep, "duration_mth"] > 0]) == (
            set() if held == "none in force" else {10} | in_force)
        for point_id in {11, _label(table, "future", 12, -13)} | (in_force & set(keep)):
            p, q = _point(model, point_id), _point(beside, point_id)
            assert _checks(p) == [], point_id
            for report in REPORTS:
                assert p.cells[report]().equals(q.cells[report]()), (point_id, report)
            _release(model, _key(model, point_id))
            _release(beside, _key(beside, point_id))
    finally:
        _close(beside)
        _close(model)


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a contract issued later than it, and 0 refuses
    all.

    The committed table's future point, issued 13 months on, reads at the shipped 120 months
    and at 13, the shortest horizon that admits it, and is refused at 12, by name.  At 0 the
    model takes no future new business, D4's fallback for a product that cannot support it,
    and the message says so.  A horizon that is not a whole number of months, 0 or more,
    below ``2**53``, is itself refused, a NaN and an infinity among them: either would admit
    every contract.  A whole number written as a float, ``13.0``, reads as 13 does, and
    ``2**53 - 1``, the last whole number the bound admits, reads; ``2**53`` does not.
    Setting the Reference clears the table, so each value is read afresh.
    """
    later = (TABLE + ": duration_mth must be -{0} or more, a contract issued at most {0} "
             "months after the valuation date; it is not at point_id [22]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [22]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        off = ("future_horizon_mth must be a whole number of months, 0 or more, below "
               "2**53, not {}")
        for horizon, refusal in ((13, None), (12, later.format(12)), (1, later.format(1)),
                                 (0, no_future), (13.0, None),
                                 *((h, off.format(float(h))) for h in (
                                     -1, math.nextafter(13.0, 12.0),
                                     math.nextafter(13.0, 14.0), math.nan, math.inf,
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


CHECKS = ("check_crd", "check_states", "check_pols_roll_fwd", "check_benefit_split",
          "check_cover_end")


def test_the_checks_are_all_named(sec_model):
    """:data:`CHECKS` is every check the model has, so a refusal is asked of each, and
    :data:`FLOORS` the residual of each but the cover's end, a plain 0 on both sides."""
    cells = sec_model.Projection.cells
    assert set(CHECKS) == {name for name in cells if name.startswith("check_")
                           and not name.endswith("_resid")}
    assert set(FLOORS) == {f"{check}_resid" for check in CHECKS[:-1]} < set(cells)


# What the model does not project, refused by proj_len(), as (case, the table's edit, the
# References set, the point, the message, and whether the point projects at the shipped
# References).  Data reads any whole age and term, as ADE_FR_S does, so each reads.  The
# bounds are the contract's (product-spec.md): adhesion from 18 to before the 65th birthday,
# a loan of one year to 35, and the 1 095 days an ITT is paid at the most, from which the
# compiled vector will be sized; and a loan its death cover outlasts, which ADE_FR_S
# projects to its end with premiums and no claim.  Each bound is refused just past it here
# and accepted at it in the edges test; and each, moved past a committed twin, refuses it,
# which at the shipped bound projects: the Reference is what refuses it.
NOT_PROJECTED = [
    ("an age at adhesion of 17", _set("entry_age", [1], 17), {}, 1,
     "point_id 1: the age at adhesion, 17, is below issue_age_min, 18", False),
    ("an age at adhesion of 65", _set("entry_age", [11], 65), {}, 11,
     "point_id 11: the age at adhesion, 65, is above issue_age_max, 64", False),
    ("an age below a bound raised to 35", None, {"issue_age_min": 35}, 6,
     "point_id 6: the age at adhesion, 34, is below issue_age_min, 35", True),
    ("an age above a bound lowered to 61", None, {"issue_age_max": 61}, 11,
     "point_id 11: the age at adhesion, 62, is above issue_age_max, 61", True),
    ("a loan of 11 months", _set("loan_term_months", [11], 11), {}, 11,
     "point_id 11: the loan's term, 11 months, is below loan_term_min, 12", False),
    ("a loan of no month", _set("loan_term_months", [14], 0), {}, 14,
     "point_id 14: the loan's term, 0 months, is below loan_term_min, 12", False),
    ("a loan of 421 months", _set("loan_term_months", [6], 421), {}, 6,
     "point_id 6: the loan's term, 421 months, is above loan_term_max, 420", False),
    ("a loan below a bound raised to 85", None, {"loan_term_min": 85}, 11,
     "point_id 11: the loan's term, 84 months, is below loan_term_min, 85", True),
    ("a loan above a bound lowered to 299", None, {"loan_term_max": 299}, 6,
     "point_id 6: the loan's term, 300 months, is above loan_term_max, 299", True),
    ("an ITT paid for 1,096 days", _set("itt_max_days", [14], 1096), {}, 14,
     "point_id 14: itt_max_days, 1096, is above itt_max_days_max, 1095", False),
    ("an ITT paid for more than a bound lowered to 1,094", None,
     {"itt_max_days_max": 1094}, 14,
     "point_id 14: itt_max_days, 1095, is above itt_max_days_max, 1094", True),
    ("a loan a year past its death cover", _set("deces_end_age", [1], 71), {}, 1,
     "point_id 1: the loan runs to policy month 240, past the end of its death cover, "
     "policy month 228", False),
    ("the same issued later", _set("deces_end_age", [22], 59), {}, 22,
     "point_id 22: the loan runs to policy month 240, past the end of its death cover, "
     "policy month 228", False),
    ("a month past its death cover", _set("loan_term_months", [1], 397), {}, 1,
     "point_id 1: the loan runs to policy month 397, past the end of its death cover, "
     "policy month 396", False),
    ("a loan at its expiry", _set("duration_mth", [20], 264), {}, 20,
     "point_id 20: duration_mth 264 is at or past the loan's expiry, policy month 264",
     False),
    ("a loan a month past it", _set("duration_mth", [20], 265), {}, 20,
     "point_id 20: duration_mth 265 is at or past the loan's expiry, policy month 264",
     False),
]


@pytest.mark.parametrize("case, edit, refs, point, message, ships", NOT_PROJECTED,
                         ids=[c[0] for c in NOT_PROJECTED])
def test_a_point_the_contract_does_not_admit_is_refused_by_proj_len(tmp_path, case, edit,
                                                                    refs, point, message,
                                                                    ships):
    """``proj_len()`` refuses a point outside the contract's bounds, naming it (§6.2).

    ``ADE_FR_S`` projects any age and any term, a loan past the end of its death cover
    without a claim, and on a loan at its expiry no month at all.  Here the frame refuses
    the point, with every report and check: each bound just past it, and each bound moved
    past a committed twin, which projects at the shipped one, on a model read afresh.  A
    bound off by one, or a refusal lost, lets a point through.  The table reads either way.
    """
    model = _read_edited(tmp_path, edit or _same)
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
            assert len(_point(shipped, point).result_cf()) > 0
        finally:
            _close(shipped)


def test_a_contract_far_outside_the_bounds_is_refused_alone(tmp_path):
    """A row no contract can be is refused by its own frame, and the others project.

    ``Data`` reads any whole term, cap and duration, since the bounds are
    ``proj_len()``'s.  So an extract may hold a claim paid for ``2**53 - 1`` days, a loan of
    a million months at a rate of 0 and one a million months old, in one table: every report
    and check refuses each of the three, by name, before it counts out the months of any,
    and points 13, 19 and 21, in force beside them, project as they do without them.  A
    table of claims with a column a month of the longest cap would have no room for the
    first.
    """
    table = _committed()
    far = _then(_set("itt_max_days", [14], int(WHOLE - 1)),
                _set("loan_term_months", [11], 10**6), _set("loan_rate_annual", [11], 0.0),
                _set("duration_mth", [20], 10**6))
    refused = {
        14: f"itt_max_days, {int(WHOLE - 1)}, is above itt_max_days_max, 1095",
        11: "the loan's term, 1000000 months, is above loan_term_max, 420",
        20: "duration_mth 1000000 is at or past the loan's expiry, policy month 264"}
    model = _read_edited(tmp_path / "far", far)
    beside = _read_edited(tmp_path / "beside", _same)
    try:
        for point_id, message in refused.items():
            for name in (*REPORTS, *CHECKS):
                _refused(_point(model, point_id).cells[name],
                         f"point_id {point_id}: {message}")
        for point_id in (13, 19, 21):
            p, q = _point(model, point_id), _point(beside, point_id)
            assert _checks(p) == [], point_id
            assert p.result_cf().equals(q.result_cf()), point_id
    finally:
        _close(beside)
        _close(model)


@pytest.mark.parametrize("points, claims, says", [
    pytest.param(_set("duration_mth", [20], 264), _same,
                 "point_id 20: duration_mth 264 is at or past the loan's expiry, policy "
                 "month 264", id="a loan at its end"),
    pytest.param(_same, _more((21, 36, 0.1)),
                 _TWICE + "point_id 21 z 36 is on line [210, 211]",
                 id="a claim given twice"),
    pytest.param(_then(lambda t: t.loc[[1, 13]], _set("duration_mth", [13], 1),
                       _set("pols_healthy_init", [13], 1.0),
                       _set("pols_ipt_init", [13], 0.0)), None, "No such file or directory",
                 id="no file of claims, beside one contract a month in force")])
def test_an_input_refused_stops_the_runner_before_it_prints(tmp_path, points, claims, says):
    """``run_sec.py --block`` reads the claims and asks every point for its frame before it
    prints a row.

    The runner reads the model beside it, so a copy of it in a directory whose table holds a
    contract at the end of its loan fails, naming the point, and prints nothing.  So does
    one whose claims are refused, which the block's first eight points, new business, never
    read; and one that holds no file of them, where a single contract is in force, for a
    month and wholly in health.
    """
    folder = _sec_inputs(tmp_path, points(_committed()), claims and claims(_cohorts()))
    if claims is None:
        (folder.parent / COHORTS).unlink()
    script = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", script)
    done = _run_sec(script, "--block", check=False)
    assert done.returncode != 0 and done.stdout == b""
    assert says in done.stderr.decode(errors="replace")


def test_a_block_of_new_business_alone_needs_no_claims(tmp_path):
    """``run_sec.py --block`` reads no claims for a table of new business alone.

    A point in force alone reads them, so a contract issued at the valuation date and one
    issued 13 months after it run as a block in a directory with no file of claims, as each
    of them projects there.
    """
    folder = _sec_inputs(tmp_path, _committed().loc[[11, 22]])
    (folder.parent / COHORTS).unlink()
    script = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", script)
    assert _run_sec(script, "--block").splitlines()[:3] == [
        "model points, t = 0 the valuation date for each:",
        "  11  ADE-FR-0011     issued at the valuation date, t = 0; proj_len 84",
        "  22  ADE-FR-0012-F13 to be issued at t = 13, 13 months after the valuation date; "
        "proj_len 253"]


@pytest.mark.parametrize("file", ["mort_table.csv", "itt_inception_table.csv"])
def test_a_sex_a_table_lacks_is_refused_naming_its_points(tmp_path, file):
    """A table without one sex reads, and the points of that sex are refused, by name.

    Each sex runs over its own ages, so a table that holds men alone is a whole one, and a
    portfolio of men projects on it; ``ADE_FR_S`` meets the missing sex as the ``KeyError``
    of a woman's first month.  Here the model point table is refused, naming every point the
    file does not rate, and the same table without them reads and projects.
    """
    men = {file: lambda rates: rates[rates["sex"] == "M"]}
    (tmp_path / "men").mkdir()
    table = _committed()
    model = _read_edited(tmp_path / "all", _same, edits=men)
    alone = _read_edited(tmp_path / "men", lambda t: t[t["sex"] == "M"], edits=men,
                         cohorts_edit=lambda h: h[h["point_id"] != 21])
    try:
        women = table.index[table["sex"] == "F"].tolist()
        assert women == [6, 12, 21, 22]
        message = f"{TABLE}: sex must be one {file} rates; it is not at point_id {women}"
        _refused(model.Data.model_point_table, message)
        assert len(alone.Data.model_point_table()) == len(table) - len(women)
        assert _checks(_point(alone, 13)) == []
    finally:
        _close(alone)
        _close(model)


# ---------------------------------------------------------------------------
# The domain of each Reference, NaN and infinity outside every one: refused by name, where
# the frame is asked for (D8, "not finite, refused everywhere").  ADE_FR_S checks none of
# them: a NaN expense prints a NaN account, and a NaN ipt_mort_factor is certain death.  An
# infinity is asked in single precision too, beside which numpy casts the largest double to
# an infinity, so that a bare comparison with it lets one through.
# Each case is (id, the References set, the point, the message of the refusal, what the
# reports do), the last one of :func:`_domain`'s: None where every report is held whole and
# finite, "frame" where proj_len() alone is asked, a number past the largest float being met
# in a report; and one text, where that is what the reports refuse the point with.


def _domain(ref, rule, accepted, refused, point=1):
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
_FROM_0_WHOLE = "a whole number below 2**53, 0 or more"
_FROM_0_TO_1 = "a number from 0 to 1"
_NOT_WHOLE = (-1, math.nextafter(5.0, 4.0), math.nextafter(5.0, 6.0), WHOLE, 1e300)
_LARGEST = int(WHOLE - 1)
DOMAINS = [
    *_domain("issue_age_min", _FROM_0_WHOLE, {0: None, 52.0: None, WHOLE - 1: (
        f"point_id 1: the age at adhesion, 52, is below issue_age_min, {_LARGEST}")},
             _NOT_WHOLE),
    *_domain("issue_age_max", _FROM_0_WHOLE, {52.0: None, WHOLE - 1: None, 0: (
        "point_id 1: the age at adhesion, 52, is above issue_age_max, 0")}, _NOT_WHOLE),
    *_domain("loan_term_min", _FROM_0_WHOLE, {0: None, 240.0: None, WHOLE - 1: (
        f"point_id 1: the loan's term, 240 months, is below loan_term_min, {_LARGEST}")},
             _NOT_WHOLE),
    *_domain("loan_term_max", _FROM_0_WHOLE, {240.0: None, WHOLE - 1: None, 0: (
        "point_id 1: the loan's term, 240 months, is above loan_term_max, 0")}, _NOT_WHOLE),
    *_domain("itt_max_days_max", _FROM_0_WHOLE, {1095.0: None, WHOLE - 1: None, 0: (
        "point_id 1: itt_max_days, 1095, is above itt_max_days_max, 0")}, _NOT_WHOLE),
    *_domain("ptia_ratio", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("ipt_mort_factor", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("ipt_share_at_cap", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1)),
    *_domain("selection_load", "a finite number, -1 or more", (-1.0, BIG),
             (math.nextafter(-1.0, -2.0),)),
    *_domain("claim_admission", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1)),
    *_domain("market_prem_ratio", "a finite number above 0", (ABOVE_0, BIG),
             (0.0, BELOW_0)),
    *_domain("lapse_beta", _FROM_0_FINITE, (0.0, BIG), (BELOW_0,)),
    *_domain("subst_acceptance", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1)),
    *_domain("lapse_rate_max", _FROM_0_TO_1, (0.0, 1.0), (BELOW_0, ABOVE_1)),
    *_domain("expense_maint", _FROM_0_FINITE, {0.0: None, BIG: FRAME_ALONE}, (BELOW_0,)),
    *_domain("expense_claim", _FROM_0_FINITE, {0.0: None, BIG: FRAME_ALONE}, (BELOW_0,)),
    *_domain("inflation_rate", "a finite number, -1 or more", {
        -1.0: None, BIG: FRAME_ALONE}, (math.nextafter(-1.0, -2.0),)),
    *_domain("disc_rate", "a finite number above -1", (math.nextafter(-1.0, 0.0), BIG),
             (-1.0, -2.0)),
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
    """Every report of ``proj`` has a row a month of its frame, in finite floats."""
    for name in REPORTS:
        frame = proj.cells[name]()
        assert len(frame) == proj.proj_len() > 0, (case, name)
        assert np.isfinite(frame.to_numpy(dtype=float)).all(), (case, name)


@pytest.mark.parametrize("case, refs, point, message, report", DOMAINS,
                         ids=[c[0] for c in DOMAINS])
def test_each_reference_is_held_to_its_domain_at_both_edges(domain_model, case, refs, point,
                                                            message, report):
    """``proj_len()`` holds each Reference to its domain, NaN and the infinities outside it,
    in either precision.

    ``ADE_FR_S`` checks none of them, and off its domain each projects a negative expense or
    incidence, more claims admitted than there are, or a NaN that a comparison loses: a NaN
    ``ipt_mort_factor`` reads as certain death and a NaN ``market_prem_ratio`` as no gap,
    every check passing.  The frame refuses each such Reference, by name, before it projects
    anything, and every report and check with it, at the nearest value outside each edge of
    its domain, and accepts the edge itself (:data:`DOMAINS`): the whole numbers at a
    fraction and at exactly ``2**53`` too.  Each edge accepted projects its reports, in
    finite floats over the whole frame, but where an amount passes the largest float, where
    the frame alone is asked; and where a bound at its edge refuses the point, the message
    names the two.  A whole float, ``240.0``, reads as the whole number.
    """
    shipped = {ref: getattr(domain_model.Projection, ref) for ref in refs}
    try:
        p = _point(_set_refs(domain_model, refs), point)
        if message is not None or report not in (None, FRAME_ALONE):
            for name in (*REPORTS, *CHECKS):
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


# ---------------------------------------------------------------------------
# The edges of the in-force interface: extra rows of the committed table, each a committed
# row under a label of its own with columns changed, and its claims with it, as _with_rows
# takes them: {duration: share}, or None for the committed row's own.  The anchor cell at 60
# opens on an anniversary with 36 claim durations held; the borrower of 58 at 84 on the very
# anniversary his ITT/IPT cover ends, and at 90 past it; and _NEW is the anchor cell issued
# now.
_NEW, _AT_18, _AT_60 = ("twin", 1, 0), ("derived", 1, 18), ("derived", 1, 60)
_CRD_PREM, _CRD_IPT = ("derived", 2, 30), ("derived", 5, 42)
_AT_END, _PAST_END = ("derived", 8, 84), ("derived", 8, 90)
_HEALTHY = {"pols_healthy_init": 1.0, "pols_ipt_init": 0.0}
_NONE = {"pols_healthy_init": 0.0, "pols_ipt_init": 0.0}


def _with_rows(rows):
    """The committed table and its claims with ``rows`` added, ``{label: (the row it is a
    copy of, the columns changed, its claims)}``, as ``(table, claims)``."""
    table, held = _committed(), _cohorts()
    added, lines = {}, [held]
    for label, (case, columns, claims) in rows.items():
        of = _label(table, *case)
        added[label] = {**table.loc[of].to_dict(), **columns}
        own = (held[held["point_id"] == of] if claims is None else pd.DataFrame(
            {"z": list(claims), "pols_itt_dur_init": list(claims.values())}))
        lines.append(own.assign(point_id=label)[list(held.columns)])
    out = pd.concat([table, pd.DataFrame(added).T.rename_axis("point_id")[
        list(table.columns)].infer_objects()])
    return out, pd.concat([part for part in lines if len(part)], ignore_index=True)


def _moved_share(by, case=_AT_60):
    """The healthy share of the row of ``case``, ``by`` past the committed one."""
    table = _committed()
    return {"pols_healthy_init": table.at[_label(table, *case), "pols_healthy_init"] + by}


EDGES = {
    # a duration written as a float
    23: (_AT_60, {"duration_mth": 60.0}, None),
    # 38 shares that miss 1 by half a millionth each, over it and under
    24: (_AT_60, _moved_share(1.9e-5), None),
    25: (_AT_60, _moved_share(-1.9e-5), None),
    # a count of 0
    26: (_AT_60, {"policy_count": 0.0}, None),
    # the horizon
    27: (("future", 12, -13), {"duration_mth": -120}, {}),
    # the youngest at adhesion, and the oldest, each on the longest loan; the shortest loan
    28: (_NEW, {"entry_age": 18, "loan_term_months": 420}, {}),
    29: (_NEW, {"entry_age": 64, "loan_term_months": 420, "deces_end_age": 99}, {}),
    30: (_NEW, {"loan_term_months": 12}, {}),
    # a loan that ends with its death cover
    31: (_NEW, {"deces_end_age": 72}, {}),
    # one month in force, a claim made in it; and two, the least an IPT takes
    32: (_AT_18, {"duration_mth": 1, "pols_healthy_init": 0.9, "pols_ipt_init": 0.0},
         {1: 0.1}),
    33: (_AT_18, {"duration_mth": 2, "pols_healthy_init": 0.0, "pols_ipt_init": 1.0}, {}),
    # the last month of a loan, of one instalment, and all of it in claim
    34: (_AT_60, {"duration_mth": 239, "itt_ipt_end_age": 85}, None),
    35: (_AT_60, {"duration_mth": 239, "itt_ipt_end_age": 85, **_NONE}, {36: 1.0}),
    # every policy in claim at the cover's very end, by cohort and in IPT, and past it none
    36: (_AT_END, _NONE, {1: 0.5, 36: 0.5}),
    37: (_AT_END, {"pols_healthy_init": 0.0, "pols_ipt_init": 1.0}, {}),
    38: (_PAST_END, {}, {}),
    # an ITT paid a month at the most, and a claim at the end of it; and one in its last
    # month on a contract of 36
    39: (_AT_60, {"itt_max_days": 16, **_NONE}, {1: 1.0}),
    40: (_AT_60, {"duration_mth": 36, **_NONE}, {36: 1.0}),
    # no ITT, IPT or PTIA cover at all, each ended before the adhesion; and none that ends
    41: (_AT_60, {"itt_ipt_end_age": 0, "ptia_end_age": 0, **_HEALTHY}, {}),
    42: (_AT_60, {"itt_ipt_end_age": WHOLE - 1, "ptia_end_age": WHOLE - 1,
                  "deces_end_age": WHOLE - 1}, None),
    # a loan at no interest, and one at its whole capital a year
    43: (_AT_60, {"loan_rate_annual": 0.0}, None),
    44: (_AT_60, {"loan_rate_annual": 1.0}, None),
    # a cent of capital, and a great deal
    45: (_AT_60, {"capital_initial": 0.01}, None),
    46: (_AT_60, {"capital_initial": 1e15}, None),
    # the least quotité there is
    47: (_AT_60, {"quotite": ABOVE_0}, None),
    # the premium's rate at both ends, and left blank where the premium is on the balance
    48: (_AT_60, {"premium_rate_annual": 0.0}, None),
    49: (_AT_60, {"premium_rate_annual": 1.0}, None),
    50: (_CRD_PREM, {"premium_rate_annual": _BLANK}, None),
    # the income lost at both ends, and left blank where the indemnity is the instalment
    51: (_AT_60, {"indemnity_basis": "indemnitaire", "income_loss_ratio": 0.0}, None),
    52: (_AT_60, {"indemnity_basis": "indemnitaire", "income_loss_ratio": 1.0}, None),
    53: (_AT_60, {"income_loss_ratio": _BLANK}, None),
    # an IPT share of 0 beside claims in their last month, where IPT is a capital
    54: (_CRD_IPT, _NONE, {36: 1.0}),
    # a claim of no share on a line of its own, and a claim of every duration past the
    # cover's end, each of no share
    55: (_AT_60, _HEALTHY, {5: 0.0}),
    56: (_PAST_END, {}, {1: 0.0, 36: 0.0}),
    # the last label a float tells from the next, on its claims' lines too
    int(WHOLE - 1): (_AT_60, {}, None),
}


def test_the_edges_of_the_in_force_interface_are_accepted(tmp_path):
    """Each edge of the in-force interface is read, and projects its reports (T5).

    :data:`EDGES`, each a committed row under a label of its own with columns changed, in
    one table: ``Data`` reads it, and each row projects its three reports in finite floats
    over the whole frame, every check closing.  So a row ``Data`` accepts fails no check for
    a rounding ``Data`` allowed: the shares 19 millionths apart from 1 project as they
    stand.  ``60.0`` is a whole number of months, read back as the ``int`` the policy clock
    counts in, and the row projects what the one it is a copy of does, bit for bit; so do
    the rows whose blank rate nothing reads.  A count of 0 projects zeros; the contract
    issued ten years on opens there; every claim at the very end of its cover is back in
    health in month 0, paid nothing; and an ITT of 16 days is one of a month, which pays its
    claim once and assesses it.
    """
    table, held = _with_rows(EDGES)
    model = mx.read_model(_sec_inputs(tmp_path, table, held), name=_name("edges"))
    try:
        assert len(model.Data.model_point_table()) == len(_committed()) + len(EDGES)
        kept = (23, 24, 25, 26, 27, 34, 35, 36, 37, 39, 40, 50, 53, int(WHOLE - 1))
        for label in EDGES:
            p = _point(model, label)
            _whole_and_finite(p, label)
            assert _checks(p) == [], label
            if label not in kept:                                       # read again below
                _release(model, _key(model, label))
        assert type(_point(model, 23).duration_mth_init()) is int
        for label, case in ((23, _AT_60), (50, _CRD_PREM), (53, _AT_60),
                            (int(WHOLE - 1), _AT_60)):
            shipped = _point(model, _label(_committed(), *case))
            for name in REPORTS:
                assert frame_mismatches(shipped.cells[name](), _point(model, label).cells[
                    name](), rtol=0.0, atol=0.0) == [], (name, label)
        for label, by in ((24, 1.9e-5), (25, -1.9e-5)):
            p = _point(model, label)
            held = pytest.approx(p.policy_count() * (1.0 + by), rel=1e-12)
            assert p.pols_states_init() == held and p.pols_if(0) == held, label
        assert (_point(model, 26).result_cf().drop(columns="crd") == 0.0).all().all()
        late = _point(model, 27)
        assert late.t_entry() == 120 and late.pols_if(120) == late.pols_healthy(120) == 1.0
        assert (late.result_cf().loc[:119] == 0.0).all().all()
        for label in (34, 35):
            p = _point(model, label)
            assert p.proj_len() == 1 and p.crd(p.duration_mth(0) + 1) == 0.0, label
            stays = p.pols_if(0) - p.pols_exit(0)
            assert p.pols_maturity(0) == pytest.approx(stays) and stays > 0.0, label
        assert _point(model, 35).claims(0, "ITT") > 0.0 == _point(model, 35).premiums(0)
        for label in (36, 37):
            p = _point(model, label)
            back = p.pols_itt_transfer(0) + p.pols_ipt_transfer(0)
            assert p.pols_healthy(0) == p.pols_if(0) == back == p.policy_count(), label
            assert p.premiums(0) == p.prem_pp(0) * p.policy_count() > 0.0, label
            assert p.claims(0, "ITT") == p.claims(0, "IPT") == 0.0, label
        short, last = _point(model, 39), _point(model, 40)
        assert (short.itt_max_months(), last.itt_max_months()) == (1, 36)
        for p in (short, last):
            stays = p.itt_surv_step(p.itt_max_months())
            assert p.pols_itt_cap(0) == p.policy_count() * stays > 0.0
            assert p.claims(0, "ITT") == p.benefit_itt_pp() * p.pols_itt_cap(0)
            assert p.pols_itt(1) == p.pols_itt_inception(0) == 0.0 < p.pols_healthy(1)
    finally:
        _close(model)


# ---------------------------------------------------------------------------
# The assumption tables
#
# Data checks each table before a value of it is read, in the cell that reads it
# (FRLIB-SEC-PLAN.md §6.1, caps, for every model; USLIB-SEC-PLAN.md §7.1, precised at M3,
# item 9).  Each case is the shipped tables with one fault, read from a copy, refused by its
# Data cell alone, naming the file, the column and its lines, the header line 1, and through
# a projection of the point that pays on the capital owed, which reads all six.  The lines
# are the shipped files': mort_table.csv holds the men's ages 30 to 85, by fives, on lines 2
# to 13 and the women's on lines 14 to 25; itt_inception_table.csv the men's 30 to 65, by
# fives, and 69 on lines 2 to 10 and the women's on lines 11 to 19; crd_rate_table.csv 30 to
# 70 on lines 2 to 10; itt_termination_table.csv the claim years 1 to 3 on lines 2 to 4;
# lapse_table.csv the policy years 1 to 6 on lines 2 to 7; and franchise_table.csv its five
# deferred periods, 30 to 180, on lines 2 to 6.  Each value refused is the next one past
# what its rule accepts, as in MALFORMED.
MORT, INCEPTION, TERMINATION, FRANCHISE, LAPSE, SCALE = (
    "mort_table.csv", "itt_inception_table.csv", "itt_termination_table.csv",
    "franchise_table.csv", "lapse_table.csv", "crd_rate_table.csv")
READERS = {file: file.removesuffix(".csv") for file in (
    MORT, INCEPTION, TERMINATION, FRANCHISE, LAPSE, SCALE)}
RATES = {MORT: ("mort_rate",), INCEPTION: ("itt_inception_rate",),
         TERMINATION: ("itt_recovery_rate", "itt_to_ipt_rate", "itt_mort_rate"),
         FRANCHISE: ("franchise_factor",), LAPSE: ("lapse_rate",), SCALE: ("crd_rate",)}
KEYS = {MORT: ("sex", "age"), INCEPTION: ("sex", "age"),
        TERMINATION: ("claim_duration_year",), FRANCHISE: ("franchise_days",),
        LAPSE: ("policy_year",), SCALE: ("age",)}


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
_AGE = ": age must be a whole number below 2**53, 0 or more" + _NOT_ON
_YEAR = " must be a whole number below 2**53" + _NOT_ON
_YEARS = ": the years must run from 1, one line a year, without a gap or a repeat; "
_PIVOTED = {MORT: "each sex and age must have one line; M, 60 is on lines [8, 26]",
            INCEPTION: "each sex and age must have one line; M, 60 is on lines [8, 20]",
            SCALE: "each age must have one line; 60 is on lines [8, 11]"}
_YEARLY = {TERMINATION: "claim_duration_year", LAPSE: "policy_year"}
UNREADABLE = [
    *[(f"no {column} column in {file}", file,
       lambda table, column=column: table.drop(columns=column),
       f"{file} has no {column} column")
      for file in READERS for column in (*KEYS[file], *RATES[file])],
    *[(f"{column} {what}", file, _written(column, value, _on(2, 4)),
       f"{file}: {column} must be a number from 0 to 1" + _NOT_ON + "[2, 4]")
      for file in READERS if file != FRANCHISE for column in RATES[file]
      for what, value in (("past 1", ABOVE_1), ("below 0", BELOW_0), ("blank", _BLANK),
                          ("without end", math.inf), ("in text", "0,9 %"))],
    *[(f"a deferral factor {what}", FRANCHISE,
       _written("franchise_factor", value, _on(2, 6)),
       f"{FRANCHISE}: franchise_factor must be a finite number, 0 or more" + _NOT_ON
       + "[2, 6]")
      for what, value in (("below 0", BELOW_0), ("that is blank", _BLANK),
                          ("without end", math.inf), ("in text", "one"))],
    *[(f"{what} in {file}", file, edit, f"{file}{message}")
      for file in _PIVOTED for what, edit, message in (
          ("an age a billionth off a whole number", _then(
              _written("age", 30.000000001, _on(2)),
              _written("age", 34.999999999, _on(3))), _AGE + "[2, 3]"),
          ("an age of 2**53 and one below 0", _then(
              _written("age", WHOLE, _on(9)), _written("age", -1, _on(2))),
           _AGE + "[2, 9]"),
          ("a blank age", _written("age", _BLANK, _on(5)), _AGE + "[5]"),
          ("a text age", _written("age", "sixty", _on(8)), _AGE + "[8]"),
          ("an age twice", _repeated(_on(8)), f": {_PIVOTED[file]}"),
          ("no line", _dropped(lambda t: t["age"] >= 0), " holds no line of rates"))],
    *[(f"{what} in {file}", file, _written("sex", value, _on(8, 19)),
       f"{file}: sex must be M or F" + _NOT_ON + "[8, 19]")
      for file in (MORT, INCEPTION)
      for what, value in (("a line of another sex", "U"), ("a line of no sex", _BLANK))],
    *[(f"{what} in {file}", file, edit, f"{file}{message}")
      for file, key in _YEARLY.items() for what, edit, message in (
          ("years a billionth off a whole number", _then(
              _written(key, 1.000000001, _on(2)),
              _written(key, 1.999999999, _on(3))), f": {key}{_YEAR}[2, 3]"),
          ("years of 2**53 either way", _then(
              _written(key, WHOLE, _on(4)), _written(key, -WHOLE, _on(2))),
           f": {key}{_YEAR}[2, 4]"),
          ("a blank year", _written(key, _BLANK, _on(3)), f": {key}{_YEAR}[3]"),
          ("a text year", _written(key, "two", _on(3)), f": {key}{_YEAR}[3]"),
          ("a year missing", _dropped(_at(key, 2)), f"{_YEARS}no line holds {key} 2"),
          ("a year 0", _written(key, 0, _on(2)),
           f"{_YEARS}{key} 0, below 1, is on lines [2]; no line holds {key} 1"),
          ("no year", _dropped(lambda t, key=key: t[key] > 0),
           f"{_YEARS}no line holds one"))],
    ("two claim years twice", TERMINATION, _repeated(_at("claim_duration_year", 1, 3)),
     f"{TERMINATION}{_YEARS}claim_duration_year 1, repeats on lines [2, 5]; "
     f"claim_duration_year 3, repeats on lines [4, 6]"),
    ("two policy years missing", LAPSE, _dropped(_at("policy_year", 2, 3)),
     f"{LAPSE}{_YEARS}no line holds policy_year 2 to 3"),
    *[(f"a deferred period {what}", FRANCHISE, edit, f"{FRANCHISE}: {message}")
      for what, edit, message in (
          ("a billionth off a whole number", _then(
              _written("franchise_days", 30.000000001, _on(2)),
              _written("franchise_days", 59.999999999, _on(3))),
           "franchise_days must be a whole number below 2**53, 0 or more; it is not on "
           "line [2, 3]"),
          ("of 2**53 and one below 0", _then(
              _written("franchise_days", WHOLE, _on(6)),
              _written("franchise_days", -1, _on(2))),
           "franchise_days must be a whole number below 2**53, 0 or more; it is not on "
           "line [2, 6]"),
          ("that is blank", _written("franchise_days", _BLANK, _on(4)),
           "franchise_days must be a whole number below 2**53, 0 or more; it is not on "
           "line [4]"),
          ("twice, and another", _repeated(_at("franchise_days", 60, 180)),
           "each franchise_days must have one line; 60 is on lines [3, 7]; 180 is on lines "
           "[6, 8]"))],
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

    ``ADE_FR_S`` reads a rate past 1 as certain, a blank one as a NaN its caps lose, and a
    negative one as policies coming back; interpolates between two lines of one age as they
    fall; and meets a missing sex or year as a ``KeyError`` only where a projection reaches
    it.  Here the cell that reads the table refuses each, naming the file, the column and
    its lines (:data:`UNREADABLE`), and so does a projection of the point that pays on the
    capital owed, whichever table it is.
    """
    model, files = unreadable
    ref, message = ASKED_FIRST[file][0], message.replace(file, files[case])
    setattr(model.Data, ref, files[case])
    try:
        _refused(model.Data.cells[READERS[file]], message)
        _refused(lambda: _point(model, 2).result_cf(), message)
    finally:
        setattr(model.Data, ref, file)


def _with_edges(columns):
    """An edit of a table that writes each column's two values of ``columns``, ``{column:
    (first, last)}``, on its first line and its last."""
    return _then(*(
        _written(column, value, lambda table, row=row: table.index == row % len(table))
        for column, values in columns.items() for value, row in zip(values, (0, -1))))


# The least and the greatest value each rule of the assumption tables accepts, by column: a
# rate from 0 to 1, and a factor on one up to the largest float.  They are written on the
# first line and the last of each table.
TABLE_EDGES = {file: dict.fromkeys(columns, (0.0, BIG if file == FRANCHISE else 1.0))
               for file, columns in RATES.items()}


def test_each_assumption_table_is_read_at_the_edges_its_rules_accept(tmp_path):
    """The last value each rule of the assumption tables accepts is read, as it stands.

    Each case of :data:`UNREADABLE` breaks a rule, so a rule drawn tighter than its message
    says, which refuses a rate of exactly 1, passes them all.  So the tables are read here
    at both edges of each column of values (:data:`TABLE_EDGES`), and S's points project on
    them, a rate of 1 emptying what it falls on, in finite floats with every check closing.
    A table may be as short as one line, a rate held flat at every age or year, a deferred
    period of no days is one, and an age may be 0.
    """
    model = _read_edited(tmp_path / "edges", _same, edits={
        file: _with_edges(columns) for file, columns in TABLE_EDGES.items()})
    try:
        for file, columns in TABLE_EDGES.items():
            read = model.Data.cells[READERS[file]]()
            raw = pd.read_csv(pathlib.Path(model.Data.input_dir()) / file).iloc[[0, -1]]
            for column, edges in columns.items():
                for edge, (_, line) in zip(edges, raw.iterrows()):
                    key = tuple(line[name] for name in KEYS[file])
                    held = read[column].loc[key if len(key) > 1 else key[0]]
                    assert held == line[column] == edge, (column, key)
        for s_point in S_POINTS:
            p = _point(model, s_point)
            _whole_and_finite(p, s_point)
            assert _checks(p) == [], s_point
            _release(model, _key(model, s_point))
    finally:
        _close(model)

    first = {file: (lambda t: t.groupby("sex").head(1).assign(age=0)) if "sex" in KEYS[file]
             else (lambda t, file=file: t.head(1).assign(**{KEYS[file][0]: 1}))
             for file in (MORT, INCEPTION, TERMINATION, LAPSE)}
    first[SCALE] = lambda t: t.head(1).assign(age=0)
    first[FRANCHISE] = lambda t: t.head(1).assign(franchise_days=0)
    model = _read_edited(tmp_path / "one", lambda t: t.assign(franchise_days=0),
                         edits=first)
    try:
        for s_point in (2, 6, 8):
            p = _point(model, s_point)
            _whole_and_finite(p, s_point)
            assert _checks(p) == [] and p.franchise_factor() == 1.6, s_point
            sex = {"M": 1.0, "F": None}[p.sex()]
            for t in (0, 40, p.proj_len() - 1):
                assert p.mort_rate(t) == p.mort_rate(0) > 0.0, (s_point, t)
                assert p.itt_inception_rate(t) == p.itt_inception_rate(0) > 0.0
                assert p.crd_rate(t) == 0.0014 and p.lapse_rate_base(t) == 0.04
            assert sex is None or p.mort_rate(0) == 0.0006
            assert [p.itt_recovery_rate(z) for z in (1, 13, 36)] == [0.55] * 3
    finally:
        _close(model)


# Each input file as (the Reference that names it, every column of numbers its check reads,
# the one it checks first ahead, and the cells of Data that must refuse it).  The model
# point table asks the two tables kept by sex for the sexes they rate and the deferred
# periods for theirs, and the claims ask it for their points.
_POINTS = ("model_point_table", "inforce_cohorts")
ASKED_FIRST = {
    TABLE: ("model_point_file", tuple(column for column in COLUMNS if column not in (
        CODES_OF)), _POINTS),
    COHORTS: ("inforce_cohorts_file", ("point_id", "z", "pols_itt_dur_init"),
              ("inforce_cohorts",)),
    MORT: ("mort_table_file", ("age", "mort_rate"), ("mort_table", *_POINTS)),
    INCEPTION: ("itt_inception_file", ("age", "itt_inception_rate"),
                ("itt_inception_table", *_POINTS)),
    TERMINATION: ("itt_termination_file", (*KEYS[TERMINATION], *RATES[TERMINATION]),
                  ("itt_termination_table",)),
    FRANCHISE: ("franchise_file", (*KEYS[FRANCHISE], *RATES[FRANCHISE]),
                ("franchise_table", *_POINTS)),
    LAPSE: ("lapse_table_file", (*KEYS[LAPSE], *RATES[LAPSE]), ("lapse_table",)),
    SCALE: ("crd_rate_file", ("age", "crd_rate"), ("crd_rate_table",))}


def test_a_cell_of_data_asked_first_refuses_a_table_in_its_own_words(tmp_path):
    """Whichever cell of ``Data`` is asked first, a malformed file is refused by its check.

    One cell reads and checks each file, whole, and names the file, the column and the
    lines.  A reader that sorted, joined or converted a column ahead of its check would
    raise pandas' ``Unable to parse string``, which names none of them.  So with a text in
    every column of numbers, the keys among them, on line 5 of the file, every cell is asked
    on its own, ``Data`` cleared before each (:data:`ASKED_FIRST`): those that need the file
    refuse it, all in the check's words, and any other reads what it read before.
    """
    folder = _sec_inputs(tmp_path, _committed(), _cohorts(), {
        TERMINATION: lambda t: pd.concat([t, t.tail(1).assign(claim_duration_year=4)])})
    model = mx.read_model(folder, name=_name("asked_first"))
    data = model.Data
    asked = [name for name, cells in data.cells.items()
             if not cells.parameters and name != "input_dir"]
    assert {*READERS.values(), *_POINTS} == set(asked)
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


def test_a_table_is_read_flat_beyond_its_ends(sec_model, tmp_path):
    """Past a table's last pivot age, year or claim year the last is read, as in
    ``ADE_FR_S``, and below its first pivot age the first is.

    Copies with a line added past an end at the value there project the committed numbers
    bit for bit, whatever lies between: mortality at 100 and at 18, inception at 80, the CRD
    scale at 90, a seventh policy year.  And copies that end short of what the frame reads
    do not: without the oldest pivot ages, the sixth policy year or the third claim year,
    their points read the last that is left.  A seventh policy year at another rate is read
    from there on.
    """
    def ends_at(key, value):
        return lambda t: pd.concat([t, t.groupby("sex").tail(1).assign(**{key: value})]
                                   if "sex" in t else [t, t.tail(1).assign(**{key: value})])

    longer = {MORT: _then(ends_at("age", 100), lambda t: pd.concat(
                  [t.groupby("sex").head(1).assign(age=18), t])),
              INCEPTION: ends_at("age", 80), SCALE: ends_at("age", 90),
              LAPSE: ends_at("policy_year", 7)}
    rows = (_NEW, _CRD_PREM, _AT_END, ("twin", 6, 0), ("future", 12, -13))
    # beside the committed points and claims themselves, which no edit writes again
    model = mx.read_model(temp_inputs(tmp_path / "longer", model_path(SEC), edits=longer),
                          name=_name("longer"))
    try:
        for case in rows:
            mine, base = _row(model, *case), _row(sec_model, *case)
            for report in REPORTS:
                assert mine.cells[report]().equals(base.cells[report]()), (case, report)
    finally:
        _close(model)
    for file, cut, case, cell in (
            (MORT, _dropped(_at("age", 80, 85)), _AT_END, "mort_rate"),
            (INCEPTION, _dropped(_at("age", 65, 69)), _NEW, "itt_inception_rate"),
            (SCALE, _dropped(_at("age", 65, 70)), _CRD_PREM, "crd_rate"),
            (LAPSE, _dropped(_at("policy_year", 6)), _NEW, "lapse_rate_base"),
            (TERMINATION, _dropped(_at("claim_duration_year", 3)), _NEW,
             "itt_recovery_rate")):
        model = _read_edited(tmp_path / file, _same, edits={file: cut})
        try:
            mine, base = _row(model, *case), _row(sec_model, *case)
            t = base.proj_len() - 1
            assert mine.cells[cell](t) != base.cells[cell](t), file
            assert mine.cells[cell](t) == mine.cells[cell](t - 12) > 0.0, file
        finally:
            _close(model)
    # a policy year the table adds is read where it is reached, and to the end from there
    model = _read_edited(tmp_path / "seventh", _same, edits={LAPSE: lambda t: pd.concat(
        [t, t.tail(1).assign(policy_year=7, lapse_rate=0.05)])})
    try:
        added, base = _row(model, *_NEW), _row(sec_model, *_NEW)
        assert added.lapse_rate_base(71) == base.lapse_rate_base(71) != 0.05
        assert {added.lapse_rate_base(t) for t in range(72, 240)} == {0.05}
    finally:
        _close(model)


# The rows the float keys are read on, by what they are: the anchor cell, new business on
# the CRD premium, the vector full, the claim in ITT, and the one issued later.
FLOAT_KEYED = (("twin", 1, 0), ("twin", 2, 0), ("derived", 1, 60), ("derived", 9, 16),
               ("derived", 12, 45), ("future", 12, -13))


def test_keys_written_as_floats_and_lines_in_any_order_read_alike(tmp_path):
    """A key written ``55.0`` is the key 55, in every table, on any line.

    ``ADE_FR_S``'s lookups match a float key to the int the projection asks, so a table
    written by a tool that writes every number with a decimal point reads the same.  Each
    assumption table's keys, and the claims', are written as floats and their lines last to
    first, the model points' whole numbers as floats and their rows last to first, and
    points of each kind project what they do on a copy of the committed tables written as
    they are, exactly, in the three reports (:data:`FLOAT_KEYED`).
    """
    def turned(*columns):
        return lambda table: table.assign(
            **{c: table[c].astype(float) for c in columns}).iloc[::-1]

    edits = {file: turned(*(key for key in keys if key != "sex"))
             for file, keys in KEYS.items()}
    model = _read_edited(tmp_path / "turned", turned("duration_mth", *WHOLE_COLUMNS),
                         turned("point_id", "z"), edits)
    as_it_is = _read_edited(tmp_path / "as_it_is", _same, _same)
    try:
        assert list(model.Data.model_point_table().index) == list(_committed().index)[::-1]
        for case in FLOAT_KEYED:
            mine, base = _row(model, *case), _row(as_it_is, *case)
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0.0, atol=0.0) == [], (case, report)
            for name in ("proj_len", "t_entry", "duration_mth_init", "age_at_entry",
                         "loan_term_months", "itt_max_months"):
                assert type(mine.cells[name]()) is int, (case, name)
    finally:
        _close(as_it_is)
        _close(model)


# ---------------------------------------------------------------------------
# Every state S reaches


def _every_state_months(s_point):
    """The S months a point is restated at by the every-state test.

    By default the first four, through which the first claim incepts, is paid and turns IPT;
    the anniversaries of the first three years and the months beside them, by when the
    claims by duration have filled and the first is assessed at the cap; those of the end of
    the PTIA and of the ITT/IPT cover, and the months beside them; each fifth anniversary;
    and the last two months.  With ``FRLIB_SEC_FULL=1``, every month.
    """
    n, x = s_point.proj_len(), s_point.age_at_entry()
    if SEC_FULL:
        return list(range(1, n))
    months = {1, 2, 3, 4, 12, 13, 24, 25, 35, 36, 37, 38, n - 2, n - 1, *range(60, n, 60)}
    for end in (s_point.ptia_end_age(), s_point.itt_ipt_end_age()):
        months |= {12 * (end - x) - 1, 12 * (end - x), 12 * (end - x) + 1}
    return sorted(m for m in months if 0 < m < n)


def _states(s):
    """Each ``(S point, month)`` of :func:`_every_state_months` on every point of ``s``."""
    return [(point_id, d) for point_id in s.Data.model_point_table().index
            for d in _every_state_months(_point(s, point_id))]


def _as_billed(table, held):
    """The generator's rows as an administration system holds them: each share to six
    decimals, and a claim whose share rounds to none on no line (D6)."""
    shares = ["pols_healthy_init", "pols_ipt_init"]
    table = table.assign(**{c: table[c].astype(float).round(6) for c in shares})
    held = held.assign(pols_itt_dur_init=held["pols_itt_dur_init"].round(6))
    return table, held[held["pols_itt_dur_init"] > 0.0]


def _refused_in_force(folder, refs, checked):
    """What ``Data`` and each row of the table in ``folder`` refuse, read with ``refs`` set
    first, and the checks that do not hold on the rows ``checked`` names: ``Data``'s
    refusal, or each row's ``proj_len()``'s, by the line that names it; and how many rows
    were asked.  Each row is released once asked."""
    model = _set_refs(mx.read_model(folder, name=_name("every")), refs)
    try:
        try:
            model.Data.model_point_table()
            model.Data.inforce_cohorts()
        except Exception as err:                # reported, with the rows' states
            return [f"Data: {_raised(err)}"], 0
        found, asked = [], 0
        for key in point_keys(model):
            p = projection(model, key)
            try:
                p.proj_len()
                if p.policy_id() in checked:
                    found += [f"{p.policy_id()}: {name}" for name in _checks(p)]
            except Exception as err:            # reported, so every row is asked
                found.append(_raised(err))
            asked += 1
            _release(model, key)
        return found, asked
    finally:
        _close(model)


# The other inputs that move the states S reaches, beside the splice's: an inception load
# under which every life in health claims in its first month, whose states hold no healthy
# life and whose whole count is one claim; a PTIA ratio under which none is left, whose
# later states are a point of no policies; and hardly a claim, each of whose shares rounds
# to none at six decimals, though together they are more than two amounts' rounding.
EVERY_STATE_SETS = {
    "all_claim": {"selection_load": 1e6}, "none_left": {"ptia_ratio": 1e6},
    "few_claims": {"selection_load": -0.9995}}


@pytest.mark.parametrize("held", [pytest.param("exact", marks=FULL_ONLY),
                                  "to six decimals"])
@pytest.mark.parametrize("inputs", ["shipped", "spliced", *EVERY_STATE_SETS])
def test_every_state_s_reaches_is_accepted_in_force(s_model, spliced, tmp_path, inputs,
                                                    held):
    """Every state ``ADE_FR_S`` reaches is a valid opening state (T5), exact or as an
    extract holds it.

    ``Data``'s rules and ``proj_len()``'s hold an opening state to what a contract in force
    can be, so they must accept each state the S model reaches: a rule exercised only on the
    rows the other tests choose could refuse a state S reaches elsewhere (D6).  So each
    point of S is restated in force by the generator at the months of
    :func:`_every_state_months`, with its claims, into one table beside the twins: ``Data``
    reads both, and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised
    at M10).  It runs on each set of inputs on which the states differ (precised at M9): S
    as shipped; the splice's S, its variants among its points; and
    :data:`EVERY_STATE_SETS`.

    *to six decimals*, each share is rounded so, as an extract carries it, and a claim that
    rounds to none has no line: the shares then miss 1 by up to half a millionth each, which
    the reader allows, and the checks close on the states whose shares miss it the most, on
    either side of 1.  These are the rows the default run asks; with the full grid the
    states are asked *exact* too.
    """
    shared = {"shipped": s_model, "spliced": spliced.pair(1)[0]}.get(inputs)
    refs = EVERY_STATE_SETS.get(inputs, SPLICED_REFS if inputs == "spliced" else {})
    s = shared or _Swept(_set_refs(
        mx.read_model(model_path(TWIN), name=_name(inputs)), refs))
    try:
        states = _states(s.model)
        table, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=tuple(states), future=()), s.model)
    finally:
        s.release()
        if shared is None:
            s.model.close()
    points, claims = {p for p, _ in states}, companions[COHORTS]
    assert points == set(S_POINTS) | (set(VARIANTS) if inputs == "spliced" else set())
    assert len(table) == len(points) + len(states) and len(states) > 15 * len(points)
    assert (claims["pols_itt_dur_init"] == 1.0).sum() > 1 or inputs != "all_claim"
    none = table[table["policy_count"] == 0.0]
    assert (len(none) > 100) is (inputs == "none_left")
    assert (none["pols_healthy_init"] == 1.0).all()
    if held != "exact":
        table, claims = _as_billed(table, claims)
    rows = table.set_index("point_id")
    held_in = claims.groupby("point_id")["pols_itt_dur_init"].sum()
    apart = (rows["pols_healthy_init"] + rows["pols_ipt_init"] - 1.0
             + held_in.reindex(rows.index).fillna(0.0))[rows["duration_mth"] > 0]
    if held != "exact":
        most = apart[~apart.index.isin(held_in.index)].abs().max()
        assert bool(most > 1.1e-6) is (inputs == "few_claims"), most
        assert apart.abs().max() > 1.1e-6 or inputs == "none_left", apart.abs().max()
    worst = {rows.at[apart.idxmax(), "policy_id"], rows.at[apart.idxmin(), "policy_id"]}
    found, asked = _refused_in_force(_sec_inputs(tmp_path, rows, claims), refs, worst)
    assert not found and asked == len(rows), (len(found), found[:5])


# ---------------------------------------------------------------------------
# T6 -- regeneration


def test_the_committed_sec_inputs_are_what_s_generates():
    """The two generated files are what ADE_FR_S generates today.

    ``tools/gen_sec_points.py ADE_FR_SEC`` writes ``model_point_table_sec.csv`` and its
    companion, ``inforce_cohorts_sec.csv``, from the spec in ``fr_sec_support.py``.  Text is
    held exactly and a number by its value, to 1e-12, so that the comparison does not depend
    on the machine that wrote the files.  A mismatch means S, its tables or the spec
    changed: regenerate the files and review the diff, never edit them by hand.
    """
    assert check_generated(SEC) == []
    assert set(SPEC.companions) == {COHORTS}


# ---------------------------------------------------------------------------
# The product's own facts


def test_the_three_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date, ``duration_mth(t)`` from adhesion, and a claim
    from its own inception (V10).

    On the anchor cell's twin the first two coincide, and it enters as new business at
    ``t = 0``.  Restated at 60 it is five completed years in force there, in policy year 6
    at attained age 57, past the lapse table's step to 7 %; its loan has paid 60
    instalments, so a death in month 0 is worth the balance after the 61st, and the loan's
    last month is ``t = 179``.  The claim restated sixteen months on is due its 35th payment
    in month 0 and its 36th, the cap's, in month 1, whatever month its contract is in; and
    the claims its recovered lives have made since stand behind it, by the months each has
    run.  The contract issued 13 months on has nothing in force before ``t = 13``, though
    Python's floor makes ``t = 0``, policy month -13, one of policy year -1, and ``t = 1``
    an anniversary.  A timing or a kind the model does not know is refused rather than
    answered with another.
    """
    new = _row(sec_model, "twin", 1, 0)
    assert [new.duration_mth(t) for t in (0, 1, 239)] == [0, 1, 239]
    assert (new.t_entry(), new.pols_new_biz(0), new.pols_if(0)) == (0, 1.0, 1.0)
    old = _row(sec_model, "derived", 1, 60)
    assert (old.duration_mth(0), old.duration(0), old.policy_year(0), old.age(0)) == (
        60, 5, 6, 57)
    assert old.pols_new_biz(0) == 0.0 == new.pols_if_init()
    assert old.pols_if(0) == pytest.approx(old.pols_states_init(), rel=1e-14)
    assert (new.lapse_rate_base(0), old.lapse_rate_base(0)) == (0.04, 0.07)
    assert old.benefit_deces_pp(0) == old.crd(61) * old.quotite() < old.crd(60)
    assert old.proj_len() == 180 and old.crd(old.duration_mth(179) + 1) == 0.0
    assert [t for t in range(180) if old.pols_maturity(t) > 0.0] == [179]
    claim = _row(sec_model, "derived", 9, 16)
    held = [z for z in range(1, 37) if claim.pols_itt_dur(0, z) > 0.0]
    assert held == [*range(1, 16), 35] and claim.duration_mth(0) == 40
    assert [claim.pols_itt_cap(t) > 0.0 for t in range(4)] == [False, True, False, False]
    assert claim.pols_itt_dur(1, 36) == claim.pols_itt_dur(0, 35) * claim.itt_surv_step(35)
    fut = _row(sec_model, "future", 12, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 253)
    assert (fut.duration(0), fut.policy_year(0), fut.duration_mth(1)) == (-2, -1, -12)
    assert (fut.duration(13), fut.policy_year(13), fut.age(13)) == (0, 1, 40)
    assert not fut.is_active(12) and fut.is_active(13) and not fut.is_active(253)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    assert (fut.result_cf().loc[:12] == 0.0).all().all()
    for refused, message in ((lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing"),
                             (lambda: old.claims(0, "SURRENDER"), "invalid kind")):
        _refused(refused, message)


def test_the_committed_rows_continue_their_s_points(sec_model, s_model, tmp_path):
    """Each committed row in force, or issued later, is its S point from its month on.

    T6 compares a float to 1e-12, which pins a small share only to that much of itself, so
    each committed row is compared with its S point frame by frame and cell by cell, at the
    shipped assumptions (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the derived
    rows from their months, and the row issued 13 months on from S's issue month, all to
    1e-9 relative with no absolute floor but on the residuals, every cell but those expense
    inflation moves (:func:`_continues_s`), which the inflation test holds.

    The rows of S's two claims are at the shipped lapse table neither S's nor meant to be:
    the lives back in health lapse at the policy year their contract is in, and in S at the
    one it restarts.  The claim in IPT returns nobody to health before its cover ends, past
    the table's last year on either clock, so its two rows are S's in every column and cell
    but the lapse rate.  The claim in ITT does, from its first month, so its two rows are
    built by the generator from the same spec out of S on :data:`FLAT_LAPSE`, and compared
    there.
    """
    lapse = ("lapse_rate",)
    policies = {policy: label for label, policy in
                s_model.model.Data.model_point_table()["policy_id"].items()}
    table, found, compared = sec_model.Data.model_point_table(), [], []
    for point_id in table.index[table["duration_mth"] != 0]:
        s_point = policies[table.at[point_id, "source_policy_id"]]
        month, row = int(table.at[point_id, "source_mth"]), _point(sec_model, point_id)
        compared.append((s_point, month))
        if s_point == 9:
            continue
        s_proj = s_model.point(s_point)
        if s_point == 10:
            moved = {"lapse_rate_base", "lapse_rate", "lapse_rate_mth", "result_states"}
            apart = _compare(s_proj, row, month, moved | INFLATION_CELLS, INFLATED + lapse)
            assert _compare(s_proj, row, month, INFLATION_CELLS, INFLATED), month
        else:
            apart = _continues_s(s_proj, row, month)
        found += [f"point {point_id}: {line}" for line in apart]
    assert not found, found[:20]
    assert compared == [(9, 0), (10, 0), *SPEC.derived, *((p, -k) for p, k in SPEC.future)]
    level = _Swept(mx.read_model(temp_inputs(
        tmp_path / "s", model_path(TWIN), edits=FLAT_LAPSE), name=_name("level_s")))
    sec = None
    try:
        rows, companions = build_sec_table(SPEC, level.model)
        level.release()
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", rows, companions[COHORTS],
                                        FLAT_LAPSE), name=_name("level"))
        for kind, month in (("twin", 0), ("derived", 16)):
            assert _continues_s(level.point(9), _row(sec, kind, 9, month), month) == []
            assert _continues_s(s_model.point(9), _row(sec_model, kind, 9, month), month)
    finally:
        if sec is not None:
            _close(sec)
        _close(level.model)


def test_the_present_values_run_on_the_valuation_clock(sec_model, spliced):
    """The four present values discount each month from the valuation date (D7).

    No report reads them, and the splice leaves them out, since each model discounts from
    its own valuation date.  The factor is ``(1 + disc_rate)^-((t + 1) / 12)`` on every
    committed point, whatever month its contract is in, a flow falling at the month's end;
    the premiums', the claims', by kind and in total, and the expenses' are the flows' sums
    at it, and the outgo's the last two; and the claims of the six kinds add up to the total
    of them.  On the splice's inputs, on which every flow is S's, a point restated at ``d``
    is worth what S's months from ``d`` on are, carried ``d`` months forward.
    """
    for point_id in sec_model.Data.model_point_table().index:
        p = _point(sec_model, point_id)
        factors = [1.025 ** (-(t + 1) / 12.0) for t in range(p.proj_len())]
        assert [p.disc_factor(t) for t in range(p.proj_len())] == pytest.approx(
            factors, rel=1e-13), point_id
        flows, worth = p.result_cf(), lambda column: float(
            (flows[column] * factors).sum())                           # noqa: B023
        kinds = [p.pv_claims(_code(p, kind)) for kind in KINDS]
        assert kinds == pytest.approx([worth(f"claims_{kind.lower()}") for kind in KINDS],
                                      rel=1e-12), point_id
        totals = p.pv_claims(), p.pv_premiums(), p.pv_expenses(), p.pv_outgo()
        assert min(totals) > 0.0 and totals == pytest.approx(
            (math.fsum(kinds), worth("premiums"), worth("expenses"),
             math.fsum(kinds) + worth("expenses")), rel=1e-12), point_id
    s, sec = spliced.pair(1)
    for s_point, d in ((1, 66), (2, 60), (8, 84)):
        p, s_proj = _row(sec, "derived", s_point, d), s.point(s_point)
        months = range(d, s_proj.proj_len())
        for name, flow in (("pv_premiums", s_proj.premiums), ("pv_claims", s_proj.claims),
                           ("pv_expenses", s_proj.expenses)):
            tail = math.fsum(flow(t) * s_proj.disc_factor(t) for t in months)
            assert p.cells[name]() == pytest.approx(
                tail * (1.0 + p.disc_rate) ** (d / 12.0), rel=1e-9), (name, s_point, d)
        _release(sec, _row_key(sec, "derived", s_point, d))


# Each history column, the claims among them (FRLIB-SEC-PLAN.md H3, K14; §6.2), as (column,
# the S point and month it is read at, the cells that read it and what each makes of it on
# that row).  Each is read on a state S reached under the References of THEN, not today's,
# beside a copy of the row that holds in its place what S reaches at the same month under
# today's; the shares being of one count, the copy's healthy share takes up what the claims
# or the IPT share give up, and where the healthy share is the one replaced the claims do,
# all in one proportion.
THEN = {"market_prem_ratio": 0.5, "selection_load": 0.5, "ipt_share_at_cap": 0.8,
        "ipt_mort_factor": 1.5}
HISTORIES = [
    ("policy_count", (1, 60), ("pols_if_init", "pols_states_init", "pols_if"),
     ("result_cf", "result_states", "result_pols")),
    ("pols_healthy_init", (1, 60), ("pols_healthy",),
     ("result_cf", "result_states", "result_pols")),
    ("pols_itt_dur_init", (1, 60), ("itt_cohorts_raw", "itt_cohorts"),
     ("result_cf", "result_states", "result_pols")),
    ("pols_itt_dur_init", (8, 84), ("itt_cohorts_raw", "pols_itt_transfer"),
     ("result_pols",)),
    ("pols_ipt_init", (1, 60), ("pols_ipt_raw", "pols_ipt"),
     ("result_cf", "result_states", "result_pols")),
    ("pols_ipt_init", (8, 84), ("pols_ipt_raw", "pols_ipt_transfer"), ("result_pols",)),
]


@pytest.fixture(scope="module")
def histories(tmp_path_factory):
    """Each history of :data:`HISTORIES` and its copy that holds today's state in its place.

    S runs to each source month under :data:`THEN`, and the generator writes its state; the
    copies are added under labels ``900 +`` the history's place, and one model reads them
    all, at the shipped References.  Returns ``(sec, [(the row's label, the copy's label,
    the state written on the row, that on the copy)])``, a state being ``(count, healthy
    share, {z: share}, IPT share)``.
    """
    sources = tuple(dict.fromkeys(source for _, source, *_ in HISTORIES))
    spec = dataclasses.replace(SPEC, derived=sources, future=())
    built = []
    for refs in (THEN, {}):
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("history_s")), refs)
        try:
            table, companions = build_sec_table(spec, s)
        finally:
            _close(s)
        built.append((table.set_index("point_id"), companions[COHORTS]))

    def state(which, label):
        table, held = built[which]
        own = held[held["point_id"] == label]
        return (table.at[label, "policy_count"], table.at[label, "pols_healthy_init"],
                dict(zip(own["z"], own["pols_itt_dur_init"])),
                table.at[label, "pols_ipt_init"])

    table, held = built[0]
    made = []
    for i, (column, source, *_) in enumerate(HISTORIES):
        label, copy = _label(table, "derived", *source), 900 + i
        mine, todays = state(0, label), state(1, label)
        count, healthy, claims, ipt = mine
        if column == "policy_count":
            count = todays[0]
        elif column == "pols_healthy_init":
            by = (1.0 - todays[1]) / (1.0 - healthy)
            healthy, ipt = todays[1], ipt * by
            claims = {z: share * by for z, share in claims.items()}
        else:
            claims = todays[2] if column == "pols_itt_dur_init" else claims
            ipt = todays[3] if column == "pols_ipt_init" else ipt
            healthy = 1.0 - math.fsum((*claims.values(), ipt))
        table = pd.concat([table, table.loc[[label]].assign(
            policy_count=count, pols_healthy_init=healthy, pols_ipt_init=ipt,
            row_kind="copy").set_axis([copy]).rename_axis("point_id")])
        held = pd.concat([held, pd.DataFrame({
            "point_id": copy, "z": list(claims),
            "pols_itt_dur_init": list(claims.values())})], ignore_index=True)
        made.append((label, copy, mine, (count, healthy, claims, ipt)))
    sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("histories"), table, held),
                        name=_name("histories"))
    yield sec, made
    _close(sec)


@pytest.mark.parametrize("place", range(len(HISTORIES)),
                         ids=[f"{c[0]}-point{c[1][0]}" for c in HISTORIES])
def test_each_history_column_is_read_and_never_rebuilt(histories, place):
    """Each history column is the point's own, read, never rebuilt (K14, D6).

    A model that rebuilt the state in force from today's References, or restarted it as S
    does, would pass every comparison with S at today's.  So each column is read on a state
    S reached under :data:`THEN`, which departs from what today's References reach at the
    same month by more than 5 % of itself, beside a copy that holds today's
    (:data:`HISTORIES`).  Month 0 opens with the values read, to the last bit, in every cell
    that reads one: the count, the healthy lives, each claim duration's and the IPT's, each
    its share times the count; and the reports the column shows in part from the copy's, in
    the anchor cell in all three.  At the very end of the covers every claim is back in
    health before anything falls, so there the claims' shares show in the transfers alone.
    """
    (column, _, cells, shows), (sec, made) = HISTORIES[place], histories
    label, copy, mine, theirs = made[place]
    at = {"policy_count": 0, "pols_healthy_init": 1, "pols_itt_dur_init": 2,
          "pols_ipt_init": 3}[column]

    def amount(state):
        return math.fsum(state[2].values()) if at == 2 else state[at]

    assert abs(amount(mine) - amount(theirs)) > 0.05 * min(
        amount(mine), 1.0 - amount(mine)) > 0.0
    p, q = _point(sec, label), _point(sec, copy)
    table, lines = sec.Data.model_point_table(), sec.Data.inforce_cohorts()
    for x, at_label, written in ((p, label, mine), (q, copy, theirs)):
        count, healthy, ipt = (float(table.at[at_label, c]) for c in (
            "policy_count", "pols_healthy_init", "pols_ipt_init"))
        held = [float(lines.get((at_label, z), 0.0)) for z in range(1, 37)]
        assert [count, healthy, ipt, *held] == pytest.approx(
            [written[0], written[1], written[3],
             *(written[2].get(z, 0.0) for z in range(1, 37))], rel=1e-14, abs=0.0)
        back = x.pols_itt_transfer(0) + x.pols_ipt_transfer(0)
        assert (x.policy_count(), x.pols_if_init()) == (count, count)
        assert (x.pols_healthy_init(), x.pols_ipt_init()) == (healthy, ipt)
        assert [x.pols_itt_dur_init(z) for z in range(1, 37)] == held
        assert x.pols_healthy(0) == count * healthy + x.pols_itt_transfer(0) + (
            x.pols_ipt_transfer(0))
        assert x.itt_cohorts_raw(0) == [count * share for share in held]
        assert x.pols_ipt_raw(0) == count * ipt
        assert (back > 0.0) is (x.itt_cohorts(0) == [0.0] * 36) is (x.pols_ipt(0) == 0.0)
        assert x.pols_states_init() == pytest.approx(count, rel=1e-12)
        assert x.pols_if(0) == pytest.approx(count, rel=1e-12)
    assert all(p.cells[cell](*((0,) if p.cells[cell].parameters else ()))
               != q.cells[cell](*((0,) if q.cells[cell].parameters else ()))
               for cell in cells), cells
    for report in REPORTS:
        parts = frame_mismatches(q.cells[report](), p.cells[report](), rtol=1e-6, atol=0.0)
        assert bool(parts) == (report in shows), (report, parts[:3])


def _assumptions(folder, proj):
    """Every input that is an assumption, as one month may see it: the Projection's
    References, and the five assumption tables beside ``folder``'s model as they stand."""
    def read(file):
        return pd.read_csv(folder.parent / file)

    def by_sex(file, column):
        return {sex: (rows["age"].tolist(), rows[column].tolist())
                for sex, rows in read(file).groupby("sex")}

    claim = read(TERMINATION).set_index("claim_duration_year")
    return {
        **{ref: getattr(proj, ref) for ref in CHANGED_REFS},
        "mort": by_sex(MORT, "mort_rate"),
        "inception": by_sex(INCEPTION, "itt_inception_rate"),
        "deferral": read(FRANCHISE).set_index("franchise_days")[
            "franchise_factor"].to_dict(),
        "lapse": read(LAPSE)["lapse_rate"].tolist(),
        "claim": [claim[column].tolist() for column in RATES[TERMINATION]]}


def _written_out(pt, scale, before, today, d, ahead=0):
    """The cash flows of S's model point ``pt`` from its month ``d`` on, the product
    written out month by month from S's first.

    ``before`` are the assumptions of every month before ``d`` and ``today`` those from it
    on (:func:`_assumptions`), so that what became of the block before the valuation date is
    what it was under the first, and everything from it on is under the second.  ``scale``
    is the contract's own premium scale on the capital owed, ``(ages, rates)``, the same in
    every month.  ``ahead`` is the months a claim's contract had run when S opens it, by
    which the lapses of its recovered lives run ahead of S's from month ``d`` on.  It is the
    technical notes' processing order and nothing of either model's: one loop over the
    months, its states plain numbers.  ``d = 0`` with one set of assumptions throughout and
    ``ahead = 0`` is ``ADE_FR_S``.
    """
    monthly = lambda rate: 1.0 - (1.0 - rate) ** (1.0 / 12.0)             # noqa: E731
    term, i = int(pt.loan_term_months), pt.loan_rate_annual / 12.0
    instalment = pt.capital_initial * i / (1.0 - (1.0 + i) ** -term)
    insured = instalment * pt.quotite * (
        pt.income_loss_ratio if pt.indemnity_basis == "indemnitaire" else 1.0)
    longest = round(pt.itt_max_days * 12.0 / 365.25)
    healthy, claims, ipt = float(pt.status == "healthy"), [0.0] * longest, 0.0
    if pt.status == "itt":
        claims[int(pt.claim_duration_months)] = 1.0
    elif pt.status == "ipt":
        ipt = 1.0
    owed, premium, flows = pt.capital_initial, None, []
    for m in range(term):
        a, year = (before if m < d else today), m // 12
        age = pt.entry_age + year
        if m % 12 == 0:                         # the premium struck at each anniversary
            premium = pt.quotite / 12.0 * (
                pt.capital_initial * pt.premium_rate_annual
                if pt.premium_basis == "capital_initial" else owed * np.interp(age, *scale))
        if age >= pt.itt_ipt_end_age:           # the ITT/IPT cover's end
            healthy += math.fsum(claims) + ipt
            claims, ipt = [0.0] * longest, 0.0
        opens = healthy, math.fsum(claims), ipt
        owed = owed * (1.0 + i) - instalment if m < term - 1 else 0.0

        q = float(np.interp(age, *a["mort"][pt.sex]))
        gone = {"death": healthy * monthly(q)}
        left = healthy - gone["death"]
        gone["ptia"] = left * monthly(min(a["ptia_ratio"] * q, 1.0)) * (
            age < pt.ptia_end_age)
        left -= gone["ptia"]
        gap = max(1.0 / a["market_prem_ratio"] - 1.0, 0.0)
        lapse = a["lapse"][min((m + (ahead if m >= d else 0)) // 12,
                               len(a["lapse"]) - 1)] * (
            1.0 + a["lapse_beta"] * a["subst_acceptance"] * gap)
        gone["lapse"] = left * monthly(min(lapse, a["lapse_rate_max"]))
        left -= gone["lapse"]
        claim = min(float(np.interp(age, *a["inception"][pt.sex]))
                    * a["deferral"][pt.franchise_days] * (1.0 + a["selection_load"]), 1.0)
        gone["claim"] = left * monthly(claim) * (age < pt.itt_ipt_end_age)

        back = to_ipt = died = stay = 0.0
        moved = [gone["claim"]]
        for z, lives in enumerate(claims, start=1):
            recovers, turns, dies = (monthly(rates[min((z - 1) // 12, len(rates) - 1)])
                                     for rates in a["claim"])
            back += lives * recovers
            lives *= 1.0 - recovers
            to_ipt += lives * turns
            lives *= 1.0 - turns
            died += lives * dies
            lives *= 1.0 - dies
            stay += lives
            moved.append(lives)
        assessed = moved.pop()                  # the cap's, paid once more and assessed
        capped = a["ipt_share_at_cap"] * assessed
        ipt_deaths = ipt * monthly(min(a["ipt_mort_factor"] * q, 1.0))

        deaths = (gone["death"] + died + ipt_deaths) * (age < pt.deces_end_age)
        once = pt.ipt_benefit_basis == "crd"
        inflation = (1.0 + a["inflation_rate"]) ** ((m - d) // 12 if m >= d else 0)
        if m >= d:
            paid = {
                "pols_if": sum(opens), "pols_healthy": opens[0], "pols_itt": opens[1],
                "pols_ipt": opens[2], "crd": owed, "premiums": premium * healthy,
                "claims_death": deaths * owed * pt.quotite,
                "claims_ptia": gone["ptia"] * owed * pt.quotite,
                "claims_itt": stay * insured * a["claim_admission"],
                "claims_ipt": a["claim_admission"] * (
                    (to_ipt + capped) * owed * pt.quotite if once
                    else (ipt - ipt_deaths + to_ipt) * insured),
                "claims_lapse": 0.0, "claims_maturity": 0.0,
                "expenses": inflation / 12.0 * (a["expense_maint"] * sum(opens)
                                                + a["expense_claim"] * sum(opens[1:]))}
            paid["liability_cf"] = math.fsum(
                value for name, value in paid.items()
                if name.startswith("claims_") or name == "expenses") - paid["premiums"]
            paid["net_cf"] = -paid["liability_cf"]
            flows.append(paid)
        healthy += back + assessed - capped - math.fsum(gone.values())
        claims, ipt = moved, 0.0 if once else ipt - ipt_deaths + to_ipt + capped
    return pd.DataFrame(flows).rename_axis("t")


def _parts(mine, theirs, count):
    """The largest relative gap between ``count`` times ``mine``'s flows and ``theirs``,
    with where it is, ``(gap, (t, column))``: a net flow's as a share of what it is struck
    from, and the rest floored at 1e-9 of a euro."""
    assert list(mine.index) == list(theirs.index)
    assert list(mine.columns) == list(theirs.columns)
    size = theirs.abs()
    for net in ("liability_cf", "net_cf"):
        size[net] = size["premiums"] + size["expenses"] + size[
            [column for column in size if column.startswith("claims_")]].sum(axis=1)
    own = mine.mul([1.0 if column == "crd" else count for column in mine], axis=1)
    gaps = (own - theirs).abs() / size.clip(lower=1e-9)
    return gaps.max().max(), (int(gaps.max(axis=1).idxmax()), gaps.max().idxmax())


# The assumptions changed at the valuation date, each Reference that is one, and each
# assumption table, in the test below: every value a contract in force could have seen
# change since it was written, one at a time and all at once.  The premium's scale on the
# capital owed is one the model never revises [std] (Data.crd_rate_table), so it is changed
# in both models alike, in the test after this one.
CHANGED_REFS = {
    "ptia_ratio": 0.25, "ipt_mort_factor": 1.7, "ipt_share_at_cap": 0.6,
    "selection_load": 0.4, "claim_admission": 0.75, "market_prem_ratio": 0.8,
    "lapse_beta": 1.5, "lapse_rate_max": 0.2, "subst_acceptance": 0.5,
    "expense_maint": 45.0, "expense_claim": 400.0, "inflation_rate": 0.04,
    "disc_rate": 0.04}
CHANGED_TABLES = {
    MORT: lambda t: t.assign(mort_rate=t["mort_rate"] * 1.4),
    INCEPTION: lambda t: t.assign(itt_inception_rate=t["itt_inception_rate"] * 0.7),
    TERMINATION: lambda t: t.assign(**{c: t[c] * 0.8 for c in RATES[TERMINATION]}),
    FRANCHISE: lambda t: t.assign(franchise_factor=t["franchise_factor"] * 1.2),
    LAPSE: lambda t: t.assign(lapse_rate=t["lapse_rate"] * 0.6)}
FILE_REFS = {file: ref for file, (ref, *_) in ASKED_FIRST.items() if file in CHANGED_TABLES}

# The rows it is asked of.  Each change on its own: the anchor cell on an anniversary, its
# cohorts full, and the IPT paid once, mid-year.  None and all of them at once: those two;
# the anchor cell mid-year; the premium on the capital owed, mid-year; the youngest borrower
# and the longest franchise; the month before the end of the covers, that end at the
# valuation date and past it; the claim in ITT before its cap and at it, and the one in IPT;
# the indemnity on the capital owed; and three variants.  With FRLIB_SEC_FULL=1 every change
# on each of these, and on more of each point's.
CHANGED_ROWS = ((1, 60), (5, 42))
MORE_CHANGED_ROWS = ((1, 18), (2, 30), (6, 7), (7, 37), (8, 83), (8, 84), (8, 90), (9, 16),
                     (9, 17), (10, 12), (12, 45), (13, 60), (14, 30), (15, 13))
STILL_MORE_ROWS = ((1, 1), (1, 2), (1, 35), (1, 215), (1, 216), (1, 239), (2, 24), (3, 66),
                   (4, 100), (5, 150), (6, 200), (7, 100), (9, 1), (9, 60), (10, 200),
                   (11, 40), (12, 12), (14, 24), (14, 270), (15, 70), (16, 25), (16, 180))


@pytest.mark.parametrize("grid", [pytest.param("core", id="core"),
                                  pytest.param("full", id="full", marks=FULL_ONLY)])
def test_an_assumption_changed_at_the_valuation_date_reaches_back_over_no_month(tmp_path,
                                                                               grid):
    """A contract in force keeps its history whatever changes at the valuation date (K14).

    ``ADE_FR_S`` cannot say what a contract in force is worth once an assumption has changed
    since it was written: it recomputes the past at today's.  So the product is written out
    here month by month (:func:`_written_out`), each month before the valuation date at the
    assumptions of then and each from it on at today's, and the model, opened with S's state
    under the former and run under the latter, must agree with it in every cash flow of
    every month, to 1e-9 relative.  Every Reference that is an assumption and every
    assumption table is changed in turn (:data:`CHANGED_REFS`, :data:`CHANGED_TABLES`) on
    the rows of :data:`CHANGED_ROWS`, and none and all of them at once on those of
    :data:`MORE_CHANGED_ROWS` too, the uplift, the load and the admission ratio being on
    before as after: so a fact of the past that the opening state did not carry, or that a
    formula rebuilt, shows wherever some cash flow reads it, whether or not
    FRLIB-SEC-PLAN.md §6.2 lists it.  A claim's contract had run two years, or one, when S
    opens it, so its recovered lives lapse at the rate of the year their contract is in,
    whatever the table.

    Held first with one set of assumptions throughout: the product written out is
    ``ADE_FR_S`` on every point and variant, month by month, so the comparison rests on the
    notes' rules and not on the loop's own.  And each change but the discount rate's, which
    no cash flow reads, moves some cash flow of some row.
    """
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table_with_variants())
    s = _set_refs(mx.read_model(s_folder, name=_name("changed_s")), SWITCHED_ON)
    sec = None
    try:
        before = _assumptions(s_folder, s.Projection)
        by_age = pd.read_csv(s_folder.parent / SCALE)
        scale = by_age["age"].tolist(), by_age["crd_rate"].tolist()
        points = s.Data.model_point_table()
        if grid == "core":
            for point_id, pt in points.iterrows():
                theirs = _point(s, point_id).result_cf()
                gap, where = _parts(_written_out(pt, scale, before, before, 0), theirs,
                                    pt.pols_if_init)
                assert gap < 1e-9, (point_id, gap, where)
                _release(s, _key(s, point_id))
        every = CHANGED_ROWS + MORE_CHANGED_ROWS
        cases = every if grid == "core" else every + STILL_MORE_ROWS
        table, companions = build_sec_table(
            dataclasses.replace(SPEC, derived=cases, future=()), s)
        folder = _sec_inputs(tmp_path / "sec", table, companions[COHORTS])
        sec = _set_refs(mx.read_model(folder, name=_name("changed")), SWITCHED_ON)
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
            for file, ref in FILE_REFS.items():
                setattr(sec.Data, ref, f"changed_{file}" if file in files else file)
            today = _assumptions(_changed_files(tmp_path / what, folder, files),
                                 sec.Projection)
            frames = {}
            for s_point, d in cases if grid == "full" or what in (
                    "nothing", "everything") else CHANGED_ROWS:
                pt, row = points.loc[s_point], _row(sec, "derived", s_point, d)
                theirs = frames[s_point, d] = row.result_cf()
                gap, where = _parts(
                    _written_out(pt, scale, before, today, d,
                                 row.duration_mth_init() - d), theirs, pt.pols_if_init)
                if not gap < 1e-9:
                    found.append(f"{what} changed, point {s_point} at {d}: {gap:.2e} apart "
                                 f"at (t, column) {where}")
            if what == "nothing":
                kept = frames
            elif all(frame.equals(kept[case]) for case, frame in frames.items()):
                unmoved.append(what)
        assert not found, found[:20]
        assert unmoved == ["disc_rate"], unmoved
    finally:
        if sec is not None:
            _close(sec)
        _close(s)


def _changed_files(root, folder, files):
    """A folder holding ``folder``'s five assumption tables, ``files`` among them as they
    are changed, under their own names; a path inside it, as :func:`_assumptions` takes
    one."""
    root.mkdir(parents=True)
    for file in CHANGED_TABLES:
        source = f"changed_{file}" if file in files else file
        shutil.copy(folder.parent / source, root / file)
    return root / SEC


def test_expense_inflation_runs_on_the_valuation_clock(sec_model, s_model):
    """Expense inflation steps on the valuation date's anniversaries, for every point (D7).

    ``ADE_FR_S`` inflates its expenses by the policy year, ``(1 + i)^duration(t)``, which on
    a contract in force would inflate today's charge by the years it has already run.  Here
    the factor is ``(1 + i)^(t // 12)`` on every committed point, the same for one issued at
    the valuation date as for one in force 90 months, so the block's expenses are in the
    euros of the valuation date; and each month's are a twelfth of the maintenance charge
    times it, a policy in force, and a twelfth of the claim's, a claim in payment.  On the
    anchor cell valued at 60, S's charge in month ``t + 60`` is this model's in month ``t``
    times the inflation of the five policy years before the valuation date, 2.73 euros a
    month for its 2.50; on S's new business the two totals are the same, bit for bit.
    """
    for point_id in sec_model.Data.model_point_table().index:
        p = _point(sec_model, point_id)
        for t in range(p.proj_len()):
            factor = (1.0 + INFLATION) ** (t // 12)
            assert p.inflation_factor(t) == factor, (point_id, t)
            assert p.expenses(t) == pytest.approx(
                factor / 12.0 * (30.0 * p.pols_if(t) + 250.0 * (
                    p.pols_itt(t) + p.pols_ipt(t))), rel=1e-13, abs=0.0), (point_id, t)
    p, s_proj = _row(sec_model, "derived", 1, 60), s_model.point(1)
    before = (1.0 + INFLATION) ** 5
    assert [round(x, 2) for x in (30.0 / 12.0, 30.0 / 12.0 * before)] == [2.50, 2.73]
    for t in range(p.proj_len()):
        assert s_proj.expenses(t + 60) == pytest.approx(p.expenses(t) * before, rel=1e-9)
    for s_point in NEW_BUSINESS:
        twin, s_proj = _row(sec_model, "twin", s_point, 0), s_model.point(s_point)
        assert [twin.expenses(t) for t in range(twin.proj_len())] == [
            s_proj.expenses(t) for t in range(s_proj.proj_len())], s_point


def test_the_premium_on_the_capital_owed_is_struck_on_its_own_anniversaries(sec_model):
    """The premium of a contract valued mid-year is the one its last anniversary struck.

    The committed row of the point that pays on the capital owed, valued at 30, pays in its
    first six months on the balance after 24 instalments and the scale at 54, both of them
    before the valuation date and neither a column: the loan's terms give the one and the
    issue age the other.  At ``t = 6``, its third anniversary, the premium is struck on the
    balance after 36 at 55; and the balance on the valuation date itself strikes none.  The
    contract issued 13 months on strikes its first at ``t = 13``, on the capital borrowed.
    """
    p = _row(sec_model, "derived", 2, 30)
    scale = _s_scale()
    struck = {k: p.crd(k) * p.quotite() * scale[52 + k // 12] / 12.0 for k in (24, 36, 48)}
    assert p.duration_mth(0) == 30 and p.quotite() == 1.0
    assert [p.prem_pp(t) for t in range(20)] == pytest.approx(
        [struck[24]] * 6 + [struck[36]] * 12 + [struck[48]] * 2, rel=1e-13)
    assert struck[24] > p.crd(30) * scale[54] / 12.0 > 0.0
    fut = _row(sec_model, "future", 12, -13)
    first = fut.capital_initial() * fut.quotite() * scale[40] / 12.0
    assert [fut.prem_pp(t) for t in (0, 11, 12, 13, 24)] == pytest.approx(
        [0.0] * 3 + [first] * 2, rel=1e-13)
    assert fut.prem_pp(25) == pytest.approx(
        fut.crd(12) * fut.quotite() * scale[41] / 12.0, rel=1e-13)


def _s_scale():
    """The shipped premium scale on the capital owed at every age from 30 to 70."""
    held = pd.read_csv(model_path(TWIN).parent / SCALE)
    return {age: float(np.interp(age, held["age"], held["crd_rate"]))
            for age in range(30, 71)}


def test_a_contract_on_another_scale_reads_it_from_a_file_of_its_own(s_model, tmp_path):
    """The premium's scale on the capital owed is one the model never revises **[std]**, and
    a contract on another reads that one, through ``Data.crd_rate_file`` (§6.2).

    ``ADE_FR_S`` has one scale and revises no premium, so a point in force carries no
    history of it: the scale its last anniversary was struck on is the one it pays on to the
    end.  Beside a second scale, a third dearer below 60 and a tenth above, a model
    pointed at it is S on it, every cell and flow, on the row restated at 30; and pointed
    back at the shipped file it charges a premium nobody was quoted, below it by a quarter.
    """
    def dearer(scale):
        return scale.assign(crd_rate=scale["crd_rate"] * scale["age"].map(
            lambda age: 4.0 / 3.0 if age < 60 else 1.1))

    s = _Swept(mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                         edits={SCALE: dearer}), name=_name("dearer_s")))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed()), name=_name("dearer"))
    try:
        beside = pathlib.Path(sec.Data.input_dir())
        dearer(pd.read_csv(beside / SCALE)).to_csv(beside / "scale_b.csv", index=False)
        # the premium moves no count, so the committed state is S's on either scale
        shipped = _row(sec, "derived", 2, 30).prem_pp(0)
        assert _continues_s(s_model.point(2), _row(sec, "derived", 2, 30), 30) == []
        sec.Data.crd_rate_file = "scale_b.csv"
        row = _row(sec, "derived", 2, 30)
        assert _continues_s(s.point(2), row, 30) == []
        assert shipped == pytest.approx(0.75 * row.prem_pp(0), rel=1e-12)
    finally:
        _close(sec)
        _close(s.model)


def test_every_claim_is_back_in_health_when_its_cover_ends(sec_model, s_model, tmp_path):
    """The end of the ITT/IPT cover returns every claim to health, and on the valuation date
    itself that is month 0's own event (H10, §6.2).

    As ``ADE_FR_S`` has it: in the first month at ``itt_ipt_end_age`` the lives in ITT and
    in IPT payment are healthy again, so they pay the premium, can lapse, and are covered
    for death to the loan's end, and no claim is paid.  The borrower of 58, whose covers end
    at 65, valued at 84, opens with the claims his state still holds, 3.5 % and 1.8 % of the
    count; month 0 moves them, before any other event of it, and charges every life in force
    its premium.  An extract that has moved them already, all in health, projects the same
    contract.  Valued at 90 nothing is left to move; and the anchor cell at 60 moves its
    own at ``t = 156``.
    """
    p, s_proj = _row(sec_model, "derived", 8, 84), s_model.point(8)
    assert (p.duration_mth(0), p.age(0), p.cover_itt(0)) == (84, 65, 0)
    count = p.policy_count()
    itt = math.fsum(p.pols_itt_dur_init(z) for z in range(1, 37))
    assert [round(share, 3) for share in (itt, p.pols_ipt_init())] == [0.035, 0.018]
    assert p.pols_itt_transfer(0) == pytest.approx(count * itt, rel=1e-13)
    assert p.pols_ipt_transfer(0) == count * p.pols_ipt_init()
    assert p.pols_healthy(0) == pytest.approx(count, rel=1e-13)
    assert p.pols_healthy(0) == pytest.approx(s_proj.pols_healthy(84), rel=1e-12)
    assert s_proj.pols_itt(83) > 0.0 == s_proj.pols_itt(84)
    assert p.pols_itt(0) == p.pols_ipt(0) == 0.0
    flows = p.result_cf()
    assert (flows[["pols_itt", "pols_ipt", "claims_itt", "claims_ipt"]] == 0.0).all().all()
    assert flows["premiums"][0] == p.prem_pp(0) * p.pols_healthy(0) > 0.0
    assert all(p.pols_itt_transfer(t) == p.pols_ipt_transfer(t) == 0.0
               for t in range(1, p.proj_len()))

    label = _label(_committed(), "derived", 8, 84)
    moved = _read_edited(
        tmp_path, _then(_set("pols_healthy_init", [label], 1.0),
                        _set("pols_ipt_init", [label], 0.0)),
        lambda held: held[held["point_id"] != label])
    try:
        q = _point(moved, label)
        assert q.pols_itt_transfer(0) == q.pols_ipt_transfer(0) == 0.0
        for report in ("result_cf", "result_states"):
            assert frame_mismatches(p.cells[report](), q.cells[report](), rtol=1e-12,
                                    atol=0.0) == [], report
    finally:
        _close(moved)

    past = _row(sec_model, "derived", 8, 90)
    assert past.pols_healthy(0) == past.policy_count()
    assert past.pols_itt_transfer(0) == past.pols_ipt_transfer(0) == 0.0
    old = _row(sec_model, "derived", 1, 60)
    assert [t for t in range(old.proj_len()) if old.pols_itt_transfer(t) > 0.0] == [156]
    assert old.pols_itt_transfer(156) == pytest.approx(
        math.fsum(old.itt_cohorts_raw(156)), rel=1e-14)


def _exact_loan(rate, term):
    """The *échéance* and every balance of a loan of 1 at ``rate`` a year over ``term``
    months, in 60-digit arithmetic."""
    with decimal.localcontext() as context:
        context.prec = 60
        i, v = decimal.Decimal(rate) / 12, decimal.Decimal(1)
        owed, worth = [decimal.Decimal(0)], decimal.Decimal(0)
        for _ in range(term):
            v /= 1 + i
            worth += v
            owed.append(worth)
        return float(1 / worth), [float(left / worth) for left in reversed(owed)]


# Loan rates either side of 0.12 % a year, 0.0001 a month, below which the loan's
# instalment and balances are summed instalment by instalment: 0 and rates so small that a
# double loses them beside 1; the last summed and the first in S's closed form; and a rate
# of S's own points.  With the largest gap from the exact value accepted at each, relative
# on the instalment and as a share of the capital on a balance.
LOAN_RATES = {0.0: 3e-14, 1e-300: 3e-14, 1e-15: 3e-14, 1e-12: 3e-14, 1e-9: 3e-14,
              1e-5: 3e-14, 0.0012: 3e-14, math.nextafter(0.0012, 1.0): 2e-12, 0.0015: 2e-12,
              0.022: 1e-13}


def test_a_loan_near_a_zero_rate_is_summed(tmp_path):
    """A loan at 0 % is a loan in equal parts of its capital, and one near it is within a
    rounding of the exact one (§6.2).

    ``ADE_FR_S`` divides by the rate: at 0 it raises, and within a thousandth of a millionth
    of it the closed form loses its digits, the instalment 47 % low at a rate of 1.4e-15 and
    its own check of the loan False still at 1e-9.  Here, below 0.0001 a month, the
    instalment and each balance are sums of discounted instalments, and above it S's
    formulas to the bit.  At each of :data:`LOAN_RATES`, over 20 years and valued at 60, the
    instalment and every balance are the exact ones, computed in 60 digits, and every check
    closes; the two forms meet at the threshold; and S fails where it is said to.
    """
    rows = {30 + i: (_AT_60, {"loan_rate_annual": rate, "capital_initial": 1e5}, None)
            for i, rate in enumerate(LOAN_RATES)}
    table, held = _with_rows(rows)
    model = mx.read_model(_sec_inputs(tmp_path / "sec", table, held), name=_name("loan"))
    try:
        for label, (rate, allowed) in zip(rows, LOAN_RATES.items()):
            p = _point(model, label)
            instalment, owed = _exact_loan(rate, 240)
            assert p.echeance() == pytest.approx(1e5 * instalment, rel=allowed), rate
            assert [p.crd(k) for k in range(241)] == pytest.approx(
                [1e5 * left for left in owed], rel=0.0, abs=1e5 * allowed), rate
            assert _checks(p) == [], rate
            assert (p.loan_rate_mth() < 0.0001) is (rate <= 0.0012), rate
        level = _point(model, 30)
        assert level.echeance() == pytest.approx(1e5 / 240.0, rel=1e-15)
        assert level.crd(60) == pytest.approx(7.5e4, rel=1e-15)
        assert level.benefit_deces_pp(0) == pytest.approx(1e5 * 179 / 240, rel=1e-15)
    finally:
        _close(model)
    fails = {1.4e-15: False, 1e-12: False, 1e-9: False, 0.022: True}
    points = pd.concat([_s_table().loc[[1]].assign(loan_rate_annual=rate).set_axis([p])
                        for p, rate in enumerate((0.0, *fails), start=1)])
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=points.rename_axis("point_id")),
                      name=_name("loan_s"))
    try:
        with pytest.raises(Exception) as excinfo:
            _point(s, 1).echeance()
        assert "ZeroDivisionError" in str(excinfo.value)
        for p, (rate, holds) in enumerate(fails.items(), start=2):
            assert _point(s, p).check_crd() is holds, rate
        assert _point(s, 2).echeance() < 0.54 * 200000.0 / 240.0
    finally:
        _close(s)


# ---------------------------------------------------------------------------
# The caps and the bound
#
# ptia_rate, itt_inception_rate and mort_rate_ipt cap the annual rate at 1, the bound
# second, as ADE_FR_S's do: min(q, 1.0).  None binds as shipped, the largest being an
# inception of 0.036, so each is held on a Reference that makes it bind partway through the
# anchor cell's covers.  Each case is (the cell, the Reference and its value, the first
# policy month it binds in, what the rate falls on and what it empties it into).
CAPS = [
    ("ptia_rate", {"ptia_ratio": 100.0}, 144, "pols_healthy", "pols_ptia"),
    ("itt_inception_rate", {"selection_load": 40.0}, 132, "pols_healthy",
     "pols_itt_inception"),
    ("mort_rate_ipt", {"ipt_mort_factor": 100.0}, 144, "pols_ipt", "pols_ipt_death"),
]


@pytest.mark.parametrize("cell, refs, binds, falls_on, into", CAPS,
                         ids=[c[0] for c in CAPS])
def test_each_cap_binds_alike_in_both_models(tmp_path, cell, refs, binds, falls_on, into):
    """Where a loaded annual rate passes 1, both models' rate is 1 (§6.2, caps).

    Under each of :data:`CAPS` the anchor cell's rate is the float 1.0 from an anniversary
    inside its covers to their end, and below it before.  Two rows built from S by the
    generator are S's in every cell, as T2 compares them: one in force the month before the
    cap binds and one half a year into it.  The uncapped rate, above 1 there, has no real
    monthly rate; and in a month at 1 all it falls on leaves by it, but the deaths before.

    What stays is then the difference of equal numbers, 0 or a rounding of the lives the
    rate falls on, which a share read back a unit in the last place off changes.  So that
    one cell is held to S's to 1e-14 of those lives.
    """
    s = _Swept(_set_refs(mx.read_model(model_path(TWIN), name=_name("capped_s")), refs))
    sec, months, stay = None, (binds - 1, binds + 6), f"{falls_on}_stay"
    try:
        table, companions = build_sec_table(dataclasses.replace(
            SPEC, derived=tuple((1, d) for d in months), future=()), s.model)
        s_proj = s.point(1)
        assert [s_proj.cells[cell](t) == 1.0 for t in (binds - 1, binds, 215)] == [
            False, True, True]
        assert 0.5 < s_proj.cells[cell](binds - 1) < 1.0
        sec = _set_refs(mx.read_model(_sec_inputs(tmp_path, table, companions[COHORTS]),
                                      name=_name("capped")), refs)
        for d in months:
            p = _row(sec, "derived", 1, d)
            assert _compare(s_proj, p, d, INFLATION_CELLS | {stay}, INFLATED) == [], d
            assert [t for t in range(p.proj_len())
                    if not abs(p.cells[stay](t) - s_proj.cells[stay](d + t))
                    <= 1e-14 * p.cells[falls_on](t)] == [], d
            capped = range(max(binds - d, 0), 216 - d)
            assert {(type(p.cells[cell](t)), p.cells[cell](t)) for t in capped} == {
                (float, 1.0)}, d
            for t in list(capped)[:3]:
                left = p.cells[falls_on](t) - (
                    0.0 if cell == "mort_rate_ipt" else p.pols_death_healthy(t))
                if cell == "itt_inception_rate":
                    left -= p.pols_ptia(t) + p.pols_lapse(t)
                assert p.cells[into](t) == pytest.approx(left, rel=1e-12) and left > 0.0
            assert _checks(p) == [], d
    finally:
        if sec is not None:
            _close(sec)
        _close(s.model)


def test_a_market_dearer_than_the_contract_moves_no_lapse():
    """Where the market's premium is above the contract's, the gap is 0 in both models, and
    the *résiliation* the lapse table's.

    As shipped the market's premium is the contract's, where the gap is 0 with its floor or
    without it, and on the splice it is below.  At a ``market_prem_ratio`` of 1.25 the one
    over the other less 1 is -0.2, which the floor lifts to 0: a borrower who pays less than
    the market has no reason to move, and lapses no less for it.
    """
    refs, models = {"market_prem_ratio": 1.25}, []
    try:
        for name, case in ((TWIN, 1), (SEC, 1), (SEC, _label(_committed(), *_AT_60))):
            models.append(mx.read_model(model_path(name), name=_name("dear")))
            p = _point(_set_refs(models[-1], refs), case)
            for t in (0, 13, 100):
                assert p.prem_pp(t) / p.market_prem_pp(t) - 1.0 == pytest.approx(-0.2), t
                assert p.prem_gap(t) == 0.0, (name, t)
                assert p.lapse_rate(t) == p.lapse_rate_base(t) > 0.0, (name, t)
    finally:
        for model in models:
            _close(model)


# A NaN that reaches a cap, the floor of the premium gap or the lapse bound, as (the
# Reference that carries it, the cells that must stay NaN).
NAN_BOUNDS = [
    ("ptia_ratio", ("ptia_rate", "ptia_rate_mth", "pols_ptia")),
    ("selection_load", ("itt_inception_rate", "itt_inception_rate_mth",
                        "pols_itt_inception")),
    ("ipt_mort_factor", ("mort_rate_ipt", "mort_rate_ipt_mth", "pols_ipt_death")),
    ("market_prem_ratio", ("prem_gap", "lapse_rate", "lapse_rate_mth", "pols_lapse")),
    ("lapse_beta", ("lapse_rate", "lapse_rate_mth", "pols_lapse")),
    ("subst_acceptance", ("lapse_rate", "lapse_rate_mth", "pols_lapse")),
]


def _frame_alone():
    return loan_term_months() - duration_mth_init()                   # noqa: F821


def test_a_nan_that_reaches_a_cap_or_a_bound_stays_nan():
    """A NaN that reaches a cap or a bound stays NaN, and is not read as the bound (H6).

    ``min`` and ``max`` keep their first argument unless a later one compares smaller, or
    larger, in modelx and compiled alike, and no comparison with NaN holds, so with its
    bound first ``min(1.0, q)`` would turn a NaN into certainty, ``max(0.0, g)`` into no gap
    and ``min(lapse_rate_max, w)`` into the largest lapse there is, every check closing.
    ``ADE_FR_S`` writes the last two so; here each is written with the value first.
    ``proj_len()`` refuses each of these References (the domain test), so its formula is
    replaced here by one that refuses nothing, on a model read for the test; and then the
    states the NaN runs through fail their checks.  So does an uplift past the largest float
    in a policy year the table rates at 0, whose product is no number.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        model.Projection.proj_len.formula = _frame_alone
        for ref, stays in NAN_BOUNDS:
            shipped = getattr(model.Projection, ref)
            _set_refs(model, {ref: math.nan})
            p = _row(model, "derived", 1, 60)
            lost = [f"{name}(0) = {p.cells[name](0)!r}" for name in stays
                    if not math.isnan(p.cells[name](0))]
            assert not lost, f"{ref}: {lost}"
            assert "check_states" in _checks(p) and "check_pols_roll_fwd" in _checks(p), ref
            _set_refs(model, {ref: shipped})
        _set_refs(model, {"lapse_beta": BIG, "market_prem_ratio": ABOVE_0})
        p = _row(model, "derived", 1, 60)
        assert p.lapse_rate(0) == p.lapse_rate_max and _checks(p) == []
        p.data.lapse_table()["lapse_rate"] = 0.0
        q = _row(model, "derived", 1, 18)
        assert math.isnan(q.lapse_rate(0)) and "check_states" in _checks(q)
    finally:
        _close(model)


def test_an_extract_of_admitted_claims_is_paid_in_full(s_model):
    """A claim admitted before the valuation date is paid in full, and the refusals to come
    are carried in the inception, as ``model-sec.md`` tells an extract.

    ``claim_admission`` scales what every claim the model holds is paid, those in payment at
    the valuation date among them, whose admission is a fact there.  So an extract of
    admitted claims leaves it at 1, and carries a ratio below 1 as a ``selection_load`` of
    the ratio less 1, as the page has it.  On the anchor cell at 60, at a ratio of 0.8,
    month 0 then pays its claims what ``ADE_FR_S`` pays them at month 60, every claim
    admitted, and four in five of the claims a year incept; with the ratio in
    ``claim_admission``, the claims in payment are cut by a fifth, and as many incept as
    before.  So the two are not one contract: under the load the claims refused stay in
    health and pay their premium, where ``ADE_FR_S``'s rule has them out of it, their
    premium waived.
    """
    ratio, s, after = 0.8, s_model.point(1), []
    label = _label(_committed(), *_AT_60)
    page = " ".join((model_path(SEC).parent / "model-sec.md").read_text(
        encoding="utf-8").split())
    assert ("at a ratio `a`, a `selection_load` of `a \N{MINUS SIGN} 1`, or "
            "`a \N{MULTIPLICATION SIGN} (1 + s) \N{MINUS SIGN} 1` where the load is `s`."
            ) in page
    for refs, paid, incepted in (({"selection_load": ratio - 1.0}, 1.0, ratio),
                                 ({"claim_admission": ratio}, ratio, 1.0)):
        model = _set_refs(mx.read_model(model_path(SEC), name=_name("admitted")), refs)
        try:
            p = _point(model, label)
            for kind in ("ITT", "IPT"):
                assert p.claims(0, _code(p, kind)) == pytest.approx(
                    paid * s.claims(60, kind), rel=1e-9), (refs, kind)
            assert p.itt_inception_rate(0) == pytest.approx(
                incepted * s.itt_inception_rate(60), rel=1e-12), refs
            assert _checks(p) == [], refs
            after.append((p.pols_healthy(1), p.pols_itt_inception(0), p.premiums(1)))
        finally:
            _close(model)
    (healthy, new, charged), (without, made, charged_without) = after
    assert healthy - without == pytest.approx(made - new, rel=1e-9) and made > new
    assert charged > charged_without


# ---------------------------------------------------------------------------
# The checks themselves


# Three contracts between which each side of every max a tolerance takes is the one that
# binds: the anchor cell for a count of ten million; half a policy on a loan of a cent,
# whose benefit, capital and count are each below 1; and the anchor cell as it is.  Each is
# valued 200 instalments in, 16 months before its ITT/IPT cover ends and 40 before its loan.
SCALES = {31: (_AT_60, {"duration_mth": 200, "policy_count": 1e7}, None),
          32: (_AT_60, {"duration_mth": 200, "policy_count": 0.5,
                        "capital_initial": 0.01}, None),
          33: (_AT_60, {"duration_mth": 200, "policy_count": 1.0}, None)}


@pytest.fixture(scope="module")
def scales(tmp_path_factory):
    """One model of :data:`SCALES`, whose cells a test may write by hand, releasing the
    point it wrote in."""
    table, held = _with_rows(SCALES)
    model = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("scales"), table, held),
                          name=_name("scales"))
    yield model
    _close(model)


def _tolerance(p, resid):
    """What the check that holds ``resid`` tolerates on point ``p``, as its docstring states
    it, written out here."""
    count = max(p.policy_count(), 1.0)
    return {"check_crd_resid": 1e-9 * max(p.capital_initial(), 1.0),
            "check_states_resid": 1e-10 * count,
            "check_pols_roll_fwd_resid": 1e-10 * count,
            "check_benefit_split_resid": 1e-10 * max(p.benefit_itt_pp(), 1.0) * count,
            "check_cover_end_resid": 1e-12}[resid]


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
    passes, so long as every ``max`` and ``min`` on the way keeps one: ``max(1.0, x)`` reads
    a NaN as 1, and ``any(resid > tol)`` as no fault.  No input the frame accepts gives a
    NaN any more, so each float the residual reads in the frame's last month, and in the
    month its cover ends, and each float the check reads itself but the residuals, the
    amounts its tolerance is a share of and the loan's balances from adhesion on among them,
    is set to one in turn: the residual is NaN there, where it reads it, and the check is
    the bool False.  With its own numbers it is True.
    """
    key, resid = _key(scales, 33), f"{check}_resid"
    p = _fresh(scales, key)
    assert p.cells[check]() is True and p.proj_len() == 40
    months = {t: _read_by(p.cells[resid], (t,)) for t in (16, 39)}
    own = [node for node in _read_by(p.cells[check], ()) if node[0] != resid]
    if check == "check_crd":            # the balances before the valuation date, and at 240
        assert {("crd", (k,)) for k in (*range(201), 240)} <= set(own)
        own = [node for node in own if node[0] != "crd" or node[1][0] in (0, 1, 100, 240)]
    assert all(len(read) >= 2 for read in months.values()) and len(own) >= (
        check != "check_cover_end")
    faults = [(node, t) for t, read in months.items() for node in read]
    for (name, args), t in dict.fromkeys(faults + [(node, None) for node in own]):
        p = _fresh(scales, key)
        p.cells[name][args] = math.nan
        assert t is None or math.isnan(p.cells[resid](t)), (name, args)
        assert p.cells[check]() is False, (name, args)
    _release(scales, key)


@pytest.mark.parametrize("check", CHECKS)
def test_a_check_holds_its_residual_to_the_tolerance_it_states(scales, check):
    """Within its tolerance a residual passes, and a thousandth past it, it fails.

    The checks close on the numbers the model computes whether their tolerances are right or
    a thousand times too wide.  So on each contract of :data:`SCALES` the residuals are
    written by hand: each month's a thousandth under the tolerance the check states
    (:func:`_tolerance`), of either sign, and the check holds; and one, the first, the last
    or one midway, a thousandth over, and it does not.  On the anchor cell for one policy
    none is as much as a tenth of a cent, or a millionth of a policy.
    """
    for label in SCALES:
        p = _point(scales, label)
        assert p.cells[check]() is True, label
        stated, resid = _tolerance(p, f"{check}_resid"), p.cells[f"{check}_resid"]
        assert label != 33 or stated <= (1e-3 if check == "check_crd" else 1e-6)
        for sign in (1.0, -1.0):
            for t in range(p.proj_len()):
                resid[t] = 0.999 * sign * stated
            assert p.cells[check]() is True, (label, sign)
            for t in (0, p.proj_len() // 2, p.proj_len() - 1):
                resid[t] = 1.001 * sign * stated
                assert p.cells[check]() is False, (label, sign, t)
                resid[t] = 0.999 * sign * stated
        _release(scales, _key(scales, label))


def test_the_loan_is_held_from_its_capital_to_its_last_instalment(scales):
    """``check_crd`` holds the loan at both its ends and at each instalment already paid.

    Beside the frame's residuals, the test before this one's, the check compares the balance
    at adhesion with the capital, the last with 0, and each before the valuation date with
    the one before it.  One is written by hand at a time, three thousandths within the
    tolerance, and passes, its interest of a month in the next comparison too, and a
    thousandth past it, and does not.  The frame's months alone hold the balances of a point
    in force to one another: with every one of them, and the instalment, a tenth too large,
    each month's roll-forward closes, and the check says False.
    """
    for label in SCALES:
        key = _key(scales, label)
        stated = _tolerance(_point(scales, label), "check_crd_resid")
        for k in (0, 1, 100, 240):
            for by, holds in ((0.997, True), (1.001, False)):
                for sign in (1.0, -1.0):
                    p = _fresh(scales, key)
                    p.cells["crd"][k] = p.crd(k) + sign * by * stated
                    if k == 240:                        # the last month reads it too
                        p.cells["check_crd_resid"][39] = 0.0
                    assert p.check_crd() is holds, (label, k, by, sign)
        _release(scales, key)
    key = _key(scales, 33)
    p = _fresh(scales, key)
    balances, instalment = [p.crd(k) for k in range(241)], p.echeance()
    p = _fresh(scales, key)
    p.cells["echeance"][()] = 1.1 * instalment
    for k in range(1, 240):
        p.cells["crd"][k] = 1.1 * balances[k]
    assert max(abs(p.check_crd_resid(t)) for t in range(40)) < 1e-9
    assert p.check_crd() is False
    _release(scales, key)


def test_an_infinite_tolerance_passes_nothing(tmp_path):
    """A check whose tolerance is infinite is False, whatever its residuals are.

    Every residual is within an infinite tolerance, an infinite one among them, so a check
    that asked only that would call right a contract whose numbers have run past the largest
    float.  ``check_benefit_split``'s is a share of a benefit times a count, and the only
    one that can: for the anchor cell to stand for ``1e306`` policies its benefits alone run
    past, and the check is False, with each other check, whose amounts stay below, True.
    """
    table, held = _with_rows({31: (_AT_60, {"policy_count": 1e306}, None),
                              32: (_AT_60, {"policy_count": 1e304}, None)})
    model = mx.read_model(_sec_inputs(tmp_path, table, held), name=_name("infinite"))
    try:
        p = _point(model, 31)
        assert p.benefit_itt_pp() * p.policy_count() == math.inf
        assert _checks(p) == ["check_benefit_split"]
        assert _checks(_point(model, 32)) == []
    finally:
        _close(model)


# What each check guards, broken, as (what is broken, the cell, the text of its formula, the
# text in its place, and the checks that must say so on each row it shows on, _on_rows).
_NOW, _IN_FORCE, _ENDING, _LATER = _ALL = (
    ("twin", 1, 0), ("derived", 1, 60), ("derived", 8, 84), ("future", 12, -13))
_COUNTS = {"check_states", "check_pols_roll_fwd"}


def _on_rows(checks, *rows):
    """``{row: checks}`` on each of ``rows``."""
    return dict.fromkeys(rows, {checks} if isinstance(checks, str) else set(checks))


BROKEN = [
    ("an instalment a thousandth too large", "echeance",
     "return capital_initial() * i / ", "return 1.001 * capital_initial() * i / ",
     _on_rows("check_crd", *_ALL)),
    ("a balance wrong a year after adhesion", "crd",
     "    return echeance() * (1.0 - (1.0 + i)",
     "    return (k == 12) + echeance() * (1.0 - (1.0 + i)", _on_rows("check_crd", *_ALL)),
    ("a loan that does not end at 0", "crd", "        return 0.0\n", "        return 1.0\n",
     _on_rows("check_crd", *_ALL)),
    ("the deaths left in health", "pols_healthy", " - pols_death_healthy(t - 1)", "",
     _on_rows(_COUNTS, *_ALL)),
    ("the claims lost at the end of the cover", "pols_healthy",
     "return h + pols_itt_transfer(t) + pols_ipt_transfer(t)", "return h",
     {**_on_rows(_COUNTS, _NOW, _IN_FORCE), **_on_rows("check_states", _ENDING)}),
    ("the claims assessed at the cap lost", "pols_cap_return",
     "return (1.0 - ipt_share_at_cap) * pols_itt_cap(t)", "return 0.0 * pols_itt_cap(t)",
     _on_rows({*_COUNTS, "check_benefit_split"}, _NOW, _IN_FORCE, _LATER)),
    ("an IPT opened short", "pols_ipt_raw", "return pols_if_init() * pols_ipt_init()",
     "return 0.9 * pols_if_init() * pols_ipt_init()",
     _on_rows("check_states", _IN_FORCE, _ENDING)),
    ("a cohort opened a month too old", "itt_cohorts_raw", "for z in range(1, n + 1)]",
     "for z in range(2, n + 2)]", _on_rows("check_states", _IN_FORCE, _ENDING)),
    ("a stay in ITT paid twice", "claims", "return benefit_itt_pp() * pols_itt_stay(t)",
     "return 2.0 * benefit_itt_pp() * pols_itt_stay(t)",
     _on_rows("check_benefit_split", _NOW, _IN_FORCE, _LATER)),
    ("the month's new IPT unpaid", "claims", "(pols_ipt_stay(t) + pols_itt_to_ipt(t))",
     "pols_ipt_stay(t)", _on_rows("check_benefit_split", _NOW, _IN_FORCE, _LATER)),
    ("a claim paid past its cover", "claims", "return benefit_itt_pp() * pols_itt_stay(t)",
     "return benefit_itt_pp() * (pols_itt_stay(t) + pols_itt_transfer(t))",
     _on_rows({"check_benefit_split", "check_cover_end"}, _NOW, _IN_FORCE, _ENDING)),
    ("claims that do not stop at the end of their cover", "itt_cohorts",
     "    if not cover_itt(t):\n        return [0.0] * itt_max_months()\n", "",
     {**_on_rows(set(CHECKS) - {"check_crd"}, _NOW, _IN_FORCE, _ENDING),
      **_on_rows("check_pols_roll_fwd", _LATER)}),
]


@pytest.mark.parametrize("what, cell, text, broken, says", BROKEN,
                         ids=[c[0] for c in BROKEN])
def test_a_check_fails_where_what_it_guards_is_broken(what, cell, text, broken, says):
    """Each ``check_*`` can fail, on a point in force too, and no other fails with it.

    The formulas are right, so no input makes a check fail, and one whose residual had
    become 0 by construction, or that no longer read the cell it guards, would pass every
    other test.  So what each guards is broken in turn in the model's own formula
    (:data:`BROKEN`), and the checks that must say so are False on the rows they must say
    it on, and every other check, and every other row, True: the anchor cell issued at the
    valuation date and in force at 60, the borrower of 58 on the very anniversary his
    ITT/IPT cover ends, and the contract issued 13 months on, whose cover outlasts its loan.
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
# Outside the months a contract is on the books

# The clocks and the discount factor, which run on either side of the books, and the loan's
# time point and the claim's duration, which are no month.
CLOCKS = {"t": {"duration_mth", "duration", "policy_year", "age", "inflation_factor",
                "disc_factor"}, "k": {"crd"}, "n": {"loan_annuity"}}

# The cells that stand at the frame's end: the states the last month closes on, which the
# two closes read there, and the exits since the valuation date, which stand after it too.
STANDING = {"itt_cohorts_raw", "pols_ipt_raw", "pols_exit_cum"}


def _off_the_books_faults(p, where):
    """Where ``p``, an ItemSpace that has evaluated nothing, is not 0 off the books.

    Every cell keyed by a month at each month before issue and at the two after the frame,
    ``proj_len()`` and the one after it, at each timing and kind, and the claims in payment
    at the first claim duration and the last: 0, in every element of a vector, and False for
    the flag.  :data:`STANDING` alone hold an amount after the frame, and are asked there
    only not to raise.  Then whether a cell of a month off the books read an assumption
    table on the way, or an age or a policy year was asked of one, which only a fresh
    ItemSpace can say.  A cell that raises is reported as a fault too, so the scan goes on.
    Returns ``(faults, the calls made, the cells of STANDING found holding an amount)``.
    """
    faults, made, stood, end = [], 0, set(), p.proj_len()
    for name, cells in p.cells.items():
        params = cells.parameters
        if params[:1] != ("t",) or name in CLOCKS["t"]:
            continue
        extra = {(): [()], ("timing",): [(_code(p, label),) for label in TIMINGS],
                 ("kind",): [()] + [(_code(p, kind),) for kind in KINDS],
                 ("z",): [(1,), (p.itt_max_months(),)]}[params[1:]]
        for t in (*range(p.t_entry()), end, end + 1):
            for more in extra:
                made += 1
                try:
                    got = cells(t, *more)
                except Exception as err:        # reported, so the scan goes on
                    faults.append(f"{where}: {name}{(t, *more)} raised {_raised(err)}")
                    continue
                values = got if isinstance(got, (list, tuple)) else [got]
                if t >= end and name in STANDING:
                    stood |= {name} if any(values) else set()
                elif isinstance(got, bool) is not (name == "is_active") or any(
                        value != 0 for value in values):
                    faults.append(f"{where}: {name}{(t, *more)} = {str(got)[:60]}, not 0")
    tables = {"mort_table", "itt_inception_table", "lapse_table", "crd_rate_table"}
    read = sorted({f"{name}{args} -> {node.obj.name}" for name, cells in p.cells.items()
                   if cells.parameters[:1] == ("t",) for args in _cached_args(cells)
                   if not p.is_active(args[0]) for node in cells.preds(*args)
                   if getattr(node.obj, "name", None) in {*tables, *KEYED_READS} - {name}
                   and name not in KEYED_READS})
    if read:
        faults.append(f"{where}: read off the books: {read[:5]}")
    return faults, made, stood


def test_every_cell_is_0_outside_the_months_on_the_books(spliced):
    """Before its issue and after the frame a contract has no flow, no state, no rate.

    On every committed point, in every month before issue and in the two after the frame, on
    a model that evaluates nothing else: every rate, amount, state and flow is 0 and the
    flag False, and no table is read, nor an age or a policy year the contract does not have
    (:func:`_off_the_books_faults`).  ``ADE_FR_S`` has no such month: asked for one before
    issue its rates answer at the age 39 of a borrower who adheres at 40.

    The committed table's one point issued later is the indemnity's, so the same scan runs
    on the splice's future rows, the core's or, with ``FRLIB_SEC_FULL=1``, all of them, a
    contract whose covers end inside the frame and one whose IPT is paid once among them.
    Each row is made afresh first and released after.

    Several of these zeros change no number a report shows, since the count is 0 there.
    They are held because they are what the docstrings promise a caller, and because the C
    step needs them: an array read at a month the contract does not have would wrap round in
    a compiled model rather than fail (USLIB-SEC-PLAN.md F4, R1).  And each cell let stand
    at the frame's end stands there on some committed point, or it would be excused for
    nothing.
    """
    faults, made, stood = [], 0, set()
    model = mx.read_model(model_path(SEC), name=_name("books"))
    try:
        for point_id in model.Data.model_point_table().index:
            found, calls, held = _off_the_books_faults(_point(model, point_id),
                                                       f"point {point_id}")
            faults, made, stood = faults + found, made + calls, stood | held
            _release(model, _key(model, point_id))
    finally:
        _close(model)
    futures = _selected(FUTURES, CORE_FUTURES)
    for s_point, k in futures:
        sec = spliced.pair(s_point)[1]
        key = _row_key(sec, "future", s_point, -k)
        try:
            found, *_ = _off_the_books_faults(_fresh(sec, key),
                                              _case_id("future", s_point, -k))
            faults += found
        finally:
            _release(sec, key)
    assert futures and made > 150 * len(_committed()), made
    assert stood == STANDING, f"0 at the frame's end: {sorted(STANDING - stood)}"
    assert not faults, (f"{len(faults)} faults off the books, first:\n  "
                        + "\n  ".join(faults[:20]))


# ---------------------------------------------------------------------------
# The block, an extract, and the runner


def test_the_points_sum_row_by_row_into_a_block(spliced):
    """Row ``t`` is the same month on every point, so a block is its frames summed (D3).

    The anchor cell's twin, the same contract restated a year on and the same issued a year
    on, summed as ``run_sec.py --block`` sums them, are indexed 0..251 and equal S's frame
    added to itself moved twelve months earlier and twelve later.  A model whose frames sat
    on the policy clock would fail it.
    """
    s, sec = spliced.pair(1)
    cases = (("twin", 1, 0), ("derived", 1, 12), ("future", 1, -12))
    assert {case for case in cases if case[0] != "twin"} <= CORE_GRID
    keys = [_row_key(sec, *case) for case in cases]
    try:
        frames = [projection(sec, key).result_cf() for key in keys]
    finally:
        for key in keys:
            _release(sec, key)
    block = pd.concat(frames).groupby(level="t").sum()
    theirs = s.point(1).result_cf()
    expected = sum(theirs.set_axis(theirs.index + moved).reindex(
        range(TERM[1] + 12), fill_value=0.0) for moved in (0, -12, 12))
    assert list(block.index) == list(range(TERM[1] + 12))
    assert frame_mismatches(expected.rename_axis("t"), block, atol=0.0) == []


# The generator's columns, which an extract carries none of.
GENERATED = ("row_kind", "source_policy_id", "source_mth")

# The committed points the default run compares an extract on: the anchor cell, S's claim in
# ITT, the anchor cell in force, that claim 16 months on, the borrower at his cover's end
# and past it, and the contract to be issued.
EXTRACT_POINTS = (1, 9, 13, 17, 19, 20, 22)


def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made each
    shipped row, and an administration extract carries none of them.  Read without them, and
    with every label changed, in the table and in its claims, :data:`EXTRACT_POINTS`, or
    with ``FRLIB_SEC_FULL=1`` every point, project what the committed table projects, in the
    three reports, to 1e-12; and ``run_sec.py``, run beside that extract, prints the point
    without saying where it came from.  On every shipped row S's own claims aside
    ``source_mth`` equals ``duration_mth``, so a formula that read the one for the other
    would pass every test that leaves ``duration_mth`` as generated.  And a refusal of the
    projection's names the extract's label.
    """
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    extract = _committed().drop(columns=list(GENERATED)).rename(index=relabel)
    held = _cohorts()
    held = held.assign(point_id=held["point_id"].map(relabel))
    folder = _sec_inputs(tmp_path / "extract", extract, held)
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
        _set_refs(model, {"issue_age_min": 53})
        _refused(_point(model, relabel[13]).result_cf,
                 f"point_id {relabel[13]}: the age at adhesion, 52, is below "
                 f"issue_age_min, 53")
    finally:
        _close(model)
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    assert _run_sec(runner, str(relabel[13])).splitlines()[:5] == [
        f"model point {relabel[13]}: ADE-FR-0001-M18 - {_product(*ANCHOR, 198)[0]}",
        _product(*ANCHOR, 198)[1], *_standing_lines(sec_model, 13)]


def test_a_column_a_label_alone_reads_is_not_asked_for(tmp_path):
    """A table without ``policy_id`` projects, and only that label raises, as
    ``ADE_FR_S``'s does.

    No formula but the label's own reads it
    (:func:`test_the_page_names_every_column_no_cell_or_check_reads`), so ``Data`` does not
    ask for it, as ``ADE_FR_S`` does not.  On the committed table without it, points in
    force, at issue and not yet issued project the three reports of a copy that has it, bit
    for bit; and ``policy_id()`` raises ``KeyError``, naming the column, on each, as
    ``ADE_FR_S``'s does on its own table without it.
    """
    (column,), points = LABEL_COLUMNS, (1, 14, 17, 22)
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN),
                                  model_points=_s_table().drop(columns=column)),
                      name=_name("unlabelled_s"))
    sec = _read_edited(tmp_path / "sec", lambda t: t.drop(columns=column))
    whole = _read_edited(tmp_path / "whole", lambda t: t)
    try:
        for point_id in points:
            p, base = _point(sec, point_id), _point(whole, point_id)
            for report in REPORTS:
                assert p.cells[report]().equals(base.cells[report]()), (point_id, report)
        for proj in (*(_point(sec, point_id) for point_id in points), _point(s, 1)):
            with pytest.raises(Exception) as excinfo:
                proj.cells[column]()
            assert _raised(excinfo.value) == f"KeyError: '{column}'"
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
        want = f"model point 14: ADE-FR-0001-M60{origin} - M52, "
        assert head.startswith(want), head


# What run_sec.py says of the anchor cell's life, loan and premium, and of its covers but
# for their ends.
ANCHOR = (
    "M52, loan 200,000.00 EUR at 3.00% over 240 months, echeance 1,109.20, quotite 100%, "
    "premium on capital_initial",
    "indemnity forfaitaire (ratio 1.00), franchise 90 days, ITT cap 36 months, IPT paid as "
    "echeance", (85, 70, 70))


def _product(life, terms, ages, *ends):
    """What ``run_sec.py`` says of a point's product, its two lines, stated here.

    ``ends`` are the months from the valuation date to the end of the PTIA cover and of the
    ITT/IPT one, one number where they are the same: a month, one before the valuation date,
    below 0, or ``None`` where the loan expires first, as it does under every death cover.
    """
    def cover(name, age, end):
        until = "through the loan's expiry" if end is None else (
            f"ended {-end} months ago" if end < 0 else f"off from t = {end}")
        return f"{name} to {age} ({until})"

    deces, ptia, itt = ages
    return life, "  {}; {}, {}, {}".format(
        terms, cover("deces", deces, None), cover("PTIA", ptia, ends[0]),
        cover("ITT/IPT", itt, ends[-1]))


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    return (f"in force {d} months: policy year {p.policy_year(0)}, attained age "
            f"{p.age(0)}, {p.pols_if(0):.6f} in force")


def _standing_lines(model, point_id):
    """The three lines ``run_sec.py`` prints of a point's standing: when it is valued, the
    state it is carried in with, the shares and the claim durations as the committed files
    hold them, and its frame."""
    p, row, held = _point(model, point_id), _committed().loc[point_id], _cohorts()
    held = held[held["point_id"] == point_id].set_index("z")["pols_itt_dur_init"]
    z = sorted(held.index)
    at = "" if not z else (f" (claim duration {z[0]})" if len(z) == 1
                           else f" (claim durations {z[0]} to {z[-1]})")
    d, term = int(row["duration_mth"]), int(row["loan_term_months"])
    return [f"at the valuation date: {_standing(p)}",
            f"carried in: crd {p.crd(max(d, 0)):,.2f}; healthy "
            f"{row['pols_healthy_init']:.6f}, ITT {held.sum():.6f}{at}, IPT "
            f"{row['pols_ipt_init']:.6f} of the count",
            f"proj_len = {term - d} months from the valuation date (t = 0.."
            f"{term - d - 1}); the loan expires at policy month {term}"]


def test_run_sec_prints_a_point_and_the_block(sec_model, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its five lines, each asserted
    whole, so that a longer number cannot pass for the one asserted, and its first twelve
    rows of cash flows and of counts.  Then the lines of S's claim in ITT, its one claim
    duration and the loan its adhesion two years ago makes of S's; of a borrower past the
    end of his ITT/IPT cover; and of a contract issued later, whose loan outruns no cover.
    And the block: a line for each point, in table order, its first twelve rows, which must
    be the points' frames summed row by row but for the loan's balance, as this test sums
    them, and those frames summed into projection years, each year's counts the ones of its
    first month.  The block is those four points, beside a copy of the runner, or with
    ``FRLIB_SEC_FULL=1`` the committed table, beside the runner itself.  Nothing else runs
    it on the committed table.
    """
    runner, table = model_path(SEC).parent / "run_sec.py", _committed()
    out = _run_sec(runner)
    assert out.splitlines()[:5] == [
        f"model point 1: ADE-FR-0001 (S's ADE-FR-0001) - {_product(*ANCHOR, 216)[0]}",
        _product(*ANCHOR, 216)[1], *_standing_lines(sec_model, 1)]
    first = _point(sec_model, 1)
    assert first.result_cf().head(12).round(2).to_string() in out
    assert first.result_pols().head(12).round(6).to_string() in out
    life, terms, ages = ANCHOR
    products = {
        9: ("ADE-FR-0009 (S's ADE-FR-0009)", _product(life.replace(
            "M52, loan 200,000.00", f"M50, loan {table.at[9, 'capital_initial']:,.2f}"
            ).replace("over 240", "over 264"), terms, ages, 216)),
        20: ("ADE-FR-0008-M90 (S's ADE-FR-0008 at its month 90)", _product(
            f"M58, loan 120,000.00 EUR at 3.60% over 264 months, echeance "
            f"{_point(sec_model, 20).echeance():,.2f}, quotite 100%, premium on "
            f"capital_initial", terms, (80, 65, 65), -6)),
        22: ("ADE-FR-0012-F13 (S's ADE-FR-0012, issued 13 months on)", _product(
            f"F40, loan 180,000.00 EUR at 3.00% over 240 months, echeance "
            f"{_point(sec_model, 22).echeance():,.2f}, quotite 75%, premium on "
            f"capital_restant_du", "indemnity indemnitaire (ratio 0.80), franchise 120 "
            "days, ITT cap 36 months, IPT paid as echeance", ages, None))}
    for point_id, (source, (life, covers)) in products.items():
        assert _run_sec(runner, str(point_id)).splitlines()[:5] == [
            f"model point {point_id}: {source} - {life}", covers,
            *_standing_lines(sec_model, point_id)], point_id
    if not SEC_FULL:
        table, held = table.loc[[1, *products]], _cohorts()
        block_runner = _sec_inputs(tmp_path, table, held[held["point_id"].isin(
            table.index)]).parent / "run_sec.py"
        shutil.copy(runner, block_runner)
    out = _run_sec(runner if SEC_FULL else block_runner, "--block")
    points = [_point(sec_model, point_id) for point_id in table.index]
    assert out.splitlines()[:len(points) + 1] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            point_id, table.at[point_id, "policy_id"], _standing(p), p.proj_len())
          for point_id, p in zip(table.index, points))]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum().drop(
        columns="crd")
    assert block.head(12).round(2).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.groupby(years).sum()
    for column in ("pols_if", "pols_healthy", "pols_itt", "pols_ipt"):
        annual[column] = block[column].groupby(years).first()
    assert annual.head(12).round(2).to_string() in out
    for wrong in (("--help",), ("1", "2"), ("--block", "1"), ("--build",)):
        done = _run_sec(runner, *wrong, check=False)
        assert done.returncode != 0 and done.stdout == b"", wrong
        assert b"usage: python run_sec.py" in done.stderr, wrong
    done = _run_sec(runner, "99", check=False)
    assert done.returncode != 0 and b"no model point 99 in the table" in done.stderr


# run_sec.py run as though it sat at /m/assurance_emprunteur, a copy too shallow to have a
# library above it: the source compiled under that name, so that its own __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/assurance_emprunteur/run_sec.py"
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


def test_no_cell_takes_a_default_but_the_totals_over_the_kinds():
    """No cell has a defaulted parameter but ``claims(t, kind=None)`` and
    ``pv_claims(kind=None)``, the totals (R12).

    ``ADE_FR_S`` defaults no other parameter, and running in force adds none: a compiled
    model declares a defaulted parameter in its ``.pxd`` as ``long long kind=*``, which the
    C step's typing guard would read as a parameter of that name.  Each ``kind=None`` is
    R12's total, which the C step settles, ``pv_claims`` with ``claims``.
    """
    assert _defaulted(TWIN) == ["claims", "pv_claims"]
    assert _defaulted(SEC) == ["claims", "pv_claims"]


# The texts a computed cell may hold at stage "E", beside a column's name read off the model
# point: the timings, the kinds, and the one value of each basis its formulas test, which
# the C step makes int References and decoded flags (FRLIB-SEC-PLAN.md §6.2, C).
CODES = frozenset({*TIMINGS, *KINDS, "capital_initial", "forfaitaire", "echeance", "crd"})

# The cells the static check leaves to the C step, each an item of FRLIB-SEC-PLAN.md §6.2's
# C list or a cell that stays Python: the reports and the five checks, which build frames
# and generators; the sums over the claim durations, over the frame and over the kinds,
# which become loops; the vector of claims and the vectors of rates, which become
# recursions in t and z; the claims' reader; the accessors that test a code or a franchise
# against a list; and the readers of the assumption tables, which become arrays.  Each is
# needed: the test takes each away in turn and the scan finds its cell.
STATIC_EXEMPT = frozenset({
    *REPORTS, *CHECKS, "pols_itt_recovery", "pols_itt_to_ipt", "pols_itt_death",
    "pols_itt_stay", "itt_annuity_months", "pv_premiums", "pv_claims", "pv_expenses",
    "claims", "itt_cohorts_raw", "itt_cohorts", "itt_rate_vectors", "pols_itt_dur_init",
    "sex", "premium_basis", "indemnity_basis", "ipt_benefit_basis", "franchise_days",
    "franchise_factor", "mort_rate", "itt_inception_rate", "lapse_rate_base", "crd_rate",
    "itt_recovery_rate", "itt_to_ipt_rate", "itt_mort_rate"})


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
    """No computed cell builds a tuple, a text or a generator but to raise (§6.2, *C*).

    The C step's static check refuses a Python object in a computed cell, and turns
    ``ADE_FR_S``'s own into the C forms FRLIB-SEC-PLAN.md §6.2 lists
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


# What only ADE_FR_S's docstrings may say, each said by one of them: a reference into its
# Spaces, which the SEC pages would link to the wrong model; its clock, t counting policy
# months from adhesion, and what it reads off that t, the policy year, the age, the loan's
# balance and the discount; and its opening state, a population seeded by status.
STALE = (r"~\.ADE_FR_S\.", r"counts \*\*policy months\*\*, 0-based",
         r"indexed by policy month t", r"equal to t\.", r"start of month t: ``t // 12``",
         r"derived from the 0-based ``t``", r"floor\(t / 12\)", r"crd\(t \+ 1\)",
         r"months from adhesion, so", r"Steps on policy anniversaries",
         r"the loan's contractual term\.", r"[Ss]eeded", r"starting population",
         r"``healthy`` cell")


def test_the_docstrings_describe_the_valuation_clock(sec_model, s_model):
    """The docstrings say what this model is, and none says what only ADE_FR_S is.

    Whitespace is collapsed first, as ``test_model_conventions_fr.py`` collapses it, so that
    a phrase split across a line break still matches.  The model docstring names the
    valuation date, BasicTerm_SE, the policy clock, the SEC table, its claims and the
    product.  The symbol map in the Projection docstring maps every cell running in force
    adds, which are exactly the cells ``ADE_FR_S`` lacks, and names nothing the model lacks:
    every name in it is a cell or a Reference.  No row of a simple table in any docstring
    puts text between two of its columns (:func:`_table_overruns`), which would drop the
    table from the rendered page.  And no docstring says what any of :data:`STALE` matches,
    each of which some docstring of ``ADE_FR_S`` does.
    """
    flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
    assert all(flat.values()), [where for where, doc in flat.items() if not doc]
    for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE, COHORTS,
                   "assurance emprunteur"):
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
        assert not stale, f"docstrings that describe ADE_FR_S, {said!r}: {stale}"
        assert any(re.search(said, doc) for doc in theirs), (
            f"nor does ADE_FR_S say {said!r}")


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
    ``model_point_file`` changed, to ``model_point_table_sec.csv``, and one added, the
    claims' file: an edit to a table reaches both models, and the two can never drift apart.
    Every Reference of S's ``Projection`` is here at S's value, and the five this model adds
    are the bounds of what the contract admits: the ages at adhesion, the loan's term and
    the days a claim in ITT is paid for.
    """
    s = s_model.model
    assert sec_model.Data.input_dir() == s.Data.input_dir()
    files = {r: v for r, v in s.Data.refs.items() if r.endswith("_file")}
    assert len(files) == 7
    assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
        **files, "model_point_file": TABLE, "inforce_cohorts_file": COHORTS}

    def numbers(model):
        return {r: v for r, v in model.Projection.refs.items()
                if isinstance(v, (int, float)) and not r.startswith("_")}

    assert numbers(sec_model) == {**numbers(s), "issue_age_min": 18, "issue_age_max": 64,
                                  "loan_term_min": 12, "loan_term_max": 420,
                                  "itt_max_days_max": 1095}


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
    section = page.split("\n## Departures from ADE_FR_S\n")[1].split("\n## ")[0]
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
    assert (f"Of `ADE_FR_S`'s {len(theirs)} cells {len(changed)} have a formula of their "
            f"own here, and {len(shared) - len(changed)} are its text.") in said
    gone = sorted(set(theirs) - shared, reverse=True)
    assert gone == sorted(SPEC.exempt, reverse=True) and len(gone) == 2
    assert f"Two are gone, `{gone[0]}()` and `{gone[1]}()`," in said
    assert len(set(mine) - shared) == 11 and "and eleven are new." in said


def _page_table(header):
    """The rows of ``model-sec.md``'s one table whose header line starts with ``header``,
    the header's first, each as the text of its cells."""
    page = (model_path(SEC).parent / "model-sec.md").read_text(encoding="utf-8")
    (table,) = [part for part in page.split("\n\n") if part.startswith(header)]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in table.splitlines() if not line.startswith("|---")]


@FULL_ONLY[0]
@FULL_ONLY[1]
def test_the_page_states_what_a_contract_in_force_is_worth(sec_model, s_model, tmp_path):
    """The values ``model-sec.md`` gives the anchor cell five years on are the models'.

    Each is the present value of ``net_cf`` at ``disc_rate``: the committed row's; that of
    ``ADE_FR_S`` on the loan as it stands at month 60, whose instalment and premium are the
    contract's, on a row in health, one for each claim duration in ITT and one in IPT, each
    for the lives it holds; and that of one row in health for them all.  The page's numbers
    are read from its table, the rows each takes among them, beside what each is.
    """
    _, *lines = _page_table("| | Rows | Value, EUR |")
    p, loan = s_model.point(1), _s_table().loc[1]
    owed, claims = p.crd(60), enumerate(p.itt_cohorts(60))
    anew = {**loan, "entry_age": loan["entry_age"] + 5, "capital_initial": owed,
            "loan_term_months": loan["loan_term_months"] - 60,
            "premium_rate_annual":
                loan["premium_rate_annual"] * loan["capital_initial"] / owed}
    held = [("healthy", 0, p.pols_healthy(60)),
            *(("itt", paid, lives) for paid, lives in claims if lives > 0.0),
            ("ipt", 0, p.pols_ipt(60)), ("healthy", 0, p.pols_if(60))]
    rows = pd.DataFrame([{**anew, "status": status, "claim_duration_months": paid,
                          "pols_if_init": lives} for status, paid, lives in held],
                        index=pd.RangeIndex(1, len(held) + 1, name="point_id"))
    s = mx.read_model(temp_inputs(tmp_path, model_path(TWIN), model_points=rows),
                      name=_name("anew"))
    try:
        points = [_point(sec_model, _label(_committed(), *_AT_60)),
                  *(_point(s, point_id) for point_id in rows.index)]
        worth, *by_state, healthy = [math.fsum(
            q.net_cf(t) * q.disc_factor(t) for t in range(q.proj_len())) for q in points]
    finally:
        _close(s)
    assert [(what, int(count), value) for what, count, value in lines] == [
        (what, count, f"{value:+.2f}".replace("-", "\N{MINUS SIGN}"))
        for what, count, value in (
            ("`ADE_FR_SEC`", 1, worth),
            ("`ADE_FR_S`, a healthy row, a row for each claim duration in ITT and one in "
             "IPT", len(by_state), math.fsum(by_state)),
            ("`ADE_FR_S`, the whole count healthy", 1, healthy))]


@FULL_ONLY[0]
@FULL_ONLY[1]
def test_the_page_states_the_shares_each_change_leaves():
    """What ``model-sec.md`` gives the anchor cell five years on, as shipped and under each
    change it names, is what ``ADE_FR_S`` holds there.

    The table's header states the count in force and its shares in health, in ITT and in
    IPT, and each row the last one, two or four of them under a Reference that the row
    names, set since adhesion.  Each number is read from the page, and the state it is of
    by the words after it.
    """
    names = ("in force", "healthy", "in ITT", "in IPT")

    def shares(text):
        return {name: number for number, name in re.findall(
            rf"(0\.\d{{6}}) (?:of it )?({'|'.join(names)})", text)}

    (*_, shipped), *lines = _page_table("| What may have changed before")
    stated = [({}, shares(shipped))]
    for changed, _, text in lines:
        ((ref, value),) = re.findall(r"`(\w+)` of ([\d.]+)", text)
        assert f"`{ref}`" in changed, ref
        stated.append(({ref: float(value)}, shares(text)))
    assert [tuple(numbers) for _, numbers in stated] == [
        names, names, names[2:], names[3:], names[3:]]
    for refs, numbers in stated:
        s = _set_refs(mx.read_model(model_path(TWIN), name=_name("changed")), refs)
        try:
            p = _point(s, 1)
            count = p.pols_if(60)
            left = dict(zip(names, (count, p.pols_healthy(60) / count,
                                    p.pols_itt(60) / count, p.pols_ipt(60) / count)))
            assert numbers == {name: f"{left[name]:.6f}" for name in numbers}, refs
        finally:
            _close(s)


@FULL_ONLY[0]
@FULL_ONLY[1]
def test_the_page_states_what_a_ratio_and_a_dearer_scale_move(sec_model, tmp_path):
    """The other amounts ``model-sec.md`` gives on *What an extract writes* are the model's.

    What an admission of 0.90 would take from the claims in payment on point 14, a tenth of
    what those it opens with are paid, no claim incepting after them; point 13's value under
    the load that carries that ratio, 0.90 less 1, and under the ratio itself; and point
    15's premiums over six months on a scale a tenth dearer, and on its own.
    """
    def worth(p, flow):
        return math.fsum(flow(t) * p.disc_factor(t) for t in range(p.proj_len()))

    model = mx.read_model(temp_inputs(tmp_path, model_path(SEC), edits={
        SCALE: lambda t: t.assign(crd_rate=1.1 * t["crd_rate"])}), name=_name("dearer"))
    try:
        dearer, now = (math.fsum(_point(m, 15).premiums(t) for t in range(6))
                       for m in (model, sec_model))
        said = [f"come to EUR {dearer:.2f}, for the EUR {now:.2f} its last anniversary"]
        p = _point(_set_refs(model, {"selection_load": -1.0}), 14)
        kinds = [_code(p, kind) for kind in ("ITT", "IPT")]
        cut = 0.1 * worth(p, lambda t: sum(p.claims(t, kind) for kind in kinds))
        q = _point(_set_refs(model, {"selection_load": 0.90 - 1.0}), 13)
        this_way = worth(q, q.net_cf)
        q = _point(_set_refs(model, {"selection_load": 0.0, "claim_admission": 0.90}), 13)
        said += [f"EUR {cut:.2f} of present value on point 14",
                 f"At 0.90 point 13 is worth EUR {this_way:.2f} this way, and EUR "
                 f"{worth(q, q.net_cf):.2f} by that rule"]
    finally:
        _close(model)
    page = " ".join((model_path(SEC).parent / "model-sec.md").read_text(
        encoding="utf-8").split())
    assert [text for text in said if text not in page] == []


# ---------------------------------------------------------------------------
# What the default run reaches

# Parameters a formula could confuse, each pair equal somewhere a point holds them: the two
# cover ends, one age on every S point; the count and its healthy share, both 1 on every
# contract S opens, and the count and the opening count, apart on new business alone; the
# IPT share and the healthy one, both 0 on a claim in ITT; the insured share of the loan and
# the indemnity's, both 1 on most points; the loan's term and the frame, and the capital
# borrowed and the balance at the valuation date, equal where the two clocks start together;
# and those clocks, the age at adhesion and at the valuation date with them.  Each pair as
# (what, how a row's value of each is read).
CONFUSABLE = [
    ("ptia_end_age and itt_ipt_end_age", lambda p: (p.ptia_end_age(), p.itt_ipt_end_age())),
    ("policy_count and pols_healthy_init",
     lambda p: (p.policy_count(), p.pols_healthy_init())),
    ("policy_count and pols_if_init", lambda p: (p.policy_count(), p.pols_if_init())),
    ("pols_healthy_init and pols_ipt_init",
     lambda p: (p.pols_healthy_init(), p.pols_ipt_init())),
    ("quotite and indemnity_ratio", lambda p: (p.quotite(), p.indemnity_ratio())),
    ("loan_term_months and proj_len", lambda p: (p.loan_term_months(), p.proj_len())),
    ("capital_initial and the balance at the valuation date",
     lambda p: (p.capital_initial(), p.crd(p.duration_mth_init()))),
    ("duration_mth and t", lambda p: (p.duration_mth(5), 5)),
    ("age_at_entry and age", lambda p: (p.age_at_entry(), p.age(p.t_entry()))),
    ("the balance a month closes on and the one the month after opens at, from t",
     lambda p: (p.crd(p.duration_mth(p.t_entry()) + 1), p.crd(p.t_entry() + 1))),
]


def test_parameters_a_formula_could_confuse_differ_on_some_core_row(sec_model, spliced):
    """Each pair of :data:`CONFUSABLE` is equal somewhere and apart on some core row.

    A formula that read one parameter of a pair for the other would pass every comparison
    with S on a row where the two are equal, so each pair that the shipped points hold equal
    somewhere must be apart on some row the default run compares with S: a core T2 or T3
    row, read through the projection as the formulas read it.  And no two of the numbers the
    Projection holds as References are one number there, those the splice sets and those it
    leaves as shipped alike.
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
    assert len(numbers) == 18
    same = [(a, b) for a, b in itertools.combinations(sorted(numbers), 2)
            if numbers[a] == numbers[b]]
    assert not same, f"References of one value on the splice: {same}"


def test_the_core_grid_reaches_every_branch(spliced, splice_records):
    """The default run's rows reach what the full grid's do, as the module docstring says.

    T2 and T3 compare :data:`CORE_GRID` by default and :data:`GRID` in full, so the core
    must hold every branch of the model a row of the grid can take, every opening column at
    a value that is not its issue value, and both sides of every ``min`` and ``max`` a row
    of the grid meets; otherwise a fault that shows on one leg of CI alone would pass
    everywhere else.  Each name of :data:`AT_VALUATION` and :data:`IN_FRAME` must hold of
    some core row, by the records its case left (:func:`_settle`).  What the table shows is
    asserted on it: every S point and variant restated, the values each column of a code
    takes in S's table, and months 1 and 12 of T3's.
    """
    reached = set()
    for case in CORE_GRID:
        reached |= _record_of(spliced, splice_records, case)["branches"]
    missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
    assert not missing, f"no core row reaches: {missing}"
    table = _s_table_with_variants()
    core = {p for _, p, _ in CORE_SPLICES}
    assert core == set(table.index)
    for column in ("sex", "premium_basis", "indemnity_basis", "ipt_benefit_basis",
                   "franchise_days", "itt_max_days"):
        want, got = set(table[column]), set(table.loc[sorted(core), column])
        assert got == want, (column, want - got)
    assert {k for _, k in CORE_FUTURES} >= {*FUTURE_MTHS, 13, 25}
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
    ``python tools/gen_sec_fingerprint.py ADE_FR_SEC --check`` runs the same comparison from
    the command line.  Until the freeze, which is committed alone, the block is empty and
    the test skips.
    """
    if not FINGERPRINT:
        pytest.skip("the Phase 1 fingerprint is frozen in a commit of its own")
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# ADE_FR_SEC's fingerprint, frozen from the model as its E step left it and committed alone,
# before its C step changes anything.  Each point is keyed by its point_id; each column
# holds (its sum over the frame, its largest absolute value, (its values at the months)).
# The block is written by tools/gen_sec_fingerprint.py, and is never edited by hand: a
# refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: ADE_FR_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "crd": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
            "premiums": (14900.804533696193, 140.0, (
                140.0, 81.34235513083308, 53.48327781253378, 34.3817251172883,
                24.340763012946457)),
            "claims_death": (8471.147166810582, 67.30641413493632, (
                65.25164817031897, 47.91054151046652, 35.64851274236455, 20.009529907050396,
                0.0)),
            "claims_ptia": (744.4327211674712, 6.512471559978613, (
                6.512471559978613, 4.291894745436958, 3.063532052194874, 1.6036293858627177,
                0.0)),
            "claims_itt": (2403.000237829445, 13.612424215050593, (
                0.0, 12.536104816569498, 11.767041604570599, 10.672674031674234, 0.0)),
            "claims_ipt": (1747.9829893209762, 15.460970600396648, (
                0.0, 3.801960407814391, 9.766923100012843, 14.055617103304899, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (408.5638837086685, 2.5907298493212423, (
                2.5, 1.9432278171411577, 1.6683024969788913, 1.4714673370273117,
                0.6100338624631144)),
            "liability_cf": (-1125.6775348590472, 65.73588026970242, (
                -65.73588026970242, -10.858625833404545, 8.431034183587975,
                13.431192647631264, -23.73072915048334)),
            "net_cf": (1125.6775348590472, 65.73588026970242, (
                65.73588026970242, 10.858625833404545, -8.431034183587975,
                -13.431192647631264, 23.73072915048334)),
        },
        "result_pols": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.06804039281378704, 0.0003389722703270883, (
                0.00032725505187847226, 0.00026794631999240467, 0.00026780985931366106,
                0.00026143474957840375, 0.0002836085310106611)),
            "pols_ptia": (0.006072095215134895, 3.382522635995715e-05, (
                3.26618449951631e-05, 2.6721209437920017e-05, 2.6669511147544252e-05,
                2.597840351803967e-05, 0.0)),
            "pols_lapse": (0.7440890216266505, 0.010046836048273696, (
                0.003394830901988587, 0.005076447150329035, 0.0023015613382850516,
                0.0014789671873936098, 0.0010465611708652207)),
            "pols_itt_inception": (0.15530164669766702, 0.000919593313120937, (
                0.0009010898668836179, 0.0007148249897771002, 0.0006898254679663563,
                0.0006180888871084448, 0.0)),
            "pols_itt_recovery": (0.10560767989061293, 0.0005807912248895782, (
                0.0, 0.000533557790991936, 0.0005054381874904697, 0.0004561064427217641,
                0.0)),
            "pols_itt_to_ipt": (0.009182129662393713, 5.5134636220943256e-05, (
                0.0, 5.058313064193775e-05, 4.672329934810293e-05, 4.2724630998288837e-05,
                0.0)),
            "pols_itt_death": (0.004815007351222191, 2.7900965381142102e-05, (
                0.0, 2.5640613870416822e-05, 2.392370736783732e-05, 2.1767012986175737e-05,
                0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.622011530121155e-05, 4.9501477816835956e-05, 4.6224912935279636e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 0.00010440878555939289, 9.19313159455525e-05, 8.584626687980504e-05,
                0.0)),
            "pols_ipt_death": (0.004451059745463693, 5.8193591540257875e-05, (
                0.0, 4.702677117607374e-06, 1.8603779811975804e-05, 4.0947724040137815e-05,
                0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (33600.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
        },
    },
    2: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "crd": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
            "premiums": (14800.884121388899, 125.33333333333333, (
                125.33333333333333, 85.90411194687935, 62.661412868999854,
                33.76540360012399, 5.502750021113615)),
            "claims_death": (8471.147166810582, 67.30641413493632, (
                65.25164817031897, 47.91054151046652, 35.64851274236455, 20.009529907050396,
                0.0)),
            "claims_ptia": (744.4327211674712, 6.512471559978613, (
                6.512471559978613, 4.291894745436958, 3.063532052194874, 1.6036293858627177,
                0.0)),
            "claims_itt": (2403.000237829445, 13.612424215050593, (
                0.0, 12.536104816569498, 11.767041604570599, 10.672674031674234, 0.0)),
            "claims_ipt": (1747.9829893209762, 15.460970600396648, (
                0.0, 3.801960407814391, 9.766923100012843, 14.055617103304899, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (408.5638837086685, 2.5907298493212423, (
                2.5, 1.9432278171411577, 1.6683024969788913, 1.4714673370273117,
                0.6100338624631144)),
            "liability_cf": (-1025.757122551754, 51.06921360303575, (
                -51.06921360303575, -15.420382649450815, -0.7471008728781001,
                14.047514164795572, -4.8927161586505)),
            "net_cf": (1025.757122551754, 51.06921360303575, (
                51.06921360303575, 15.420382649450815, 0.7471008728781001,
                -14.047514164795572, 4.8927161586505)),
        },
        "result_pols": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.06804039281378704, 0.0003389722703270883, (
                0.00032725505187847226, 0.00026794631999240467, 0.00026780985931366106,
                0.00026143474957840375, 0.0002836085310106611)),
            "pols_ptia": (0.006072095215134895, 3.382522635995715e-05, (
                3.26618449951631e-05, 2.6721209437920017e-05, 2.6669511147544252e-05,
                2.597840351803967e-05, 0.0)),
            "pols_lapse": (0.7440890216266505, 0.010046836048273696, (
                0.003394830901988587, 0.005076447150329035, 0.0023015613382850516,
                0.0014789671873936098, 0.0010465611708652207)),
            "pols_itt_inception": (0.15530164669766702, 0.000919593313120937, (
                0.0009010898668836179, 0.0007148249897771002, 0.0006898254679663563,
                0.0006180888871084448, 0.0)),
            "pols_itt_recovery": (0.10560767989061293, 0.0005807912248895782, (
                0.0, 0.000533557790991936, 0.0005054381874904697, 0.0004561064427217641,
                0.0)),
            "pols_itt_to_ipt": (0.009182129662393713, 5.5134636220943256e-05, (
                0.0, 5.058313064193775e-05, 4.672329934810293e-05, 4.2724630998288837e-05,
                0.0)),
            "pols_itt_death": (0.004815007351222191, 2.7900965381142102e-05, (
                0.0, 2.5640613870416822e-05, 2.392370736783732e-05, 2.1767012986175737e-05,
                0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.622011530121155e-05, 4.9501477816835956e-05, 4.6224912935279636e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 0.00010440878555939289, 9.19313159455525e-05, 8.584626687980504e-05,
                0.0)),
            "pols_ipt_death": (0.004451059745463693, 5.8193591540257875e-05, (
                0.0, 4.702677117607374e-06, 1.8603779811975804e-05, 4.0947724040137815e-05,
                0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (31891.131180885903, 164.0250590550777, (
                125.33333333333333, 147.8513334562205, 164.0250590550777,
                137.49038152947082, 31.649993985239934)),
            "benefit_deces_pp": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
        },
    },
    3: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "crd": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
            "premiums": (8940.482720217713, 83.99999999999999, (
                83.99999999999999, 48.805413078499846, 32.08996668752026,
                20.629035070372975, 14.604457807767872)),
            "claims_death": (5082.68830008635, 40.383848480961795, (
                39.150988902191386, 28.746324906279913, 21.389107645418733,
                12.005717944230238, 0.0)),
            "claims_ptia": (446.6596327004827, 3.9074829359871677, (
                3.9074829359871677, 2.5751368472621747, 1.8381192313169246,
                0.9621776315176305, 0.0)),
            "claims_itt": (1441.800142697667, 8.167454529030355, (
                0.0, 7.521662889941698, 7.0602249627423594, 6.40360441900454, 0.0)),
            "claims_ipt": (1048.7897935925857, 9.276582360237988, (
                0.0, 2.2811762446886346, 5.860153860007705, 8.433370261982938, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (408.5638837086685, 2.5907298493212423, (
                2.5, 1.9432278171411577, 1.6683024969788913, 1.4714673370273117,
                0.6100338624631144)),
            "liability_cf": (-511.9809674319598, 38.44152816182143, (
                -38.44152816182143, -5.737884373186269, 5.725941508944352,
                8.647302523389683, -13.994423945304758)),
            "net_cf": (511.9809674319598, 38.44152816182143, (
                38.44152816182143, 5.737884373186269, -5.725941508944352,
                -8.647302523389683, 13.994423945304758)),
        },
        "result_pols": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.06804039281378704, 0.0003389722703270883, (
                0.00032725505187847226, 0.00026794631999240467, 0.00026780985931366106,
                0.00026143474957840375, 0.0002836085310106611)),
            "pols_ptia": (0.006072095215134895, 3.382522635995715e-05, (
                3.26618449951631e-05, 2.6721209437920017e-05, 2.6669511147544252e-05,
                2.597840351803967e-05, 0.0)),
            "pols_lapse": (0.7440890216266505, 0.010046836048273696, (
                0.003394830901988587, 0.005076447150329035, 0.0023015613382850516,
                0.0014789671873936098, 0.0010465611708652207)),
            "pols_itt_inception": (0.15530164669766702, 0.000919593313120937, (
                0.0009010898668836179, 0.0007148249897771002, 0.0006898254679663563,
                0.0006180888871084448, 0.0)),
            "pols_itt_recovery": (0.10560767989061293, 0.0005807912248895782, (
                0.0, 0.000533557790991936, 0.0005054381874904697, 0.0004561064427217641,
                0.0)),
            "pols_itt_to_ipt": (0.009182129662393713, 5.5134636220943256e-05, (
                0.0, 5.058313064193775e-05, 4.672329934810293e-05, 4.2724630998288837e-05,
                0.0)),
            "pols_itt_death": (0.004815007351222191, 2.7900965381142102e-05, (
                0.0, 2.5640613870416822e-05, 2.392370736783732e-05, 2.1767012986175737e-05,
                0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.622011530121155e-05, 4.9501477816835956e-05, 4.6224912935279636e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 0.00010440878555939289, 9.19313159455525e-05, 8.584626687980504e-05,
                0.0)),
            "pols_ipt_death": (0.004451059745463693, 5.8193591540257875e-05, (
                0.0, 4.702677117607374e-06, 1.8603779811975804e-05, 4.0947724040137815e-05,
                0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (20159.999999999996, 83.99999999999999, (
                83.99999999999999, 83.99999999999999, 83.99999999999999, 83.99999999999999,
                83.99999999999999)),
            "benefit_deces_pp": (15769643.272770636, 119634.4828825753, (
                119634.4828825753, 96370.51995138374, 68922.11938748565, 37037.596665610516,
                0.0)),
        },
    },
    4: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "crd": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
            "premiums": (14900.804533696193, 140.0, (
                140.0, 81.34235513083308, 53.48327781253378, 34.3817251172883,
                24.340763012946457)),
            "claims_death": (8471.147166810582, 67.30641413493632, (
                65.25164817031897, 47.91054151046652, 35.64851274236455, 20.009529907050396,
                0.0)),
            "claims_ptia": (744.4327211674712, 6.512471559978613, (
                6.512471559978613, 4.291894745436958, 3.063532052194874, 1.6036293858627177,
                0.0)),
            "claims_itt": (1321.6501308061947, 7.486833318277826, (
                0.0, 6.894857649113224, 6.471872882513829, 5.869970717420829, 0.0)),
            "claims_ipt": (961.3906441265369, 8.503533830218156, (
                0.0, 2.091078224297915, 5.371807705007063, 7.730589406817694, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (408.5638837086685, 2.5907298493212423, (
                2.5, 1.9432278171411577, 1.6683024969788913, 1.4714673370273117,
                0.6100338624631144)),
            "liability_cf": (-2993.619987076737, 65.73588026970242, (
                -65.73588026970242, -18.210755184377312, -1.259249933474571,
                2.3034616368906526, -23.73072915048334)),
            "net_cf": (2993.619987076737, 65.73588026970242, (
                65.73588026970242, 18.210755184377312, 1.259249933474571,
                -2.3034616368906526, 23.73072915048334)),
        },
        "result_pols": {
            "pols_if": (110.29152975180884, 1.0, (
                1.0, 0.5963103808467697, 0.4019854229553867, 0.268396475949551,
                0.17386259294961756)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (106.43431809782994, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.17386259294961756)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (1.5711709859926142, 0.013957673992691296, (
                0.0, 0.003381794334940779, 0.008777294656261855, 0.012670128955684177,
                0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.06804039281378704, 0.0003389722703270883, (
                0.00032725505187847226, 0.00026794631999240467, 0.00026780985931366106,
                0.00026143474957840375, 0.0002836085310106611)),
            "pols_ptia": (0.006072095215134895, 3.382522635995715e-05, (
                3.26618449951631e-05, 2.6721209437920017e-05, 2.6669511147544252e-05,
                2.597840351803967e-05, 0.0)),
            "pols_lapse": (0.7440890216266505, 0.010046836048273696, (
                0.003394830901988587, 0.005076447150329035, 0.0023015613382850516,
                0.0014789671873936098, 0.0010465611708652207)),
            "pols_itt_inception": (0.15530164669766702, 0.000919593313120937, (
                0.0009010898668836179, 0.0007148249897771002, 0.0006898254679663563,
                0.0006180888871084448, 0.0)),
            "pols_itt_recovery": (0.10560767989061293, 0.0005807912248895782, (
                0.0, 0.000533557790991936, 0.0005054381874904697, 0.0004561064427217641,
                0.0)),
            "pols_itt_to_ipt": (0.009182129662393713, 5.5134636220943256e-05, (
                0.0, 5.058313064193775e-05, 4.672329934810293e-05, 4.2724630998288837e-05,
                0.0)),
            "pols_itt_death": (0.004815007351222191, 2.7900965381142102e-05, (
                0.0, 2.5640613870416822e-05, 2.392370736783732e-05, 2.1767012986175737e-05,
                0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.622011530121155e-05, 4.9501477816835956e-05, 4.6224912935279636e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 0.00010440878555939289, 9.19313159455525e-05, 8.584626687980504e-05,
                0.0)),
            "pols_ipt_death": (0.004451059745463693, 5.8193591540257875e-05, (
                0.0, 4.702677117607374e-06, 1.8603779811975804e-05, 4.0947724040137815e-05,
                0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (33600.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
        },
    },
    5: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (108.41230366092631, 1.0, (
                1.0, 0.5929285865118289, 0.3932081282991248, 0.2557263469938668,
                0.16212206601891535)),
            "pols_healthy": (106.12626299294003, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.16212206601891535)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "crd": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
            "premiums": (14857.676819011604, 140.0, (
                140.0, 81.34235513083308, 53.48327781253378, 34.3817251172883,
                22.69708924264815)),
            "claims_death": (8125.355921455261, 67.2911361317109, (
                65.25164817031897, 47.15520911215437, 33.51149285359873, 17.481854428094817,
                0.0)),
            "claims_ptia": (744.4327211674712, 6.512471559978613, (
                6.512471559978613, 4.291894745436958, 3.063532052194874, 1.6036293858627177,
                0.0)),
            "claims_itt": (2403.000237829445, 13.612424215050593, (
                0.0, 12.536104816569498, 11.767041604570599, 10.672674031674234, 0.0)),
            "claims_ipt": (2094.1392666482334, 20.74724477739187, (
                0.0, 17.154473906728025, 11.053359299660203, 5.49079555300252, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (362.0937055423574, 2.5889734390350014, (
                2.5, 1.858482620923678, 1.427828863605591, 1.091954288584688,
                0.5688397282368756)),
            "liability_cf": (-1128.6549663688347, 65.73588026970242, (
                -65.73588026970242, 1.6538100709794463, 7.339976861096218,
                1.9591825699306753, -22.128249514411277)),
            "net_cf": (1128.6549663688347, 65.73588026970242, (
                65.73588026970242, -1.6538100709794463, -7.339976861096218,
                -1.9591825699306753, 22.128249514411277)),
        },
        "result_pols": {
            "pols_if": (108.41230366092631, 1.0, (
                1.0, 0.5929285865118289, 0.3932081282991248, 0.2557263469938668,
                0.16212206601891535)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (106.12626299294003, 1.0, (
                1.0, 0.5810168223630935, 0.38202341294666986, 0.24558375083777356,
                0.16212206601891535)),
            "pols_itt": (2.286040667986285, 0.01293173652673984, (
                0.0, 0.011911764148735399, 0.011184715352454952, 0.010142596156093272,
                0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.06756382323896132, 0.0003389722703270883, (
                0.00032725505187847226, 0.00026794631999240467, 0.00026780985931366106,
                0.00026143474957840375, 0.000264457122190522)),
            "pols_ptia": (0.006072095215134895, 3.382522635995715e-05, (
                3.26618449951631e-05, 2.6721209437920017e-05, 2.6669511147544252e-05,
                2.597840351803967e-05, 0.0)),
            "pols_lapse": (0.7422345358827077, 0.010046836048273696, (
                0.003394830901988587, 0.005076447150329035, 0.0023015613382850516,
                0.0014789671873936098, 0.0009758893868850348)),
            "pols_itt_inception": (0.15530164669766702, 0.000919593313120937, (
                0.0009010898668836179, 0.0007148249897771002, 0.0006898254679663563,
                0.0006180888871084448, 0.0)),
            "pols_itt_recovery": (0.10560767989061293, 0.0005807912248895782, (
                0.0, 0.000533557790991936, 0.0005054381874904697, 0.0004561064427217641,
                0.0)),
            "pols_itt_to_ipt": (0.009182129662393713, 5.5134636220943256e-05, (
                0.0, 5.058313064193775e-05, 4.672329934810293e-05, 4.2724630998288837e-05,
                0.0)),
            "pols_itt_death": (0.004815007351222191, 2.7900965381142102e-05, (
                0.0, 2.5640613870416822e-05, 2.392370736783732e-05, 2.1767012986175737e-05,
                0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.622011530121155e-05, 4.9501477816835956e-05, 4.6224912935279636e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 0.00010440878555939289, 9.19313159455525e-05, 8.584626687980504e-05,
                0.0)),
            "pols_ipt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_capital": (0.018432818802134064, 0.00011760460288554676, (
                0.0, 0.0001068032459431493, 9.622477716493888e-05, 8.894954393356847e-05,
                0.0)),
            "pols_maturity": (0.1608817195098398, 0.1608817195098398, (
                0.0, 0.0, 0.0, 0.0, 0.1608817195098398)),
            "prem_pp": (33600.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (26282738.787951056, 199390.8048042922, (
                199390.8048042922, 160617.53325230625, 114870.19897914276,
                61729.32777601753, 0.0)),
        },
    },
    6: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (125.19541158707622, 1.0, (
                1.0, 0.5535132179717539, 0.3523046705786606, 0.22537928195115495,
                0.14552594912513878)),
            "pols_healthy": (121.5666583148596, 1.0, (
                1.0, 0.5450912645425996, 0.34007401194664494, 0.20933732516258827,
                0.12616473474858952)),
            "pols_itt": (1.7544907559870229, 0.006560161719051634, (
                0.0, 0.005871526243584768, 0.0059642177686738025, 0.006160257263074288,
                0.006191725878574686)),
            "pols_ipt": (1.8742625162296187, 0.013169488497974552, (
                0.0, 0.0025504271855695424, 0.006266440863341893, 0.009881699525492397,
                0.013169488497974552)),
            "crd": (40792154.794759735, 249374.18683180984, (
                249374.18683180984, 199733.34214487718, 142064.55342388633,
                75903.61624498136, 0.0)),
            "premiums": (3419.0622651054255, 28.125, (
                28.125, 15.330691815260614, 9.564581585999388, 5.887612270197795,
                3.5483831648040804)),
            "claims_death": (1015.9129164899956, 5.601896027993426, (
                4.739100103291321, 4.571729085118382, 3.7597083110178016,
                2.2772261768251645, 0.0)),
            "claims_ptia": (73.99718761396902, 0.4738028489663562, (
                0.4738028489663562, 0.3266098747975283, 0.27053613594725134,
                0.15570294001411586, 0.0)),
            "claims_itt": (901.3889918221221, 3.3745535576123906, (
                0.0, 3.0194183853832732, 3.0658406405785565, 3.166281789466184,
                3.183068492001534)),
            "claims_ipt": (1019.2384247306261, 7.1456876114108665, (
                0.0, 1.3956843119137434, 3.4091040910301933, 5.367188200469868,
                7.1456876114108665)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (463.7223191883353, 2.522491365740514, (
                2.5, 1.735400623262083, 1.4066502379178767, 1.2375699825772615,
                1.1771729339865347)),
            "liability_cf": (55.19757473962227, 20.41209704774232, (
                -20.41209704774232, -4.281849534785604, 2.347257830492291,
                6.316356819154799, 7.957545872594855)),
            "net_cf": (-55.19757473962227, 20.41209704774232, (
                20.41209704774232, 4.281849534785604, -2.347257830492291,
                -6.316356819154799, -7.957545872594855)),
        },
        "result_pols": {
            "pols_if": (125.19541158707622, 1.0, (
                1.0, 0.5535132179717539, 0.3523046705786606, 0.22537928195115495,
                0.14552594912513878)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (121.5666583148596, 1.0, (
                1.0, 0.5450912645425996, 0.34007401194664494, 0.20933732516258827,
                0.12616473474858952)),
            "pols_itt": (1.7544907559870229, 0.006560161719051634, (
                0.0, 0.005871526243584768, 0.0059642177686738025, 0.006160257263074288,
                0.006191725878574686)),
            "pols_ipt": (1.8742625162296187, 0.013169488497974552, (
                0.0, 0.0025504271855695424, 0.006266440863341893, 0.009881699525492397,
                0.013169488497974552)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.01140332766499572, 4.47396726093938e-05, (
                3.8007944314522035e-05, 3.2716273646870805e-05, 3.811177189038523e-05,
                4.107441277447783e-05, 4.1456874453388075e-05)),
            "pols_ptia": (0.0011393552207834543, 4.465228600110089e-06, (
                3.799934989148753e-06, 3.270459216174542e-06, 3.8086366996844997e-06,
                4.102648799013202e-06, 4.1375899885680894e-06)),
            "pols_lapse": (0.8379800889141905, 0.010127145125641281, (
                0.00339591121713531, 0.003286306182983279, 0.002050158232252392,
                0.0012618868367224726, 0.0007604111498082)),
            "pols_itt_inception": (0.11842148774191177, 0.0004601621926608075, (
                0.0004571786709723058, 0.0003770665364359645, 0.00038910569515804804,
                0.00039350075289770476, 0.00038450250552898483)),
            "pols_itt_recovery": (0.08085557809629729, 0.00029415921001505656, (
                0.0, 0.0002640462079618911, 0.00027106265875612753, 0.00028074607857138617,
                0.00028080562762263525)),
            "pols_itt_to_ipt": (0.007078757118825393, 2.79494241286548e-05, (
                0.0, 2.47476823312844e-05, 2.4678554944553838e-05, 2.5352904945240942e-05,
                2.5684873933978e-05)),
            "pols_itt_death": (0.00370183321307162, 1.4146052656915383e-05, (
                0.0, 1.2602520948521021e-05, 1.2708379232644226e-05, 1.3099372820071545e-05,
                1.3208879624128955e-05)),
            "pols_cap_to_ipt": (0.007211446665698014, 3.190172023046874e-05, (
                0.0, 2.8347152186428588e-05, 2.6652696984014172e-05, 2.6775150904617995e-05,
                2.637005691992446e-05)),
            "pols_cap_return": (0.01339268666486774, 5.924605185658481e-05, (
                0.0, 5.2644711203367384e-05, 4.9497865827454896e-05, 4.9725280251433424e-05,
                4.897296285128829e-05)),
            "pols_ipt_death": (0.0010816897989569146, 1.3029443261951177e-05, (
                0.0, 4.5953200770746634e-07, 2.1094251914751157e-06, 5.829315429658591e-06,
                1.3029443261951177e-05)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.14469370518800248, 0.14469370518800248, (
                0.0, 0.0, 0.0, 0.0, 0.14469370518800248)),
            "prem_pp": (8437.5, 28.125, (
                28.125, 28.125, 28.125, 28.125, 28.125)),
            "benefit_deces_pp": (20396077.397379868, 124687.09341590492, (
                124687.09341590492, 99866.67107243859, 71032.27671194317, 37951.80812249068,
                0.0)),
        },
    },
    7: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (98.28814827889005, 1.0, (
                1.0, 0.6875432120797847, 0.49585313299288686, 0.3720499888122294,
                0.2777703965757891)),
            "pols_healthy": (97.10967919827652, 1.0, (
                1.0, 0.682181064508231, 0.4890990932607113, 0.36375465177901084,
                0.2681016135204584)),
            "pols_itt": (0.7501858558813902, 0.004797335605787917, (
                0.0, 0.004722210204066231, 0.004374513366723562, 0.004385541892187202,
                0.004386307816731086)),
            "pols_ipt": (0.4282832247321407, 0.005282475238599593, (
                0.0, 0.0006399373674875004, 0.002379526365451944, 0.00390979514103137,
                0.005282475238599593)),
            "crd": (8878648.61975773, 89637.26176231014, (
                89637.26176231014, 72387.51273598758, 51853.22431916078, 27912.426266917475,
                0.0)),
            "premiums": (2951.291736926328, 30.241553583707795, (
                30.0, 23.02412644471471, 16.78914423306611, 9.429304632684492,
                2.3728155740947634)),
            "claims_death": (1514.697020559232, 15.562923335262298, (
                14.953255732896395, 11.975267395580703, 8.9038190801407, 5.095514014164428,
                0.0)),
            "claims_ptia": (142.47866619362833, 1.5188338912133552, (
                1.4938420822410632, 1.1191970238565014, 0.8283489724025311,
                0.46695340747769865, 0.0)),
            "claims_itt": (476.353635270863, 3.050607820802067, (
                0.0, 3.003270354218407, 2.7800927911429754, 2.7877138729170383,
                2.788318882666049)),
            "claims_ipt": (288.66293128583305, 3.5464319694285322, (
                0.0, 0.44208095960576793, 1.6053652613786087, 2.6290755334902856,
                3.5464319694285322)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (299.90747422269254, 2.5, (
                2.5, 1.9312101769635737, 1.5639438137909745, 1.3420825042789204,
                1.1500283310996973)),
            "liability_cf": (-229.19200939407946, 11.052902184862543, (
                -11.052902184862543, -4.553100534489758, -1.1075743142103214,
                2.8920346996438795, 5.111963609099515)),
            "net_cf": (229.19200939407946, 11.052902184862543, (
                11.052902184862543, 4.553100534489758, 1.1075743142103214,
                -2.8920346996438795, -5.111963609099515)),
        },
        "result_pols": {
            "pols_if": (98.28814827889005, 1.0, (
                1.0, 0.6875432120797847, 0.49585313299288686, 0.3720499888122294,
                0.2777703965757891)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (97.10967919827652, 1.0, (
                1.0, 0.682181064508231, 0.4890990932607113, 0.36375465177901084,
                0.2681016135204584)),
            "pols_itt": (0.7501858558813902, 0.004797335605787917, (
                0.0, 0.004722210204066231, 0.004374513366723562, 0.004385541892187202,
                0.004386307816731086)),
            "pols_ipt": (0.4282832247321407, 0.005282475238599593, (
                0.0, 0.0006399373674875004, 0.002379526365451944, 0.00390979514103137,
                0.005282475238599593)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.02903238477064495, 0.00017849345568653953, (
                0.00016681963994558124, 0.00015482081282032563, 0.00016006014913874783,
                0.00016775197648820385, 0.0001586955797740033)),
            "pols_ptia": (0.002897242015085175, 1.7829511513341407e-05, (
                1.6665414057406875e-05, 1.5461189113355055e-05, 1.5974878771356173e-05,
                1.6729230308120646e-05, 1.5813764381259114e-05)),
            "pols_lapse": (0.6899690035890768, 0.010119797022632165, (
                0.0033954300739129587, 0.005961872927578332, 0.002947867738718457,
                0.0021920765620341833, 0.001615415050344205)),
            "pols_itt_inception": (0.05214437688283782, 0.00033847376436520063, (
                0.00032441715739376064, 0.00028629655647885346, 0.0002852143308050574,
                0.00029099003491944394, 0.0002712661202516207)),
            "pols_itt_recovery": (0.03491945892947346, 0.00021594540833686358, (
                0.0, 0.00021104805920232824, 0.00019925473405443976, 0.00019864884378244355,
                0.0001984775404237944)),
            "pols_itt_to_ipt": (0.0029719097918659357, 2.0253200624708572e-05, (
                0.0, 2.0087218385125013e-05, 1.8034101466067743e-05, 1.8240308118833668e-05,
                1.8267589716693253e-05)),
            "pols_itt_death": (0.0015716299969950466, 1.0303878542508627e-05, (
                0.0, 1.0175172728606029e-05, 9.307216420660694e-06, 9.364719767118112e-06,
                9.371987419651685e-06)),
            "pols_cap_to_ipt": (0.002906467322865994, 2.346541177947559e-05, (
                0.0, 2.180944329366486e-05, 1.9697095863870053e-05, 2.0205535095844974e-05,
                1.899485208771396e-05)),
            "pols_cap_return": (0.005397725028179704, 4.357862187616896e-05, (
                0.0, 4.0503251831091884e-05, 3.658032089004439e-05, 3.752456517799781e-05,
                3.527615387718307e-05)),
            "pols_ipt_death": (0.0005680816921900161, 9.442257862086635e-06, (
                0.0, 4.3679343405413313e-07, 2.344600225727122e-06, 5.436907843357275e-06,
                9.442257862086635e-06)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.2759616579360079, 0.2759616579360079, (
                0.0, 0.0, 0.0, 0.0, 0.2759616579360079)),
            "prem_pp": (5177.56533059992, 34.55548194340207, (
                30.0, 33.750755690224686, 34.32667217012557, 25.922155459919747,
                8.85043377000675)),
            "benefit_deces_pp": (8878648.61975773, 89637.26176231014, (
                89637.26176231014, 72387.51273598758, 51853.22431916078, 27912.426266917475,
                0.0)),
        },
    },
    8: {"rows": 264, "months": (0, 65, 131, 197, 263),
        "result_cf": {
            "pols_if": (109.90933696760791, 1.0, (
                1.0, 0.5640510418738994, 0.3541463110755428, 0.21273094637646406,
                0.11857222755437449)),
            "pols_healthy": (108.26640428693912, 1.0, (
                1.0, 0.5396827160506763, 0.3541463110755428, 0.21273094637646406,
                0.11857222755437449)),
            "pols_itt": (1.376625559225003, 0.020438771756817728, (
                0.0, 0.018129496483865845, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.26630712144379853, 0.008758410342011795, (
                0.0, 0.006238829339357224, 0.0, 0.0, 0.0)),
            "crd": (17846278.145449743, 119701.29229380169, (
                119701.29229380169, 98234.05183476346, 71710.04263158464, 39387.85483303302,
                0.0)),
            "premiums": (11909.304471563304, 110.0, (
                110.0, 59.365098765574395, 38.95609421830971, 23.400404101411045,
                13.042945030981194)),
            "claims_death": (8768.861528878248, 66.84298243343532, (
                65.63428136853976, 49.49995771406697, 32.1797634948656, 17.73102458217665,
                0.0)),
            "claims_ptia": (428.65052787189376, 6.542049847389232, (
                6.542049847389232, 4.389773404822661, 0.0, 0.0, 0.0)),
            "claims_itt": (858.1179084125672, 12.779021563779889, (
                0.0, 11.332169880120283, 0.0, 0.0, 0.0)),
            "claims_ipt": (178.3856012560692, 5.8014011262837455, (
                0.0, 4.1501040335643955, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (349.10972743456637, 2.6798963935753135, (
                2.5, 2.0967296865046623, 1.0582798109254652, 0.7075141480935256,
                0.43114795001329004)),
            "liability_cf": (-1326.1791777099609, 35.323668784071, (
                -35.323668784071, 12.103635953504572, -5.718050912518649,
                -4.961865371140867, -12.611797080967904)),
            "net_cf": (1326.1791777099609, 35.323668784071, (
                35.323668784071, -12.103635953504572, 5.718050912518649, 4.961865371140867,
                12.611797080967904)),
        },
        "result_pols": {
            "pols_if": (109.90933696760791, 1.0, (
                1.0, 0.5640510418738994, 0.3541463110755428, 0.21273094637646406,
                0.11857222755437449)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (108.26640428693912, 1.0, (
                1.0, 0.5396827160506763, 0.3541463110755428, 0.21273094637646406,
                0.11857222755437449)),
            "pols_itt": (1.376625559225003, 0.020438771756817728, (
                0.0, 0.018129496483865845, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.26630712144379853, 0.008758410342011795, (
                0.0, 0.006238829339357224, 0.0, 0.0, 0.0)),
            "pols_itt_transfer": (0.0171393063950257, 0.0171393063950257, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.008886644108206367, 0.008886644108206367, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.12228135431677686, 0.0005571714725713694, (
                0.0005483172329288077, 0.00044908683821941637, 0.0004487483525869784,
                0.0004501647692503007, 0.00041704808330351594)),
            "pols_ptia": (0.004014863793873736, 5.552125900261639e-05, (
                5.465312631155269e-05, 4.468688120700311e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.7527762615012381, 0.009967644053057485, (
                0.003394005479500208, 0.003250936239164233, 0.00213255156789494,
                0.0012799062288280953, 0.0007123939766395989)),
            "pols_itt_inception": (0.10355629365992944, 0.0014629373030390488, (
                0.0014558515984714054, 0.0011203981486572073, 0.0, 0.0, 0.0)),
            "pols_itt_recovery": (0.06590705667462401, 0.0009181425420337194, (
                0.0, 0.0008095023784767286, 0.0, 0.0, 0.0)),
            "pols_itt_to_ipt": (0.005164140702335985, 8.785182192862485e-05, (
                0.0, 7.726284826828484e-05, 0.0, 0.0, 0.0)),
            "pols_itt_death": (0.0028249412904147917, 4.4241729858309496e-05, (
                0.0, 3.909180750332915e-05, 0.0, 0.0, 0.0)),
            "pols_cap_to_ipt": (0.004382297009135122, 0.00010142123212340808, (
                0.0, 8.866548052149596e-05, 0.0, 0.0, 0.0)),
            "pols_cap_return": (0.008138551588393796, 0.00018835371680061503, (
                0.0, 0.00016466446382563536, 0.0, 0.0, 0.0)),
            "pols_ipt_death": (0.0006597936032647419, 2.3825804811027158e-05, (
                0.0, 1.571951168329686e-05, 0.0, 0.0, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.11744278549443138, 0.11744278549443138, (
                0.0, 0.0, 0.0, 0.0, 0.11744278549443138)),
            "prem_pp": (29040.0, 110.0, (
                110.0, 110.0, 110.0, 110.0, 110.0)),
            "benefit_deces_pp": (17846278.145449743, 119701.29229380169, (
                119701.29229380169, 98234.05183476346, 71710.04263158464, 39387.85483303302,
                0.0)),
        },
    },
    9: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (143.3231321586461, 1.0, (
                1.0, 0.748975073125274, 0.572179009677888, 0.4303593695832978,
                0.29699887941551)),
            "pols_healthy": (73.72698171581189, 0.6145563641570693, (
                0.0, 0.4408396807246664, 0.2905043750229961, 0.18675074535300992,
                0.29699887941551)),
            "pols_itt": (15.32141993179993, 1.0, (
                1.0, 0.008750822626444636, 0.008505280650262369, 0.007712796085227211,
                0.0)),
            "pols_ipt": (54.27473051103429, 0.3137052486670856, (
                0.0, 0.299384569774163, 0.27316935400462955, 0.23589582814506066, 0.0)),
            "crd": (26282738.787951123, 199390.80480429265, (
                199390.80480429265, 160617.53325230666, 114870.19897914304,
                61729.32777601768, 0.0)),
            "premiums": (10321.777440213664, 86.0378909819897, (
                0.0, 61.717555301453295, 40.67061250321945, 26.145104349421388,
                41.579843118171404)),
            "claims_death": (25550.150458694145, 533.599233220321, (
                488.13907764310363, 102.52565008005224, 91.99226994901595,
                60.35476672110993, 0.0)),
            "claims_ptia": (490.3424896162219, 4.127307128284113, (
                0.0, 3.2564246618317707, 2.329620211811546, 1.2194576475773475, 0.0)),
            "claims_itt": (16430.237097962327, 1068.4588044900656, (
                1068.4588044900656, 9.20565844379223, 8.94810414518794, 8.115886428255731,
                0.0)),
            "claims_ipt": (60201.04583754901, 347.58950042712974, (
                5.537542737860102, 331.65462901539934, 302.39533008670736,
                260.84493293574576, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (2061.677309532168, 23.333333333333332, (
                23.333333333333332, 8.905257432983676, 8.569858974968739, 7.896236237556831,
                1.042083696575048)),
            "liability_cf": (94411.6757531402, 1585.4687582043625, (
                1585.4687582043625, 393.83006433260596, 373.5645708644721,
                312.2861756208242, -40.537759421596355)),
            "net_cf": (-94411.6757531402, 1585.4687582043625, (
                -1585.4687582043625, -393.83006433260596, -373.5645708644721,
                -312.2861756208242, 40.537759421596355)),
        },
        "result_pols": {
            "pols_if": (143.3231321586461, 1.0, (
                1.0, 0.748975073125274, 0.572179009677888, 0.4303593695832978,
                0.29699887941551)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (73.72698171581189, 0.6145563641570693, (
                0.0, 0.4408396807246664, 0.2905043750229961, 0.18675074535300992,
                0.29699887941551)),
            "pols_itt": (15.32141993179993, 1.0, (
                1.0, 0.008750822626444636, 0.008505280650262369, 0.007712796085227211,
                0.0)),
            "pols_ipt": (54.27473051103429, 0.3137052486670856, (
                0.0, 0.299384569774163, 0.27316935400462955, 0.23589582814506066, 0.0)),
            "pols_itt_transfer": (0.007046420803976862, 0.007046420803976862, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.20687717263101527, 0.20687717263101527, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.05448929704329578, 0.000527178489153429, (
                0.0, 0.000203301119021617, 0.0002036522714794248, 0.00019880441673519243,
                0.00048447118194800017)),
            "pols_ptia": (0.004224234169605016, 2.2393976288462007e-05, (
                0.0, 2.0274403397270482e-05, 2.028045770369506e-05, 1.97549153945447e-05,
                0.0)),
            "pols_lapse": (0.48209509442086695, 0.005370101208951889, (
                0.0, 0.0026566102371613264, 0.0017501902121609685, 0.0011246600137679748,
                0.0017877767132854579)),
            "pols_itt_inception": (0.10736687940434758, 0.0006061534429680077, (
                0.0, 0.000543849085179699, 0.0005245681538227801, 0.0004700170917992194,
                0.0)),
            "pols_itt_recovery": (0.34440220647447056, 0.029285530376777613, (
                0.029285530376777613, 0.00039622126861589606, 0.0003843536228478706,
                0.0003468397963990838, 0.0)),
            "pols_itt_to_ipt": (0.12012353022772382, 0.008352113270589523, (
                0.004992396973308439, 3.649746325202704e-05, 3.553030573153552e-05,
                3.2489351016455824e-05, 0.0)),
            "pols_itt_death": (0.04413881936136263, 0.0026488150531450657, (
                0.0024481524016226578, 1.8700435731450484e-05, 1.81925182987081e-05,
                1.6552422078940904e-05, 0.0)),
            "pols_cap_to_ipt": (0.20707956588788484, 0.2007888947753932, (
                0.0, 3.938858127764082e-05, 3.7644322265446724e-05, 3.515109172317314e-05,
                0.0)),
            "pols_cap_return": (0.384576336648929, 0.37289366172573024, (
                0.0, 7.315022237276152e-05, 6.99108842072582e-05, 6.528059891446441e-05,
                0.0)),
            "pols_ipt_death": (0.12032592348459341, 0.0009035656903326342, (
                0.0, 0.0004163201029391811, 0.0005789919003865543, 0.0007623756085584465,
                0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.29472663152027656, 0.29472663152027656, (
                0.0, 0.0, 0.0, 0.0, 0.29472663152027656)),
            "prem_pp": (33600.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (26282738.787951123, 199390.80480429265, (
                199390.80480429265, 160617.53325230666, 114870.19897914304,
                61729.32777601768, 0.0)),
        },
    },
    10: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (195.44768991323903, 1.0, (
                1.0, 0.9331480900705492, 0.8381001237797296, 0.7115687948330155,
                0.5182405866875618)),
            "pols_healthy": (13.597912532593798, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.5182405866875618)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (181.84977738064524, 1.0, (
                1.0, 0.9331480900705492, 0.8381001237797296, 0.7115687948330155, 0.0)),
            "crd": (26282738.787951097, 199390.80480429245, (
                199390.80480429245, 160617.5332523065, 114870.19897914292,
                61729.32777601762, 0.0)),
            "premiums": (1903.707754563132, 86.4039670698789, (
                0.0, 0.0, 0.0, 0.0, 72.55368213625867)),
            "claims_death": (40669.2533963553, 229.07403135515497, (
                196.46419251306165, 208.4210082118271, 204.05337902341327,
                141.95711824089057, 0.0)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ipt": (201282.26753804466, 1108.1022810236477, (
                1108.1022810236477, 1033.6040611730095, 927.6462761949523,
                786.7179050991681, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4946.509765846906, 23.771790956443713, (
                23.333333333333332, 23.38398204052225, 22.961628814881102,
                21.31388271171223, 1.818357252234108)),
            "liability_cf": (244994.32294568373, 1327.8998068700425, (
                1327.8998068700425, 1265.4090514253587, 1154.6612840332466,
                949.988906051771, -70.73532488402456)),
            "net_cf": (-244994.32294568373, 1327.8998068700425, (
                -1327.8998068700425, -1265.4090514253587, -1154.6612840332466,
                -949.988906051771, 70.73532488402456)),
        },
        "result_pols": {
            "pols_if": (195.44768991323903, 1.0, (
                1.0, 0.9331480900705492, 0.8381001237797296, 0.7115687948330155,
                0.5182405866875618)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (13.597912532593798, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.5182405866875618)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (181.84977738064524, 1.0, (
                1.0, 0.9331480900705492, 0.8381001237797296, 0.7115687948330155, 0.0)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.6171711933562778, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.021036338276203496, 0.0009198866003993003, (
                0.0, 0.0, 0.0, 0.0, 0.0008453655786851984)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.08185916915120525, 0.003715644608863886, (
                0.0, 0.0, 0.0, 0.0, 0.0031195351800072566)),
            "pols_itt_inception": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_recovery": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_return": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_death": (0.3828288066437224, 0.002705462860141325, (
                0.0009853222304102571, 0.001297623017808575, 0.0017763822195560348,
                0.0022996705675457254, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5142756859288693, 0.5142756859288693, (
                0.0, 0.0, 0.0, 0.0, 0.5142756859288693)),
            "prem_pp": (33600.00000000001, 140.00000000000003, (
                140.00000000000003, 140.00000000000003, 140.00000000000003,
                140.00000000000003, 140.00000000000003)),
            "benefit_deces_pp": (26282738.787951097, 199390.80480429245, (
                199390.80480429245, 160617.5332523065, 114870.19897914292,
                61729.32777601762, 0.0)),
        },
    },
    11: {"rows": 84, "months": (0, 20, 41, 62, 83),
        "result_cf": {
            "pols_if": (60.28924172371538, 1.0, (
                1.0, 0.868400526037511, 0.6919759264637899, 0.5700322210632649,
                0.491764556211667)),
            "pols_healthy": (57.64020163698706, 1.0, (
                1.0, 0.8412533187160868, 0.6557061598352696, 0.5317285003212171,
                0.4511266695672344)),
            "pols_itt": (2.2198171104207636, 0.033443128724930306, (
                0.0, 0.02657347940482124, 0.03259975924687755, 0.02896085468740581,
                0.026816174040630553)),
            "pols_ipt": (0.42922297630755407, 0.013821712603802, (
                0.0, 0.0005737279166028865, 0.0036700073816428045, 0.009342866054641914,
                0.013821712603802)),
            "crd": (1761462.4850737308, 39604.210268627154, (
                39604.210268627154, 31318.1667337272, 21811.093112493778,
                11400.336989051753, 0.0)),
            "premiums": (3400.771896582236, 59.0, (
                59.0, 49.63394580424912, 38.68666343028091, 31.37198151895181,
                26.61647350446683)),
            "claims_death": (1303.9506221998727, 30.358882316306413, (
                30.358882316306413, 23.475812235785412, 15.559422108429008,
                8.158911541588994, 0.0)),
            "claims_ptia": (119.84740629514592, 3.022072966056537, (
                3.022072966056537, 2.1815474232907013, 1.3699783261025247,
                0.701796882800042, 0.0)),
            "claims_itt": (1195.615324945971, 18.069288368703525, (
                0.0, 14.22951521115725, 17.614985936101696, 15.643799706953109,
                14.480783558609188)),
            "claims_ipt": (248.1855779548808, 7.900702797879717, (
                0.0, 0.3636109932208916, 2.163407668473663, 5.369346357752563,
                7.900702797879717)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (216.67224401487334, 2.842001967060547, (
                2.5, 2.7858263607073352, 2.622210651844534, 2.430485043822082,
                2.3105806706855057)),
            "liability_cf": (-316.5007211714916, 23.119044717637053, (
                -23.119044717637053, -6.597633580087539, 0.6433412606705176,
                0.9323580139649827, -1.9244064772924148)),
            "net_cf": (316.5007211714916, 23.119044717637053, (
                23.119044717637053, 6.597633580087539, -0.6433412606705176,
                -0.9323580139649827, 1.9244064772924148)),
        },
        "result_pols": {
            "pols_if": (60.28924172371538, 1.0, (
                1.0, 0.868400526037511, 0.6919759264637899, 0.5700322210632649,
                0.491764556211667)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (57.64020163698706, 1.0, (
                1.0, 0.8412533187160868, 0.6557061598352696, 0.5317285003212171,
                0.4511266695672344)),
            "pols_itt": (2.2198171104207636, 0.033443128724930306, (
                0.0, 0.02657347940482124, 0.03259975924687755, 0.02896085468740581,
                0.026816174040630553)),
            "pols_ipt": (0.42922297630755407, 0.013821712603802, (
                0.0, 0.0005737279166028865, 0.0036700073816428045, 0.009342866054641914,
                0.013821712603802)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.05496563726820626, 0.0007745024349320458, (
                0.0007665569420621798, 0.0007000331524575326, 0.0006317217235578558,
                0.0006198779661525956, 0.0005716347832666361)),
            "pols_ptia": (0.005464574616725602, 7.706771911100425e-05, (
                7.630686095135952e-05, 6.965757101424926e-05, 6.281108053762684e-05,
                6.155931034968603e-05, 5.673411732718004e-05)),
            "pols_lapse": (0.4452066513773915, 0.009853380781615195, (
                0.003393190788603083, 0.008905967108449117, 0.005725856814309435,
                0.0032018463407084957, 0.002716193037985834)),
            "pols_itt_inception": (0.1661360345579524, 0.0024390204364904307, (
                0.0024390204364904307, 0.0021793837622372417, 0.001924826203971141,
                0.0017925904367209727, 0.0016176525688282731)),
            "pols_itt_recovery": (0.10609892999847471, 0.0015046849958112603, (
                0.0, 0.0014562248991116882, 0.0014357142709936746, 0.0012859535086047705,
                0.001200601670963064)),
            "pols_itt_to_ipt": (0.008354522050032512, 0.00014489747199667705, (
                0.0, 6.661461800022484e-05, 0.0001420147898285607, 0.00012465855754181,
                0.00011381980344303841)),
            "pols_itt_death": (0.004560863526448837, 7.262302769359851e-05, (
                0.0, 4.811215057871618e-05, 7.092834449579891e-05, 6.26908471464073e-05,
                5.772392527498514e-05)),
            "pols_cap_to_ipt": (0.00714661039176372, 0.00016909026608943436, (
                0.0, 0.0, 0.00016376643489602664, 0.00014940916220356073,
                0.0001255971711372215)),
            "pols_cap_return": (0.013272276441846911, 0.00031402477988037815, (
                0.0, 0.0, 0.00030413766480690663, 0.00027747415837804136,
                0.00023325188925483992)),
            "pols_ipt_death": (0.0014932955797434997, 5.3292716329537805e-05, (
                0.0, 1.4455793222582084e-06, 1.0721885758064005e-05, 3.3104025970955394e-05,
                5.3292716329537805e-05)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.48830897763148273, 0.48830897763148273, (
                0.0, 0.0, 0.0, 0.0, 0.48830897763148273)),
            "prem_pp": (4956.0, 59.0, (
                59.0, 59.0, 59.0, 59.0, 59.0)),
            "benefit_deces_pp": (1761462.4850737308, 39604.210268627154, (
                39604.210268627154, 31318.1667337272, 21811.093112493778,
                11400.336989051753, 0.0)),
        },
    },
    12: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (114.10758460771379, 1.0, (
                1.0, 0.6061365022627748, 0.41897293850598294, 0.29030990993895583,
                0.20118672848848568)),
            "pols_healthy": (111.96749652472604, 1.0, (
                1.0, 0.5995799552410477, 0.4099013782597639, 0.27866599148741494,
                0.1872446205550344)),
            "pols_itt": (1.1763803273872315, 0.005451395200787465, (
                0.0, 0.005120663036718342, 0.0050742449140509125, 0.005195282057759862,
                0.005218973476334597)),
            "pols_ipt": (0.9637077556005194, 0.008723134457116664, (
                0.0, 0.0014358839850087848, 0.0039973153321681545, 0.00644863639378101,
                0.008723134457116664)),
            "crd": (23654464.909155954, 179451.72432386296, (
                179451.72432386296, 144555.77992707564, 103383.17908122849,
                55556.39499841578, 0.0)),
            "premiums": (3828.47673987503, 29.833562109069398, (
                29.25, 21.19970241856008, 16.544694440023463, 10.115885064080718,
                1.8621837165303825)),
            "claims_death": (1292.397086183987, 9.044185900152778, (
                8.077993679153195, 7.221216674013353, 5.684596561006738, 3.346781571229298,
                0.0)),
            "claims_ptia": (109.30627217614625, 0.8425033274714697, (
                0.8075109397036458, 0.5980171741573174, 0.47035228868551954,
                0.2693529902300558, 0.0)),
            "claims_itt": (667.7062506437486, 3.0978321418532855, (
                0.0, 2.910134185232874, 2.8822941619970894, 2.951114320005985,
                2.9647607280096375)),
            "claims_ipt": (579.642501689008, 5.232278130101075, (
                0.0, 0.8728155938877767, 2.40578239368112, 3.872719477986932,
                5.232278130101075)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (379.24683005445945, 2.5060618442437184, (
                2.5, 1.7741254495478158, 1.451767741635727, 1.243094438244232,
                1.1135634759087811)),
            "liability_cf": (-800.1777991276806, 17.864495381143158, (
                -17.864495381143158, -7.8233933417209425, -3.649901293017269,
                1.5671777336157842, 7.448418617489112)),
            "net_cf": (800.1777991276806, 17.864495381143158, (
                17.864495381143158, 7.8233933417209425, 3.649901293017269,
                -1.5671777336157842, -7.448418617489112)),
        },
        "result_pols": {
            "pols_if": (114.10758460771379, 1.0, (
                1.0, 0.6061365022627748, 0.41897293850598294, 0.29030990993895583,
                0.20118672848848568)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (111.96749652472604, 1.0, (
                1.0, 0.5995799552410477, 0.4099013782597639, 0.27866599148741494,
                0.1872446205550344)),
            "pols_itt": (1.1763803273872315, 0.005451395200787465, (
                0.0, 0.005120663036718342, 0.0050742449140509125, 0.005195282057759862,
                0.005218973476334597)),
            "pols_ipt": (0.9637077556005194, 0.008723134457116664, (
                0.0, 0.0014358839850087848, 0.0039973153321681545, 0.00644863639378101,
                0.008723134457116664)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.015255682799846664, 7.178166801902737e-05, (
                6.0019809112743516e-05, 5.518928723115268e-05, 6.0714841725642225e-05,
                6.473315110379238e-05, 6.641400313109035e-05)),
            "pols_ptia": (0.001523936772491146, 7.164146233266583e-06, (
                5.999837878375964e-06, 5.515906957245158e-06, 6.066135617877286e-06,
                6.464374089013192e-06, 6.627398965510397e-06)),
            "pols_lapse": (0.7800996600871135, 0.010131634927302497, (
                0.0033958289926842035, 0.005240764043761188, 0.002471019043172764,
                0.0016797338384173857, 0.0011285151119365161)),
            "pols_itt_inception": (0.08032687912398595, 0.00038415340835203034, (
                0.0003678039244913711, 0.00030732219979106743, 0.0003164442273291146,
                0.00032335939985668715, 0.00032343311340079893)),
            "pols_itt_recovery": (0.054426568948389625, 0.00024543390583937885, (
                0.0, 0.00022932346825223964, 0.00023027638272029162, 0.0002356290223430302,
                0.00023631404160290954)),
            "pols_itt_to_ipt": (0.00471260220023131, 2.3002476357997364e-05, (
                0.0, 2.1718272275161667e-05, 2.1027003268887738e-05, 2.1550522439574067e-05,
                2.1710494065919884e-05)),
            "pols_itt_death": (0.002475187604383615, 1.1706037090932804e-05, (
                0.0, 1.101985172492969e-05, 1.0820269215246553e-05, 1.1082868754895317e-05,
                1.1145997317624678e-05)),
            "pols_cap_to_ipt": (0.004726273741065612, 2.663225000725113e-05, (
                0.0, 2.3625658006607855e-05, 2.1621728512978145e-05, 2.220152451153019e-05,
                2.2524231084253353e-05)),
            "pols_cap_return": (0.008777365519121852, 4.9459892870609244e-05, (
                0.0, 4.387622201227174e-05, 4.0154638666959415e-05, 4.1231402664270354e-05,
                4.183071487075623e-05)),
            "pols_ipt_death": (0.000680825283371042, 9.318524340956302e-06, (
                0.0, 3.9690684534926754e-07, 1.7791568994057219e-06, 4.505524194575256e-06,
                9.318524340956302e-06)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.19996470745279396, 0.19996470745279396, (
                0.0, 0.0, 0.0, 0.0, 0.19996470745279396)),
            "prem_pp": (8011.240664841983, 40.46639972902647, (
                29.25, 35.35759031510187, 40.36262212697101, 36.30111091090055,
                9.945192075534447)),
            "benefit_deces_pp": (17740848.681866966, 134588.79324289723, (
                134588.79324289723, 108416.83494530673, 77537.38431092136,
                41667.296248811836, 0.0)),
        },
    },
    13: {"rows": 222, "months": (0, 55, 110, 165, 221),
        "result_cf": {
            "pols_if": (92.95423904995053, 0.8951215869315605, (
                0.8951215869315605, 0.5431888425863554, 0.3786647174277472,
                0.2610677039331895, 0.17386259294961756)),
            "pols_healthy": (89.19510976247761, 0.8854285780388682, (
                0.8854285780388682, 0.5267882113803803, 0.3580732350205083,
                0.2381263094128052, 0.17386259294961756)),
            "pols_itt": (2.1888787345107046, 0.01293173652673984, (
                0.009522157890327392, 0.011622736738357915, 0.011120414702009097,
                0.010085723829750412, 0.0)),
            "pols_ipt": (1.570250552962201, 0.013957673992691296, (
                0.00017085100236488107, 0.004777894467617163, 0.00947106770522982,
                0.012855670690633947, 0.0)),
            "crd": (22788401.81086413, 188161.13372426858, (
                188161.13372426858, 150547.80246073302, 107397.60673921421,
                57895.49330608563, 0.0)),
            "premiums": (12487.31536674687, 123.96000092544155, (
                123.96000092544155, 73.75034959325325, 50.13025290287116,
                33.337683317792724, 24.340763012946457)),
            "claims_death": (7313.1777604066965, 62.90220780681458, (
                62.736102772279686, 48.420855117864626, 34.39171509278114,
                19.961795704812335, 0.0)),
            "claims_ptia": (631.9109222615464, 5.941224420657747, (
                5.941224420657747, 4.334364972338324, 2.934472553090794, 1.5960847452399511,
                0.0)),
            "claims_itt": (2302.316768432383, 13.612424215050593, (
                9.92074227059099, 12.228251896299536, 11.699262892422587,
                10.612627410225638, 0.0)),
            "claims_ipt": (1746.7725423146662, 15.460970600396648, (
                0.21391529298313322, 5.344795517801686, 10.53236743537451,
                14.256000411253547, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (353.4229212762791, 2.4397416525933235, (
                2.4397416525933235, 1.8253708129730801, 1.6152445095631218,
                1.4257252755840732, 0.5992474090993265)),
            "liability_cf": (-139.7144520552962, 42.70827451633666, (
                -42.70827451633666, -1.5967112759759914, 11.042809580360988,
                14.514550229322822, -23.74151560384713)),
            "net_cf": (139.7144520552962, 42.70827451633666, (
                42.70827451633666, 1.5967112759759914, -11.042809580360988,
                -14.514550229322822, 23.74151560384713)),
        },
        "result_pols": {
            "pols_if": (92.95423904995053, 0.8951215869315605, (
                0.8951215869315605, 0.5431888425863554, 0.3786647174277472,
                0.2610677039331895, 0.17386259294961756)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (89.19510976247761, 0.8854285780388682, (
                0.8854285780388682, 0.5267882113803803, 0.3580732350205083,
                0.2381263094128052, 0.17386259294961756)),
            "pols_itt": (2.1888787345107046, 0.01293173652673984, (
                0.009522157890327392, 0.011622736738357915, 0.011120414702009097,
                0.010085723829750412, 0.0)),
            "pols_ipt": (1.570250552962201, 0.013957673992691296, (
                0.00017085100236488107, 0.004777894467617163, 0.00947106770522982,
                0.012855670690633947, 0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.062232218926791726, 0.0003204636640436197, (
                0.0003164240587358225, 0.00028884705440360603, 0.0002744835240716331,
                0.0002776026718091331, 0.0002836085310106611)),
            "pols_ptia": (0.005492443021063912, 3.197256604326835e-05, (
                3.1575194638038375e-05, 2.8790622656008846e-05, 2.732344455511341e-05,
                2.756837629488132e-05, 0.0)),
            "pols_lapse": (0.645756910504921, 0.009378527148490726, (
                0.009378527148490726, 0.0031742532766078843, 0.002157114156982947,
                0.0014338969078377727, 0.0010465611708652207)),
            "pols_itt_inception": (0.13938919749778048, 0.0008638046461068262, (
                0.000858422573159949, 0.0007648990676599466, 0.0006949418738825357,
                0.0006398048852057682, 0.0)),
            "pols_itt_recovery": (0.09954671544906275, 0.0005807912248895782, (
                0.0005390691841020357, 0.0005247859203903741, 0.0005027100181274024,
                0.00045378193083445584, 0.0)),
            "pols_itt_to_ipt": (0.009010312153057202, 5.5134636220943256e-05, (
                2.2189203379814435e-05, 4.8637695175174237e-05, 4.6403119726820224e-05,
                4.244239880230433e-05, 0.0)),
            "pols_itt_death": (0.004657497992549715, 2.7900965381142102e-05, (
                1.6808950541991146e-05, 2.487671735338961e-05, 2.377761373186988e-05,
                2.163673683048597e-05, 0.0)),
            "pols_cap_to_ipt": (0.009250689139740352, 6.375275732967141e-05, (
                0.0, 5.5572992830281146e-05, 5.00029664062402e-05, 4.781180075855712e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517792, 0.0001183979778979612, (
                0.0, 0.00010320698668480785, 9.286265189730325e-05, 8.87933442658918e-05,
                0.0)),
            "pols_ipt_death": (0.0044500932384920625, 5.8193591540257875e-05, (
                1.8389532169413365e-07, 7.907326979859796e-06, 2.196680895411923e-05,
                4.555073934784216e-05, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (31080.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (22788401.81086413, 188161.13372426858, (
                188161.13372426858, 150547.80246073302, 107397.60673921421,
                57895.49330608563, 0.0)),
        },
    },
    14: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (62.32584447420997, 0.5909089228760223, (
                0.5909089228760223, 0.44371204390336016, 0.3290437919965577,
                0.24185409445284833, 0.17386259294961756)),
            "pols_healthy": (59.12851398890439, 0.5755688492701083, (
                0.5755688492701083, 0.42478864466193683, 0.30728746835540655,
                0.21870330557974688, 0.17386259294961756)),
            "pols_itt": (1.6858548801736473, 0.011856178702147602, (
                0.011856178702147602, 0.011369507692742191, 0.010810019477521714,
                0.009838599176034983, 0.0)),
            "pols_ipt": (1.5114756051319402, 0.013957673992691296, (
                0.0034838949037663213, 0.007553891548681134, 0.01094630416362947,
                0.013312189697066466, 0.0)),
            "crd": (15454423.256788395, 159909.88188972918, (
                159909.88188972918, 126957.34319475357, 89294.44624427386,
                47152.85986947652, 0.0)),
            "premiums": (8277.991958446613, 80.57963889781516, (
                80.57963889781516, 59.47041025267116, 43.020245569756916,
                30.618462781164563, 24.340763012946457)),
            "claims_death": (4969.261766290613, 51.38371589662693, (
                51.38371589662693, 39.20394144623314, 29.360794469750665,
                16.483105310211307, 0.0)),
            "claims_ptia": (417.5313542040072, 4.631581126028351, (
                4.631581126028351, 3.4145878696155885, 2.450226598239498,
                1.2969080489775062, 0.0)),
            "claims_itt": (1773.8019312364754, 12.477487497637869, (
                12.477487497637869, 11.961557326682605, 11.37410902120623,
                10.352927775280271, 0.0)),
            "claims_ipt": (1679.5134805725165, 15.460970600396648, (
                3.914253096468287, 8.415307425108717, 12.158854908076925, 14.75483851827353,
                0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (247.3085727441561, 1.7968571739799293, (
                1.7968571739799293, 1.5861777316442065, 1.4455715288123918,
                1.3226120127824796, 0.5579754010219766)),
            "liability_cf": (809.4251466011551, 23.78278761192448, (
                -6.3757441070737855, 5.111161546613104, 13.769310956328795,
                13.59192888436053, -23.78278761192448)),
            "net_cf": (-809.4251466011551, 23.78278761192448, (
                6.3757441070737855, -5.111161546613104, -13.769310956328795,
                -13.59192888436053, 23.78278761192448)),
        },
        "result_pols": {
            "pols_if": (62.32584447420997, 0.5909089228760223, (
                0.5909089228760223, 0.44371204390336016, 0.3290437919965577,
                0.24185409445284833, 0.17386259294961756)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (59.12851398890439, 0.5755688492701083, (
                0.5755688492701083, 0.42478864466193683, 0.30728746835540655,
                0.21870330557974688, 0.17386259294961756)),
            "pols_itt": (1.6858548801736473, 0.011856178702147602, (
                0.011856178702147602, 0.011369507692742191, 0.010810019477521714,
                0.009838599176034983, 0.0)),
            "pols_ipt": (1.5114756051319402, 0.013957673992691296, (
                0.0034838949037663213, 0.007553891548681134, 0.01094630416362947,
                0.013312189697066466, 0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.04994799847200949, 0.0003086093094083587, (
                0.00029050809040522023, 0.0002699745148934029, 0.0002758682085351493,
                0.0002771248634107702, 0.0002836085310106611)),
            "pols_ptia": (0.004267026553434621, 2.899056139942615e-05, (
                2.8963695497081297e-05, 2.6895552346094575e-05, 2.7439854339167512e-05,
                2.7504334892251876e-05, 0.0)),
            "pols_lapse": (0.3561771472437068, 0.003468355711699997, (
                0.003468355711699997, 0.0025593916805683277, 0.0018509020738249555,
                0.0013167929011380763, 0.0010465611708652207)),
            "pols_itt_inception": (0.10637264135308251, 0.0007728593084965949, (
                0.0007728593084965949, 0.0007097504156786643, 0.0006795555104341104,
                0.0006248636102549128, 0.0)),
            "pols_itt_recovery": (0.07599385965667613, 0.0005314454338446918, (
                0.0005312038104068169, 0.0005137220041426282, 0.0004871318838176667,
                0.00044232478338414945, 0.0)),
            "pols_itt_to_ipt": (0.007069973312524418, 5.0322755389844646e-05, (
                5.0322755389844646e-05, 4.747193392286047e-05, 4.534467739468586e-05,
                4.143056548431074e-05, 0.0)),
            "pols_itt_death": (0.003611806165171893, 2.5516235004680725e-05, (
                2.5516235004680725e-05, 2.4317057820069907e-05, 2.3162925105238256e-05,
                2.1114457131277105e-05, 0.0)),
            "pols_cap_to_ipt": (0.007800412034337171, 5.988508963445329e-05, (
                5.988508963445329e-05, 5.073823159120633e-05, 4.990091046925514e-05,
                4.679115444331457e-05, 0.0)),
            "pols_cap_return": (0.01448647949234046, 0.0001112151664639847, (
                0.0001112151664639847, 9.422814438366891e-05, 9.267311944290241e-05,
                8.689785825186993e-05, 0.0)),
            "pols_ipt_death": (0.004372521193957539, 5.8193591540257875e-05, (
                5.304883825962074e-06, 1.4504598186968777e-05, 2.9777607604631047e-05,
                5.132813635957163e-05, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (25200.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (15454423.256788395, 159909.88188972918, (
                159909.88188972918, 126957.34319475357, 89294.44624427386,
                47152.85986947652, 0.0)),
        },
    },
    15: {"rows": 210, "months": (0, 52, 104, 156, 209),
        "result_cf": {
            "pols_if": (82.83277841606245, 0.7849975985957645, (
                0.7849975985957645, 0.5123116356859945, 0.3638423644285638,
                0.2556886771065374, 0.17386259294961756)),
            "pols_healthy": (79.2073382356499, 0.7723041338949321, (
                0.7723041338949321, 0.4951360812007503, 0.342901811523274,
                0.23266829192451705, 0.17386259294961756)),
            "pols_itt": (2.059005745692515, 0.01293173652673984, (
                0.012156013488153837, 0.011556135423271007, 0.011028883380884884,
                0.010032349919557633, 0.0)),
            "pols_ipt": (1.566434434720036, 0.013957673992691296, (
                0.0005374512126784542, 0.005619419061973197, 0.009911669524404967,
                0.012988035262462732, 0.0)),
            "crd": (20572981.822015915, 180389.3413478952, (
                180389.3413478952, 143886.03076281853, 102321.76808696442,
                54994.884467436576, 0.0)),
            "premiums": (11272.180712168145, 105.22439635232311, (
                105.22439635232311, 78.40065989968676, 55.13841542414623,
                28.964288798177538, 5.502750021113615)),
            "claims_death": (6581.417185311795, 58.56869054533661, (
                58.56869054533661, 43.95534549321816, 34.16579883687223, 18.631138765983064,
                0.0)),
            "claims_ptia": (563.4807937097569, 5.385921587885734, (
                5.385921587885734, 3.893661718065866, 2.905222181296742, 1.481369172004314,
                0.0)),
            "claims_itt": (2166.4824386719474, 13.612424215050593, (
                12.762673617194137, 12.15712052246908, 11.603317103450216,
                10.556440467027846, 0.0)),
            "claims_ipt": (1742.1330911021785, 15.460970600396648, (
                0.644451972980936, 6.276145509150471, 11.017373913475307,
                14.402032680919614, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (319.5816109637866, 2.2269411777567507, (
                2.2269411777567507, 1.7598064089964152, 1.5523316322687184,
                1.4108428374725368, 0.5886516788794957)),
            "liability_cf": (100.91440759131842, 25.635717451168944, (
                -25.635717451168944, -10.358580247786762, 6.105628243216977,
                17.517535125229838, -4.914098342234119)),
            "net_cf": (-100.91440759131842, 25.635717451168944, (
                25.635717451168944, 10.358580247786762, -6.105628243216977,
                -17.517535125229838, 4.914098342234119)),
        },
        "result_pols": {
            "pols_if": (82.83277841606245, 0.7849975985957645, (
                0.7849975985957645, 0.5123116356859945, 0.3638423644285638,
                0.2556886771065374, 0.17386259294961756)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (79.2073382356499, 0.7723041338949321, (
                0.7723041338949321, 0.4951360812007503, 0.342901811523274,
                0.23266829192451705, 0.17386259294961756)),
            "pols_itt": (2.059005745692515, 0.01293173652673984, (
                0.012156013488153837, 0.011556135423271007, 0.011028883380884884,
                0.010032349919557633, 0.0)),
            "pols_ipt": (1.566434434720036, 0.013957673992691296, (
                0.0005374512126784542, 0.005619419061973197, 0.009911669524404967,
                0.012988035262462732, 0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.01398175905667037, 0.01398175905667037, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.05851761125282498, 0.0003086093094083587, (
                0.00029926122841177023, 0.0002714916459672089, 0.0002853393035885874,
                0.0002712398291595074, 0.0002836085310106611)),
            "pols_ptia": (0.005121804693719056, 3.005446837457959e-05, (
                2.985720524084932e-05, 2.7060734787271818e-05, 2.8393002150114926e-05,
                2.6936490299956144e-05, 0.0)),
            "pols_lapse": (0.539967364252277, 0.008180033337071811, (
                0.008180033337071811, 0.0029835279039367, 0.0020655690693852044,
                0.0014010310123444124, 0.0010465611708652207)),
            "pols_itt_inception": (0.12934441412030998, 0.0008091782944882018, (
                0.0008066538222771403, 0.0007189400193349866, 0.0007118748541982278,
                0.0006251401206900104, 0.0)),
            "pols_itt_recovery": (0.09275158396157307, 0.0005807912248895782, (
                0.0005807912248895782, 0.0005229636287506398, 0.0004981993218091163,
                0.00045141994561634634, 0.0)),
            "pols_itt_to_ipt": (0.008639382770014548, 5.5134636220943256e-05, (
                4.4184866749605156e-05, 4.8168651350080165e-05, 4.6067991814423116e-05,
                4.220288693616097e-05, 0.0)),
            "pols_itt_death": (0.0044126310834379755, 2.7900965381142102e-05, (
                2.4790645193719568e-05, 2.4695553025232972e-05, 2.3592481556510353e-05,
                2.1519919252136398e-05, 0.0)),
            "pols_cap_to_ipt": (0.00925068913974035, 6.375275732967141e-05, (
                0.0, 5.1076171826877064e-05, 5.131937299641521e-05, 4.676606255325319e-05,
                0.0)),
            "pols_cap_return": (0.017179851259517796, 0.0001183979778979612, (
                0.0, 9.485574767848598e-05, 9.530740699334254e-05, 8.685125902747022e-05,
                0.0)),
            "pols_ipt_death": (0.004445764065762981, 5.8193591540257875e-05, (
                6.274567124929201e-07, 9.300034620069697e-06, 2.4973692405234764e-05,
                4.601973892439902e-05, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.17253242324774168, 0.17253242324774168, (
                0.0, 0.0, 0.0, 0.0, 0.17253242324774168)),
            "prem_pp": (27994.2747660405, 164.0250590550777, (
                136.2473561052288, 158.3416415736821, 160.79942879043026,
                124.48747768163537, 31.649993985239934)),
            "benefit_deces_pp": (20572981.822015915, 180389.3413478952, (
                180389.3413478952, 143886.03076281853, 102321.76808696442,
                54994.884467436576, 0.0)),
        },
    },
    16: {"rows": 198, "months": (0, 49, 98, 147, 197),
        "result_cf": {
            "pols_if": (72.072560774484, 0.6946172169861423, (
                0.6946172169861423, 0.47666674871011244, 0.33919189585295273,
                0.23731204814839876, 0.16212206601891535)),
            "pols_healthy": (70.16568202822067, 0.6819269545823144, (
                0.6819269545823144, 0.46516020560607635, 0.3282337448763001,
                0.22735810947341994, 0.16212206601891535)),
            "pols_itt": (1.906878746263334, 0.012690262403827918, (
                0.012690262403827918, 0.011506543104036095, 0.010958150976652627,
                0.009953938674978825, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "crd": (18452116.4339919, 172381.1624694613, (
                172381.1624694613, 137072.8615266231, 97169.31440588052, 52072.466630759925,
                0.0)),
            "premiums": (9823.195483950893, 95.46977364152403, (
                95.46977364152403, 65.12242878485068, 45.95272428268201, 31.830135326278793,
                22.69708924264815)),
            "claims_death": (5558.782987913015, 54.51855442578111, (
                53.82423865217442, 41.10965005366127, 28.81948936699376, 14.91379657664781,
                0.0)),
            "claims_ptia": (501.56231032257944, 4.989629206145571, (
                4.897050209151462, 3.7608833993909254, 2.6409118304908348,
                1.3706368589551245, 0.0)),
            "claims_itt": (2006.4569080307913, 13.359675188862944, (
                13.359675188862944, 12.104646037719156, 11.52932890512111,
                10.474078330281984, 0.0)),
            "claims_ipt": (1817.9278406193278, 19.873774905825375, (
                19.873774905825375, 13.614077252193754, 9.236453224506791,
                4.563289016416659, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (245.4339266180529, 2.0009235092117708, (
                2.0009235092117708, 1.5372625062403167, 1.2413815762008422,
                0.991786353719571, 0.5391959062859962)),
            "liability_cf": (306.96848955287226, 22.157893336362154, (
                -1.5141111762980586, 7.004090464354732, 7.514840620631325,
                0.48345180974235547, -22.157893336362154)),
            "net_cf": (-306.96848955287226, 22.157893336362154, (
                1.5141111762980586, -7.004090464354732, -7.514840620631325,
                -0.48345180974235547, 22.157893336362154)),
        },
        "result_pols": {
            "pols_if": (72.072560774484, 0.6946172169861423, (
                0.6946172169861423, 0.47666674871011244, 0.33919189585295273,
                0.23731204814839876, 0.16212206601891535)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (70.16568202822067, 0.6819269545823144, (
                0.6819269545823144, 0.46516020560607635, 0.3282337448763001,
                0.22735810947341994, 0.16212206601891535)),
            "pols_itt": (1.906878746263334, 0.012690262403827918, (
                0.012690262403827918, 0.011506543104036095, 0.010958150976652627,
                0.009953938674978825, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_transfer": (0.009266289394180036, 0.009266289394180036, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.05452942149500957, 0.0002973113449561404, (
                0.0002847894642670952, 0.0002753391430477828, 0.00027313354735928724,
                0.0002650493295047084, 0.000264457122190522)),
            "pols_ptia": (0.004771482962764643, 2.964966533993791e-05, (
                2.840826769583372e-05, 2.7437111602579803e-05, 2.7178454912830085e-05,
                2.6321719473635814e-05, 0.0)),
            "pols_lapse": (0.45344956365545985, 0.00595840228375502, (
                0.00595840228375502, 0.0028027686483875647, 0.0019772116919800587,
                0.001369055317531611, 0.0009758893868850348)),
            "pols_itt_inception": (0.11989619327870146, 0.000793164761975135, (
                0.000764856437218566, 0.0007262812313185228, 0.0006814234904119047,
                0.0006108725637706438, 0.0)),
            "pols_itt_recovery": (0.08584345450620862, 0.0005638403512823759, (
                0.0005638403512823759, 0.0005211146579687431, 0.00049452460620835,
                0.000447743553866371, 0.0)),
            "pols_itt_to_ipt": (0.008015780934646999, 5.44955910865152e-05, (
                5.44955910865152e-05, 4.7857675685317084e-05, 4.585029415356692e-05,
                4.188659387698104e-05, 0.0)),
            "pols_itt_death": (0.004089111741227959, 2.7450213671669245e-05, (
                2.7450213671669245e-05, 2.45717918798922e-05, 2.3456889068137565e-05,
                2.1355320430542107e-05, 0.0)),
            "pols_cap_to_ipt": (0.00888013668719301, 6.375275732967141e-05, (
                6.079412283072429e-05, 5.146232902290553e-05, 4.920495328726319e-05,
                4.574683913809839e-05, 0.0)),
            "pols_cap_return": (0.016491682419072735, 0.0001183979778979612, (
                0.00011290337097134513, 9.557289675682456e-05, 9.138062753348879e-05,
                8.495841554218273e-05, 0.0)),
            "pols_ipt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_capital": (0.016895917621840006, 0.00011672787268919623, (
                0.0001152897139172395, 9.932000470822261e-05, 9.505524744083012e-05,
                8.763343301507943e-05, 0.0)),
            "pols_maturity": (0.1608817195098398, 0.1608817195098398, (
                0.0, 0.0, 0.0, 0.0, 0.1608817195098398)),
            "prem_pp": (27720.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (18452116.4339919, 172381.1624694613, (
                172381.1624694613, 137072.8615266231, 97169.31440588052, 52072.466630759925,
                0.0)),
        },
    },
    17: {"rows": 224, "months": (0, 55, 111, 167, 223),
        "result_cf": {
            "pols_if": (128.68871599159388, 0.9469151393653082, (
                0.9469151393653082, 0.7154425864319806, 0.5553914532284812,
                0.4243225136301365, 0.29876728921116896)),
            "pols_healthy": (72.31070257362603, 0.6227643500115756, (
                0.23845227144801334, 0.41164126905187637, 0.27793402739460193,
                0.18351005929475384, 0.29876728921116896)),
            "pols_itt": (2.7804314497873706, 0.6078306418167779, (
                0.6078306418167779, 0.008857617432590477, 0.008583551666594554,
                0.007772479162902364, 0.0)),
            "pols_ipt": (53.59758196818045, 0.3137059218690734, (
                0.10063222610051695, 0.2949436999475137, 0.2688738741672847,
                0.23303997517248032, 0.0)),
            "crd": (23166634.08737585, 189433.94342440556, (
                189433.94342440556, 152007.97591073517, 108236.21140640629,
                57895.493306085766, 0.0)),
            "premiums": (10123.498360307643, 87.18700900162058, (
                33.383318002721865, 57.629777667262694, 38.91076383524427,
                25.691408301265536, 41.82742048956366)),
            "claims_death": (18149.456635719725, 417.8322437131195, (
                417.8322437131195, 102.71842381627265, 92.54406244944786, 61.15635004427299,
                0.0)),
            "claims_ptia": (481.5954154266923, 4.182527746502198, (
                1.6108376248910492, 3.1487775210187343, 2.295503139697315,
                1.2300094305441989, 0.0)),
            "claims_itt": (2956.0153848900404, 655.7816822526809, (
                655.7816822526809, 9.316734389690163, 9.030300347057821, 8.178533023712511,
                0.0)),
            "claims_ipt": (59338.38715532633, 347.59037610678484, (
                118.53310865632976, 326.69259282330376, 297.58162146167604,
                257.6072191951266, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (1708.325986951705, 17.12693093002358, (
                17.12693093002358, 8.718253448343443, 8.417419870321094, 7.6641269439243125,
                1.0297529845037088)),
            "liability_cf": (72510.28221800685, 1177.5014851743229, (
                1177.5014851743229, 392.965004331366, 370.95814343295586,
                310.14483033631507, -40.79766750505995)),
            "net_cf": (-72510.28221800685, 1177.5014851743229, (
                -1177.5014851743229, -392.965004331366, -370.95814343295586,
                -310.14483033631507, 40.79766750505995)),
        },
        "result_pols": {
            "pols_if": (128.68871599159388, 0.9469151393653082, (
                0.9469151393653082, 0.7154425864319806, 0.5553914532284812,
                0.4243225136301365, 0.29876728921116896)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (72.31070257362603, 0.6227643500115756, (
                0.23845227144801334, 0.41164126905187637, 0.27793402739460193,
                0.18351005929475384, 0.29876728921116896)),
            "pols_itt": (2.7804314497873706, 0.6078306418167779, (
                0.6078306418167779, 0.008857617432590477, 0.008583551666594554,
                0.007772479162902364, 0.0)),
            "pols_ipt": (53.59758196818045, 0.3137059218690734, (
                0.10063222610051695, 0.2949436999475137, 0.2688738741672847,
                0.23303997517248032, 0.0)),
            "pols_itt_transfer": (0.00714098883219575, 0.00714098883219575, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.20701276471482014, 0.20701276471482014, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.05433650011651516, 0.0005303174491593195, (
                8.521527022933328e-05, 0.00020776857391759587, 0.00021305225813463217,
                0.00021393218955812138, 0.000487355851363445)),
            "pols_ptia": (0.004201679486603967, 2.269359276394444e-05, (
                8.50342655477613e-06, 2.071455462881642e-05, 2.120827318205124e-05,
                2.1245339840897506e-05, 0.0)),
            "pols_lapse": (0.4649376527433884, 0.005441824027770635, (
                0.002083637735875802, 0.00248053442867527, 0.0016743374443103636,
                0.0011050207229463063, 0.0017984216081700674)),
            "pols_itt_inception": (0.10664194890988102, 0.0006142633719883929, (
                0.00023161270450546177, 0.0005527414955683154, 0.0005394091904195586,
                0.0004930603120281256, 0.0)),
            "pols_itt_recovery": (0.08925219867611253, 0.008255354869518007, (
                0.008255354869518007, 0.00040259710386021024, 0.0003880787188381787,
                0.00034970326983068865, 0.0)),
            "pols_itt_to_ipt": (0.01886770219674233, 0.006340155354803792, (
                0.006340155354803792, 3.660790754540185e-05, 3.581234354018043e-05,
                3.270788154539524e-05, 0.0)),
            "pols_itt_death": (0.007302363580251849, 0.002012157682812348, (
                0.002012157682812348, 1.8867935469168644e-05, 1.8352039229988564e-05,
                1.6674171235349617e-05, 0.0)),
            "pols_cap_to_ipt": (0.20716826810447475, 0.2007888947753932, (
                0.0, 3.8286387732500274e-05, 3.880270321345136e-05, 3.684576650459667e-05,
                0.0)),
            "pols_cap_return": (0.38474106933688174, 0.37289366172573024, (
                0.0, 7.110329150321481e-05, 7.206216311069539e-05, 6.842785207996525e-05,
                0.0)),
            "pols_ipt_death": (0.11965543168691423, 0.0009041156353022228, (
                0.0001083154054433296, 0.0004491071363058325, 0.00062361512032326,
                0.0008257167923913115, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.29648151175163545, 0.29648151175163545, (
                0.0, 0.0, 0.0, 0.0, 0.29648151175163545)),
            "prem_pp": (31360.0, 140.0, (
                140.0, 140.0, 140.0, 140.0, 140.0)),
            "benefit_deces_pp": (23166634.08737585, 189433.94342440556, (
                189433.94342440556, 152007.97591073517, 108236.21140640629,
                57895.493306085766, 0.0)),
        },
    },
    18: {"rows": 228, "months": (0, 56, 113, 170, 227),
        "result_cf": {
            "pols_if": (183.51250806404482, 0.9882399999999999, (
                0.9882399999999999, 0.9205594413092529, 0.8266699505292554,
                0.7042518059565247, 0.5182405866875618)),
            "pols_healthy": (13.597912532593796, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.5182405866875618)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (169.91459553145103, 0.9882399999999999, (
                0.9882399999999999, 0.9205594413092529, 0.8266699505292554,
                0.7042518059565247, 0.0)),
            "crd": (23930694.322413735, 191960.57361964192, (
                191960.57361964192, 154184.60945283825, 109907.15210558249,
                58857.544640193046, 0.0)),
            "premiums": (1903.707754563132, 86.4039670698789, (
                0.0, 0.0, 0.0, 0.0, 72.55368213625867)),
            "claims_death": (38364.16438761949, 229.07403135515497, (
                204.18677850631101, 216.12434676170378, 210.72988865875453,
                146.86922442809146, 0.0)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ipt": (188056.8653065205, 1094.9712190052028, (
                1094.9712190052028, 1019.5253235670116, 914.8116281032019,
                778.3849073993592, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (4585.483486606785, 23.3514645937561, (
                23.058933333333332, 23.068520068643444, 22.648473634467177,
                21.09471424360504, 1.7862055522928368)),
            "liability_cf": (229102.80542618365, 1322.216930844847, (
                1322.216930844847, 1258.7181903973587, 1148.1899903964236,
                946.3488460710557, -70.76747658396583)),
            "net_cf": (-229102.80542618365, 1322.216930844847, (
                -1322.216930844847, -1258.7181903973587, -1148.1899903964236,
                -946.3488460710557, 70.76747658396583)),
        },
        "result_pols": {
            "pols_if": (183.51250806404482, 0.9882399999999999, (
                0.9882399999999999, 0.9205594413092529, 0.8266699505292554,
                0.7042518059565247, 0.5182405866875618)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (13.597912532593796, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.5182405866875618)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (169.91459553145103, 0.9882399999999999, (
                0.9882399999999999, 0.9205594413092529, 0.8266699505292554,
                0.7042518059565247, 0.0)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.6171711933562778, 0.6171711933562778, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.021036338276203496, 0.0009198866003993003, (
                0.0, 0.0, 0.0, 0.0, 0.0008453655786851984)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.08185916915120525, 0.003715644608863886, (
                0.0, 0.0, 0.0, 0.0, 0.0031195351800072566)),
            "pols_itt_inception": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_recovery": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_return": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_death": (0.3710688066437223, 0.002705462860141325, (
                0.0010636912291734164, 0.001401724514065793, 0.00191734463701067,
                0.0024953338663026114, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5142756859288693, 0.5142756859288693, (
                0.0, 0.0, 0.0, 0.0, 0.5142756859288693)),
            "prem_pp": (31920.000000000004, 140.00000000000003, (
                140.00000000000003, 140.00000000000003, 140.00000000000003,
                140.00000000000003, 140.00000000000003)),
            "benefit_deces_pp": (23930694.322413735, 191960.57361964192, (
                191960.57361964192, 154184.60945283825, 109907.15210558249,
                58857.544640193046, 0.0)),
        },
    },
    19: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (49.246005059077774, 0.49583244897699, (
                0.49583244897699, 0.36200448473828745, 0.2576994558948351,
                0.1786895750459326, 0.11857222755437449)),
            "pols_healthy": (49.246005059077774, 0.49583244897699, (
                0.49583244897699, 0.36200448473828745, 0.2576994558948351,
                0.1786895750459326, 0.11857222755437449)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "crd": (8926893.605665892, 91127.99859249633, (
                91127.99859249633, 73032.83071317045, 51886.82134385554, 27689.326487336915,
                0.0)),
            "premiums": (5417.060556498555, 54.541569387468904, (
                54.541569387468904, 39.82049332121162, 28.346940148431862,
                19.655853255052588, 13.042945030981194)),
            "claims_death": (4105.29143077453, 43.531469232864495, (
                43.531469232864495, 33.50057256585385, 23.968794973783176,
                12.797364815453173, 0.0)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (135.70530672356878, 1.239581122442475, (
                1.239581122442475, 0.954766766208689, 0.7299413329118222,
                0.5435816438799187, 0.38053260967351005)),
            "liability_cf": (-1176.063819000456, 12.662412421307684, (
                -9.770519032161936, -5.3651539891490785, -3.6482038417368656,
                -6.314906795719496, -12.662412421307684)),
            "net_cf": (1176.063819000456, 12.662412421307684, (
                9.770519032161936, 5.3651539891490785, 3.6482038417368656,
                6.314906795719496, 12.662412421307684)),
        },
        "result_pols": {
            "pols_if": (49.246005059077774, 0.49583244897699, (
                0.49583244897699, 0.36200448473828745, 0.2576994558948351,
                0.1786895750459326, 0.11857222755437449)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (49.246005059077774, 0.49583244897699, (
                0.49583244897699, 0.36200448473828745, 0.2576994558948351,
                0.1786895750459326, 0.11857222755437449)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_transfer": (0.0171393063950257, 0.0171393063950257, (
                0.0171393063950257, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.008886644108206367, 0.008886644108206367, (
                0.008886644108206367, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.0819645172805111, 0.00048791358844491956, (
                0.000477695877284953, 0.0004587056566029077, 0.0004619437913712471,
                0.00046217681825181837, 0.00041704808330351594)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.2964251462020478, 0.002986646408458347, (
                0.002986646408458347, 0.0021798708820913323, 0.0015509642066358288,
                0.0010745878897389658, 0.0007123939766395989)),
            "pols_itt_inception": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_recovery": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_return": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.11744278549443138, 0.11744278549443138, (
                0.0, 0.0, 0.0, 0.0, 0.11744278549443138)),
            "prem_pp": (19800.0, 110.0, (
                110.0, 110.0, 110.0, 110.0, 110.0)),
            "benefit_deces_pp": (8926893.605665892, 91127.99859249633, (
                91127.99859249633, 73032.83071317045, 51886.82134385554, 27689.326487336915,
                0.0)),
        },
    },
    20: {"rows": 174, "months": (0, 43, 86, 129, 173),
        "result_cf": {
            "pols_if": (46.322493927469765, 0.4754061068588668, (
                0.4754061068588668, 0.34896707067131166, 0.2517077779720149,
                0.17715281033794184, 0.11857222755437449)),
            "pols_healthy": (46.322493927469765, 0.4754061068588668, (
                0.4754061068588668, 0.34896707067131166, 0.2517077779720149,
                0.17715281033794184, 0.11857222755437449)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "crd": (8385928.641271006, 88798.64724849122, (
                88798.64724849122, 70821.55674224265, 50373.14766475071, 27113.686760600638,
                0.0)),
            "premiums": (5095.474332021674, 52.294671754475345, (
                52.294671754475345, 38.38637777384428, 27.68785557692164, 19.4868091371736,
                13.042945030981194)),
            "claims_death": (3851.324383309207, 41.938022755240034, (
                40.671262526399126, 33.82382333372636, 22.72853052927953,
                12.423545737965513, 0.0)),
            "claims_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (127.29807282468064, 1.188515267147167, (
                1.188515267147167, 0.9203813091405281, 0.7129697279304498,
                0.5293779343909676, 0.38053260967351005)),
            "liability_cf": (-1116.8518758877865, 12.662412421307684, (
                -10.434893960929053, -3.6421731309773904, -4.2463553197116575,
                -6.53388546481712, -12.662412421307684)),
            "net_cf": (1116.8518758877865, 12.662412421307684, (
                10.434893960929053, 3.6421731309773904, 4.2463553197116575,
                6.53388546481712, 12.662412421307684)),
        },
        "result_pols": {
            "pols_if": (46.322493927469765, 0.4754061068588668, (
                0.4754061068588668, 0.34896707067131166, 0.2517077779720149,
                0.17715281033794184, 0.11857222755437449)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (46.322493927469765, 0.4754061068588668, (
                0.4754061068588668, 0.34896707067131166, 0.2517077779720149,
                0.17715281033794184, 0.11857222755437449)),
            "pols_itt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.07914794241203044, 0.00048791358844491956, (
                0.00045801669041856005, 0.00047759220341384555, 0.00045120330142053297,
                0.0004582020087367233, 0.00041704808330351594)),
            "pols_ptia": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.27881537895240527, 0.0028636083510441878, (
                0.0028636083510441878, 0.00210115042348685, 0.0015149032923288286,
                0.0010653462272404083, 0.0007123939766395989)),
            "pols_itt_inception": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_recovery": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_itt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_to_ipt": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_cap_return": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.11744278549443138, 0.11744278549443138, (
                0.0, 0.0, 0.0, 0.0, 0.11744278549443138)),
            "prem_pp": (19140.0, 110.0, (
                110.0, 110.0, 110.0, 110.0, 110.0)),
            "benefit_deces_pp": (8385928.641271006, 88798.64724849122, (
                88798.64724849122, 70821.55674224265, 50373.14766475071, 27113.686760600638,
                0.0)),
        },
    },
    21: {"rows": 195, "months": (0, 48, 97, 145, 194),
        "result_cf": {
            "pols_if": (75.46659658208931, 0.6857046646795442, (
                0.6857046646795442, 0.49113361121350596, 0.36402034829263735,
                0.2714343711933042, 0.20118672848848568)),
            "pols_healthy": (73.50926752048838, 0.6795754594800939, (
                0.6795754594800939, 0.48319779603360496, 0.35396445981432445,
                0.25936681722623833, 0.1872446205550344)),
            "pols_itt": (1.0020542372772985, 0.005352451422174664, (
                0.005352451422174664, 0.0050176598668224175, 0.005103013789128046,
                0.005180114515766858, 0.005218973476334597)),
            "pols_ipt": (0.9552748243236543, 0.008723134457116664, (
                0.0007767537772756284, 0.0029181553130785977, 0.004952874689184858,
                0.006887439451299049, 0.008723134457116664)),
            "crd": (16143308.43215206, 153307.21009020566, (
                153307.21009020566, 121984.12724421226, 85891.14441604808,
                45984.10734146614, 0.0)),
            "premiums": (2616.0006111217263, 23.393174790370384, (
                23.28586772892545, 18.985316462934986, 14.32366732071538, 8.555631924961043,
                1.8621837165303825)),
            "claims_death": (912.7492422297876, 8.240481356001158, (
                7.914970488691673, 6.560482123708357, 4.93353029994004, 2.7998105813141607,
                0.0)),
            "claims_ptia": (75.50921343971652, 0.6913987389615844, (
                0.6563332153367152, 0.5481342562615187, 0.40583962450972305,
                0.22360135501270895, 0.0)),
            "claims_itt": (569.2054929170429, 3.0420612759333814, (
                3.0420612759333814, 2.849588078498908, 2.898310718873357, 2.942696526628137,
                2.9647607280096375)),
            "claims_ipt": (574.2616152161322, 5.232278130101075, (
                0.4787625498437475, 1.7595722797325186, 2.977639491693718,
                4.135141189467437, 5.232278130101075)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (258.63460539117045, 1.8419534366874082, (
                1.8419534366874082, 1.4962122395690518, 1.2912940645428637,
                1.1520017977831865, 1.0555325828958093)),
            "liability_cf": (-225.64044192787645, 9.351786762432525, (
                -9.351786762432525, -5.7713274851646315, -1.817053121155677,
                2.6976195252445887, 7.390387724476139)),
            "net_cf": (225.64044192787645, 9.351786762432525, (
                9.351786762432525, 5.7713274851646315, 1.817053121155677,
                -2.6976195252445887, -7.390387724476139)),
        },
        "result_pols": {
            "pols_if": (75.46659658208931, 0.6857046646795442, (
                0.6857046646795442, 0.49113361121350596, 0.36402034829263735,
                0.2714343711933042, 0.20118672848848568)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (73.50926752048838, 0.6795754594800939, (
                0.6795754594800939, 0.48319779603360496, 0.35396445981432445,
                0.25936681722623833, 0.1872446205550344)),
            "pols_itt": (1.0020542372772985, 0.005352451422174664, (
                0.005352451422174664, 0.0050176598668224175, 0.005103013789128046,
                0.005180114515766858, 0.005218973476334597)),
            "pols_ipt": (0.9552748243236543, 0.008723134457116664, (
                0.0007767537772756284, 0.0029181553130785977, 0.004952874689184858,
                0.006887439451299049, 0.008723134457116664)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.012555213928609777, 7.178166801902737e-05, (
                5.7110728557471677e-05, 5.9957428668757814e-05, 6.306744070909175e-05,
                6.493103290958145e-05, 6.641400313109035e-05)),
            "pols_ptia": (0.0012540043623041443, 7.164146233266583e-06, (
                5.708217853989864e-06, 5.991317817540351e-06, 6.3000615840577105e-06,
                6.483438675955379e-06, 6.627398965510397e-06)),
            "pols_lapse": (0.46911382129638757, 0.005940035142344134, (
                0.005940035142344134, 0.002912950743851011, 0.0021337425346396517,
                0.0015633718633382497, 0.0011285151119365161)),
            "pols_itt_inception": (0.0644539769578832, 0.0003513528130367116, (
                0.0003233815542665459, 0.00031955205554782667, 0.0003222936099119129,
                0.0003226048262634848, 0.00032343311340079893)),
            "pols_itt_recovery": (0.0454417748126522, 0.0002393027818213472, (
                0.0002393027818213472, 0.00022886106830637977, 0.00023220388302694266,
                0.00023453088664255383, 0.00023631404160290954)),
            "pols_itt_to_ipt": (0.004159882503317471, 2.2758098988527507e-05, (
                2.2758098988527507e-05, 2.061845636827461e-05, 2.10825710825039e-05,
                2.1553940168892603e-05, 2.1710494065919884e-05)),
            "pols_itt_death": (0.0021381085125050606, 1.1530815787802702e-05, (
                1.1530815787802702e-05, 1.0663377953200225e-05, 1.0865705652677087e-05,
                1.1063933819114204e-05, 1.1145997317624678e-05)),
            "pols_cap_to_ipt": (0.0045002235042762165, 2.663225000725113e-05, (
                2.4651555643571876e-05, 2.1690190292787984e-05, 2.211403225782983e-05,
                2.257397201794354e-05, 2.2524231084253353e-05)),
            "pols_cap_return": (0.008357557936512976, 4.9459892870609244e-05, (
                4.57814604809192e-05, 4.0281781972320544e-05, 4.10689170502554e-05,
                4.192309089046658e-05, 4.183071487075623e-05)),
            "pols_ipt_death": (0.0006788091269434363, 9.318524340956302e-06, (
                1.9601377552563323e-07, 1.0877811745976015e-06, 2.652634915712886e-06,
                5.1870109351230925e-06, 9.318524340956302e-06)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.19996470745279396, 0.19996470745279396, (
                0.0, 0.0, 0.0, 0.0, 0.19996470745279396)),
            "prem_pp": (6582.9603423633735, 40.46639972902647, (
                34.26531579986746, 39.29098315178286, 40.46639972902647, 32.98660953030937,
                9.945192075534447)),
            "benefit_deces_pp": (12107481.324114043, 114980.40756765424, (
                114980.40756765424, 91488.0954331592, 64418.358312036056,
                34488.080506099606, 0.0)),
        },
    },
    22: {"rows": 253, "months": (0, 63, 126, 189, 252),
        "result_cf": {
            "pols_if": (114.10758460771379, 1.0, (
                0.0, 0.6561495418201552, 0.43461715832005143, 0.29567793780819374,
                0.20118672848848568)),
            "pols_healthy": (111.96749652472604, 1.0, (
                0.0, 0.6498644990515423, 0.4257783541807459, 0.2841357325315183,
                0.1872446205550344)),
            "pols_itt": (1.1763803273872315, 0.005451395200787465, (
                0.0, 0.005269810427165702, 0.005090071632186876, 0.005212406295947532,
                0.005218973476334597)),
            "pols_ipt": (0.9637077556005191, 0.008723134457116664, (
                0.0, 0.0010152323414472184, 0.003748732507118677, 0.006329798980727873,
                0.008723134457116664)),
            "crd": (23654464.90915595, 179451.72432386296, (
                0.0, 150216.75815832554, 107783.50250802767, 58121.711804836516, 0.0)),
            "premiums": (3828.47673987503, 29.833562109069398, (
                0.0, 22.977642717793337, 17.185530819641073, 10.314442740376618,
                1.8621837165303825)),
            "claims_death": (1292.397086183987, 9.044185900152778, (
                0.0, 8.049382244556101, 6.109381364998862, 3.5543335920590793, 0.0)),
            "claims_ptia": (109.30627217614627, 0.8425033274714697, (
                0.0, 0.6735537958057656, 0.5093659046865515, 0.2873214330669027, 0.0)),
            "claims_itt": (667.7062506437486, 3.0978321418532855, (
                0.0, 2.994995790870858, 2.891083097203367, 2.9607190563527053,
                2.9647607280096375)),
            "claims_ipt": (579.642501689008, 5.232278130101075, (
                0.0, 0.6213319355864166, 2.256957337325925, 3.801609311020991,
                5.232278130101075)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (386.636239983496, 2.5562425025278084, (
                0.0, 1.9365736353430139, 1.5188523700169163, 1.2802386005391093,
                1.1540125556076917)),
            "liability_cf": (-792.7883891986442, 17.81949538114316, (
                0.0, -8.701805315631184, -3.8998907454094525, 1.569779252662169,
                7.488867697188021)),
            "net_cf": (792.7883891986442, 17.81949538114316, (
                -0.0, 8.701805315631184, 3.8998907454094525, -1.569779252662169,
                -7.488867697188021)),
        },
        "result_pols": {
            "pols_if": (114.10758460771379, 1.0, (
                0.0, 0.6561495418201552, 0.43461715832005143, 0.29567793780819374,
                0.20118672848848568)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_healthy": (111.96749652472604, 1.0, (
                0.0, 0.6498644990515423, 0.4257783541807459, 0.2841357325315183,
                0.1872446205550344)),
            "pols_itt": (1.1763803273872315, 0.005451395200787465, (
                0.0, 0.005269810427165702, 0.005090071632186876, 0.005212406295947532,
                0.005218973476334597)),
            "pols_ipt": (0.9637077556005191, 0.008723134457116664, (
                0.0, 0.0010152323414472184, 0.003748732507118677, 0.006329798980727873,
                0.008723134457116664)),
            "pols_itt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_ipt_transfer": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_death_healthy": (0.015255682799846664, 7.178166801902737e-05, (
                0.0, 5.981780776021068e-05, 6.30665490661171e-05, 6.600375313031397e-05,
                6.641400313109035e-05)),
            "pols_ptia": (0.0015239367724911462, 7.164146233266583e-06, (
                0.0, 5.978505585871256e-06, 6.301099182887339e-06, 6.591258794571927e-06,
                6.627398965510397e-06)),
            "pols_lapse": (0.7800996600871135, 0.010131634927302497, (
                0.0, 0.005680287458203934, 0.002566730626323088, 0.0017127041663361972,
                0.0011285151119365161)),
            "pols_itt_inception": (0.08032687912398595, 0.00038415340835203034, (
                0.0, 0.00033309617119262763, 0.00032870126681253434, 0.0003297063967469505,
                0.00032343311340079893)),
            "pols_itt_recovery": (0.05442656894838962, 0.00024543390583937885, (
                0.0, 0.00023579006047433002, 0.00023140696607136302, 0.00023665639571041264,
                0.00023631404160290954)),
            "pols_itt_to_ipt": (0.0047126022002313105, 2.3002476357997364e-05, (
                0.0, 2.239022836866866e-05, 2.102898340411763e-05, 2.1583246802490625e-05,
                2.1710494065919884e-05)),
            "pols_itt_death": (0.002475187604383615, 1.1706037090932804e-05, (
                0.0, 1.13483817169204e-05, 1.0840896607910253e-05, 1.1111464829231618e-05,
                1.1145997317624678e-05)),
            "pols_cap_to_ipt": (0.004726273741065612, 2.663225000725113e-05, (
                0.0, 2.6056708914180315e-05, 2.2450255405969953e-05, 2.26310190200107e-05,
                2.2524231084253353e-05)),
            "pols_cap_return": (0.008777365519121852, 4.9459892870609244e-05, (
                0.0, 4.839103084062059e-05, 4.169333146822992e-05, 4.2029035322877016e-05,
                4.183071487075623e-05)),
            "pols_ipt_death": (0.0006808252833710422, 9.318524340956302e-06, (
                0.0, 2.806303783225917e-07, 1.6685156786089988e-06, 4.422495038171276e-06,
                9.318524340956302e-06)),
            "pols_ipt_capital": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.19996470745279396, 0.19996470745279396, (
                0.0, 0.0, 0.0, 0.0, 0.19996470745279396)),
            "prem_pp": (8011.240664841982, 40.46639972902647, (
                0.0, 35.35759031510187, 40.36262212697101, 36.30111091090055,
                9.945192075534447)),
            "benefit_deces_pp": (17740848.681866966, 134588.79324289723, (
                0.0, 112662.56861874415, 80837.62688102075, 43591.283853627385, 0.0)),
        },
    },
}
# END generated fingerprint: ADE_FR_SEC
